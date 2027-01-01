import sqlite3
import threading
import traceback
from PySide6.QtCore import QThread, Signal, QTimer, Qt
from PySide6.QtGui import QIcon, QKeySequence, QShortcut
from PySide6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QMessageBox, QApplication, QComboBox
from config import ASSETS, MUTED, ACCENT
from core.models import CheckResult
from core.lesson_loader import discover_installed
from core.progress_store import ProgressStore
from core.checker import run_example
from core.learning_path import resume_target, level_unlocked
from core.lesson_loader import LessonError
from core.weekly import ensure_weekly, challenge_lesson
from core.walkthrough import load_guide, load_check_hints
from strings import tr
from ui.theme import label, column, button, install_theme
from ui.appearance import is_light
from ui.sounds import SoundEngine
from ui.music import MusicEngine
from ui.widgets.background import NightSurface
from ui.widgets.sidebar import Sidebar
from ui.widgets.transitions import fade_in, finish_transition, stop_motion, reveal_cards
from ui.widgets.feedback import Feedback
from ui.home import Home
from ui.learn import Learn
from ui.level import LevelScreen
from ui.lesson import LessonScreen
from ui.exercise import Exercise
from ui.projects import Projects
from ui.progress import Progress
from ui.about import About
from ui.celebration import Celebration
from ui.walkthrough import SablePopover


class Job(QThread):
    result = Signal(object)

    def __init__(self, function, parent):
        super().__init__(parent)
        self.function = function
        self.cancel = threading.Event()

    def run(self):
        try:
            result = self.function(self.cancel)
        except Exception as error:
            result = CheckResult("error", tr("source_error", detail=str(error)), stderr=traceback.format_exc())
        self.result.emit(result)


