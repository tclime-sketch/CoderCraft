"""Live themes, interruptible motion and opt-in, non-musical UI effects."""
import sys
from types import SimpleNamespace
import wave

import pytest
from PySide6.QtCore import QEvent, QEventLoop, QTimer, QPoint, QPointF, Qt, QAbstractAnimation
from PySide6.QtGui import QWheelEvent
from PySide6.QtWidgets import QApplication, QCheckBox, QLabel
from config import ASSETS, TEXT, MUTED, SURFACE_LOW, SYNTAX
from core.progress_store import ProgressStore
from ui.appearance import color, LIGHT_SYNTAX
from ui.main_window import MainWindow
from ui.theme import install_theme
from ui.widgets.transitions import SmoothScrollArea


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
    install_theme(app, "dark")


def wait(milliseconds):
    loop = QEventLoop()
    QTimer.singleShot(milliseconds, loop.quit)
    loop.exec()


def test_theme_switch_preserves_live_editor_and_undo(desktop):
    window, app = desktop
    window.open_exercise(window.current_course.lessons[0])
    page = window.page
    page.editor.setPlainText("# saved")
    page.editor.moveCursor(page.editor.textCursor().MoveOperation.End)
    page.editor.insertPlainText("\n# unsaved")
    cursor = page.editor.textCursor()
    cursor.setPosition(2)
    cursor.setPosition(5, cursor.MoveMode.KeepAnchor)
    page.editor.setTextCursor(cursor)
    window.set_color_mode("light")
    assert window.page is page
    assert page.editor.toPlainText() == "# saved\n# unsaved"
    assert page.editor.textCursor().selectedText() == "sav"
    assert page.editor.document().isUndoAvailable()
    assert page.editor.highlighter.styles["keyword"].foreground().color().name() == LIGHT_SYNTAX["keyword"]
    assert window.store.get("color_mode") == "light"
    window.set_color_mode("dark")
    assert page.editor.highlighter.styles["keyword"].foreground().color().name() == SYNTAX["keyword"]
    page.editor.undo()
    assert page.editor.toPlainText() == "# saved"


def test_theme_restyles_existing_labels_and_gutter(desktop):
    window, app = desktop
    heading = next(w for w in window.page.findChildren(QLabel) if "discovery" in w.text())
    window.set_color_mode("light")
    assert color(TEXT) in heading.styleSheet()
    assert color(TEXT) != TEXT
    assert color(MUTED) != MUTED
    assert color(SURFACE_LOW) == "#ffffff"
    window.set_color_mode("dark")
    assert TEXT in heading.styleSheet()
    assert color(TEXT) == TEXT


@pytest.mark.parametrize("mode", ["dark", "light"])
@pytest.mark.parametrize("page", ["home", "learn", "projects", "progress", "about"])
def test_all_screens_render_in_both_modes(desktop, mode, page):
    window, app = desktop
    window.set_color_mode(mode)
    window.navigate(page, animate=False)
    app.processEvents()
    assert window.width() == 1280 and window.height() == 720
    assert not window.grab().isNull()


def test_preferences_and_toolbar_stay_in_sync(desktop):
    window, app = desktop
    window.navigate("about", animate=False)
    about = window.page
    about.theme_choices.button(1).click()
    assert app.property("colorMode") == "light"
    assert about.theme_choices.checkedId() == 1
    window.theme_button.click()
    assert about.theme_choices.checkedId() == 0
    assert app.property("colorMode") == "dark"


def test_saved_theme_and_sound_restore_on_startup(tmp_path):
    app = QApplication.instance() or QApplication([])
    store = ProgressStore(tmp_path)
    store.set("color_mode", "light")
    store.set("ui_sounds", True)
    window = MainWindow(store, show_errors=False)
    assert app.property("colorMode") == "light"
    assert window.sound_engine.enabled
    window.close()
    window.deleteLater()
    app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    install_theme(app, "dark")


@pytest.mark.parametrize("invalid", ["invalid-mode", {"mode": "bad"}, None])
def test_invalid_saved_theme_has_safe_fallback(tmp_path, invalid):
    app = QApplication.instance() or QApplication([])
    store = ProgressStore(tmp_path)
    store.set("color_mode", invalid)
    window = MainWindow(store, show_errors=False)
    assert app.property("colorMode") == "dark"
    assert not window.set_color_mode("invalid-mode")
    window.close()
    window.deleteLater()
    app.sendPostedEvents(None, QEvent.Type.DeferredDelete)


