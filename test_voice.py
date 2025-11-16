# test_stt.py
from voice.speech_to_text import SpeechToText
import time

def on_text(text):
    print(f"\n>>> YOU SAID: {text}\n")

print("Starting voice recognition...")
print("Speak normally. Results appear after you pause.\n")

stt = SpeechToText(model_size="tiny.en")

try:
    stt.start_listening(callback=on_text)
    
    # Keep running
    while True:
        time.sleep(1)
        
except KeyboardInterrupt:
    print("\nStopping...")
    stt.cleanup()