class MainWindow(QMainWindow):
    def __init__(self, store: ProgressStore | None = None, show_errors=True):
        super().__init__()
        self.setWindowTitle(tr("app"))
        self.setWindowIcon(QIcon(str(ASSETS / "codercraft.svg")))
        self.setMinimumSize(1280, 720)
        self.resize(1440, 940)
        self.store = store or ProgressStore()
        self._closed = False
        install_theme(QApplication.instance(), self.store.get("color_mode", "dark"))
        self.sound_engine = SoundEngine(self)
        self.sound_engine.set_enabled(self.store.get("ui_sounds", False))
        QApplication.instance().installEventFilter(self.sound_engine)
        self.music_engine = MusicEngine(self)
        self.music_engine.set_volume(self.store.get("music_volume", 22))
        self.music_engine.changed.connect(self.refresh_audio)
        self.courses, self.errors = discover_installed()
        active = self.store.get("active_course")
        self.current_course = next((c for c in self.courses if c.installed and c.id == active),
                                   next((c for c in self.courses if c.installed), None))
        self.page, self.jobs = None, set()
        self.guide_jobs = {}
        self.guide_panel = None
        self._storage_warning = False
        self.store.sync_prestige(self.courses)
        self.weekly_challenge = None
        try:
            self.weekly_challenge = ensure_weekly(self.store, self.courses)
        except LessonError as error:
            self.errors.append(error)
        self.reduce_motion(self.store.get("reduced_motion", False), persist=False)
        surface = NightSurface()
        self.setCentralWidget(surface)
        layout = QHBoxLayout(surface)
        layout.setContentsMargins(18, 18, 22, 18)
        layout.setSpacing(24)
        self.sidebar = Sidebar()
        self.sidebar.picked.connect(self.navigate)
        layout.addWidget(self.sidebar)
        body = QWidget()
        self.body_box = column(body, 0, 16)
        header = QHBoxLayout()
        self.breadcrumb = label(tr("home"), 14, MUTED, 500)
        header.addWidget(self.breadcrumb)
        header.addStretch()
        self.current_label = label("", 12, MUTED)
        header.addWidget(self.current_label)
        self.course_picker = QComboBox()
        self.course_picker.setAccessibleName(tr("switch_course"))
        self.course_picker.setToolTip(tr("switch_course"))
        self.course_picker.setMaximumWidth(215)
        for course in self.courses:
            if course.installed:
                self.course_picker.addItem(course.title, course.id)
        self.course_picker.activated.connect(
            lambda index: self.select_course(self.course_picker.itemData(index)))
        header.addWidget(self.course_picker)
        self.theme_button = button("", lambda: self.set_color_mode("dark" if is_light() else "light"))
        header.addWidget(self.theme_button)
        self.music_button = button(tr("music_play"), self.toggle_music)
        self.music_button.setProperty("silentClick", True)
        self.music_button.setToolTip(tr("music_tooltip"))
        self.sounds_button = button("", lambda: self.set_ui_sounds(not self.sound_engine.enabled))
        self.sounds_button.setProperty("silentClick", True)
        header.addWidget(self.music_button)
        header.addWidget(self.sounds_button)
        self.refresh_audio()
        self.refresh_theme()
        self.header_xp = label("", 12, ACCENT, 500)
        header.addSpacing(20)
        header.addWidget(self.header_xp)
        self.body_box.addLayout(header)
        layout.addWidget(body, 1)
        self.nav_shortcuts = []
        for index, key in enumerate(("home", "learn", "projects", "progress", "about"), 1):
            shortcut = QShortcut(QKeySequence(f"Alt+{index}"), self)
            shortcut.activated.connect(lambda k=key: self.navigate(k))
            self.nav_shortcuts.append(shortcut)
        self.navigate("home", animate=False)
        self.music_restore_timer = QTimer(self)
        self.music_restore_timer.setSingleShot(True)
        self.music_restore_timer.setInterval(200)
        self.music_restore_timer.timeout.connect(lambda: self.set_music_enabled(True))
        if self.store.get("music_enabled", False):
            self.music_restore_timer.start()
        if show_errors and self.errors:
            QTimer.singleShot(100, self.show_lesson_errors)

    def safe_store(self, operation):
        try:
            result = operation()
            self._storage_warning = False
            return True if result is None else result
        except (sqlite3.Error, OSError) as error:
            if not self._storage_warning:
                self._storage_warning = True
                QMessageBox.warning(self, tr("storage_error"), tr("storage_body", detail=str(error)))
            return False

    def update_header(self):
        self.current_label.setText(tr("switch_course"))
        if self.current_course:
            self.course_picker.setCurrentIndex(self.course_picker.findData(self.current_course.id))
        self.header_xp.setText(tr("xp_value", value=self.store.xp))

    def show_lesson_errors(self):
        for error in self.errors:
            QMessageBox.warning(self, tr("bad_lesson"), tr("bad_lesson_body", path=error.path, detail=error.detail))

    def replace_page(self, page, nav, animate=True):
        if self.guide_panel:
            self.guide_panel.close()
        if self.page:
            finish_transition(self.page)
            if hasattr(self.page, "dispose"):
                self.page.dispose()
            self.body_box.removeWidget(self.page)
            self.page.hide()
            self.page.deleteLater()
        self.page = page
        self.body_box.addWidget(page, 1)
        self.sidebar.select(nav)
        self.breadcrumb.setText(tr(nav))
        self.update_header()
        if animate:
            fade_in(page)
        if not isinstance(page, Exercise):
            reveal_cards(page)

    def navigate(self, key, animate=True):
        if key in {"learn", "projects"} and not self.current_course:
            key = "home"
        # Save before building the replacement so Home/Progress see the latest state.
        if isinstance(self.page, Exercise):
            self.page.save()
        self.refresh_endgame()
        screen = {"home": Home, "learn": Learn, "projects": Projects, "progress": Progress, "about": About}[key]
        self.replace_page(screen(self), key, animate)

    def select_course(self, course_id):
        self.save_current()
        course = next(c for c in self.courses if c.id == course_id)
        if not course.installed:
            QMessageBox.information(self, course.title, tr("not_delivered_detail"))
            return
        self.current_course = course
        self.safe_store(lambda: self.store.set("active_course", course.id))
        self.navigate("learn")

    def open_lesson(self, lesson):
        state = self.store.walkthrough(self.current_course.id, lesson.id)
        if state and state["phase"] == "check":
            self.open_exercise(lesson)
            return
        self.save_current()
        self.remember(lesson, "read")
        self.replace_page(LessonScreen(self, lesson), "learn")

    def open_exercise(self, lesson):
        self.save_current()
        self.remember(lesson, "exercise")
        state = self.store.walkthrough(self.current_course.id, lesson.id)
        phase = state["phase"] if state else None
        if phase in {"passed", "ready"}:
            # Recover idempotently if the app closed between recording the
            # independent pass and writing ordinary completion.
            self.safe_store(lambda: self.store.complete(self.current_course.id, lesson.id))
        if phase == "guide":
            if not isinstance(self.page, LessonScreen) or self.page.lesson.id != lesson.id:
                self.replace_page(LessonScreen(self, lesson), "learn")
            self.open_walkthrough(lesson)
            return
        if phase == "reread":
            self.open_lesson(lesson)
            return
        mode = "guide_check" if phase == "check" else "guide_practice" if phase == "practice" else "normal"
        self.replace_page(Exercise(self, lesson, mode=mode), "learn")

    def open_walkthrough(self, lesson):
        if isinstance(self.page, Exercise) and (self.page.busy or self.page.mode in {"mastery", "weekly"}):
            return
        if self.guide_panel:
            self.guide_panel.raise_()
            self.guide_panel.setFocus()
            return
        state = self.store.walkthrough(self.current_course.id, lesson.id)
        if state and state["phase"] in {"reread", "practice"}:
            self.open_exercise(lesson)
            return
        hints_only = bool(state and state["phase"] == "check")
        guide = load_guide(self.current_course.language, lesson)
        if not guide or (hints_only and not load_check_hints(self.current_course.language, lesson)):
            QMessageBox.information(self, tr("guide_title"), tr("guide_unavailable"))
            return
        self.save_current()
        if hints_only:
            if not isinstance(self.page, Exercise) or self.page.mode != "guide_check":
                self.open_exercise(lesson)
            started = state
        else:
            started = self.safe_store(lambda: self.store.start_walkthrough(
                self.current_course.id, lesson.id, guide["content_key"], lesson.exercise["starter"]))
        anchor = getattr(self.page, "guide_button", None)
        if not anchor:
            self.open_lesson(lesson)
            anchor = self.page.guide_button
        if started:
            panel = SablePopover(self, lesson, guide, anchor, hints_only=hints_only)
            self.guide_panel = panel
            def closed():
                if self.guide_panel is panel:
                    self.guide_panel = None
            panel.closed.connect(closed)
            panel.open()

    def begin_walkthrough_check(self, lesson):
        ready = self.safe_store(lambda: self.store.start_walkthrough_check(
            self.current_course.id, lesson.id, lesson.exercise["starter"]))
        if ready:
            self.open_exercise(lesson)

    def restart_walkthrough_practice(self, lesson):
        ready = self.safe_store(lambda: self.store.acknowledge_walkthrough_read(
            self.current_course.id, lesson.id, lesson.exercise["starter"]))
        if ready:
            self.open_exercise(lesson)

    def remember(self, lesson, view):
        self.safe_store(lambda: self.store.set("last_session", {
            "course": self.current_course.id, "lesson": lesson.id, "view": view}))
        self.safe_store(lambda: self.store.set("active_course", self.current_course.id))

    def save_current(self):
        if isinstance(self.page, Exercise):
            self.page.save()

    def resume(self, course_id=None):
        target = resume_target(self.courses, self.store, course_id)
        if target:
            self.current_course = target.course
            if target.lesson.id in self.store.completed(target.course.id) and self.store.prestige_state:
                self.open_mastery(target.lesson)
            else:
                self.open_exercise(target.lesson)

    def open_level(self, level):
        self.save_current()
        if not level_unlocked(self.current_course, level, self.store):
            QMessageBox.information(self, tr("learn"), tr("level_locked"))
            return
        self.replace_page(LevelScreen(self, level), "learn")

    def level_for(self, lesson):
        return next((level for level in self.current_course.levels if lesson in level.lessons), None)

    def back_to_level(self, lesson):
        level = self.level_for(lesson)
        if level:
            self.open_level(level)
        else:
            self.navigate("home")

    def open_mastery(self, lesson, restart=False):
        guide = self.store.walkthrough(self.current_course.id, lesson.id)
        if guide and guide["phase"] in {"guide", "check", "reread", "practice"}:
            self.open_exercise(lesson)
            return
        self.save_current()
        if not self.store.prestige_state:
            QMessageBox.information(self, tr("mastery"), tr("mastery_unlock"))
            return
        if lesson.id not in self.store.completed(self.current_course.id):
            QMessageBox.information(self, tr("mastery"), tr("mastery_need_completion"))
            return
        self.replace_page(Exercise(self, lesson, mode="mastery", restart=restart), "learn")

    def open_weekly(self):
        self.save_current()
        self.refresh_endgame()
        challenge = self.weekly_challenge
        if not challenge:
            QMessageBox.information(self, tr("weekly_heading"), tr("weekly_wait"))
            return
        course = next((course for course in self.courses
                       if course.id == challenge["payload"]["course"] and course.installed), None)
        if not course:
            QMessageBox.information(self, tr("weekly_heading"), tr("weekly_unavailable"))
            return
        self.current_course = course
        self.replace_page(Exercise(self, challenge_lesson(challenge), mode="weekly", challenge=challenge), "learn")

    def refresh_endgame(self):
        self.safe_store(lambda: self.store.sync_prestige(self.courses))
        try:
            self.weekly_challenge = ensure_weekly(self.store, self.courses)
        except LessonError as error:
            # Report pack errors once; a broken weekly template never prevents
            # normal lessons or alters the original completion rows.
            if not any(item.path == error.path for item in self.errors):
                self.errors.append(error)
                QMessageBox.warning(self, tr("weekly_error"), str(error))
        except (sqlite3.Error, OSError) as error:
            def report():
                raise error
            self.safe_store(report)

    def next_lesson(self, lesson):
        lessons = self.current_course.lessons
        index = lessons.index(lesson)
        if index+1 < len(lessons):
            self.open_exercise(lessons[index+1])
        else:
            self.navigate("progress")

    def confirm_trust(self):
        if self.store.get("trusted_execution", False):
            return True
        box = QMessageBox(self)
        box.setWindowTitle(tr("trust_title"))
        box.setText(tr("trust_body"))
        accept = box.addButton(tr("trust_accept"), QMessageBox.ButtonRole.AcceptRole)
        box.addButton(QMessageBox.StandardButton.Cancel)
        box.exec()
        if box.clickedButton() is accept:
            self.safe_store(lambda: self.store.set("trusted_execution", True))
            return True
        return False

    def submit(self, function, callback):
        job = Job(function, self)
        self.jobs.add(job)
        job.result.connect(callback)
        job.finished.connect(lambda: self.jobs.discard(job))
        job.finished.connect(job.deleteLater)
        job.start()
        return job

    def example(self, source):
        if not self.confirm_trust():
            return
        language = self.current_course.language
        self.submit(lambda event: run_example(language, source, event), self.example_finished)

    def example_finished(self, result):
        from PySide6.QtWidgets import QDialog
        dialog = QDialog(self)
        dialog.setWindowTitle(tr("example_result"))
        dialog.resize(640, 380)
        box = column(dialog, 20)
        feedback = Feedback()
        feedback.show_result(result)
        box.addWidget(feedback)
        dialog.exec()

    def reduce_motion(self, enabled, persist=True):
        QApplication.instance().setProperty("reducedMotion", enabled)
        if enabled:
            stop_motion(self)
        if persist:
            self.safe_store(lambda: self.store.set("reduced_motion", enabled))

    def refresh_theme(self):
        if hasattr(self, "theme_button"):
            self.theme_button.setText(tr("switch_dark") if is_light() else tr("switch_light"))
            self.theme_button.setAccessibleName(tr("theme_toggle", mode=tr("theme_dark" if is_light() else "theme_light")))
            self.theme_button.setToolTip(self.theme_button.accessibleName())

    def set_color_mode(self, mode):
        if mode not in ("light", "dark"):
            return False
        if not self.safe_store(lambda: self.store.set("color_mode", mode)):
            return False
        # Restyle live widgets instead of reconstructing the page: drafts, undo,
        # cursor position, scrolling, timed sessions and running jobs stay intact.
        install_theme(QApplication.instance(), mode)
        return True

    def set_ui_sounds(self, enabled):
        if self.safe_store(lambda: self.store.set("ui_sounds", bool(enabled))):
            self.sound_engine.set_enabled(enabled)
            self.refresh_audio()
            if enabled:
                self.sound_engine.play("success")

    def refresh_audio(self):
        if hasattr(self, "music_button"):
            self.music_button.setText(tr("music_pause" if self.music_engine.playing else "music_play"))
            self.music_button.setEnabled(self.music_engine.available)
            self.music_button.setToolTip(tr("music_missing") if not self.music_engine.available else
                                         tr("music_error") if self.music_engine.error else tr("music_tooltip"))
            self.sounds_button.setText(tr("sounds_on" if self.sound_engine.enabled else "sounds_off"))
            self.sounds_button.setEnabled(bool(self.sound_engine.backend))
        if isinstance(getattr(self, "page", None), About):
            self.page.refresh_audio()

    def toggle_music(self):
        self.set_music_enabled(not self.music_engine.playing)

    def set_music_enabled(self, enabled):
        if enabled:
            started = self.music_engine.play()
            self.safe_store(lambda: self.store.set("music_enabled", started))
        else:
            self.music_engine.pause()
            self.safe_store(lambda: self.store.set("music_enabled", False))
        self.refresh_audio()

    def set_music_volume(self, value):
        self.music_engine.set_volume(value)
        self.safe_store(lambda: self.store.set("music_volume", self.music_engine.volume))

    def celebrate(self):
        dialog = Celebration(self)
        dialog.showFullScreen()
        dialog.exec()

    def closeEvent(self, event):
        if any(job.isRunning() for job in self.jobs):
            answer = QMessageBox.question(self, tr("close_title"), tr("close_body"))
            if answer != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
        if self.page and hasattr(self.page, "dispose"):
            self.page.dispose()
        for job in list(self.jobs):
            job.cancel.set()
        for job in list(self.jobs):
            job.wait(7000)
            if job.isRunning():
                event.ignore()
                return
        QApplication.instance().removeEventFilter(self.sound_engine)
        if self.guide_panel:
            self.guide_panel.close()
        self.music_restore_timer.stop()
        self.music_engine.close()
        self.sound_engine.stop()
        if self.sound_engine.process.state() != self.sound_engine.process.ProcessState.NotRunning:
            self.sound_engine.process.waitForFinished(200)
        self.store.close()
        self._closed = True
        event.accept()
