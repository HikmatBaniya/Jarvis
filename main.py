# main.py
import uuid
from datetime import datetime
import time
import torch
import threading
import queue
import msvcrt

from core.llm_client import chat_with_ollama
from database.connection import get_db_connection, save_message
from voice.text_to_speech import TextToSpeech
from voice.speech_to_text import SpeechToText
from utils.logger import logger


def main():
    logger.info("Jarvis starting up...")

    # === 1. TTS ===
    tts = TextToSpeech(voice="en-GB-RyanNeural", rate="-10%")
    tts.speak("Jarvis online. Always listening. Speak freely.")
    print("Jarvis online. (Always Listening)")

    # === 2. STT THREAD (NO WAKE WORD) ===
    input_queue = queue.Queue()

   # In stt_worker():
    def stt_worker():
        try:
            stt = SpeechToText(model_size="tiny.en", device_index=2)
            while True:
                try:
                    text = stt.listen()
                    if text and len(text.strip()) > 1:
                        input_queue.put(("voice", text.strip()))
                except Exception as e:
                    logger.error(f"STT error: {e}")
                    time.sleep(0.1)
        except Exception as e:
            logger.error(f"STT failed: {e}")
    threading.Thread(target=stt_worker, daemon=True).start()
    time.sleep(3)

    # === 3. DB ===
    conn = get_db_connection()
    with conn.cursor() as cursor:
        session_id = str(uuid.uuid4())
        cursor.execute("INSERT INTO conversations (session_id) VALUES (%s) RETURNING id", (session_id,))
        conv_id = cursor.fetchone()[0]
    conn.commit()

    # === 4. MAIN LOOP ===
    history = []
    text_buffer = ""

    print("\nSpeak or type → ", end="", flush=True)
    try:
        while True:
            # Voice input
            try:
                src, msg = input_queue.get_nowait()
                process_input(msg, src, tts, conn, conv_id, history)
                print("\nSpeak or type → ", end="", flush=True)
                text_buffer = ""
            except queue.Empty:
                pass

            # Text input
            if msvcrt.kbhit():
                char = msvcrt.getch().decode('utf-8', errors='ignore')
                if char == '\r':
                    if text_buffer.strip():
                        process_input(text_buffer.strip(), "text", tts, conn, conv_id, history)
                        text_buffer = ""
                    print("\nSpeak or type → ", end="", flush=True)
                elif char == '\x08':
                    if text_buffer:
                        text_buffer = text_buffer[:-1]
                        print("\b \b", end="", flush=True)
                else:
                    text_buffer += char
                    print(char, end="", flush=True)

            time.sleep(0.01)

    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        tts.stop()
        conn.close()


def process_input(user_input, source, tts, conn, conv_id, history):
    if user_input.lower() in ["quit", "exit", "bye"]:
        tts.speak("Goodbye, sir.")
        raise SystemExit

    print(f"\nYou ({source}): {user_input}")
    save_message(conn, conv_id, "user", user_input)
    response = chat_with_ollama(user_input, history)
    reply = "Certainly, sir. " + response
    print(f"Jarvis: {reply}")
    tts.speak(reply)
    save_message(conn, conv_id, "assistant", reply)
    history.append({"role": "user", "content": user_input})
    history.append({"role": "assistant", "content": reply})
    if len(history) > 20:
        history = history[-20:]


if __name__ == "__main__":
    main()