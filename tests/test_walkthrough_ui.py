import pytest
from threading import Event
from types import SimpleNamespace
from PySide6.QtCore import QEvent, QEventLoop, QTimer, Qt, QPoint
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from core.progress_store import ProgressStore
from core.lesson_loader import discover
from core.models import CheckResult
from core.walkthrough import content_key
from ui.main_window import MainWindow
from ui.theme import install_theme
from ui.walkthrough import SablePopover
from ui.exercise import Exercise
from ui.lesson import LessonScreen
from strings import tr


@pytest.fixture
def desktop(tmp_path):
    app = QApplication.instance() or QApplication([])
    install_theme(app)
    store = ProgressStore(tmp_path)
    store.set("reduced_motion", True)
    store.set("trusted_execution", True)
    window = MainWindow(store, show_errors=False)
    window.resize(1280, 720)
    window.show()
    app.processEvents()
    yield window, app
    app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    window.close()
    window.deleteLater()
    app.sendPostedEvents(None, QEvent.Type.DeferredDelete)


def finish_guide(window):
    lesson = window.current_course.lessons[0]
    window.open_lesson(lesson)
    window.page.guide_button.click()
    assert isinstance(window.guide_panel, SablePopover)
    for _ in range(11):
        window.guide_panel.next_button.click()
    assert isinstance(window.page, Exercise) and window.page.mode == "guide_check"
    return lesson


def wait_check(page):
    loop = QEventLoop()
    timer = QTimer()
    timer.setInterval(10)
    timer.timeout.connect(lambda: loop.quit() if not page.busy or page.disposed else None)
    timer.start()
    QTimer.singleShot(5000, loop.quit)
    loop.exec()
    timer.stop()


def test_circular_snake_opens_all_questions_and_fresh_redo(desktop):
    window, app = desktop
    lesson = window.current_course.lessons[0]
    window.store.save_draft("python", lesson.id, "# my original draft", 2)
    window.open_lesson(lesson)
    snake = window.page.guide_button
    assert snake.width() == snake.height() == 64
    assert snake.accessibleName() == tr("guide_title")
    snake.click()
    page = window.guide_panel
    assert page.questions.count() == 10
    assert not page.questions.model().item(9).isEnabled()
    for _ in range(10):
        page.next_button.click()
    assert page.code.toPlainText() == lesson.exercise["solution"]
    page.next_button.click()
    page = window.page
    app.processEvents()
    assert page.mode == "guide_check"
    assert page.editor.toPlainText() == lesson.exercise["starter"]
    assert not page.hint_button.isVisible() and not page.solution_button.isVisible()
    assert page.guide_button.isVisible() and not page.read_button.isVisible()
    assert window.store.draft("python", lesson.id) == ("# my original draft", 2)


def test_sable_opens_compact_window_without_replacing_lesson(desktop):
    window, app = desktop
    lesson = window.current_course.lessons[0]
    window.open_lesson(lesson)
    original_page = window.page
    original_page.scroll.verticalScrollBar().setValue(100)
    position = original_page.scroll.verticalScrollBar().value()
    original_page.guide_button.click()
    dialog = window.guide_panel
    app.processEvents()
    assert window.page is original_page
    assert original_page.isVisible()
    assert dialog.parentWidget() is window.centralWidget()
    assert not dialog.isWindow()
    assert dialog.window() is window
    assert dialog.width() <= 460 and dialog.height() <= 440
    assert window.centralWidget().rect().contains(dialog.geometry())
    assert dialog.width() < window.width() and dialog.height() < window.height()
    dialog.next_button.click()
    dialog.next_button.click()
    dialog.close_button.click()
    assert window.guide_panel is None
    assert window.page is original_page
    assert original_page.scroll.verticalScrollBar().value() == position
    original_page.guide_button.click()
    assert window.guide_panel.questions.currentIndex() == 1
    assert window.store.walkthrough("python", lesson.id)["attempts"] == 0


