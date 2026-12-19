from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QHBoxLayout
from config import ACCENT, MUTED
from strings import tr
from ui.theme import label, eyebrow, button, column, scroll_page
from ui.widgets.card import Card
from ui.widgets.editor import Editor


class LessonScreen(QWidget):
    def __init__(self, controller, lesson):
        super().__init__()
        self.controller, self.lesson = controller, lesson
        outer = column(self, 0)
        scroll, _, box = scroll_page()
        outer.addWidget(scroll)
        top = QHBoxLayout()
        top.addWidget(button(tr("back_level"), lambda: controller.back_to_level(lesson)))
        top.addStretch()
        top.addWidget(label(tr("min", minutes=lesson.minutes), 12, MUTED))
        box.addLayout(top)
        theory = Card(hero=True, padding=27)
        theory.box.addWidget(eyebrow(tr("read").upper()))
        theory.box.addWidget(label(lesson.title, 30, weight=500, wrap=True))
        theory.box.addWidget(label(tr("lesson_steps"), 13, MUTED, wrap=True))
        theory.box.addWidget(label(lesson.theory, 16, wrap=True))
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
        footer.addWidget(label(tr("next_thing", title=tr("practice")), 13, MUTED), 1)
        footer.addWidget(button(tr("got_it"), lambda: controller.open_exercise(lesson), True))
        outer.addLayout(footer)
