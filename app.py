import sys, os

def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QLabel, QPushButton
from PyQt5.QtGui import QIcon, QPixmap, QFontDatabase, QFont
from PyQt5.QtCore import Qt, QSize
from resource.menus.gpumenu import GPUDiagnosticMenu
from resource.menus.driversmenu import NextDriveMenu
from resource.menus.softwaremenu import SoftwareInstallerMenu


class NextHexApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('NextHex Toolkit')
        self.setGeometry(100, 100, 600, 600)
        self.setMaximumSize(600, 600)
        self.setWindowIcon(QIcon(resource_path('resource/background/nexthexlogo.png')))
        self.show_main_menu()

    def show_main_menu(self):
        font_id = QFontDatabase.addApplicationFont(resource_path('resource/fonts/CobraroDemo-1jrDg.ttf'))
        font_family = QFontDatabase.applicationFontFamilies(font_id)[0] if font_id != -1 else 'Arial'
        self.central = QWidget(self)
        self.setCentralWidget(self.central)
        bg_label = QLabel(self.central)
        bg_pixmap = QPixmap(resource_path('resource/background/circuitbackground.png'))
        if not bg_pixmap.isNull():
            bg_label.setPixmap(bg_pixmap.scaled(600, 600, Qt.IgnoreAspectRatio, Qt.SmoothTransformation))
        bg_label.setGeometry(0, 0, 600, 600)
        bg_label.lower()
        logo_label = QLabel(self.central)
        logo_pixmap = QPixmap(resource_path('resource/background/nexthexlogo.png'))
        if not logo_pixmap.isNull():
            logo_label.setPixmap(logo_pixmap.scaled(180, 180, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        logo_label.setGeometry(210, 0, 180, 180)
        logo_label.setStyleSheet('background: transparent;')
        nexthex_label = QLabel("NextHex", self.central)
        nexthex_label.setFont(QFont(font_family, 52))
        nexthex_label.setAlignment(Qt.AlignCenter)
        nexthex_label.setGeometry(0, 170, 600, 60)
        nexthex_label.setStyleSheet('color: #222; background: transparent;')
        toolkit_label = QLabel("Toolkit", self.central)
        toolkit_label.setFont(QFont(font_family, 32))
        toolkit_label.setAlignment(Qt.AlignCenter)
        toolkit_label.setGeometry(0, 220, 600, 40)
        toolkit_label.setStyleSheet('color: #222; background: transparent;')
        btn1 = QPushButton('', self.central)
        btn1.setGeometry(80, 340, 100, 100)
        btn1.setIcon(QIcon(resource_path('resource/icons/icon1.png')))
        btn1.setIconSize(QSize(80, 80))
        btn1.setStyleSheet('background: #eee; border-radius: 16px;')
        btn1.clicked.connect(self.show_gpu_diagnostic_menu)
        btn1.setToolTip('GPU Diagnostic')
        btn2 = QPushButton('', self.central)
        btn2.setGeometry(250, 340, 100, 100)
        btn2.setIcon(QIcon(resource_path('resource/icons/icon2.png')))
        btn2.setIconSize(QSize(80, 80))
        btn2.setStyleSheet('background: #eee; border-radius: 16px;')
        btn2.clicked.connect(self.show_next_drive_menu)
        btn2.setToolTip('Next-Drive')
        btn3 = QPushButton('', self.central)
        btn3.setGeometry(420, 340, 100, 100)
        btn3.setIcon(QIcon(resource_path('resource/icons/icon3.png')))
        btn3.setIconSize(QSize(80, 80))
        btn3.setStyleSheet('background: #eee; border-radius: 16px;')
        btn3.clicked.connect(self.show_software_installer_menu)
        btn3.setToolTip('Software Installer')

    def show_gpu_diagnostic_menu(self):
        self.gpu_menu = GPUDiagnosticMenu(self, self.show_main_menu)
        self.setCentralWidget(self.gpu_menu)

    def show_next_drive_menu(self):
        self.next_drive_menu = NextDriveMenu(self, self.show_main_menu)
        self.setCentralWidget(self.next_drive_menu)

    def show_software_installer_menu(self):
        self.software_menu = SoftwareInstallerMenu(self, self.show_main_menu)
        self.setCentralWidget(self.software_menu)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = NextHexApp()
    window.show()
    sys.exit(app.exec_())