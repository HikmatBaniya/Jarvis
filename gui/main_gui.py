# gui/main_gui.py - CYBERPUNK EDITION
import sys
import os
import traceback
import threading
from datetime import datetime
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
import numpy as np
import uuid

from core.llm_client import OllamaClient
from database.connection import get_db_connection, save_message
from voice.text_to_speech import TextToSpeech
from utils.logger import logger


# =============================================================================
# GLOBAL EXCEPTION HOOK
# =============================================================================
def thread_excepthook(args):
    logger.critical(f"UNCAUGHT EXCEPTION IN THREAD: {args.exc_type.__name__}")
    logger.critical(f"Message: {args.exc_value}")
    logger.critical("".join(traceback.format_tb(args.exc_traceback)))

threading.excepthook = thread_excepthook


# =============================================================================
# CUSTOM TERMINAL MESSAGE WIDGET
# =============================================================================
class TerminalMessage(QWidget):
    def __init__(self, sender, text, is_user, timestamp):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(5)
        
        # Header with timestamp
        header = QHBoxLayout()
        
        if is_user:
            prefix = QLabel(">>> USER")
            prefix.setStyleSheet("""
                color: #00FF41; 
                font-family: 'Consolas', 'Monaco', monospace;
                font-weight: bold;
                font-size: 13px;
            """)
        else:
            prefix = QLabel("<<< JARVIS")
            prefix.setStyleSheet("""
                color: #00D9FF; 
                font-family: 'Consolas', 'Monaco', monospace;
                font-weight: bold;
                font-size: 13px;
            """)
        
        time_label = QLabel(timestamp)
        time_label.setStyleSheet("""
            color: #666;
            font-family: 'Consolas', 'Monaco', monospace;
            font-size: 11px;
        """)
        
        header.addWidget(prefix)
        header.addStretch()
        header.addWidget(time_label)
        layout.addLayout(header)
        
        # Message text
        msg = QLabel(text)
        msg.setWordWrap(True)
        msg.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        
        if is_user:
            msg.setStyleSheet("""
                color: #E0E0E0;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 13px;
                padding: 8px;
                background: rgba(0, 255, 65, 0.05);
                border-left: 3px solid #00FF41;
                border-radius: 4px;
            """)
        else:
            msg.setStyleSheet("""
                color: #E0E0E0;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 13px;
                padding: 8px;
                background: rgba(0, 217, 255, 0.05);
                border-left: 3px solid #00D9FF;
                border-radius: 4px;
            """)
        
        layout.addWidget(msg)
        
        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background: rgba(255, 255, 255, 0.1); height: 1px;")
        layout.addWidget(separator)


# =============================================================================
# ENHANCED ARC REACTOR
# =============================================================================
class ArcReactorWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(180, 180)
        self.angle = 0
        self.active = False
        self.pulse = 0
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_animation)
        self.timer.start(30)
    
    def set_active(self, active):
        self.active = active
    
    def update_animation(self):
        self.angle = (self.angle + 3) % 360
        self.pulse = (self.pulse + 0.05) % (2 * 3.14159)
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        center = QPointF(self.rect().center())
        
        # Outer glow
        if self.active:
            pulse_size = 95 + np.sin(self.pulse) * 10
            gradient = QRadialGradient(center, pulse_size)
            gradient.setColorAt(0, QColor(0, 217, 255, 80))
            gradient.setColorAt(0.8, QColor(0, 217, 255, 20))
            gradient.setColorAt(1, QColor(0, 217, 255, 0))
            painter.setBrush(gradient)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(center, pulse_size, pulse_size)
        
        # Main core
        gradient = QRadialGradient(center, 55)
        gradient.setColorAt(0, QColor(0, 255, 255, 255))
        gradient.setColorAt(0.5, QColor(0, 217, 255, 230))
        gradient.setColorAt(1, QColor(0, 150, 200, 200))
        
        painter.setBrush(gradient)
        painter.setPen(QPen(QColor(0, 255, 255), 2))
        painter.drawEllipse(center, 55, 55)
        
        # Inner dark core
        painter.setBrush(QColor(5, 10, 20))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(center, 35, 35)
        
        # Rotating arcs
        painter.setPen(QPen(QColor(0, 255, 255), 3))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        
        for i in range(6):
            start_angle = (self.angle + i * 60) * 16
            painter.drawArc(int(center.x() - 45), int(center.y() - 45), 
                          90, 90, start_angle, 40 * 16)


