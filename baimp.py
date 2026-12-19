import sys
from PyQt6.QtCore import QUrl
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QSlider, QLabel, QFileDialog)


def fmt(ms: int) -> str:
    s = ms // 1000
    return f"{s // 60:02d}:{s % 60:02d}"


class AudioDemo(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Минимальный аудиоплеер")
        self.resize(420, 180)

        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)          # без него не будет звука!
        self.player.setAudioOutput(self.audio)
        self.audio.setVolume(0.7)

        root = QVBoxLayout(self)
        self.info = QLabel("Откройте аудиофайл")
        root.addWidget(self.info)

        row = QHBoxLayout()
        open_btn = QPushButton("Открыть…")
        self.play_btn = QPushButton("▶")
        stop_btn = QPushButton("⏹")
        row.addWidget(open_btn)
        row.addWidget(self.play_btn)
        row.addWidget(stop_btn)
        root.addLayout(row)

        self.seek = QSlider()
        self.seek.setOrientation(Qt.Orientation.Horizontal) if False else None
        from PyQt6.QtCore import Qt
        self.seek.setOrientation(Qt.Orientation.Horizontal)
        root.addWidget(self.seek)

        vol_row = QHBoxLayout()
        vol_row.addWidget(QLabel("Громкость"))
        vol = QSlider(Qt.Orientation.Horizontal)
        vol.setRange(0, 100)
        vol.setValue(70)
        vol_row.addWidget(vol)
        root.addLayout(vol_row)

        open_btn.clicked.connect(self.open_file)
        self.play_btn.clicked.connect(self.toggle)
        stop_btn.clicked.connect(self.player.stop)
        vol.valueChanged.connect(lambda v: self.audio.setVolume(v / 100))
        self.player.positionChanged.connect(self.on_position)
        self.player.durationChanged.connect(
            lambda d: self.seek.setRange(0, max(0, d)))
        self.seek.sliderMoved.connect(self.player.setPosition)

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Аудио", "", "Аудио (*.mp3 *.wav *.ogg *.flac *.m4a);;Все файлы (*)")
        if path:
            self.player.setSource(QUrl.fromLocalFile(path))
            self.player.play()
            self.info.setText(path.split("/")[-1])

    def toggle(self):
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
            self.play_btn.setText("▶")
        else:
            self.player.play()
            self.play_btn.setText("⏸")

    def on_position(self, pos):
        self.seek.blockSignals(True)
        self.seek.setValue(pos)
        self.seek.blockSignals(False)
        self.info.setText(f"{fmt(pos)} / {fmt(self.player.duration())}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = AudioDemo()
    w.show()
    sys.exit(app.exec())