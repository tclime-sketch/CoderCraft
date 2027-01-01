"""Offline, continuous ambient playback on a native miniaudio device.

The original recording is decoded once on first play. A small callback generator
loops its PCM without launching a process per loop or using a UI update timer.
"""
from array import array
import importlib.util
from PySide6.QtCore import QObject, QTimer, Signal
from config import ASSETS

RATE = 22050
TRACK = ASSETS / "music/quiet-orbit.ogg"


class LoopBuffer:
    """Interleaved stereo PCM, a continuous playhead and click-free gain ramps."""
    def __init__(self, samples):
        if not samples or len(samples) % 2:
            raise ValueError("Expected nonempty stereo PCM")
        self.samples = samples
        self.position = 0
        self.gain = 0.0
        self.target = 0.0

    def read(self, frames):
        result = array("f")
        for _ in range(frames):
            # At most 350 ms from full volume to silence; UI controls only
            # change the target, never the active generator or the playhead.
            step = 1 / (RATE * .35)
            self.gain += max(-step, min(step, self.target - self.gain))
            result.append(self.samples[self.position] * self.gain)
            result.append(self.samples[self.position + 1] * self.gain)
            self.position = (self.position + 2) % len(self.samples)
        return result

    def stream(self):
        frames = yield b""
        while True:
            frames = yield self.read(frames)


class MusicEngine(QObject):
    changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.available = importlib.util.find_spec("miniaudio") is not None and TRACK.is_file()
        self.playing = False
        self.volume = 22
        self.error = ""
        self.device = None
        self.buffer = None
        self.fade_timer = QTimer(self)
        self.fade_timer.setSingleShot(True)
        self.fade_timer.setInterval(480)
        self.fade_timer.timeout.connect(self.release_device)

    def set_volume(self, value):
        try:
            self.volume = max(0, min(100, int(value)))
        except (ValueError, TypeError):
            self.volume = 22
        if self.buffer:
            self.buffer.target = self.volume / 100 if self.playing else 0
        self.changed.emit()

    def play(self):
        if not self.available:
            self.error = "unavailable"
            self.changed.emit()
            return False
        self.fade_timer.stop()
        try:
            import miniaudio
            if self.buffer is None:
                decoded = miniaudio.decode_file(str(TRACK), miniaudio.SampleFormat.FLOAT32, 2, RATE)
                self.buffer = LoopBuffer(decoded.samples)
            if self.device is None:
                self.device = miniaudio.PlaybackDevice(
                    output_format=miniaudio.SampleFormat.FLOAT32, nchannels=2,
                    sample_rate=RATE, buffersize_msec=80, app_name="Codercraft · Quiet Orbit")
                stream = self.buffer.stream()
                next(stream)
                self.device.start(stream)
            self.playing = True
            self.buffer.target = self.volume / 100
            self.error = ""
        except Exception:
            # No device, decoder error or unavailable native library must not
            # prevent lessons from opening. The controls expose a retry message.
            self.release_device()
            self.error = "playback"
            self.playing = False
        self.changed.emit()
        return self.playing

    def pause(self):
        self.playing = False
        if self.buffer:
            self.buffer.target = 0
        if self.device:
            self.fade_timer.start()
        self.changed.emit()

    def release_device(self):
        self.fade_timer.stop()
        device, self.device = self.device, None
        if device:
            try:
                device.close()
            except Exception:
                pass
        if self.buffer:
            self.buffer.gain = 0

    def close(self):
        self.playing = False
        if self.buffer:
            self.buffer.target = 0
        self.release_device()