# =============================================================================
# ENHANCED WAVEFORM
# =============================================================================
class WaveformWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedHeight(60)
        self.data = np.zeros(150)
        self.active = False
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_wave)
        self.timer.start(30)
    
    def set_active(self, active):
        self.active = active
    
    def update_wave(self):
        if self.active:
            self.data = np.roll(self.data, -1)
            self.data[-1] = np.random.random() * 0.7 + 0.2
        else:
            self.data *= 0.95  # Smooth decay
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        width = self.width()
        height = self.height()
        center_y = height // 2
        
        # Glow effect
        painter.setPen(QPen(QColor(0, 217, 255, 50), 4))
        for i in range(len(self.data) - 1):
            x1 = int(i * width / len(self.data))
            y1 = int(center_y - self.data[i] * center_y * 0.8)
            x2 = int((i + 1) * width / len(self.data))
            y2 = int(center_y - self.data[i + 1] * center_y * 0.8)
            painter.drawLine(x1, y1, x2, y2)
        
        # Main line
        painter.setPen(QPen(QColor(0, 255, 255), 2))
        for i in range(len(self.data) - 1):
            x1 = int(i * width / len(self.data))
            y1 = int(center_y - self.data[i] * center_y * 0.8)
            x2 = int((i + 1) * width / len(self.data))
            y2 = int(center_y - self.data[i + 1] * center_y * 0.8)
            painter.drawLine(x1, y1, x2, y2)


# =============================================================================
# STT WORKER
# =============================================================================
class STTWorker(QObject):
    ready = pyqtSignal(object)
    error = pyqtSignal(str)
    progress = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.should_stop = False
    
    @pyqtSlot()
    def init_stt(self):
        try:
            self.progress.emit("INIT: Loading speech modules...")
            logger.info("STTWorker: Starting initialization...")
            
            if self.should_stop:
                return
            
            from voice.speech_to_text import SpeechToText
            
            self.progress.emit("INIT: Loading Whisper model...")
            logger.info("STTWorker: Creating SpeechToText instance...")
            
            if self.should_stop:
                return
            
            stt = SpeechToText(model_size="tiny.en")
            
            if self.should_stop:
                return
            
            self.progress.emit("READY: All systems operational")
            logger.info("STTWorker: Successfully initialized!")
            self.ready.emit(stt)
            
        except Exception as e:
            error_msg = f"ERROR: {type(e).__name__}: {str(e)}"
            logger.error(f"STT initialization failed: {error_msg}")
            logger.error(traceback.format_exc())
            self.error.emit(error_msg)
            self.ready.emit(None)
    
    def stop(self):
        self.should_stop = True
        logger.info("STTWorker: Stop requested")


