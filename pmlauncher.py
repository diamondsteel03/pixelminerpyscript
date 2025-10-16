from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QVBoxLayout, QLabel, QFileDialog
from PyQt5.QtCore import Qt
import subprocess
import sys
import os

class Launcher(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PixelMiner Launcher")
        self.setFixedSize(400, 300)

        layout = QVBoxLayout()

        title = QLabel("PixelMiner Launcher")
        title.setStyleSheet("font-size: 24px; font-weight: bold;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        title2 = QLabel("If quit unexpected, click ignore, for mac")
        title2.setStyleSheet("font-size: 14px;")
        title2.setAlignment(Qt.AlignBottom | Qt.AlignHCenter)
        layout.addWidget(title2)

        self.play_btn = QPushButton("Play")
        self.play_btn.clicked.connect(self.launch_game)
        layout.addWidget(self.play_btn)

        self.select_btn = QPushButton("Select Game Executable")
        self.select_btn.clicked.connect(self.select_game)
        layout.addWidget(self.select_btn)

        self.game_path = os.path.join(os.path.dirname(__file__), '..', 'game', 'pixelminer.py')
        self.setLayout(layout)

    def select_game(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Game Executable")
        if path:
            self.game_path = path
            print(f"Game path set to: {self.game_path}")

    def launch_game(self):
        if not self.game_path or not os.path.exists(self.game_path):
            print("Game executable not set or does not exist!")
            return
        print("Launching game...")
        if self.game_path.endswith('.py'):
            subprocess.Popen([sys.executable, self.game_path])
        else:
            subprocess.Popen([self.game_path])

app = QApplication(sys.argv)
launcher = Launcher()
launcher.show()
sys.exit(app.exec_())
from PyQt5.QtWidgets import QApplication, QOpenGLWidget
from PyQt5.QtCore import Qt
from OpenGL.GL import *
import sys