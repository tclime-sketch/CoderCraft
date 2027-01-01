from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QWidget, QHBoxLayout, QCheckBox
from config import ACCENT, MUTED
from strings import tr
from ui.theme import label, eyebrow, button, column, scroll_page
from ui.widgets.card import Card
from ui.widgets.editor import Editor
from ui.widgets.snake import SnakeButton
from core.walkthrough import load_guide


class LessonScreen(QWidget):
    def __init__(self, controller, lesson):
        super().__init__()
        self.controller, self.lesson = controller, lesson
        outer = column(self, 0)
        scroll, _, box = scroll_page()
        self.scroll = scroll
        outer.addWidget(scroll)
        state = controller.store.walkthrough(controller.current_course.id, lesson.id)
        reread = bool(state and state["phase"] == "reread")
        if reread:
            notice = Card(hero=True)
            notice.box.addWidget(label(tr("guide_reread_title"), 23, ACCENT, 500, wrap=True))
            notice.box.addWidget(label(tr("guide_reread_body"), 14, wrap=True))
            if state["feedback"]:
                detail = state["feedback"]
                notice.box.addWidget(label(detail.get("message", ""), 13, MUTED, wrap=True))
                notice.box.addWidget(label(tr("guide_concept", concept=detail["concept"]), 13, MUTED, wrap=True))
                if detail.get("line"):
                    notice.box.addWidget(label(tr("guide_line", line=detail["line"],
                                                  excerpt=detail.get("excerpt", "")), 13, MUTED, wrap=True))
            box.addWidget(notice)
        top = QHBoxLayout()
        top.addWidget(button(tr("back_level"), lambda: controller.back_to_level(lesson)))
        top.addStretch()
        top.addWidget(label(tr("min", minutes=lesson.minutes), 12, MUTED))
        box.addLayout(top)
        theory = Card(hero=True, padding=27)
        theory.box.addWidget(eyebrow(tr("read").upper()))
        theory.box.addWidget(label(lesson.title, 30, weight=500, wrap=True))
        theory.box.addWidget(label(tr("lesson_steps"), 13, MUTED, wrap=True))
        theory_text = label(lesson.theory, 16, wrap=True)
        theory_text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        theory.box.addWidget(theory_text)
        box.addWidget(theory)
        goal = Card(padding=20)
        goal.box.addWidget(eyebrow(tr("lesson_goal")))
        goal.box.addWidget(label(lesson.exercise["task"], 15, wrap=True))
        box.addWidget(goal)
        box.addWidget(label(tr("examples"), 22, weight=500))
        for index, example in enumerate(lesson.examples, 1):
            card = Card(padding=20)
            card.box.addWidget(eyebrow(tr("example_number", number=index)))
            card.box.addWidget(label(tr("predict_example"), 12, MUTED, wrap=True))
            card.box.addWidget(label(example["annotation"], 14, MUTED, wrap=True))
            editor = Editor(controller.current_course.language)
            editor.setReadOnly(True)
            editor.setPlainText(example["code"])
            editor.setFixedHeight(min(360, max(90, 45 + 20*example["code"].count("\n"))))
            card.box.addWidget(editor)
            result = QHBoxLayout()
            output = (tr("markup_output") if controller.current_course.language in {"html", "css"}
                      else tr("output") + "\n" + (example["output"] or tr("no_output")))
            result.addWidget(label(output, 12, ACCENT, wrap=True), 1)
            result.addWidget(button(tr("run_example"),
                                   lambda checked=False, code=example["code"]: controller.example(code)))
            card.box.addLayout(result)
            box.addWidget(card)
        mistakes = Card()
        mistakes.box.addWidget(eyebrow(tr("mistakes").upper()))
        mistakes.box.addWidget(label(lesson.mistakes, 14, MUTED, wrap=True))
        box.addWidget(mistakes)
        box.addStretch()
        footer = QHBoxLayout()
        self.guide_button = SnakeButton(lambda: controller.open_walkthrough(lesson))
        guide = load_guide(controller.current_course.language, lesson)
        blocked = bool(state and state["phase"] in {"reread", "practice"})
        self.guide_button.setEnabled(bool(guide) and not blocked)
        if not guide or blocked:
            self.guide_button.setToolTip(tr("guide_locked" if blocked else "guide_unavailable"))
        footer.addWidget(self.guide_button)
        if reread:
            self.read_ack = QCheckBox(tr("guide_read_ack"))
            self.read_ack.setEnabled(False)
            self.read_ack.setToolTip(tr("guide_read_note"))
            footer.addWidget(self.read_ack, 1)
            self.start_button = button(tr("guide_rebuild"),
                                       lambda: controller.restart_walkthrough_practice(lesson), True)
            self.start_button.setEnabled(False)
            self.read_ack.toggled.connect(self.start_button.setEnabled)
            def reached_bottom(*_):
                if not self.isVisible():
                    return
                bar = scroll.verticalScrollBar()
                content_height = scroll.widget().sizeHint().height()
                if bar.value() >= bar.maximum() and (bar.maximum() > 0 or content_height <= scroll.viewport().height()):
                    self.read_ack.setEnabled(True)
            scroll.verticalScrollBar().valueChanged.connect(reached_bottom)
            scroll.verticalScrollBar().rangeChanged.connect(reached_bottom)
            QTimer.singleShot(0, self, reached_bottom)
            footer.addWidget(self.start_button)
            outer.addLayout(footer)
            return
        footer.addWidget(label(tr("guide_title"), 12, MUTED, wrap=True))
        footer.addWidget(label(tr("next_thing", title=tr("practice")), 13, MUTED), 1)
        footer.addWidget(button(tr("got_it"), lambda: controller.open_exercise(lesson), True))
        outer.addLayout(footer)