def test_closing_or_repeated_opening_keeps_one_popup_and_saved_questions(desktop):
    window, app = desktop
    lesson = window.current_course.lessons[0]
    window.open_lesson(lesson)
    window.open_walkthrough(lesson)
    first = window.guide_panel
    first.next_button.click()
    window.open_walkthrough(lesson)
    assert window.guide_panel is first
    first.close()
    assert window.guide_panel is None
    window.navigate("home")
    window.open_exercise(lesson)
    assert isinstance(window.page, LessonScreen)
    assert isinstance(window.guide_panel, SablePopover)
    assert window.guide_panel.questions.currentIndex() == 0


def test_navigation_closes_popup_without_losing_question_progress(desktop):
    window, app = desktop
    lesson = window.current_course.lessons[0]
    window.open_lesson(lesson)
    window.open_walkthrough(lesson)
    window.guide_panel.next_button.click()
    window.select_course("javascript")
    assert window.guide_panel is None
    assert window.store.walkthrough("python", lesson.id)["question"] == 1


def test_practice_under_popup_keeps_draft_and_cannot_bypass_redo(desktop):
    window, app = desktop
    lesson = window.current_course.lessons[0]
    window.open_exercise(lesson)
    original_page = window.page
    original_page.editor.setPlainText("# keep my draft")
    original_page.guide_button.click()
    assert window.page is original_page
    window.guide_panel.close()
    assert original_page.editor.toPlainText() == "# keep my draft"
    original_page.run()
    assert isinstance(window.page, LessonScreen)
    assert window.guide_panel is not None
    assert window.store.xp == 0


def test_panel_is_anchored_cannot_be_dragged_and_stays_inside_resized_app(desktop):
    window, app = desktop
    window.open_lesson(window.current_course.lessons[0])
    window.page.guide_button.click()
    panel = window.guide_panel
    app.processEvents()
    anchor = panel.anchor.mapTo(panel.parentWidget(), QPoint(0, 0))
    assert abs(panel.geometry().bottom() - anchor.y()) < 16
    before = panel.pos()
    QTest.mousePress(panel, Qt.MouseButton.LeftButton, pos=QPoint(5, 5))
    QTest.mouseMove(panel, QPoint(80, 60))
    QTest.mouseRelease(panel, Qt.MouseButton.LeftButton, pos=QPoint(80, 60))
    assert window.guide_panel is panel and panel.pos() == before
    window.resize(1440, 940)
    app.processEvents()
    app.processEvents()
    assert window.centralWidget().rect().contains(panel.geometry())
    assert not panel.isWindow()


def test_outside_click_and_escape_dismiss_child_panel(desktop):
    window, app = desktop
    window.open_lesson(window.current_course.lessons[0])
    window.page.guide_button.click()
    QTest.keyClick(window.guide_panel.questions, Qt.Key.Key_Escape)
    assert window.guide_panel is None
    window.page.guide_button.click()
    QTest.mouseClick(window.breadcrumb, Qt.MouseButton.LeftButton)
    assert window.guide_panel is None


def test_sable_on_redo_exposes_only_five_saved_hints(desktop):
    window, app = desktop
    lesson = finish_guide(window)
    page = window.page
    app.processEvents()
    assert page.guide_button.isVisible() and page.guide_button.isEnabled()
    page.guide_button.click()
    panel = window.guide_panel
    assert panel.hints_only and panel.questions.count() == 5
    assert not panel.questions.model().item(4).isEnabled()
    for _ in range(5):
        panel.next_button.click()
    assert panel.questions.currentIndex() == 4
    assert not panel.next_button.isEnabled()
    assert not panel.code.isVisible()
    assert panel.code.toPlainText() == ""
    assert lesson.exercise["hints"][2] in panel.answer.text()
    assert window.store.walkthrough("python", lesson.id)["attempts"] == 0
    panel.close_button.click()
    page.editor.setPlainText("print('wrong')")
    page.run()
    wait_check(page)
    page.guide_button.click()
    assert window.guide_panel.questions.currentIndex() == 4
    assert window.store.walkthrough("python", lesson.id)["check_hints"] == 5
    assert window.store.walkthrough("python", lesson.id)["attempts"] == 1


