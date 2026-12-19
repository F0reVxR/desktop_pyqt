import sys
from pathlib import Path
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput, QMediaMetaData
from PyQt6.QtMultimediaWidgets import QVideoWidget
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QPushButton, QSlider, QLabel,
                             QListWidget, QFileDialog, QComboBox, QCheckBox,
                             QInputDialog, QSplitter)


def fmt(ms: int) -> str:
    s = max(0, ms) // 1000
    return f"{s // 60:02d}:{s % 60:02d}"


class MediaPlayer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyQt6 Media Player")
        self.resize(960, 600)
        self.tracks: list[QUrl] = []
        self.index = -1
        self.setAcceptDrops(True)

        # --- движок ---
        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.player.setAudioOutput(self.audio)
        self.video = QVideoWidget()
        self.video.setAspectRatioMode(Qt.AspectRatioMode.KeepAspectRatio)
        self.player.setVideoOutput(self.video)
        self.audio.setVolume(0.7)

        # --- интерфейс ---
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)

        split = QSplitter(Qt.Orientation.Horizontal)
        split.addWidget(self.video)

        right = QWidget()
        right_lay = QVBoxLayout(right)
        right_lay.addWidget(QLabel("Плейлист"))
        self.playlist = QListWidget()
        right_lay.addWidget(self.playlist, 1)
        split.addWidget(right)
        split.setSizes([640, 300])
        root.addWidget(split, 1)

        # перемотка
        seek_row = QHBoxLayout()
        self.seek = QSlider(Qt.Orientation.Horizontal)
        self.time = QLabel("00:00 / 00:00")
        seek_row.addWidget(self.seek, 1)
        seek_row.addWidget(self.time)
        root.addLayout(seek_row)

        # кнопки
        btns = QHBoxLayout()
        open_btn = QPushButton("📂 Открыть")
        url_btn = QPushButton("🔗 URL")
        prev_btn = QPushButton("⏮")
        self.play_btn = QPushButton("▶")
        stop_btn = QPushButton("⏹")
        next_btn = QPushButton("⏭")
        full_btn = QPushButton("⛶")
        for b in (open_btn, url_btn, prev_btn, self.play_btn,
                  stop_btn, next_btn, full_btn):
            btns.addWidget(b)
        root.addLayout(btns)

        # громкость / скорость / повтор
        opts = QHBoxLayout()
        opts.addWidget(QLabel("Громкость"))
        self.vol = QSlider(Qt.Orientation.Horizontal)
        self.vol.setRange(0, 100)
        self.vol.setValue(70)
        self.vol.setFixedWidth(120)
        opts.addWidget(self.vol)

        opts.addWidget(QLabel("Скорость"))
        self.rate = QComboBox()
        self.rate.addItems(["0.5", "1.0", "1.5", "2.0"])
        self.rate.setCurrentText("1.0")
        opts.addWidget(self.rate)

        self.loop = QCheckBox("Повтор")
        opts.addWidget(self.loop)
        opts.addStretch()
        root.addLayout(opts)

        self.statusBar().showMessage("Откройте файлы или перетащите их в окно")

        # --- сигналы ---
        open_btn.clicked.connect(self.open_files)
        url_btn.clicked.connect(self.open_url)
        prev_btn.clicked.connect(self.prev)
        next_btn.clicked.connect(self.next)
        self.play_btn.clicked.connect(self.toggle)
        stop_btn.clicked.connect(self.player.stop)
        full_btn.clicked.connect(lambda: self.video.setFullScreen(True))
        self.playlist.itemDoubleClicked.connect(
            lambda item: self.play_index(self.playlist.row(item)))

        self.seek.sliderMoved.connect(self.player.setPosition)
        self.vol.valueChanged.connect(lambda v: self.audio.setVolume(v / 100))
        self.rate.currentTextChanged.connect(
            lambda t: self.player.setPlaybackRate(float(t)))
        self.loop.toggled.connect(
            lambda on: self.player.setLoops(-1 if on else 1))  # -1 = бесконечно

        self.player.positionChanged.connect(self.on_position)
        self.player.durationChanged.connect(
            lambda d: self.seek.setRange(0, max(0, d)))
        self.player.mediaStatusChanged.connect(self.on_status)
        self.player.playbackStateChanged.connect(self.on_state)
        self.player.metaDataChanged.connect(self.on_meta)
        self.player.errorOccurred.connect(
            lambda err, msg: self.statusBar().showMessage(f"Ошибка: {msg}", 6000))

    # ---------- источники ----------
    def open_files(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Медиафайлы", "",
            "Медиа (*.mp3 *.wav *.ogg *.flac *.m4a *.mp4 *.mkv *.avi *.mov *.webm);;Все файлы (*)")
        self.add_urls([QUrl.fromLocalFile(p) for p in paths])

    def open_url(self):
        text, ok = QInputDialog.getText(
            self, "URL", "Ссылка на поток или файл:",
            text="https://example.com/video.mp4")
        if ok and text:
            self.add_urls([QUrl(text)])

    def add_urls(self, urls):
        for url in urls:
            self.tracks.append(url)
            name = url.fileName() or url.toString()
            self.playlist.addItem(name)
        if self.index < 0 and self.tracks:
            self.play_index(0)

    def play_index(self, i):
        if not self.tracks:
            return
        self.index = i % len(self.tracks)
        self.player.setSource(self.tracks[self.index])
        self.player.play()
        self.playlist.setCurrentRow(self.index)
        self.statusBar().showMessage(self.playlist.item(self.index).text())

    def next(self):
        self.play_index(self.index + 1)

    def prev(self):
        self.play_index(self.index - 1)

    def toggle(self):
        if not self.tracks:
            self.open_files()
            return
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
        else:
            self.player.play()

    # ---------- события плеера ----------
    def on_position(self, pos):
        self.seek.blockSignals(True)
        self.seek.setValue(pos)
        self.seek.blockSignals(False)
        self.time.setText(f"{fmt(pos)} / {fmt(self.player.duration())}")

    def on_status(self, status):
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.next()

    def on_state(self, state):
        self.play_btn.setText(
            "⏸" if state == QMediaPlayer.PlaybackState.PlayingState else "▶")

    def on_meta(self):
        md = self.player.metaData()
        title = md.value(QMediaMetaData.Key.Title)
        author = md.value(QMediaMetaData.Key.Author)
        if title:
            self.statusBar().showMessage(f"{title} — {author or 'неизвестен'}")

    # ---------- drag & drop ----------
    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()

    def dropEvent(self, e):
        urls = []
        for url in e.mimeData().urls():
            if url.isLocalFile():
                urls.append(QUrl.fromLocalFile(url.toLocalFile()))
            else:
                urls.append(url)
        self.add_urls(urls)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = MediaPlayer()
    w.show()
    sys.exit(app.exec())