def test_navigation_motion_finishes_and_releases_effect(desktop):
    window, app = desktop
    window.reduce_motion(False)
    window.navigate("learn")
    page = window.page
    assert page.graphicsEffect() is not None
    assert page._transition.state() == QAbstractAnimation.State.Running
    wait(420)
    assert page._transition is None
    assert page.graphicsEffect() is None


def test_reduced_motion_interrupts_and_cleans_up_entrance(desktop):
    window, app = desktop
    window.reduce_motion(False)
    window.navigate("progress")
    assert window.page._transition
    window.reduce_motion(True)
    assert window.page.graphicsEffect() is None
    assert window.page._transition is None
    window.navigate("about")
    assert window.page.graphicsEffect() is None


def test_smooth_wheel_is_interruptible_and_native_when_reduced(desktop):
    window, app = desktop
    scroll = window.page.findChild(SmoothScrollArea)
    bar = scroll.verticalScrollBar()
    assert bar.maximum() > 0
    window.reduce_motion(False)
    event = QWheelEvent(QPointF(5, 5), QPointF(5, 5), QPoint(), QPoint(0, -120),
                        Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
                        Qt.ScrollPhase.NoScrollPhase, False)
    assert scroll.eventFilter(scroll.viewport(), event)
    assert scroll.scroll_animation.state() == QAbstractAnimation.State.Running
    window.reduce_motion(True)
    assert scroll.scroll_animation.state() == QAbstractAnimation.State.Stopped
    assert bar.value() > 0


def test_sound_is_opt_in_and_missing_backend_is_safe(desktop, monkeypatch):
    window, app = desktop
    engine = window.sound_engine
    calls = []
    monkeypatch.setattr(engine.process, "start", lambda *args: calls.append(args))
    assert not engine.enabled
    assert not engine.play()
    assert not calls
    engine.backend = None
    engine.set_enabled(True)
    assert not engine.play("success")
    assert not calls


def test_sound_uses_only_bundled_assets_and_throttles(desktop, monkeypatch):
    window, app = desktop
    engine = window.sound_engine
    engine.backend = "/example/paplay"
    engine.set_enabled(True)
    calls = []
    monkeypatch.setattr(engine.process, "start", lambda *args: calls.append(args))
    assert engine.play("tap")
    assert not engine.play("tap")
    assert not engine.play("../unexpected")
    assert len(calls) == 1
    assert calls[0] == ("/example/paplay", [str(ASSETS / "sounds/tap.wav")])
    assert engine.timeout.isActive()
    engine.set_enabled(False)
    assert not engine.timeout.isActive()


def test_windows_sound_is_async_and_does_not_use_system_default(desktop, monkeypatch):
    window, app = desktop
    calls = []
    fake = SimpleNamespace(SND_FILENAME=1, SND_ASYNC=2, SND_NODEFAULT=4,
                           PlaySound=lambda *args: calls.append(args))
    monkeypatch.setitem(sys.modules, "winsound", fake)
    engine = window.sound_engine
    engine.backend = "winsound"
    engine.set_enabled(True)
    assert engine.play("success")
    assert calls[-1] == (str(ASSETS / "sounds/success.wav"), 7)
    engine.set_enabled(False)
    assert calls[-1] == (None, 0)
    engine.backend = None


def test_sound_controls_persist_without_playing(desktop, monkeypatch):
    window, app = desktop
    window.sound_engine.backend = "/example/paplay"
    window.navigate("about", animate=False)
    checkbox = window.page.findChild(QCheckBox, "uiSounds")
    checkbox.setChecked(True)
    assert window.store.get("ui_sounds") is True
    assert window.sound_engine.enabled
    checkbox.setChecked(False)
    assert window.store.get("ui_sounds") is False
    assert not window.sound_engine.enabled


@pytest.mark.parametrize("kind", ["tap", "success", "notice"])
def test_original_sound_files_are_short_pcm(kind):
    with wave.open(str(ASSETS / "sounds" / f"{kind}.wav")) as stream:
        assert stream.getnchannels() == 1
        assert stream.getsampwidth() == 2
        assert stream.getframerate() == 22050
        assert 0 < stream.getnframes() / stream.getframerate() <= .2
        assert any(stream.readframes(stream.getnframes()))
