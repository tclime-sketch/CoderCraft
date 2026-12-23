import time
import pytest
from PySide6.QtCore import QEventLoop, QTimer, Qt, QEvent
from PySide6.QtWidgets import QApplication
from core.progress_store import ProgressStore
from ui.theme import install_theme
from ui.main_window import MainWindow
from ui.widgets.moon import Moon
from ui.widgets.highlighter import Highlighter
from PySide6.QtGui import QTextDocument
from unittest.mock import Mock
from core.models import CheckResult
from ui.learn import Learn
from ui.level import LevelScreen
from ui.exercise import Exercise
from core.lesson_loader import discover
from test_prestige import small_courses, unlock


@pytest.fixture(scope="module")
def app():
    instance = QApplication.instance() or QApplication([])
    install_theme(instance)
    yield instance


@pytest.fixture
def window(app, tmp_path):
    store = ProgressStore(tmp_path)
    store.set("reduced_motion", True)
    store.set("trusted_execution", True)
    window = MainWindow(store, show_errors=False)
    window.resize(1280, 720)
    window.show()
    app.processEvents()
    yield window
    # processEvents alone doesn't drain DeferredDelete outside a running exec().
    # Destroy replaced pages before tearing down their top-level backing store.
    app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    window.close()
    window.deleteLater()
    app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    app.processEvents()


@pytest.mark.parametrize("page", ["home", "learn", "projects", "progress", "about"])
def test_screens_render_at_minimum_size(window, app, page):
    window.navigate(page)
    app.processEvents()
    assert window.page.isVisible()
    assert window.page.width() <= 1280
    assert not window.grab().isNull()


def test_lesson_exercise_and_draft_resume(window, app):
    lesson = window.current_course.lessons[0]
    window.open_lesson(lesson)
    app.processEvents()
    window.open_exercise(lesson)
    page = window.page
    page.editor.setPlainText("print('draft')")
    page.show_hint()
    window.navigate("home")
    window.open_exercise(lesson)
    assert window.page.editor.toPlainText() == "print('draft')"
    assert window.page.hints == 1


def test_lesson_has_learning_steps_and_goal(window):
    from PySide6.QtWidgets import QLabel
    from strings import tr
    lesson = window.current_course.lessons[0]
    window.open_lesson(lesson)
    texts = [widget.text() for widget in window.page.findChildren(QLabel)]
    assert tr("lesson_steps") in texts
    assert tr("lesson_goal") in texts
    assert lesson.exercise["task"] in texts
    assert tr("predict_example") in texts


def test_sidebar_brand_fits_without_clipping(window, app):
    from ui.widgets.sidebar import Sidebar
    app.processEvents()
    sidebar = window.findChild(Sidebar)
    title = sidebar.brand_label
    assert title.width() >= title.fontMetrics().horizontalAdvance(title.text())


def test_practice_pairs_input_with_expected_output(window):
    from PySide6.QtWidgets import QLabel
    from strings import tr
    lesson = next(lesson for lesson in window.current_course.lessons
                  if any(test.get("stdin") for test in lesson.exercise["tests"]))
    window.open_exercise(lesson)
    texts = [widget.text() for widget in window.page.findChildren(QLabel)]
    assert tr("practice_steps") in texts
    assert any(text.startswith(tr("sample_input") + "\n") for text in texts)
    assert any(text.startswith(tr("expected") + "\n") for text in texts)


def test_async_run_awards_xp_once(window, app):
    lesson = window.current_course.lessons[0]
    window.open_exercise(lesson)
    page = window.page
    page.editor.setPlainText(lesson.exercise["solution"])
    page.run()
    loop = QEventLoop()
    timer = QTimer()
    timer.setInterval(20)
    timer.timeout.connect(lambda: loop.quit() if not page.busy else None)
    timer.start()
    QTimer.singleShot(5000, loop.quit)
    loop.exec()
    timer.stop()
    assert not page.busy
    assert window.store.xp == 25
    assert page.next_button.isVisible()
    for job in list(window.jobs):
        job.wait(1000)
    app.processEvents()