def test_keyboard_check_closes_hint_panel_before_grading(desktop, monkeypatch):
    window, app = desktop
    finish_guide(window)
    page = window.page
    page.guide_button.click()
    assert window.guide_panel is not None
    callbacks = []
    job = SimpleNamespace(cancel=Event())
    monkeypatch.setattr(window, "submit", lambda function, callback: (callbacks.append(callback), job)[1])
    page.run()
    assert window.guide_panel is None and page.busy
    callbacks[0](CheckResult("cancelled", "Stopped"))


def test_failure_gives_feedback_then_independent_pass_awards_once(desktop):
    window, app = desktop
    lesson = finish_guide(window)
    page = window.page
    page.editor.setPlainText("print('wrong')")
    page.run()
    wait_check(page)
    assert window.store.walkthrough("python", lesson.id)["attempts"] == 1
    assert tr("guide_failed_test", number=1) in page.feedback.detail.text()
    assert window.store.xp == 0
    page.editor.setPlainText(lesson.exercise["solution"])
    page.run()
    wait_check(page)
    assert page.reward_finished and window.store.xp == 25
    assert window.store.walkthrough("python", lesson.id)["phase"] == "passed"
    page.run()
    assert window.store.xp == 25


def test_actual_syntax_failure_highlights_reported_line(desktop):
    window, app = desktop
    finish_guide(window)
    page = window.page
    page.editor.setPlainText("print('oops'\n")
    page.run()
    wait_check(page)
    assert page.editor.error_line == 1
    assert "line 1" in page.feedback.detail.text()
    page.editor.insertPlainText(")")
    assert page.editor.error_line is None


def test_tenth_failure_requires_scroll_ack_and_fresh_rebuild(desktop):
    window, app = desktop
    lesson = finish_guide(window)
    for _ in range(10):
        page = window.page
        page.editor.setPlainText("print('wrong')")
        page.run()
        wait_check(page)
    app.processEvents()
    assert isinstance(window.page, LessonScreen)
    assert not window.page.guide_button.isEnabled()
    assert not window.page.start_button.isEnabled()
    scroll = window.page.scroll
    scroll.verticalScrollBar().setValue(scroll.verticalScrollBar().maximum())
    app.processEvents()
    assert window.page.read_ack.isEnabled()
    window.page.read_ack.setChecked(True)
    window.page.start_button.click()
    assert window.page.mode == "guide_practice"
    assert window.page.editor.toPlainText() == lesson.exercise["starter"]
    window.page.editor.setPlainText(lesson.exercise["solution"])
    page = window.page
    page.run()
    wait_check(page)
    assert window.store.walkthrough("python", lesson.id)["phase"] == "ready"
    window.open_lesson(lesson)
    assert window.page.guide_button.isEnabled()
    window.page.guide_button.click()
    state = window.store.walkthrough("python", lesson.id)
    assert state["phase"] == "guide" and state["attempts"] == 0


def test_navigation_resumes_same_independent_attempt_count(desktop):
    window, app = desktop
    lesson = finish_guide(window)
    page = window.page
    page.editor.setPlainText("print('wrong')")
    page.run()
    wait_check(page)
    window.navigate("home")
    window.open_lesson(lesson)
    assert window.page.mode == "guide_check"
    assert window.store.walkthrough("python", lesson.id)["attempts"] == 1
    assert window.page.editor.toPlainText() == "print('wrong')"