# =============================================================================
# MAIN GUI - CYBERPUNK EDITION
# =============================================================================
class JarvisGUI(QMainWindow):
    text_received = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        logger.info("=== Initializing JARVIS Cyberpunk UI ===")
        
        self.setWindowTitle("J.A.R.V.I.S. - NEURAL INTERFACE")
        self.setGeometry(100, 100, 1600, 900)
        
        self.listening = False
        self.history = []
        self.message_count = 0
        self.stt = None
        self.db = None
        self.llm = None
        self.tts = None
        self.stt_worker = None
        self.stt_thread = None
        
        logger.info("Building cyberpunk UI...")
        self.init_ui()
        
        self.text_received.connect(self.handle_voice_input)
        
        self.heartbeat = QTimer()
        self.heartbeat.timeout.connect(lambda: None)
        self.heartbeat.start(1000)
        
        QTimer.singleShot(200, self.init_components)
    
    def init_tools(self):
        """Initialize tool executor"""
        try:
            from core.tool_executor import ToolExecutor
            self.tool_executor = ToolExecutor()
            logger.info("Tools initialized")
        except Exception as e:
            logger.error(f"Tools init error: {e}")
            import traceback
            traceback.print_exc()
            self.tool_executor = None
    
    def init_components(self):
        logger.info("Initializing components...")
        self.init_database()
        self.init_tools()
        self.init_llm()
        self.init_voice()
    
    def init_database(self):
        try:
            logger.info("Connecting to database...")
            self.db = get_db_connection()
            with self.db.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO conversations (session_id) VALUES (%s) RETURNING id",
                    (str(uuid.uuid4()),)
                )
                self.conv_id = cursor.fetchone()[0]
            self.db.commit()
            logger.info(f"Database connected. Conversation ID: {self.conv_id}")
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            self.db = None
            self.conv_id = 1
            QTimer.singleShot(500, lambda: self.add_message(
                "System", "Database offline - running in memory mode", False
            ))
    
    def init_llm(self):
        try:
            logger.info("Initializing LLM...")
            self.llm = OllamaClient()
            logger.info("LLM initialized")
        except Exception as e:
            logger.error(f"LLM initialization failed: {e}")
            self.llm = None
            QTimer.singleShot(500, lambda: self.add_message(
                "System", "LLM initialization failed", False
            ))
    
    def init_voice(self):
        try:
            logger.info("Initializing text-to-speech...")
            self.tts = TextToSpeech(voice="en-GB-RyanNeural", rate="-10%")
            logger.info("TTS initialized")
            QTimer.singleShot(300, lambda: self.tts.speak(
                "Neural interface online. Initializing speech recognition."
            ))

            logger.info("Starting STT background worker...")
            
            self.stt_worker = STTWorker()
            self.stt_thread = QThread()
            self.stt_worker.moveToThread(self.stt_thread)
            
            self.stt_worker.progress.connect(self.on_stt_progress)
            self.stt_worker.ready.connect(self.on_stt_ready)
            self.stt_worker.error.connect(self.on_stt_error)
            
            self.stt_thread.started.connect(self.stt_worker.init_stt)
            
            self.stt_thread.start()
            logger.info("STT worker thread started")

        except Exception as e:
            logger.error(f"Voice initialization error: {e}")
            logger.error(traceback.format_exc())
    
    def on_stt_progress(self, message):
        logger.info(f"STT Progress: {message}")
        self.status_label.setText(message)
    
    def on_stt_ready(self, stt):
        if self.stt_thread and self.stt_thread.isRunning():
            self.stt_thread.quit()
            self.stt_thread.wait(2000)
        
        if stt is None:
            logger.error("STT initialization failed!")
            self.status_label.setText("ERROR: Voice input unavailable")
            self.status_label.setStyleSheet("color: #FF0040;")
            self.voice_btn.setText("[ VOICE DISABLED ]")
            self.voice_btn.setEnabled(False)
            if self.tts:
                QTimer.singleShot(100, lambda: self.tts.speak(
                    "Speech recognition unavailable."
                ))
            return
        
        self.stt = stt
        logger.info("STT ready!")
        self.status_label.setText("STATUS: All systems operational")
        self.status_label.setStyleSheet("color: #00FF41;")
        self.voice_btn.setEnabled(True)
        self.voice_btn.setText("[ ACTIVATE VOICE ]")
        if self.tts:
            QTimer.singleShot(100, lambda: self.tts.speak("All systems operational."))
    
    def on_stt_error(self, error_msg):
        logger.error(f"STT Error: {error_msg}")
        self.status_label.setText(f"ERROR: {error_msg}")
        self.status_label.setStyleSheet("color: #FF0040;")
        self.voice_btn.setText("[ VOICE ERROR ]")
        self.voice_btn.setEnabled(False)

    # =========================================================================
    # UI CREATION - CYBERPUNK STYLE
    # =========================================================================
    def init_ui(self):
        self.setStyleSheet("""
            QMainWindow { 
                background: #0a0a0a;
            }
            QWidget { 
                color: #E0E0E0; 
                font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
            }
            QScrollBar:vertical {
                background: #0a0a0a;
                width: 12px;
                border: none;
            }
            QScrollBar::handle:vertical {
                background: #00D9FF;
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background: #00FF41;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)
        
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        main_layout.addWidget(self.create_top_bar())
        
        content = QHBoxLayout()
        content.setSpacing(15)
        content.setContentsMargins(15, 15, 15, 15)
        
        content.addWidget(self.create_chat_panel(), 3)
        content.addWidget(self.create_control_panel(), 1)
        
        main_layout.addLayout(content, 1)
        
        logger.info("Cyberpunk UI built successfully")
    
    def create_top_bar(self):
        bar = QWidget()
        bar.setFixedHeight(60)
        bar.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                stop:0 #0a0a0a, stop:0.5 #0f0f0f, stop:1 #0a0a0a);
            border-bottom: 2px solid #00D9FF;
        """)
        
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(30, 0, 30, 0)
        
        title = QLabel("J.A.R.V.I.S.")
        title.setStyleSheet("""
            font-size: 28px; 
            font-weight: bold; 
            color: #00D9FF;
            font-family: 'Consolas', monospace;
            letter-spacing: 4px;
        """)
        layout.addWidget(title)
        
        subtitle = QLabel("// NEURAL INTERFACE v2.1")
        subtitle.setStyleSheet("""
            font-size: 11px; 
            color: #666;
            margin-left: 15px;
            font-family: 'Consolas', monospace;
        """)
        layout.addWidget(subtitle)
        
        layout.addStretch()
        
        self.status_label = QLabel("INIT: Booting systems...")
        self.status_label.setStyleSheet("""
            font-size: 12px; 
            color: #FFA500;
            font-family: 'Consolas', monospace;
        """)
        layout.addWidget(self.status_label)
        
        return bar

    def create_chat_panel(self):
        panel = QWidget()
        panel.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #0f0f0f, stop:1 #0a0a0a);
            border: 1px solid #00D9FF;
            border-radius: 8px;
        """)
        
        layout = QVBoxLayout(panel)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Arc reactor and waveform
        visual_container = QWidget()
        visual_layout = QVBoxLayout(visual_container)
        visual_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        visual_layout.setSpacing(10)
        
        self.arc_reactor = ArcReactorWidget()
        visual_layout.addWidget(
            self.arc_reactor, 
            alignment=Qt.AlignmentFlag.AlignCenter
        )
        
        self.waveform = WaveformWidget()
        visual_layout.addWidget(self.waveform)
        
        layout.addWidget(visual_container)
        
        # Terminal display (ScrollArea with messages)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                background: #050505;
                border: 1px solid #00D9FF;
                border-radius: 6px;
            }
        """)
        
        self.messages_widget = QWidget()
        self.messages_layout = QVBoxLayout(self.messages_widget)
        self.messages_layout.setSpacing(0)
        self.messages_layout.setContentsMargins(10, 10, 10, 10)
        self.messages_layout.addStretch()
        
        scroll.setWidget(self.messages_widget)
        layout.addWidget(scroll, 1)
        
        # Input field
        input_container = QWidget()
        input_container.setStyleSheet("""
            background: #0a0a0a;
            border: 1px solid #00D9FF;
            border-radius: 6px;
        """)
        input_layout = QHBoxLayout(input_container)
        input_layout.setContentsMargins(5, 5, 5, 5)
        
        prompt_label = QLabel(">>>")
        prompt_label.setStyleSheet("""
            color: #00FF41;
            font-size: 14px;
            font-weight: bold;
            padding: 0 5px;
        """)
        input_layout.addWidget(prompt_label)
        
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Enter command or query...")
        self.input_field.setStyleSheet("""
            QLineEdit {
                background: transparent;
                border: none;
                color: #E0E0E0;
                font-size: 13px;
                font-family: 'Consolas', monospace;
                padding: 8px;
            }
            QLineEdit::placeholder {
                color: #444;
            }
        """)
        self.input_field.returnPressed.connect(self.send_text_message)
        input_layout.addWidget(self.input_field)
        
        send_btn = QPushButton("SEND")
        send_btn.setStyleSheet("""
            QPushButton {
                background: #00D9FF;
                color: #000;
                border: none;
                padding: 8px 20px;
                font-weight: bold;
                font-size: 12px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background: #00FF41;
            }
            QPushButton:pressed {
                background: #00B8D4;
            }
        """)
        send_btn.clicked.connect(self.send_text_message)
        input_layout.addWidget(send_btn)
        
        layout.addWidget(input_container)
        
        # Voice button
        voice_layout = QHBoxLayout()
        voice_layout.addStretch()
        
        self.voice_btn = QPushButton("[ INITIALIZING... ]")
        self.voice_btn.setCheckable(True)
        self.voice_btn.clicked.connect(self.toggle_listening)
        self.voice_btn.setEnabled(False)
        self.voice_btn.setStyleSheet("""
            QPushButton {
                background: #1a1a1a;
                color: #666;
                border: 2px solid #333;
                padding: 12px 40px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 6px;
                font-family: 'Consolas', monospace;
            }
            QPushButton:enabled {
                background: #00FF41;
                color: #000;
                border: 2px solid #00FF41;
            }
            QPushButton:enabled:hover {
                background: #00D9FF;
                border: 2px solid #00D9FF;
            }
            QPushButton:checked {
                background: #FF0040;
                color: #FFF;
                border: 2px solid #FF0040;
            }
        """)
        voice_layout.addWidget(self.voice_btn)
        voice_layout.addStretch()
        layout.addLayout(voice_layout)
        
        return panel

    def create_control_panel(self):
        panel = QWidget()
        panel.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #0f0f0f, stop:1 #0a0a0a);
            border: 1px solid #00D9FF;
            border-radius: 8px;
        """)
        
        layout = QVBoxLayout(panel)
        layout.setSpacing(25)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("// VOICE SETTINGS")
        title.setStyleSheet("""
            font-size: 14px; 
            font-weight: bold; 
            color: #00D9FF;
            border-bottom: 1px solid #00D9FF;
            padding-bottom: 8px;
        """)
        layout.addWidget(title)
        
        # Sensitivity
        sens_label = QLabel("Sensitivity:")
        sens_label.setStyleSheet("color: #999; font-size: 11px;")
        layout.addWidget(sens_label)
        
        self.sensitivity_slider = QSlider(Qt.Orientation.Horizontal)
        self.sensitivity_slider.setRange(5, 50)
        self.sensitivity_slider.setValue(15)
        self.sensitivity_slider.valueChanged.connect(self.update_sensitivity)
        self.sensitivity_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: #1a1a1a;
                height: 4px;
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                background: #00D9FF;
                width: 14px;
                height: 14px;
                margin: -5px 0;
                border-radius: 7px;
            }
            QSlider::handle:horizontal:hover {
                background: #00FF41;
            }
        """)
        layout.addWidget(self.sensitivity_slider)
        
        self.sensitivity_label = QLabel("0.015")
        self.sensitivity_label.setStyleSheet("""
            color: #00D9FF; 
            font-size: 12px;
            font-family: 'Consolas', monospace;
        """)
        layout.addWidget(self.sensitivity_label)
        
        # Silence Duration
        silence_label = QLabel("Silence Duration (s):")
        silence_label.setStyleSheet("color: #999; font-size: 11px;")
        layout.addWidget(silence_label)
        
        self.silence_slider = QSlider(Qt.Orientation.Horizontal)
        self.silence_slider.setRange(5, 30)
        self.silence_slider.setValue(15)
        self.silence_slider.valueChanged.connect(self.update_silence)
        self.silence_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: #1a1a1a;
                height: 4px;
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                background: #00D9FF;
                width: 14px;
                height: 14px;
                margin: -5px 0;
                border-radius: 7px;
            }
            QSlider::handle:horizontal:hover {
                background: #00FF41;
            }
        """)
        layout.addWidget(self.silence_slider)
        
        self.silence_label = QLabel("1.5")
        self.silence_label.setStyleSheet("""
            color: #00D9FF; 
            font-size: 12px;
            font-family: 'Consolas', monospace;
        """)
        layout.addWidget(self.silence_label)
        
        layout.addStretch()
        
        # Statistics
        stats_title = QLabel("// STATISTICS")
        stats_title.setStyleSheet("""
            font-size: 14px; 
            font-weight: bold; 
            color: #00D9FF;
            border-bottom: 1px solid #00D9FF;
            padding-bottom: 8px;
        """)
        layout.addWidget(stats_title)
        
        self.msg_count_label = QLabel("Messages: 0")
        self.msg_count_label.setStyleSheet("""
            color: #999;
            font-size: 12px;
            font-family: 'Consolas', monospace;
        """)
        layout.addWidget(self.msg_count_label)
        
        return panel

    # =========================================================================
    # CONTROLS
    # =========================================================================
    def update_sensitivity(self, value):
        threshold = value / 1000.0
        self.sensitivity_label.setText(f"{threshold:.3f}")
        if self.stt:
            self.stt.ENERGY_THRESHOLD = threshold
    
    def update_silence(self, value):
        duration = value / 10.0
        self.silence_label.setText(f"{duration:.1f}")
        if self.stt:
            self.stt.SILENCE_DURATION = duration
    
    def toggle_listening(self):
        if not self.stt:
            return
        
        self.listening = not self.listening
        
        if self.listening:
            logger.info("Starting voice listening...")
            self.voice_btn.setText("[ LISTENING... ]")
            self.arc_reactor.set_active(True)
            self.waveform.set_active(True)
            self.stt.start_listening(callback=self.on_voice_detected)
        else:
            logger.info("Stopping voice listening...")
            self.voice_btn.setText("[ ACTIVATE VOICE ]")
            self.arc_reactor.set_active(False)
            self.waveform.set_active(False)
            self.stt.stop_listening()
    
    def on_voice_detected(self, text):
        logger.info(f"Voice detected: {text}")
        self.text_received.emit(text)
    
    def handle_voice_input(self, text):
        self.add_message("You", text, True)
        self.process_message(text)

    # =========================================================================
    # MESSAGE HANDLING
    # =========================================================================
    def send_text_message(self):
        text = self.input_field.text().strip()
        if not text:
            return
        
        self.input_field.clear()
        self.add_message("You", text, True)
        self.process_message(text)
    
    def remove_message_widget(self, widget):
        """Remove a specific message widget from layout"""
        for i in range(self.messages_layout.count()):
            item = self.messages_layout.itemAt(i)
            if item and item.widget() is widget:
                widget.deleteLater()
                self.messages_layout.takeAt(i)
                break
    
    
        """Process user message and get AI response (with tools!)"""
        if self.db:
            try:
                save_message(self.db, self.conv_id, "user", text)
            except Exception as e:
                logger.error(f"Failed to save message: {e}")
        
        if not self.llm:
            self.add_message("Jarvis", "LLM is not available.", False)
            return
        
        try:
            from mcp_servers.tools import TOOL_DEFINITIONS
            
            messages = self.history + [{"role": "user", "content": text}]
            thinking_widget = self.add_message("Jarvis", "Processing...", False)
            
            logger.info("Calling LLM with tools...")
            response = self.llm.chat_with_tools(
                messages, 
                tools=TOOL_DEFINITIONS,
                max_tokens=300
            )
            
            message = response.get('message', {})
            tool_calls = message.get('tool_calls', [])
            
            if tool_calls and self.tool_executor:
                logger.info(f"LLM requested {len(tool_calls)} tool(s)")
                
                self.remove_message_widget(thinking_widget)
                tool_names = [tc['function']['name'] for tc in tool_calls]
                self.add_message("System", f"[TOOL] Executing: {', '.join(tool_names)}", False)
                
                tool_results = self.tool_executor.parse_and_execute(tool_calls)
                for r in tool_results:
                    logger.info(f"TOOL RESULT: {r}")
                
                tool_messages = messages.copy()
                tool_messages.append({
                    "role": "assistant",
                    "content": message.get('content', ''),
                    "tool_calls": tool_calls
                })
                for result in tool_results:
                    tool_messages.append(result)
                
                analyzing_widget = self.add_message("Jarvis", "Analyzing results...", False)
                
                # â† FIXED: Added tools=TOOL_DEFINITIONS
                response = self.llm.chat_with_tools(
                    tool_messages,
                    tools=TOOL_DEFINITIONS,
                    max_tokens=500
                )
                self.remove_message_widget(analyzing_widget)
            else:
                self.remove_message_widget(thinking_widget)
            
            reply = response['message']['content'].strip()
        
            if not reply or reply.startswith('[') or reply.startswith('{'):
                reply = "I attempted to use a tool but encountered an issue."
            
            if "sir" not in reply.lower() and self.message_count % 3 == 0:
                reply = "Certainly, sir. " + reply
            
            self.history.append({"role": "user", "content": text})
            self.history.append({"role": "assistant", "content": reply})
            if len(self.history) > 20:
                self.history = self.history[-20:]
            
            self.add_message("Jarvis", reply, False)
            if self.tts:
                QTimer.singleShot(100, lambda: self.tts.speak(reply))
            
            if self.db:
                try:
                    save_message(self.db, self.conv_id, "assistant", reply)
                except: pass
            
            self.message_count += 1
            self.msg_count_label.setText(f"Messages: {self.message_count}")
            
        except Exception as e:
            logger.error(f"Failed to process message: {e}")
            import traceback
            traceback.print_exc()
            error_msg = "My apologies, sir. I'm experiencing technical difficulties."
            self.add_message("Jarvis", error_msg, False)
            if self.tts:
                self.tts.speak(error_msg)

    def process_message(self, text):
        """Process user message and get AI response (with tools!)"""
        if self.db:
            try:
                save_message(self.db, self.conv_id, "user", text)
            except Exception as e:
                logger.error(f"Failed to save message: {e}")
        
        if not self.llm:
            self.add_message("Jarvis", "LLM is not available.", False)
            return
        
        try:
            from mcp_servers.tools import TOOL_DEFINITIONS
            
            messages = self.history + [{"role": "user", "content": text}]
            thinking_widget = self.add_message("Jarvis", "Processing...", False)
            
            logger.info("Calling LLM with tools...")
            response = self.llm.chat_with_tools(
                messages, 
                tools=TOOL_DEFINITIONS,
                max_tokens=300
            )
            
            message = response.get('message', {})
            tool_calls = message.get('tool_calls', [])
            
            if tool_calls and self.tool_executor:
                logger.info(f"LLM requested {len(tool_calls)} tool(s)")
                
                self.remove_message_widget(thinking_widget)
                tool_names = [tc['function']['name'] for tc in tool_calls]
                self.add_message("System", f"[TOOL] Executing: {', '.join(tool_names)}", False)
                
                tool_results = self.tool_executor.parse_and_execute(tool_calls)
                for r in tool_results:
                    logger.info(f"TOOL RESULT: {r}")
                
                tool_messages = messages.copy()
                tool_messages.append({
                    "role": "assistant",
                    "content": message.get('content', ''),
                    "tool_calls": tool_calls
                })
                for result in tool_results:
                    tool_messages.append(result)
                
                analyzing_widget = self.add_message("Jarvis", "Analyzing results...", False)
                
                # CRITICAL: Use regular chat() method without tools for final response
                response = self.llm.chat(
                    tool_messages,
                    max_tokens=500
                )
                self.remove_message_widget(analyzing_widget)
            else:
                self.remove_message_widget(thinking_widget)
            
            reply = response['message']['content'].strip()
            
            # Clean up any XML/JSON artifacts that slip through
            if reply.startswith('<') or reply.startswith('[') or reply.startswith('{'):
                reply = "I found the information but had trouble formatting the response. Please try asking again."
            
            if "sir" not in reply.lower() and self.message_count % 3 == 0:
                reply = "Certainly, sir. " + reply
            
            self.history.append({"role": "user", "content": text})
            self.history.append({"role": "assistant", "content": reply})
            if len(self.history) > 20:
                self.history = self.history[-20:]
            
            self.add_message("Jarvis", reply, False)
            if self.tts:
                QTimer.singleShot(100, lambda: self.tts.speak(reply))
            
            if self.db:
                try:
                    save_message(self.db, self.conv_id, "assistant", reply)
                except: pass
            
            self.message_count += 1
            self.msg_count_label.setText(f"Messages: {self.message_count}")
            
        except Exception as e:
            logger.error(f"Failed to process message: {e}")
            import traceback
            traceback.print_exc()
            error_msg = "My apologies, sir. I'm experiencing technical difficulties."
            self.add_message("Jarvis", error_msg, False)
            if self.tts:
                self.tts.speak(error_msg)

    def add_message(self, sender, text, is_user):
        timestamp = datetime.now().strftime("%H:%M:%S")
        msg_widget = TerminalMessage(sender, text, is_user, timestamp)
        
        count = self.messages_layout.count()
        if count > 0:
            item = self.messages_layout.takeAt(count - 1)
            if item and item.widget():
                item.widget().deleteLater()
        
        self.messages_layout.addWidget(msg_widget)
        self.messages_layout.addStretch()
        QTimer.singleShot(50, self.scroll_to_bottom)
        return msg_widget

    def scroll_to_bottom(self):
        scroll = self.findChild(QScrollArea)
        if scroll:
            scrollbar = scroll.verticalScrollBar()
            scrollbar.setValue(scrollbar.maximum())

    # =========================================================================
    # CLEANUP
    # =========================================================================
    def closeEvent(self, event):
        logger.info("Shutting down JARVIS...")
        if self.stt:
            try:
                self.stt.cleanup()
                logger.info("STT cleaned up")
            except Exception as e:
                logger.error(f"STT cleanup error: {e}")
        
        if self.stt_worker:
            self.stt_worker.stop()
        
        if self.stt_thread and self.stt_thread.isRunning():
            self.stt_thread.quit()
            if not self.stt_thread.wait(3000):
                logger.warning("STT thread did not stop gracefully")
        
        if self.db:
            try:
                self.db.close()
                logger.info("Database closed")
            except Exception as e:
                logger.error(f"Database close error: {e}")
        
        if self.heartbeat:
            self.heartbeat.stop()
        
        logger.info("JARVIS shutdown complete")
        event.accept()


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================
def main():
    logger.info("=" * 60)
    logger.info("JARVIS NEURAL INTERFACE - CYBERPUNK EDITION")
    logger.info("=" * 60)
    
    def exception_hook(exctype, value, tb):
        logger.error(f"UNCAUGHT EXCEPTION: {exctype.__name__}: {value}")
        logger.error(''.join(traceback.format_tb(tb)))
    
    sys.excepthook = exception_hook
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(10, 10, 10))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(224, 224, 224))
    palette.setColor(QPalette.ColorRole.Base, QColor(15, 15, 15))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(20, 20, 20))
    palette.setColor(QPalette.ColorRole.Text, QColor(224, 224, 224))
    palette.setColor(QPalette.ColorRole.Button, QColor(20, 20, 20))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(224, 224, 224))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(0, 217, 255))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor(0, 0, 0))
    app.setPalette(palette)
    
    window = JarvisGUI()
    window.show()
    
    logger.info("GUI displayed")
    logger.info("Event loop starting...")
    logger.info("=" * 60)
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()