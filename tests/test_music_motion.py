"""Offline soundtrack and visible motion, without audio hardware in tests."""
from array import array
from types import SimpleNamespace
import pytest
from PySide6.QtCore import QEvent, QEventLoop, QTimer, QAbstractAnimation
from PySide6.QtWidgets import QApplication
from core.progress_store import ProgressStore
from ui.main_window import MainWindow
from ui.music import LoopBuffer, MusicEngine, TRACK
from ui.theme import install_theme, meter, button
from ui.widgets.card import Card


@pytest.fixture
def desktop(tmp_path):
    app = QApplication.instance() or QApplication([])
    install_theme(app)
    store = ProgressStore(tmp_path)
    store.set("reduced_motion", True)
    window = MainWindow(store, show_errors=False)
    window.resize(1280, 720)
    window.show()
    app.processEvents()
    yield window, app
    app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    window.close()
    window.deleteLater()
    app.sendPostedEvents(None, QEvent.Type.DeferredDelete)


def wait(milliseconds):
    loop = QEventLoop()
    QTimer.singleShot(milliseconds, loop.quit)
    loop.exec()


def test_pcm_loop_is_continuous_stereo_and_volume_is_bounded():
    buffer = LoopBuffer(array("f", [.25, -.25, .5, -.5]))
    buffer.target = buffer.gain = .5
    result = buffer.read(5)
    assert result.tolist() == [.125, -.125, .25, -.25, .125, -.125, .25, -.25, .125, -.125]
    assert buffer.position == 2
    buffer.target = 0
    fade = buffer.read(5000)
    assert abs(fade[0]) < .25
    assert buffer.gain == 0
    assert fade[-1] == 0


def test_pcm_invalid_data_rejected():
    for data in (array("f"), array("f", [1])):
        with pytest.raises(ValueError):
            LoopBuffer(data)


def test_pcm_generator_returns_requested_frame_count():
    buffer = LoopBuffer(array("f", [.2, -.2]))
    stream = buffer.stream()
    assert next(stream) == b""
    assert len(stream.send(256)) == 512
    assert len(stream.send(48)) == 96


def fake_audio(monkeypatch):
    audio = pytest.importorskip("miniaudio")
    devices = []
    class Device:
        def __init__(self, **kwargs):
            self.closed = False
            self.kwargs = kwargs
            devices.append(self)
        def start(self, stream):
            self.stream = stream
        def close(self):
            self.closed = True
    monkeypatch.setattr(audio, "PlaybackDevice", Device)
    monkeypatch.setattr(audio, "decode_file", lambda *args:
                        SimpleNamespace(samples=array("f", [.1, -.1, .2, -.2])))
    return audio, devices


def test_music_is_lazy_and_pause_releases_device(desktop, monkeypatch):
    window, app = desktop
    _, devices = fake_audio(monkeypatch)
    engine = window.music_engine
    assert not engine.playing and engine.device is None and engine.buffer is None
    assert engine.play()
    assert len(devices) == 1
    engine.set_volume(35)
    assert engine.buffer.target == .35
    first = engine.device
    engine.pause()
    assert not engine.playing and engine.buffer.target == 0
    assert engine.fade_timer.isActive()
    wait(550)
    assert engine.device is None and first.closed
    assert engine.play()
    assert len(devices) == 2


def test_pause_resume_during_fade_reuses_device(desktop, monkeypatch):
    window, app = desktop
    _, devices = fake_audio(monkeypatch)
    engine = window.music_engine
    engine.play()
    engine.pause()
    engine.play()
    assert len(devices) == 1
    assert not engine.fade_timer.isActive()
    assert engine.buffer.target == .22


def test_music_failure_is_visible_and_retryable(desktop, monkeypatch):
    window, app = desktop
    audio, devices = fake_audio(monkeypatch)
    good = audio.PlaybackDevice
    def fail(**kwargs):
        raise RuntimeError("no audio output")
    monkeypatch.setattr(audio, "PlaybackDevice", fail)
    assert not window.music_engine.play()
    assert window.music_engine.error == "playback"
    assert not window.music_engine.playing
    monkeypatch.setattr(audio, "PlaybackDevice", good)
    assert window.music_engine.play()
    assert not window.music_engine.error


@pytest.mark.parametrize("value, expected", [(-5, 0), (500, 100), (35, 35), ({}, 22)])
def test_music_volume_validation(desktop, value, expected):
    window, app = desktop
    window.music_engine.set_volume(value)
    assert window.music_engine.volume == expected


def test_header_controls_are_visible_and_settings_stay_synced(desktop, monkeypatch):
    window, app = desktop
    fake_audio(monkeypatch)
    monkeypatch.setattr(window.sound_engine, "play", lambda *args: True)
    window.music_button.click()
    assert window.music_engine.playing
    assert window.store.get("music_enabled") is True
    window.navigate("about", animate=False)
    window.page.music_volume.setValue(19)
    assert window.store.get("music_volume") == 19
    assert window.music_engine.volume == 19
    window.music_button.click()
    assert not window.music_engine.playing
    window.set_ui_sounds(True)
    assert window.page.sound_toggle.isChecked()
    assert window.sound_engine.enabled


def test_progress_animates_appearance_not_reported_value(desktop):
    window, app = desktop
    window.reduce_motion(False)
    bar = meter(70, 100)
    bar.show()
    app.processEvents()
    assert bar.value() == 70
    assert bar.fill_animation.state() == QAbstractAnimation.State.Running
    wait(760)
    assert bar.get_display() == 70
    bar.close()
    bar.deleteLater()


def test_visible_cards_cascade_then_release_effects(desktop):
    window, app = desktop
    window.reduce_motion(False)
    window.navigate("home")
    app.processEvents()
    cards = window.page.findChildren(Card)
    assert any(getattr(card, "_transition", None) for card in cards)
    wait(1000)
    assert all(getattr(card, "_transition", None) is None for card in cards)


def test_reduced_motion_skips_cascade_and_ripples(desktop):
    window, app = desktop
    window.navigate("home")
    app.processEvents()
    assert not any(getattr(card, "_transition", None) for card in window.page.findChildren(Card))
    control = button("Test")
    control.press_feedback()
    assert control.get_ripple() == 1
    assert control.ripple_animation.state() == QAbstractAnimation.State.Stopped
    control.deleteLater()


def test_original_soundtrack_is_packaged_and_decodable():
    audio = pytest.importorskip("miniaudio")
    assert TRACK.is_file()
    info = audio.get_file_info(str(TRACK))
    assert info.nchannels == 2 and info.sample_rate == 22050
    assert info.duration == pytest.approx(96, abs=.05)
    decoded = audio.decode_file(str(TRACK), audio.SampleFormat.FLOAT32, 2, 22050)
    assert max(map(abs, decoded.samples)) < 1
