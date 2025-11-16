# voice/speech_to_text.py (OpenAI Whisper version)
import pyaudio
import numpy as np
import whisper  # pip install openai-whisper
from utils.logger import logger
import threading
import queue
import time
import traceback

class SpeechToText:
    def __init__(self, model_size="tiny.en"):
        logger.info("🎤 Initializing Speech-to-Text (OpenAI Whisper)...")
        
        # Audio settings
        self.CHUNK = 1024
        self.RATE = 16000
        self.CHANNELS = 1
        
        # Thresholds
        self.ENERGY_THRESHOLD = 0.015
        self.SILENCE_DURATION = 1.5
        self.MIN_AUDIO_LENGTH = 0.5
        
        # State
        self.listening = False
        self.audio_queue = queue.Queue()
        
        # Load Whisper (OpenAI version - more stable)
        try:
            logger.info(f"Loading OpenAI Whisper model: {model_size}")
            # Convert "tiny.en" to "tiny" for OpenAI Whisper
            model_name = model_size.replace(".en", "")
            self.model = whisper.load_model(model_name)
            logger.info("✓ OpenAI Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"CRITICAL: Whisper loading failed: {e}")
            logger.error(traceback.format_exc())
            raise Exception(f"Failed to load Whisper: {e}")
        
        # Setup PyAudio
        try:
            self.p = pyaudio.PyAudio()
            self.device_index = 1  # Your AMD Audio Device
            logger.info(f"Using device 1: Microphone Array (AMD Audio Dev)")
        except Exception as e:
            logger.error(f"PyAudio init failed: {e}")
            raise
    
    def start_listening(self, callback):
        """Start listening continuously"""
        if self.listening:
            logger.warning("Already listening!")
            return
        
        self.listening = True
        self.callback = callback
        
        # Start audio stream thread
        self.stream_thread = threading.Thread(target=self._stream_audio, daemon=True)
        self.stream_thread.start()
        
        # Start processing thread
        self.process_thread = threading.Thread(target=self._process_audio, daemon=True)
        self.process_thread.start()
        
        logger.info("🎤 Started listening...")
    
    def _stream_audio(self):
        """Continuously capture audio from microphone"""
        stream = None
        try:
            stream = self.p.open(
                format=pyaudio.paInt16,
                channels=self.CHANNELS,
                rate=self.RATE,
                input=True,
                frames_per_buffer=self.CHUNK,
                input_device_index=self.device_index
            )
            
            logger.info("✓ Audio stream opened")
            
            while self.listening:
                try:
                    data = stream.read(self.CHUNK, exception_on_overflow=False)
                    self.audio_queue.put(data)
                except Exception as e:
                    logger.error(f"Stream read error: {e}")
                    time.sleep(0.1)
            
            if stream:
                stream.stop_stream()
                stream.close()
            logger.info("Audio stream closed")
            
        except Exception as e:
            logger.error(f"Failed to open audio stream: {e}")
            self.listening = False
    
    def _process_audio(self):
        """Process audio and detect speech"""
        audio_buffer = []
        silence_chunks = 0
        speech_detected = False
        
        chunks_per_second = self.RATE / self.CHUNK
        silence_threshold = int(self.SILENCE_DURATION * chunks_per_second)
        min_chunks = int(self.MIN_AUDIO_LENGTH * chunks_per_second)
        
        logger.info(f"VAD params: silence={silence_threshold} chunks, min={min_chunks} chunks")
        
        while self.listening:
            try:
                if self.audio_queue.empty():
                    time.sleep(0.01)
                    continue
                
                data = self.audio_queue.get(timeout=0.1)
                audio_np = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0
                
                # Calculate energy
                energy = np.sqrt(np.mean(audio_np ** 2))
                
                # Detect speech
                if energy > self.ENERGY_THRESHOLD:
                    if not speech_detected:
                        logger.debug("🗣️ Speech started")
                        speech_detected = True
                    
                    audio_buffer.append(audio_np)
                    silence_chunks = 0
                else:
                    if speech_detected:
                        silence_chunks += 1
                        audio_buffer.append(audio_np)
                        
                        if silence_chunks >= silence_threshold:
                            if len(audio_buffer) >= min_chunks:
                                logger.info(f"🛑 Speech ended ({len(audio_buffer)} chunks)")
                                self._transcribe_buffer(audio_buffer)
                            
                            audio_buffer = []
                            silence_chunks = 0
                            speech_detected = False
                
                # Prevent buffer overflow
                max_buffer = int(30 * chunks_per_second)
                if len(audio_buffer) > max_buffer:
                    logger.warning("Buffer too large, forcing transcription")
                    self._transcribe_buffer(audio_buffer)
                    audio_buffer = []
                    silence_chunks = 0
                    speech_detected = False
                
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Process error: {e}")
                time.sleep(0.1)
    
    def _transcribe_buffer(self, buffer):
        """Transcribe audio buffer"""
        try:
            audio_np = np.concatenate(buffer)
            logger.info(f"🔊 Transcribing {len(audio_np)/self.RATE:.1f}s of audio...")
            
            # OpenAI Whisper transcription
            result = self.model.transcribe(
                audio_np,
                language="en",
                fp16=False  # Disable FP16 for CPU
            )
            
            text = result["text"].strip()
            
            if text:
                logger.info(f"✓ Transcribed: {text}")
                if self.callback:
                    self.callback(text)
            else:
                logger.debug("(empty transcription)")
                
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            logger.error(traceback.format_exc())
    
    def stop_listening(self):
        """Stop listening"""
        logger.info("Stopping listener...")
        self.listening = False
    
    def cleanup(self):
        """Cleanup resources"""
        self.stop_listening()
        time.sleep(0.5)
        if hasattr(self, 'p'):
            self.p.terminate()
        logger.info("STT cleanup complete")