def test_result_is_recorded_after_submitting_page_is_destroyed(desktop, monkeypatch):
    window, app = desktop
    lesson = finish_guide(window)
    callbacks = []
    def submit(function, callback):
        callbacks.append(callback)
        return SimpleNamespace(cancel=Event())
    monkeypatch.setattr(window, "submit", submit)
    page = window.page
    page.editor.setPlainText("print('wrong')")
    page.run()
    window.navigate("home")
    app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    callbacks[0](CheckResult("mismatch", "Wrong output", expected="right", stdout="wrong", test_index=1))
    state = window.store.walkthrough("python", lesson.id)
    assert state["attempts"] == 1 and state["pending"] is None
    window.open_exercise(lesson)
    assert not window.page.busy
    assert window.page.mode == "guide_check"


def test_reopening_while_pending_tracks_original_job_and_result(desktop, monkeypatch):
    window, app = desktop
    lesson = finish_guide(window)
    callbacks = []
    job = SimpleNamespace(cancel=Event())
    monkeypatch.setattr(window, "submit", lambda function, callback: (callbacks.append(callback), job)[1])
    window.page.run()
    window.navigate("home")
    window.open_exercise(lesson)
    current = window.page
    assert current.busy and current.job is job
    assert current.editor.isReadOnly()
    callbacks[0](CheckResult("cancelled", "Stopped"))
    assert not current.busy
    assert window.store.walkthrough("python", lesson.id)["attempts"] == 0


def test_success_after_navigation_still_awards_completion_once(desktop, monkeypatch):
    window, app = desktop
    lesson = finish_guide(window)
    callbacks = []
    job = SimpleNamespace(cancel=Event())
    monkeypatch.setattr(window, "submit", lambda function, callback: (callbacks.append(callback), job)[1])
    window.page.editor.setPlainText(lesson.exercise["solution"])
    window.page.run()
    window.navigate("home")
    app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    callbacks[0](CheckResult("success", lesson.exercise["why"]))
    assert window.store.xp == 25
    assert window.store.walkthrough("python", lesson.id)["phase"] == "passed"
    callbacks[0](CheckResult("success", lesson.exercise["why"]))
    assert window.store.xp == 25


def test_pending_walkthrough_cannot_be_bypassed_by_mastery(desktop):
    window, app = desktop
    lesson = window.current_course.lessons[0]
    window.store.complete("python", lesson.id)
    finish_guide(window)
    window.open_mastery(lesson)
    assert window.page.mode == "guide_check"


def test_mastery_does_not_open_walkthrough(desktop, tmp_path):
    from test_prestige import small_courses, unlock
    window, app = desktop
    unlock(window.store, small_courses(tmp_path))
    lesson = window.current_course.lessons[0]
    window.open_mastery(lesson)
    page = window.page
    assert page.mode == "mastery" and not page.guide_button.isVisible()
    window.open_walkthrough(lesson)
    assert window.page is page


def test_weekly_does_not_open_walkthrough(desktop):
    window, app = desktop
    for course in window.courses:
        for lesson in course.lessons:
            window.store.complete(course.id, lesson.id)
    window.refresh_endgame()
    window.open_weekly()
    page = window.page
    assert page.mode == "weekly" and not page.guide_button.isVisible()
    window.open_walkthrough(page.lesson)
    assert window.page is page


@pytest.mark.parametrize("course_id", ["python", "c", "cpp", "csharp", "rust", "html", "css", "javascript", "assembly"])
def test_guides_render_for_every_course_at_minimum_size(desktop, course_id):
    window, app = desktop
    window.select_course(course_id)
    lesson = window.current_course.lessons[0]
    window.open_walkthrough(lesson)
    app.processEvents()
    assert isinstance(window.guide_panel, SablePopover)
    assert not window.guide_panel.isWindow()
    assert window.guide_panel.width() < window.width()
    assert window.guide_panel.height() < window.height()
    assert window.width() == 1280 and window.height() == 720
    assert not window.grab().isNull()
