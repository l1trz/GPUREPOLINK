from PyQt5.QtWidgets import QWidget, QLabel, QPushButton
from PyQt5.QtGui import QFontDatabase, QFont, QPixmap
from PyQt5.QtCore import Qt
import webbrowser, wmi

class NextDriveMenu(QWidget):
    def __init__(self, parent, back_callback):
        super().__init__(parent)
        self.setGeometry(0, 0, 600, 600)
        self.setStyleSheet('background: transparent;')
        bg_label = QLabel(self)
        bg_pixmap = QPixmap('resource/background/circuitbackground.png')
        if not bg_pixmap.isNull():
            bg_label.setPixmap(bg_pixmap.scaled(600, 600, Qt.IgnoreAspectRatio, Qt.SmoothTransformation))
        bg_label.setGeometry(0, 0, 600, 600)
        bg_label.lower()
        font_id = QFontDatabase.addApplicationFont('resource/fonts/CobraroDemo-1jrDg.ttf')
        font_family = QFontDatabase.applicationFontFamilies(font_id)[0] if font_id != -1 else 'Arial'
        title_label = QLabel('Next-Drive', self)
        title_label.setFont(QFont(font_family, 52))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setGeometry(0, 30, 600, 60)
        title_label.setStyleSheet('color: #222; background: transparent;')
        components = []
        try:
            c = wmi.WMI()
            for cpu in c.Win32_Processor():
                components.append(('CPU', cpu.Name, self.get_driver_url(cpu.Name)))
            for board in c.Win32_BaseBoard():
                mb_name = (board.Manufacturer + ' ' + board.Product).lower()
                if 'msi' in mb_name:
                    url = 'https://www.msi.com/support'
                elif 'asus' in mb_name:
                    url = 'https://www.asus.com/support/'
                elif 'gigabyte' in mb_name:
                    url = 'https://www.gigabyte.com/Support'
                else:
                    url = self.get_driver_url(mb_name)
                components.append(('Motherboard', board.Product, url))
            for mem in c.Win32_PhysicalMemory():
                ram_info = f"{mem.Manufacturer} {mem.PartNumber.strip()} {int(mem.Capacity)//(1024**3)}GB {mem.Speed}MHz"
                components.append(('RAM', ram_info, None))
            for disk in c.Win32_DiskDrive():
                disk_info = f"{disk.Model} {int(disk.Size)//(1024**3)}GB"
                components.append(('Storage', disk_info, None))
            for gpu in c.Win32_VideoController():
                components.append(('GPU', gpu.Name, self.get_driver_url(gpu.Name)))
        except Exception as e:
            print("WMI error:", e)
        y = 120
        for comp_type, comp_name, url in components:
            name_text = comp_name if len(comp_name) < 45 else comp_name[:42] + "..."
            btn = QPushButton(f'{comp_type}: {name_text}', self)
            btn.setGeometry(60, y, 340, 40)
            btn.setStyleSheet('background: #eee; border-radius: 8px; font-size: 14px;')
            if url:
                btn.clicked.connect(lambda checked=False, u=url: webbrowser.open(u))
                dl_btn = QPushButton('Download', self)
                dl_btn.setGeometry(410, y, 130, 40)
                dl_btn.setStyleSheet('background: #d0f0d0; border-radius: 8px; font-size: 14px;')
                dl_btn.clicked.connect(lambda checked=False, u=url: webbrowser.open(u))
            else:
                btn.setEnabled(False)
                dl_btn = QPushButton('Download', self)
                dl_btn.setGeometry(410, y, 130, 40)
                dl_btn.setStyleSheet('background: #d0f0d0; border-radius: 8px; font-size: 14px;')
                dl_btn.setEnabled(False)
            y += 50
        back_btn = QPushButton('Back', self)
        back_btn.setGeometry(250, 530, 100, 40)
        back_btn.setStyleSheet('background: #ccc; border-radius: 8px; font-size: 16px;')
        back_btn.clicked.connect(back_callback)
    def get_driver_url(self, name):
        name = name.lower()
        if 'intel' in name:
            return 'https://downloadcenter.intel.com/'
        if 'amd' in name:
            return 'https://www.amd.com/en/support'
        if 'nvidia' in name:
            return 'https://www.nvidia.com/Download/index.aspx'
        if 'asus' in name:
            return 'https://www.asus.com/support/'
        if 'msi' in name:
            return 'https://www.msi.com/support'
        if 'gigabyte' in name:
            return 'https://www.gigabyte.com/Support'
        return f'https://www.google.com/search?q={name}+drivers'
