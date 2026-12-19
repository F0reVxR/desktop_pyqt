import sys
from pathlib import Path
from PyQt6.QtCore import QUrl
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QListWidget, QFileDialog, QLabel)


class PlaylistDemo(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Плейлист")
        self.resize(460, 380)
        self.tracks: list[QUrl] = []
        self.index = -1

        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.player.setAudioOutput(self.audio)

        root = QVBoxLayout(self)
        self.info = QLabel("Добавьте файлы")
        root.addWidget(self.info)

        self.list = QListWidget()
        root.addWidget(self.list, 1)

        row = QHBoxLayout()
        add_btn = QPushButton("Добавить…")
        prev_btn = QPushButton("⏮")
        self.play_btn = QPushButton("▶")
        next_btn = QPushButton("⏭")
        for b in (add_btn, prev_btn, self.play_btn, next_btn):
            row.addWidget(b)
        root.addLayout(row)

        add_btn.clicked.connect(self.add_files)
        prev_btn.clicked.connect(self.prev)
        next_btn.clicked.connect(self.next)
        self.play_btn.clicked.connect(self.toggle)
        self.list.itemDoubleClicked.connect(
            lambda item: self.play_index(self.list.row(item)))

        # автопереход в конце трека
        self.player.mediaStatusChanged.connect(self.on_status)
        self.player.playbackStateChanged.connect(self.on_state)

    def add_files(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Аудио", "", "Аудио (*.mp3 *.wav *.ogg *.flac);;Все файлы (*)")
        for p in paths:
            self.tracks.append(QUrl.fromLocalFile(p))
            self.list.addItem(Path(p).name)
        if self.index < 0 and self.tracks:
            self.play_index(0)

    def play_index(self, i):
        if not self.tracks:
            return
        self.index = i % len(self.tracks)          # зацикливаем
        self.player.setSource(self.tracks[self.index])
        self.player.play()
        self.list.setCurrentRow(self.index)
        self.info.setText(self.list.item(self.index).text())

    def next(self):
        self.play_index(self.index + 1)

    def prev(self):
        self.play_index(self.index - 1)

    def toggle(self):
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
        else:
            self.player.play()

    def on_status(self, status):
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.next()

    def on_state(self, state):
        self.play_btn.setText(
            "⏸" if state == QMediaPlayer.PlaybackState.PlayingState else "▶")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = PlaylistDemo()
    w.show()
    sys.exit(app.exec())