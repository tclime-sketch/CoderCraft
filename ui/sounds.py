"""Optional, bounded native UI sounds without QtMultimedia or network access."""
import os
import shutil
import sys
import time
from PySide6.QtCore import QObject, QEvent, QProcess, QTimer, Qt
from PySide6.QtWidgets import QAbstractButton
from config import ASSETS


def backend():
    if sys.platform == "win32":
        return "winsound"
    if sys.platform.startswith("linux"):
        return next((path for name in ("paplay", "pw-play", "aplay")
                     if (path := shutil.which(name))), None)
    return None


class SoundEngine(QObject):
    """One local effect at a time; throttled, opt-in and fail-silent."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.enabled = False
        self.backend = backend()
        self.last_played = -1.0
        self.pending = None
        self.process = QProcess(self)
        self.process.setStandardErrorFile(os.devnull)
        self.process.setStandardOutputFile(os.devnull)
        self.timeout = QTimer(self)
        self.timeout.setSingleShot(True)
        self.timeout.setInterval(1500)
        self.timeout.timeout.connect(self.stop)
        self.process.finished.connect(self.finished)
        self.process.errorOccurred.connect(self.timeout.stop)

    def set_enabled(self, enabled):
        self.enabled = bool(enabled)
        if not self.enabled:
            self.stop()

    def stop(self):
        self.timeout.stop()
        self.pending = None
        if self.backend == "winsound":
            try:
                import winsound
                winsound.PlaySound(None, 0)
            except (ImportError, RuntimeError):
                pass
        if self.process.state() != QProcess.ProcessState.NotRunning:
            self.process.kill()

    def finished(self, *_):
        self.timeout.stop()
        pending, self.pending = self.pending, None
        if pending and self.enabled:
            self.play(pending)

    def play(self, kind="tap"):
        if not self.enabled or not self.backend or kind not in {"tap", "success", "notice"}:
            return False
        now = time.monotonic()
        if kind == "tap" and now - self.last_played < .09:
            return False
        path = ASSETS / "sounds" / f"{kind}.wav"
        if not path.is_file():
            return False
        if self.backend != "winsound" and self.process.state() != QProcess.ProcessState.NotRunning:
            if kind == "tap":
                return False
            self.pending = kind
            self.process.kill()
            return True
        self.last_played = now
        if self.backend == "winsound":
            try:
                import winsound
                winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
            except (ImportError, RuntimeError):
                return False
        else:
            self.process.start(self.backend, [str(path)])
            self.timeout.start()
        return True

    def eventFilter(self, watched, event):
        if (self.enabled and isinstance(watched, QAbstractButton) and watched.isEnabled()
                and not watched.property("silentClick")):
            mouse = event.type() == QEvent.Type.MouseButtonPress and event.button() == Qt.MouseButton.LeftButton
            key = (event.type() == QEvent.Type.KeyPress and not event.isAutoRepeat()
                   and event.key() in (Qt.Key.Key_Space, Qt.Key.Key_Return, Qt.Key.Key_Enter))
            if mouse or key:
                self.play()
        return False
