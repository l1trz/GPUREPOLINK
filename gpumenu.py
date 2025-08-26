from PyQt5.QtWidgets import QWidget, QLabel, QPushButton
from PyQt5.QtGui import QFontDatabase, QFont, QPixmap
from PyQt5.QtCore import Qt, QTimer
import subprocess, time

class GPUDiagnosticMenu(QWidget):
    def __init__(self, parent, back_callback):
        super().__init__(parent)
        self.setGeometry(0, 0, 600, 600)
        self.setStyleSheet('background: transparent;')

        # Background
        bg_label = QLabel(self)
        bg_pixmap = QPixmap('resource/background/circuitbackground.png')
        if not bg_pixmap.isNull():
            bg_label.setPixmap(bg_pixmap.scaled(600, 600, Qt.IgnoreAspectRatio, Qt.SmoothTransformation))
        bg_label.setGeometry(0, 0, 600, 600)
        bg_label.lower()

        # Font
        font_id = QFontDatabase.addApplicationFont('resource/fonts/CobraroDemo-1jrDg.ttf')
        font_family = QFontDatabase.applicationFontFamilies(font_id)[0] if font_id != -1 else 'Arial'

        # Title
        title_label = QLabel('GPU Diagnostic', self)
        title_label.setFont(QFont(font_family, 52))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setGeometry(0, 30, 600, 60)
        title_label.setStyleSheet('color: #222; background: transparent;')

        # Info labels
        self.gpu_info_label = QLabel('', self)
        self.gpu_info_label.setFont(QFont('Arial', 18))
        self.gpu_info_label.setGeometry(50, 110, 500, 40)
        self.gpu_info_label.setStyleSheet('background: #eee; border-radius: 8px;')

        self.gpu_health_label = QLabel('', self)
        self.gpu_health_label.setFont(QFont('Arial', 16))
        self.gpu_health_label.setGeometry(50, 160, 500, 40)
        self.gpu_health_label.setStyleSheet('background: #eee; border-radius: 8px;')

        self.log_label = QLabel('', self)
        self.log_label.setFont(QFont('Arial', 14))
        self.log_label.setGeometry(50, 220, 500, 150)
        self.log_label.setStyleSheet('background: #f8f8f8; border-radius: 8px;')
        self.log_label.setWordWrap(True)

        # Hints label
        self.hints_label = QLabel('', self)
        self.hints_label.setFont(QFont('Arial', 14))
        self.hints_label.setGeometry(50, 390, 500, 120)
        self.hints_label.setStyleSheet('background: #e8f7ff; border: 1px solid #88c; border-radius: 8px;')
        self.hints_label.setWordWrap(True)

        # Back button
        back_btn = QPushButton('Back', self)
        back_btn.setGeometry(250, 530, 100, 40)
        back_btn.setStyleSheet('background: #ccc; border-radius: 8px; font-size: 16px;')
        back_btn.clicked.connect(back_callback)

        # Timer for updates
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_gpu_info)
        self.timer.start(5000)  # update every 5 sec

        self.update_gpu_info()  # initial check

    def run_wmic_query(self):
        try:
            out = subprocess.check_output(
                ["wmic", "path", "win32_videocontroller", "get",
                 "Name,DriverVersion,AdapterRAM,Status,VideoProcessor,CurrentRefreshRate",
                 "/format:list"],
                shell=True, text=True, stderr=subprocess.STDOUT
            )
            return out
        except Exception as e:
            return f"ERR:{e}"

    def parse_gpu_info(self, raw):
        info = {}
        for line in raw.splitlines():
            if "=" in line:
                k,v = line.split("=",1)
                info[k.strip()] = v.strip()
        return info

    def analyze_hints(self, info):
        hints = []
        if not info.get("Name"):
            hints.append("⚠ No GPU detected → reseat card, check PCIe power, or system may only have iGPU.")
        else:
            if not info.get("DriverVersion"):
                hints.append("⚠ Driver missing → reinstall the correct GPU driver.")
            if info.get("Status","").lower() != "ok":
                hints.append(f"⚠ GPU status not OK ({info.get('Status')}) → check Device Manager for error code.")
            if info.get("AdapterRAM") in ("", None):
                hints.append("⚠ VRAM not reported → possible driver/VBIOS issue.")
            if not hints:
                hints.append("✅ GPU appears healthy.")
        return "\n".join(hints)

    def update_gpu_info(self):
        raw = self.run_wmic_query()
        if raw.startswith("ERR"):
            self.gpu_info_label.setText("Error detecting GPU.")
            self.gpu_health_label.setText("")
            self.log_label.setText(raw)
            self.hints_label.setText("⚠ Could not query GPU. Try running as Administrator.")
            return

        info = self.parse_gpu_info(raw)
        if not info.get("Name"):
            self.gpu_info_label.setText("No GPU detected.")
            self.gpu_health_label.setText("")
            self.log_label.setText(f"Last Update: {time.strftime('%H:%M:%S')}\nNo GPU found.")
            self.hints_label.setText(self.analyze_hints(info))
            return

        # GPU detected
        vram = info.get("AdapterRAM")
        if vram and vram.isdigit():
            vram_str = f"{int(vram)//(1024**2)} MB"
        else:
            vram_str = "Unknown"

        self.gpu_info_label.setText(f"Brand/Model: {info.get('Name','Unknown')}\nDriver: {info.get('DriverVersion','?')}")
        self.gpu_health_label.setText(f"VRAM: {vram_str} | Status: {info.get('Status','Unknown')}")

        log = f"Last Update: {time.strftime('%H:%M:%S')}\n"
        log += f"Refresh Rate: {info.get('CurrentRefreshRate','N/A')}\n"
        log += f"Video Processor: {info.get('VideoProcessor','N/A')}\n"
        log += f"Errors: {'None' if info.get('Status') == 'OK' else info.get('Status')}"
        self.log_label.setText(log)

        self.hints_label.setText(self.analyze_hints(info))

    def closeEvent(self, event):
        self.timer.stop()
        event.accept()