def test_moon_phases_render_without_timers(app):
    for progress in (0, .1, .5, .9, 1):
        moon = Moon(progress, 120)
        moon.show()
        app.processEvents()
        assert not moon.grab().isNull()
        assert not moon.findChildren(QTimer)
        moon.close()


def test_finishing_capstone_celebrates_even_if_explored_early(window):
    window.celebrate = Mock()
    lesson = window.current_course.lessons[-1]
    window.open_exercise(lesson)
    window.page.finished(CheckResult("success", lesson.exercise["why"]))
    window.celebrate.assert_called_once()
    window.page.finished(CheckResult("success", lesson.exercise["why"]))
    window.celebrate.assert_called_once()


@pytest.mark.parametrize("language", ["python", "c", "cpp", "csharp", "rust", "html", "css", "javascript", "assembly"])
def test_all_highlighters(app, language):
    document = QTextDocument()
    highlighter = Highlighter(document, language)
    document.setPlainText('/* comment */\nprint("hello")\nfor i in range(3):\n    pass\n<!-- text -->')
    highlighter.rehighlight()
    assert document.blockCount() == 5


@pytest.mark.parametrize("course_id", ["cpp", "csharp", "rust", "html", "css", "javascript", "assembly"])
def test_new_course_navigation_and_capstone_fit_minimum_window(window, app, course_id):
    course = next(c for c in window.courses if c.id == course_id)
    window.select_course(course.id)
    app.processEvents()
    assert isinstance(window.page, Learn)
    window.store.save_draft(course.id, course.lessons[-1].id,
                            course.lessons[-1].exercise["starter"], 0)
    window.open_level(course.levels[-1])
    app.processEvents()
    window.open_exercise(course.lessons[-1])
    app.processEvents()
    assert window.width() == 1280 and window.height() == 720
    assert not window.grab().isNull()


def test_three_click_path_and_one_click_resume(window, app):
    # Whole cards/waypoints are interactive, not only their small buttons.
    window.page.grid.itemAtPosition(0, 0).widget().clicked.emit()
    assert isinstance(window.page, Learn)
    window.page.roadmap.nodes[0].clicked.emit()
    assert isinstance(window.page, LevelScreen)
    window.page.stepper.rows[0].clicked.emit()
    assert isinstance(window.page, Exercise)
    lesson = window.page.lesson
    window.page.editor.setPlainText("# saved resume")
    window.navigate("home")
    window.resume()
    assert isinstance(window.page, Exercise) and window.page.lesson == lesson
    assert window.page.editor.toPlainText() == "# saved resume"


def test_mastery_draft_and_hint_budget_are_isolated_and_resume_deadline(window, app, tmp_path):
    unlock(window.store, small_courses(tmp_path))
    lesson = window.current_course.lessons[0]
    window.store.save_draft("python", lesson.id, "ordinary draft", 3)
    window.open_mastery(lesson)
    page = window.page
    assert page.mode == "mastery" and not page.solution_button.isVisible()
    deadline = page.run_state["deadline"]
    page.editor.setPlainText("# mastery draft")
    page.show_hint()
    page.show_hint()
    assert page.hints == 1
    window.navigate("home")
    assert not page.deadline_timer.isActive()
    window.open_mastery(lesson)
    assert window.page.run_state["deadline"] == deadline
    assert window.page.editor.toPlainText() == "# mastery draft"
    assert window.page.hints == 1
    assert window.store.draft("python", lesson.id) == ("ordinary draft", 3)


def test_weekly_completion_never_changes_regular_progress_or_awards_twice(window, app, tmp_path):
    from test_weekly import all_courses
    unlock(window.store, all_courses(tmp_path))
    window.refresh_endgame()
    window.open_weekly()
    page = window.page
    assert page.mode == "weekly"
    before = window.store.xp
    page.finished(CheckResult("success", "test"))
    assert window.store.xp == before+250 and window.store.trophies == 1
    page.finished(CheckResult("success", "test"))
    assert window.store.xp == before+250 and window.store.trophies == 1
