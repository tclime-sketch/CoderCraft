"""The original practice loop, plus isolated Mastery and weekly sessions.

Timed sessions keep their own draft, hint count and persisted deadline. Reopening
one doesn't reset the timer or overwrite a learner's ordinary lesson draft.
"""
import math
import time
import traceback
from pathlib import Path
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QWidget, QHBoxLayout, QSplitter, QFileDialog, QMessageBox, QScrollArea
from config import ACCENT, MUTED
from strings import tr
from core.checker import check, run_example
from core.prestige import MASTERY_HINT_LIMIT
from ui.theme import label, eyebrow, button, column
from ui.widgets.card import Card
from ui.widgets.editor import Editor
from ui.widgets.feedback import Feedback
from core.source_export import write_bundle
from core.models import CheckResult
from core.walkthrough import diagnose, load_guide, load_check_hints
from ui.widgets.snake import SnakeButton, SnakeAvatar


class Exercise(QWidget):
    def __init__(self, controller, lesson, mode="normal", challenge=None, restart=False):
        super().__init__()
        self.controller, self.lesson = controller, lesson
        self.course, self.mode, self.challenge = controller.current_course, mode, challenge
        self.guide_mode = mode in {"guide_check", "guide_practice"}
        self.guide_state = controller.store.walkthrough(self.course.id, lesson.id) if self.guide_mode else None
        self.busy, self.disposed, self.preview = False, False, False
        self.job, self.run_state, self.reward_finished = None, None, False
        self.hint_limit = MASTERY_HINT_LIMIT if mode == "mastery" else 3
        if self.guide_mode:
            draft, self.hints = self.guide_state["draft"], 0
        elif mode == "mastery":
            self.run_state = controller.store.start_mastery(self.course, lesson, restart=restart)
            draft, self.hints = self.run_state["draft"] or None, self.run_state["hints"]
        elif mode == "weekly":
            draft, self.hints = challenge["draft"], challenge["hints"]
        else:
            draft, self.hints = controller.store.draft(self.course.id, lesson.id)
        outer = column(self, 0, 11)
        heading = QHBoxLayout()
        heading.addWidget(button(tr("back_trail") if self.guide_mode else tr("back_level"), self.back))
        heading.addWidget(label(tr("guide_check_title" if mode == "guide_check" else "guide_practice_title")
                                if self.guide_mode else lesson.title, 21, weight=500, wrap=True), 1)
        self.clock_label = label("", 13, ACCENT, 500)
        heading.addWidget(self.clock_label)
        export_button = button(tr("export"), self.export)
        export_button.setVisible(not self.guide_mode)
        heading.addWidget(export_button)
        outer.addLayout(heading)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)
        outer.addWidget(splitter, 1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumWidth(295)
        instructions = Card(padding=22)
        if self.guide_mode:
            intro = QHBoxLayout()
            intro.addWidget(SnakeAvatar())
            intro.addWidget(label(tr("guide_snake"), 13, ACCENT, 500, wrap=True), 1)
            instructions.box.addLayout(intro)
            instructions.box.addWidget(label(tr("guide_check_rules" if mode == "guide_check" else
                                                "guide_practice_rules"), 13, MUTED, wrap=True))
            self.guide_attempt_label = eyebrow("")
            instructions.box.addWidget(self.guide_attempt_label)
            self.snake_feedback = label(tr("guide_check_voice"), 14, ACCENT, wrap=True)
            instructions.box.addWidget(self.snake_feedback)
        instructions.box.addWidget(eyebrow(tr("mastery") if mode == "mastery" else tr("task")))
        if mode == "mastery":
            instructions.box.addWidget(label(tr("mastery_rules"), 12, MUTED, wrap=True))
        instructions.box.addWidget(label(lesson.exercise["task"], 15, wrap=True))
        if mode == "normal":
            instructions.box.addWidget(label(tr("practice_steps"), 12, MUTED, wrap=True))
        if lesson.exercise.get("mode") == "gui":
            instructions.box.addWidget(label(tr("gui_check_note"), 12, MUTED, wrap=True))
        for index, test in enumerate(lesson.exercise["tests"][:3], 1):
            if "stdout" not in test or self.course.language in {"html", "css"}:
                continue
            instructions.box.addWidget(eyebrow(tr("test_case", number=index)))
            if test.get("stdin"):
                instructions.box.addWidget(label(tr("sample_input") + "\n" + test["stdin"],
                                                13, MUTED, wrap=True))
            instructions.box.addWidget(label(tr("expected") + "\n" +
                                            (test["stdout"] or tr("no_output")),
                                            13, ACCENT, wrap=True))
        if any("assertions" in test for test in lesson.exercise["tests"]):
            instructions.box.addWidget(label(tr("function_checks"), 12, MUTED, wrap=True))
        instructions.box.addStretch()
        self.hint_text = label("", 13, MUTED, wrap=True)
        instructions.box.addWidget(self.hint_text)
        self.hint_button = button(tr("mastery_hint") if mode == "mastery" else tr("hint"), self.show_hint)
        self.hint_button.setVisible(not self.guide_mode)
        instructions.box.addWidget(self.hint_button)
        self.solution_button = button(tr("reveal"), self.reveal)
        self.solution_button.setVisible(mode == "normal")
        instructions.box.addWidget(self.solution_button)
        self.reset_button = button(tr("reset"), self.reset)
        instructions.box.addWidget(self.reset_button)
        self.restart_button = button(tr("mastery_restart"),
                                     lambda: controller.open_mastery(lesson, restart=True))
        self.restart_button.setVisible(mode == "mastery")
        instructions.box.addWidget(self.restart_button)
        if mode == "normal" and controller.store.prestige_state and lesson.id in controller.store.completed(self.course.id):
            instructions.box.addWidget(button(tr("mastery_start"), lambda: controller.open_mastery(lesson)))
        scroll.setWidget(instructions)
        splitter.addWidget(scroll)
        workspace = QWidget()
        right = column(workspace, 0, 10)
        editor_header = QHBoxLayout()
        editor_header.addWidget(eyebrow(tr("editor")))
        editor_header.addStretch()
        editor_header.addWidget(label(self.course.title, 12, MUTED))
        right.addLayout(editor_header)
        self.editor = Editor(self.course.language)
        self.editor.setMinimumWidth(350)
        self.editor.setMinimumHeight(170)
        self.editor.setPlainText(draft if draft is not None else lesson.exercise["starter"])
        self.editor.textChanged.connect(self.changed)
        right.addWidget(self.editor, 1)
        status = QHBoxLayout()
        self.save_status = label(tr("editor_saved"), 11, MUTED)
        self.position_status = label("", 11, MUTED)
        status.addWidget(self.save_status)
        status.addStretch()
        status.addWidget(self.position_status)
        self.editor.cursorPositionChanged.connect(self.update_position)
        self.update_position()
        right.addLayout(status)
        actions = QHBoxLayout()
        self.run_button = button(tr("run"), self.run, True)
        self.run_button.setToolTip(tr("editor_shortcut"))
        actions.addWidget(self.run_button)
        self.stop_button = button(tr("cancel"), self.stop)
        self.stop_button.hide()
        actions.addWidget(self.stop_button)
        self.preview_button = button(tr("launch"), self.launch)
        self.preview_button.setVisible(lesson.exercise.get("mode") == "gui" and mode == "normal")
        actions.addWidget(self.preview_button)
        self.read_button = button(tr("read_lesson"), lambda: controller.open_lesson(lesson))
        self.read_button.setVisible(mode == "normal")
        actions.addWidget(self.read_button)
        right.addLayout(actions)
        self.feedback = Feedback()
        right.addWidget(self.feedback)
        splitter.addWidget(workspace)
        splitter.setSizes([350, 670])
        splitter.setStretchFactor(1, 1)
        footer = QHBoxLayout()
        self.guide_button = SnakeButton(lambda: controller.open_walkthrough(lesson))
        self.guide_button.setVisible(mode in {"normal", "guide_check"})
        self.guide_button.setEnabled(bool(load_check_hints(self.course.language, lesson)
                                          if mode == "guide_check" else load_guide(self.course.language, lesson)))
        if mode == "guide_check":
            self.guide_button.setAccessibleName(tr("guide_hint_title"))
            self.guide_button.setToolTip(tr("guide_hint_tip"))
        if not self.guide_button.isEnabled():
            self.guide_button.setToolTip(tr("guide_unavailable"))
        footer.addWidget(self.guide_button)
        self.next_label = label("", 12, MUTED, wrap=True)
        footer.addWidget(self.next_label, 1)
        self.next_button = button(tr("next_run"), self.footer_action)
        footer.addWidget(self.next_button)
        outer.addLayout(footer)
        self.save_timer = QTimer(self)
        self.save_timer.setSingleShot(True)
        self.save_timer.setInterval(450)
        self.save_timer.timeout.connect(self.save)
        self.deadline_timer = QTimer(self)
        self.deadline_timer.setInterval(1000)
        self.deadline_timer.timeout.connect(self.tick)
        if mode == "mastery":
            self.deadline_timer.start()
            self.tick()
        self.shortcut = QShortcut(QKeySequence("Ctrl+Return"), self)
        self.shortcut.activated.connect(self.run)
        self.update_hint()
        self.update_footer()
        if self.guide_mode:
            self.update_guide_status()
            if self.guide_state.get("feedback"):
                self.feedback.title.setText(tr("guide_retry_voice"))
                self.feedback.detail.setText("\n\n".join(self.guide_guidance(self.guide_state["feedback"])))
                self.feedback.detail.show()
            pending = self.guide_state.get("pending")
            if pending:
                self.job = controller.guide_jobs.get(pending)
                self.set_busy(True)

    def back(self):
        if self.guide_mode:
            self.controller.navigate("learn")
        elif self.mode == "weekly":
            self.controller.navigate("home")
        else:
            self.controller.back_to_level(self.lesson)

    def update_footer(self):
        if self.guide_mode:
            self.next_label.setText(tr("guide_practice_done") if self.reward_finished and self.mode == "guide_practice"
                                   else tr("guide_check_title"))
            self.next_button.setText(tr("read_lesson") if self.reward_finished else tr("next_run"))
            return
        done = self.lesson.id in self.controller.store.completed(self.course.id)
        if self.reward_finished or (done and self.mode == "normal"):
            if self.mode == "normal":
                lessons = self.course.lessons
                index = lessons.index(self.lesson)
                title = lessons[index+1].title if index+1 < len(lessons) else tr("next_progress")
            else:
                title = tr("progress")
            self.next_label.setText(tr("next_thing", title=title))
            self.next_button.setText(tr("next"))
        else:
            self.next_label.setText(tr("next_thing", title=tr("next_finish")))
            self.next_button.setText(tr("next_run"))

    def footer_action(self):
        if self.guide_mode:
            if self.reward_finished:
                self.controller.open_lesson(self.lesson)
            else:
                self.run()
        elif self.reward_finished and self.mode != "normal":
            self.controller.navigate("progress")
        elif self.mode == "normal" and self.lesson.id in self.controller.store.completed(self.course.id):
            self.controller.next_lesson(self.lesson)
        else:
            self.run()

    def changed(self):
        self.editor.clear_error_line()
        self.save_status.setText(tr("editor_pending"))
        self.save_timer.start()

    def update_position(self):
        cursor = self.editor.textCursor()
        self.position_status.setText(tr("editor_position", line=cursor.blockNumber()+1,
                                       column=cursor.positionInBlock()+1))

    def save(self):
        text = self.editor.toPlainText()
        if self.guide_mode:
            operation = lambda: self.controller.store.save_walkthrough_draft(self.course.id, self.lesson.id, text)
        elif self.mode == "mastery":
            operation = lambda: self.controller.store.save_mastery(self.run_state["id"], text, self.hints)
        elif self.mode == "weekly":
            operation = lambda: self.controller.store.save_weekly(self.challenge["week"], text, self.hints)
        else:
            operation = lambda: self.controller.store.save_draft(self.course.id, self.lesson.id, text, self.hints)
        saved = self.controller.safe_store(operation)
        self.save_status.setText(tr("editor_saved" if saved else "editor_save_failed"))

    def tick(self):
        if self.disposed or self.reward_finished:
            self.deadline_timer.stop()
            return
        remaining = math.ceil(self.run_state["deadline"]-time.time())
        if self.run_state["status"] != "open":
            remaining = 0
        self.clock_label.setText(tr("mastery_clock", seconds=max(0, remaining)))
        if remaining <= 0 or time.time() < self.run_state["started"]:
            self.stop()
            self.deadline_timer.stop()
            self.run_button.setEnabled(False)
            self.feedback.title.setText(tr("mastery_expired"))

    def update_hint(self):
        self.hint_text.setText(
            (tr("mastery_hint_label") if self.mode == "mastery" else tr("hint_n", number=self.hints))
            + "\n\n" + self.lesson.exercise["hints"][self.hints-1]
            if self.hints else "")
        self.hint_button.setEnabled(self.hints < self.hint_limit)
        self.solution_button.setEnabled(self.mode == "normal" and self.hints == 3 and not self.busy)
        if self.mode == "mastery" and self.hints:
            self.hint_button.setText(tr("mastery_hint_used"))

    def show_hint(self):
        if self.guide_mode:
            return
        if self.hints >= self.hint_limit:
            return
        self.hints += 1
        self.update_hint()
        self.save()

    def reveal(self):
        if self.mode != "normal":
            return
        if QMessageBox.question(self, tr("reveal_title"), tr("reveal_body")) == QMessageBox.StandardButton.Yes:
            self.editor.setPlainText(self.lesson.exercise["solution"])

    def reset(self):
        if QMessageBox.question(self, tr("reset_title"), tr("reset_body")) == QMessageBox.StandardButton.Yes:
            self.editor.setPlainText(self.lesson.exercise["starter"])

    def set_busy(self, busy):
        self.busy = busy
        self.run_button.setText(tr("running") if busy else tr("run").replace("&", "&&"))
        self.run_button.setEnabled(not busy)
        self.preview_button.setEnabled(not busy)
        self.editor.setReadOnly(busy)
        self.reset_button.setEnabled(not busy)
        self.restart_button.setEnabled(not busy)
        self.stop_button.setVisible(busy)
        self.update_hint()
        if self.mode == "guide_check":
            state = self.controller.store.walkthrough(self.course.id, self.lesson.id)
            available = state["phase"] == "check" and bool(load_check_hints(self.course.language, self.lesson))
        else:
            available = bool(load_guide(self.course.language, self.lesson))
        self.guide_button.setEnabled(not busy and available)

    def run(self):
        if self.mode == "normal":
            state = self.controller.store.walkthrough(self.course.id, self.lesson.id)
            if state and state["phase"] in {"guide", "check", "reread", "practice"}:
                self.controller.open_exercise(self.lesson)
                return
        if (self.mode == "mastery" or self.guide_mode) and self.reward_finished:
            return
        if self.guide_mode and self.controller.guide_panel:
            self.controller.guide_panel.close()
        if self.busy or not self.controller.confirm_trust():
            return
        if self.mode == "mastery" and (self.run_state["status"] != "open" or time.time() > self.run_state["deadline"]):
            self.tick()
            return
        self.preview = False
        self.save()
        token = None
        if self.mode == "guide_check":
            state = self.controller.store.walkthrough(self.course.id, self.lesson.id)
            if state["phase"] != "check" or state["pending"]:
                return
            token = self.controller.safe_store(lambda: self.controller.store.reserve_walkthrough_attempt(
                self.course.id, self.lesson.id))
            if not token:
                return
            self.guide_state = self.controller.store.walkthrough(self.course.id, self.lesson.id)
            self.update_guide_status()
        self.set_busy(True)
        source = self.editor.toPlainText()
        def perform(event):
            try:
                return check(self.course.language, self.lesson, source, event, strict=self.mode == "mastery")
            except Exception:
                if self.guide_mode:
                    return CheckResult("internal_error", tr("guide_internal"), stderr=traceback.format_exc())
                raise
        def completed(result):
            if self.controller._closed:
                return
            if self.guide_mode:
                self.finish_guide_check(result, source, token)
            else:
                self.finished(result)
        self.job = self.controller.submit(perform, completed)
        if token:
            self.controller.guide_jobs[token] = self.job

    def update_guide_status(self):
        state = self.controller.store.walkthrough(self.course.id, self.lesson.id)
        self.guide_state = state
        if self.mode == "guide_check":
            if state["phase"] == "passed":
                self.guide_attempt_label.setText(tr("status_done"))
                return
            number = state["attempts"] if state["pending"] else min(10, state["attempts"]+1)
            self.guide_attempt_label.setText(tr("guide_attempt", number=number) + " · " +
                                              tr("guide_attempts_left", count=10-state["attempts"]))
        else:
            self.guide_attempt_label.setText(tr("guide_practice_title"))

    def guide_guidance(self, detail):
        if detail.get("uncharged"):
            return [tr("guide_uncharged"), detail.get("message", "")]
        items = [tr("guide_concept", concept=detail.get("concept", self.lesson.title))]
        if detail.get("line"):
            items.append(tr("guide_line", line=detail["line"], excerpt=detail.get("excerpt", "")))
        else:
            items.append(tr("guide_no_line"))
        if detail.get("test"):
            items.append(tr("guide_failed_test", number=detail["test"]))
        if detail.get("input"):
            items.append(tr("guide_input", value=repr(detail["input"])))
        if detail.get("assertions"):
            items.append(tr("guide_contract", value=detail["assertions"]))
        if "expected" in detail:
            items.extend([tr("expected") + "\n" + detail["expected"],
                          tr("actual") + "\n" + detail.get("actual", "")])
        items.extend(detail.get("guidance", []))
        items.append(tr("guide_pitfall", value=detail.get("pitfall", self.lesson.mistakes)))
        return items

    def finish_guide_check(self, result, source, token):
        """Record outcomes even if the submitting page was navigated away from."""
        detail = diagnose(self.course.language, self.lesson, source, result)
        if self.mode == "guide_check":
            self.controller.guide_jobs.pop(token, None)
            state = None
            def record():
                nonlocal state
                state = self.controller.store.finish_walkthrough_attempt(
                    self.course.id, self.lesson.id, token, result.status, detail)
            saved = self.controller.safe_store(record)
            if not saved or state is None:
                return
        else:
            if result.passed:
                self.controller.safe_store(lambda: self.controller.store.finish_walkthrough_practice(
                    self.course.id, self.lesson.id))
            state = self.controller.store.walkthrough(self.course.id, self.lesson.id)
        target = self
        if self.disposed:
            candidate = self.controller.page
            if (not isinstance(candidate, Exercise) or not candidate.guide_mode or
                    candidate.course.id != self.course.id or candidate.lesson.id != self.lesson.id):
                if result.passed and state["phase"] in {"passed", "ready"}:
                    self.controller.safe_store(lambda: self.controller.store.complete(self.course.id, self.lesson.id))
                    self.controller.refresh_endgame()
                    self.controller.update_header()
                return
            target = candidate
        target.guide_state = state
        target._guide_detail = detail
        if not result.passed:
            result.guidance = target.guide_guidance(detail)
        target.finished(result)

    def launch(self):
        if self.busy or self.mode != "normal" or not self.controller.confirm_trust():
            return
        self.preview = True
        self.set_busy(True)
        source = self.editor.toPlainText()
        self.job = self.controller.submit(
            lambda event: run_example(self.course.language, source, event), self.finished)
        self.feedback.title.setText(tr("preview_running"))
        self.feedback.detail.setText(tr("gui_check_note"))
        self.feedback.detail.show()

    def stop(self):
        if self.job:
            self.job.cancel.set()

    def finished(self, result):
        if self.disposed:
            return
        self.set_busy(False)
        if self.guide_mode:
            self.snake_feedback.setText(tr("guide_pass_voice" if result.passed else
                                           "guide_uncharged" if result.status in {"missing", "cancelled", "internal_error"}
                                           else "guide_retry_voice"))
            if not result.passed and getattr(self, "_guide_detail", {}).get("line"):
                self.editor.show_error_line(self._guide_detail["line"])
            if self.guide_state["phase"] == "reread":
                self.controller.open_lesson(self.lesson)
                return
            self.reward_finished = bool(result.passed and self.guide_state["phase"] in {"passed", "ready"})
            self.update_guide_status()
        if self.preview and result.status == "timeout":
            result.message = tr("preview_ended")
        self.feedback.show_result(result)
        self.controller.sound_engine.play("success" if result.passed else "notice")
        if result.passed and not self.preview:
            if self.mode == "mastery":
                reward = None
                def award():
                    nonlocal reward
                    reward = self.controller.store.finish_mastery(self.run_state["id"], self.controller.courses)
                self.controller.safe_store(award)
                if reward and reward["status"] == "passed":
                    self.reward_finished = True
                    self.deadline_timer.stop()
                    self.run_button.setEnabled(False)
                    self.feedback.detail.setText(tr("mastery_result", seconds=f"{reward['elapsed_ms']/1000:.1f}",
                                                     xp=reward["xp"]) +
                        ("\n" + tr("mastery_repeat") if not reward["xp"] else "") +
                        ("\n" + tr("ring_earned") if reward["ring"] else ""))
                else:
                    self.feedback.title.setText(tr("mastery_expired"))
            elif self.mode == "weekly":
                bonus = 0
                def award():
                    nonlocal bonus
                    bonus = self.controller.store.finish_weekly(self.challenge["week"])
                self.controller.safe_store(award)
                self.reward_finished = self.reward_finished or bool(bonus) or bool(self.challenge["completed"])
                self.feedback.detail.setText(tr("weekly_result", xp=bonus) if bonus else tr("weekly_expired"))
            else:
                old_done = self.controller.store.completed(self.course.id)
                saved = self.controller.safe_store(
                    lambda: self.controller.store.complete(self.course.id, self.lesson.id))
                total_ids = {lesson.id for lesson in self.course.lessons}
                new_done = self.controller.store.completed(self.course.id)
                finished_capstone = (bool(self.lesson.project) and self.lesson.id == self.course.lessons[-1].id
                                     and self.lesson.id not in old_done)
                newly_complete = total_ids <= new_done and not total_ids <= old_done
                if saved and (finished_capstone or newly_complete):
                    self.controller.celebrate()
            self.controller.refresh_endgame()
            self.controller.update_header()
        if self.mode == "mastery" and not self.reward_finished:
            self.tick()
        self.update_footer()

    def export(self):
        if self.guide_mode:
            return
        suffix = {"python": ".py", "c": ".c", "cpp": ".cpp", "csharp": ".cs",
                  "rust": ".rs", "html": ".html", "css": ".css",
                  "javascript": ".cjs", "assembly": ".asm"}[self.course.language]
        bundled = bool(self.lesson.exercise.get("companion_files"))
        name, _ = QFileDialog.getSaveFileName(
            self, tr("export_title"), self.lesson.id+(".zip" if bundled else suffix),
            tr("bundle_filter") if bundled else tr("save_filter"))
        if name:
            try:
                if bundled:
                    write_bundle(Path(name), self.lesson.exercise, self.editor.toPlainText())
                else:
                    Path(name).write_text(self.editor.toPlainText(), encoding="utf-8")
                QMessageBox.information(self, tr("export"), tr("export_ok"))
            except OSError as error:
                QMessageBox.warning(self, tr("export"), tr("export_error", detail=str(error)))

    def dispose(self):
        self.save_timer.stop()
        self.deadline_timer.stop()
        self.save()
        self.stop()
        self.disposed = True
