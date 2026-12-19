import sys
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtMultimediaWidgets import QVideoWidget
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QFileDialog, QLabel)


class VideoDemo(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Минимальный видеоплеер")
        self.resize(720, 520)

        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.player.setAudioOutput(self.audio)     # звук
        self.video = QVideoWidget()
        self.video.setAspectRatioMode(Qt.AspectRatioMode.KeepAspectRatio)
        self.player.setVideoOutput(self.video)     # картинка

        root = QVBoxLayout(self)
        root.addWidget(self.video, 1)
        self.info = QLabel("Откройте видеофайл")
        root.addWidget(self.info)

        row = QHBoxLayout()
        open_btn = QPushButton("Открыть…")
        self.play_btn = QPushButton("▶ / ⏸")
        stop_btn = QPushButton("⏹")
        full_btn = QPushButton("На весь экран")
        row.addWidget(open_btn)
        row.addWidget(self.play_btn)
        row.addWidget(stop_btn)
        row.addWidget(full_btn)
        root.addLayout(row)

        open_btn.clicked.connect(self.open_file)
        self.play_btn.clicked.connect(self.toggle)
        stop_btn.clicked.connect(self.player.stop)
        full_btn.clicked.connect(lambda: self.video.setFullScreen(True))
        self.player.errorOccurred.connect(
            lambda err, msg: self.info.setText(f"Ошибка: {msg}"))

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Видео", "", "Видео (*.mp4 *.mkv *.avi *.mov *.webm);;Все файлы (*)")
        if path:
            self.player.setSource(QUrl.fromLocalFile(path))
            self.player.play()
            self.info.setText(path)

    def toggle(self):
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
        else:
            self.player.play()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = VideoDemo()
    w.show()
    sys.exit(app.exec())