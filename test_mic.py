#!/usr/bin/env python3
"""
Test script to verify Whisper can load without crashing
Run this BEFORE the GUI to diagnose issues
"""

import sys
import traceback

print("=" * 60)
print("WHISPER MODEL LOADING TEST")
print("=" * 60)

print("\n1. Testing imports...")
try:
    from faster_whisper import WhisperModel
    print("✓ faster_whisper imported successfully")
except Exception as e:
    print(f"✗ Import failed: {e}")
    traceback.print_exc()
    sys.exit(1)

print("\n2. Testing model loading with float32...")
try:
    print("   Loading tiny.en with float32 (safest option)...")
    model = WhisperModel(
        "tiny.en",
        device="cpu",
        compute_type="float32",
        num_workers=1
    )
    print("✓ Model loaded with float32")
except Exception as e:
    print(f"✗ float32 failed: {e}")
    traceback.print_exc()
    sys.exit(1)

print("\n3. Testing model loading with int8...")
try:
    print("   Loading tiny.en with int8 (faster option)...")
    model = WhisperModel(
        "tiny.en",
        device="cpu",
        compute_type="int8",
        num_workers=1
    )
    print("✓ Model loaded with int8")
except Exception as e:
    print(f"✗ int8 failed: {e}")
    print("   (This is OK - we'll use float32)")

print("\n4. Testing basic transcription...")
try:
    import numpy as np
    # Create 1 second of silence
    audio = np.zeros(16000, dtype=np.float32)
    segments, info = model.transcribe(audio, language="en")
    result = " ".join([seg.text for seg in segments])
    print(f"✓ Transcription works (result: '{result}')")
except Exception as e:
    print(f"✗ Transcription failed: {e}")
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("ALL TESTS PASSED! Whisper is working correctly.")
print("You can now run the GUI application.")
print("=" * 60)