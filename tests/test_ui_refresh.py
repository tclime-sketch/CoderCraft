"""Interaction and layout contracts for the desktop UI refresh."""
import pytest
from PySide6.QtCore import QEvent, Qt, QPoint, QPointF
from PySide6.QtGui import QWheelEvent
from PySide6.QtWidgets import QApplication, QCheckBox
from core.progress_store import ProgressStore
from strings import tr
from ui.main_window import MainWindow
from ui.theme import install_theme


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


def visible_ids(page):
    return [course.id for course, card in page.cards if not card.isHidden()]


def test_search_by_language_and_project_and_empty_state(desktop):
    window, app = desktop
    page = window.page
    page.search.setText("JAVASCRIPT")
    assert visible_ids(page) == ["javascript"]
    page.search.setText("native calculator")
    assert visible_ids(page) == ["assembly"]
    page.search.setText("not a real course")
    assert not visible_ids(page)
    assert page.result_label.text() == tr("library_empty")
    page.search.clear()
    assert len(visible_ids(page)) == 9


def test_in_progress_filter_excludes_unstarted_and_finished(desktop):
    window, app = desktop
    python = window.current_course
    window.store.complete(python.id, python.lessons[0].id)
    javascript = next(c for c in window.courses if c.id == "javascript")
    for lesson in javascript.lessons:
        window.store.complete(javascript.id, lesson.id)
    window.navigate("home", animate=False)
    page = window.page
    page.filter_buttons[1].click()
    assert visible_ids(page) == ["python"]
    page.filter_buttons[0].click()
    assert len(visible_ids(page)) == 9


def test_course_picker_saves_draft_under_original_course(desktop):
    window, app = desktop
    original = window.current_course
    lesson = original.lessons[0]
    window.open_exercise(lesson)
    window.page.editor.setPlainText("# keep my original draft")
    picker = window.course_picker
    index = picker.findData("assembly")
    picker.setCurrentIndex(index)
    picker.activated.emit(index)
    assert window.current_course.id == "assembly"
    assert window.store.draft(original.id, lesson.id)[0] == "# keep my original draft"
    assert window.store.draft("assembly", lesson.id)[0] is None


def test_editor_status_and_local_save(desktop):
    window, app = desktop
    window.open_exercise(window.current_course.lessons[0])
    page = window.page
    page.editor.setPlainText("# hello\n# world")
    assert page.save_status.text() == tr("editor_pending")
    cursor = page.editor.textCursor()
    cursor.movePosition(cursor.MoveOperation.End)
    page.editor.setTextCursor(cursor)
    assert page.position_status.text() == tr("editor_position", line=2, column=8)
    page.save()
    assert page.save_status.text() == tr("editor_saved")


def test_library_reflows_and_restores_filtered_cards(desktop):
    window, app = desktop
    page = window.page
    app.processEvents()
    assert page.grid.itemAtPosition(0, 1)
    assert page.grid.itemAtPosition(0, 2) is None
    window.resize(1600, 1000)
    app.processEvents()
    assert page.grid.itemAtPosition(0, 2)
    page.search.setText("Assembly")
    window.resize(1280, 720)
    app.processEvents()
    assert visible_ids(page) == ["assembly"]
    page.search.clear()
    assert len(visible_ids(page)) == 9


def test_preferences_toggle_persists(desktop):
    window, app = desktop
    window.navigate("about", animate=False)
    toggle = window.page.findChild(QCheckBox)
    toggle.setChecked(False)
    assert window.store.get("reduced_motion") is False
    toggle.setChecked(True)
    assert window.store.get("reduced_motion") is True


def test_editor_zoom_is_bounded(desktop):
    window, app = desktop
    window.open_exercise(window.current_course.lessons[0])
    editor = window.page.editor
    before = editor.font().pointSize()
    event = QWheelEvent(QPointF(5, 5), QPointF(5, 5), QPoint(), QPoint(0, 120),
                        Qt.MouseButton.NoButton, Qt.KeyboardModifier.ControlModifier,
                        Qt.ScrollPhase.NoScrollPhase, False)
    editor.wheelEvent(event)
    assert editor.font().pointSize() == before + 1
    assert editor.toPlainText() == window.page.lesson.exercise["starter"]
