# scripts/download_voice.py
import os
import urllib.request
from pathlib import Path

VOICE = "en_US-lessac-medium"

FILES = {
    f"{VOICE}.onnx": f"https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/{VOICE}.onnx",
    f"{VOICE}.onnx.json": f"https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/{VOICE}.onnx.json"
}

def download():
    os.makedirs("voices", exist_ok=True)
    for name, url in FILES.items():
        path = Path("voices") / name
        if not path.exists():
            print(f"Downloading {name}...")
            urllib.request.urlretrieve(url, path)
            print(f"Saved to {path}")
        else:
            print(f"{name} already exists")

if __name__ == "__main__":
    download()
    print("\nAll voice files ready! Run: python main.py")