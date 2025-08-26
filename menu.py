import sys, os
from PyQt5.QtWidgets import QWidget, QLabel, QPushButton, QGraphicsDropShadowEffect
from PyQt5.QtGui import QFontDatabase, QFont, QPixmap, QColor
from PyQt5.QtCore import Qt
import wmi, threading, time

def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

class GPUDiagnosticMenu(QWidget):
    def __init__(self, parent, back_callback):
        super().__init__(parent)
        self.setGeometry(0, 0, 600, 600)
        self.setStyleSheet('background: transparent;')

        # Background
        bg_label = QLabel(self)
        bg_pixmap = QPixmap(resource_path('resource/background/circuitbackground.png'))
        if not bg_pixmap.isNull():
            bg_label.setPixmap(bg_pixmap.scaled(600, 600, Qt.IgnoreAspectRatio, Qt.SmoothTransformation))
        bg_label.setGeometry(0, 0, 600, 600)
        bg_label.lower()

        # Title font
        font_id = QFontDatabase.addApplicationFont(resource_path('resource/fonts/CobraroDemo-1jrDg.ttf'))
        font_family = QFontDatabase.applicationFontFamilies(font_id)[0] if font_id != -1 else 'Arial'

        # Title
        title_label = QLabel('GPU Diagnostic', self)
        title_label.setFont(QFont(font_family, 52))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setGeometry(0, 30, 600, 60)
        title_label.setStyleSheet('color: #222; background: transparent;')

        # GPU Info
        self.gpu_info_label = QLabel('', self)
        self.gpu_info_label.setFont(QFont('Arial', 18, QFont.Bold))
        self.gpu_info_label.setGeometry(50, 110, 500, 60)
        self.gpu_info_label.setStyleSheet('''
            background: rgba(255,255,255,0.85);
            border-radius: 10px;
            padding: 8px;
            color: #111;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.25);
        ''')

        # GPU Health
        self.gpu_health_label = QLabel('', self)
        self.gpu_health_label.setFont(QFont('Arial', 16))
        self.gpu_health_label.setGeometry(50, 180, 500, 50)
        self.gpu_health_label.setStyleSheet('''
            background: rgba(255,255,255,0.85);
            border-radius: 10px;
            padding: 6px;
            color: #111;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.25);
        ''')

        # Log Box
        self.log_label = QLabel('', self)
        self.log_label.setFont(QFont('Arial', 14))
        self.log_label.setGeometry(50, 240, 500, 220)
        self.log_label.setStyleSheet('''
            background: rgba(248,248,248,0.9);
            border-radius: 10px;
            padding: 8px;
            color: #111;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.2);
        ''')
        self.log_label.setWordWrap(True)

        # Back Button
        back_btn = QPushButton('Back', self)
        back_btn.setGeometry(250, 530, 100, 40)
        back_btn.setStyleSheet('background: #ccc; border-radius: 8px; font-size: 16px;')
        back_btn.clicked.connect(back_callback)

        self.running = True
        self.update_thread = threading.Thread(target=self.update_gpu_info, daemon=True)
        self.update_thread.start()

    def update_gpu_info(self):
        import pythoncom
        pythoncom.CoInitialize()
        while self.running:
            try:
                c = wmi.WMI()
                gpus = c.Win32_VideoController()
                if gpus:
                    gpu = gpus[0]
                    info = f"Brand/Model: {gpu.Name}\nDriver Version: {gpu.DriverVersion}"
                    vram = getattr(gpu, 'AdapterRAM', None)
                    if vram is not None and vram > 0:
                        vram_str = f"{int(vram)//(1024**2)} MB"
                    else:
                        vram_str = "Unknown"
                    health = f"VRAM: {vram_str} | Status: {gpu.Status}"
                    self.gpu_info_label.setText(info)
                    self.gpu_health_label.setText(health)
                    log = f"Last Update: {time.strftime('%H:%M:%S')}\n"
                    log += f"Current Refresh Rate: {getattr(gpu, 'CurrentRefreshRate', 'N/A')}\n"
                    log += f"Video Processor: {getattr(gpu, 'VideoProcessor', 'N/A')}\n"
                    log += f"Errors: {'None' if gpu.Status == 'OK' else gpu.Status}"
                    self.log_label.setText(log)
                else:
                    self.gpu_info_label.setText("No GPU detected.")
                    self.gpu_health_label.setText("")
                    self.log_label.setText(f"Last Update: {time.strftime('%H:%M:%S')}\nNo GPU found.")
            except Exception as e:
                self.gpu_info_label.setText("Error detecting GPU.")
                self.gpu_health_label.setText("")
                self.log_label.setText(str(e))
            time.sleep(5)

    def closeEvent(self, event):
        self.running = False
        event.accept()

# You can add more menu classes here, e.g. NextDriveMenu
