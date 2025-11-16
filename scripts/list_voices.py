from voice.text_to_speech import TextToSpeech

tts = TextToSpeech()
voices = tts.engine.getProperty('voices')

print("AVAILABLE VOICES:")
for i, v in enumerate(voices):
    print(f"[{i}] {v.name}")
    print(f"     ID: {v.id}")
    print(f"     Lang: {getattr(v, 'languages', 'N/A')}")
    print()