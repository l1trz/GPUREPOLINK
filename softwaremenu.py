import sys
import os
from PyQt5.QtWidgets import QWidget, QLabel, QPushButton
from PyQt5.QtGui import QFontDatabase, QFont, QPixmap
from PyQt5.QtCore import Qt
from functools import partial

def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

class SoftwareInstallerMenu(QWidget):
    def __init__(self, parent, back_callback):
        super().__init__(parent)
        self.setGeometry(0, 0, 600, 600)
        self.setStyleSheet('background: transparent;')
        bg_label = QLabel(self)
        bg_pixmap = QPixmap(resource_path('resource/background/circuitbackground.png'))
        if not bg_pixmap.isNull():
            bg_label.setPixmap(bg_pixmap.scaled(600, 600, Qt.IgnoreAspectRatio, Qt.SmoothTransformation))
        bg_label.setGeometry(0, 0, 600, 600)
        bg_label.lower()
        font_id = QFontDatabase.addApplicationFont(resource_path('resource/fonts/CobraroDemo-1jrDg.ttf'))
        font_family = QFontDatabase.applicationFontFamilies(font_id)[0] if font_id != -1 else 'Arial'
        title_label = QLabel('Software Installer', self)
        title_label.setFont(QFont(font_family, 52))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setGeometry(0, 30, 600, 60)
        title_label.setStyleSheet('color: #222; background: transparent;')
        # List of software installers and their filenames
        software_list = [
            ("Ventoy (Bootable Media)", os.path.join('Bootable Media Maker', 'ventoy-1.1.05-windows', 'ventoy-1.1.05', 'Ventoy2Disk.exe')),
            ("Balena Etcher (Bootable Media)", os.path.join('Bootable Media Maker', 'balenaEtcher-2.1.0.Setup.exe')),
            ("CPU-Z (CPU Monitoring)", os.path.join('CPU Mon', 'cpu-z_2.15-en', 'cpuz_x64.exe')),
            ("HWMonitor (CPU Monitoring)", os.path.join('CPU Mon', 'hwmonitor_1.57.exe')),
            ("OCCT (CPU Monitoring)", os.path.join('CPU Mon', 'OCCT.exe')),
            ("Mini Tool (USB Formatter)", os.path.join('Mini Tool & WinRar', 'pw-free-online.exe')),
            ("WinRAR", os.path.join('Mini Tool & WinRar', 'winrar-x64-711.exe')),
        ]
        installers_path = resource_path('resource/installers')
        y = 120
        for label, rel_path in software_list:
            btn = QPushButton(label, self)
            btn.setGeometry(60, y, 340, 40)
            btn.setStyleSheet('background: #eee; border-radius: 8px; font-size: 14px;')
            btn.clicked.connect(partial(self.run_installer, installers_path, rel_path))
            dl_btn = QPushButton('Download', self)
            dl_btn.setGeometry(410, y, 130, 40)
            dl_btn.setStyleSheet('background: #d0f0d0; border-radius: 8px; font-size: 14px;')
            dl_btn.clicked.connect(partial(self.run_installer, installers_path, rel_path))
            y += 50
        back_btn = QPushButton('Back', self)
        back_btn.setGeometry(250, 530, 100, 40)
        back_btn.setStyleSheet('background: #ccc; border-radius: 8px; font-size: 16px;')
        back_btn.clicked.connect(back_callback)

    def run_installer(self, base_path, rel_path):
        full_path = os.path.join(base_path, rel_path)
        if not os.path.exists(full_path):
            from PyQt5.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Error", f"Installer not found at:\n{full_path}")
            return
        try:
            os.startfile(full_path)
        except Exception as e:
            from PyQt5.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Error", f"Could not launch installer:\n{e}")
