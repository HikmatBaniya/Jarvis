# voice/text_to_speech.py
import edge_tts
import pygame
import asyncio
import tempfile
import os
import threading
from utils.logger import logger

class TextToSpeech:
    def __init__(self, voice="en-GB-RyanNeural", rate="-10%"):
        self.voice = voice
        self.rate = rate
        pygame.mixer.init(frequency=24000)
        logger.info(f"Edge TTS initialized: voice={voice}, rate={rate}")

    async def _speak_async(self, text):
        try:
            # Use mkstemp to keep file alive
            fd, tmp_file_path = tempfile.mkstemp(suffix=".mp3", prefix="jarvis_")
            os.close(fd)  # Close fd, keep path

            communicate = edge_tts.Communicate(text, self.voice, rate=self.rate)
            await communicate.save(tmp_file_path)

            pygame.mixer.music.load(tmp_file_path)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                await asyncio.sleep(0.1)

            # Clean up
            try:
                os.unlink(tmp_file_path)
            except:
                pass

        except Exception as e:
            logger.error(f"TTS error: {e}")

    def speak(self, text):
        if not text.strip():
            return
        thread = threading.Thread(target=lambda: asyncio.run(self._speak_async(text)), daemon=True)
        thread.start()

    def stop(self):
        pygame.mixer.music.stop()