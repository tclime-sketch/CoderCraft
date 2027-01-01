from PySide6.QtWidgets import QWidget, QHBoxLayout
from config import MUTED, ACCENT
from strings import tr
from ui.theme import label, eyebrow, button, column, scroll_page, page_heading
from ui.widgets.card import Card
from ui.widgets.moon import Moon


class Projects(QWidget):
    def __init__(self, controller):
        super().__init__()
        outer = column(self)
        scroll, _, box = scroll_page()
        outer.addWidget(scroll)
        page_heading(box, tr("project_heading"), tr("project_sub"))
        course = controller.current_course
        lessons = [l for l in course.lessons if l.project] if course else []
        done = controller.store.completed(course.id) if course else set()
        for index, lesson in enumerate(lessons):
            card = Card(interactive=True)
            card.clicked.connect(lambda item=lesson: controller.open_lesson(item))
            row = QHBoxLayout()
            row.addWidget(eyebrow(tr("checkpoint", number=index+1)))
            row.addStretch()
            row.addWidget(label(lesson.project, 11, MUTED))
            card.box.addLayout(row)
            card.box.addWidget(label(lesson.title, 24, weight=500, wrap=True))
            card.box.addWidget(label(lesson.exercise["task"], 14, MUTED, wrap=True))
            bottom = QHBoxLayout()
            bottom.addWidget(button(tr("project_open"), lambda checked=False, l=lesson: controller.open_lesson(l)))
            bottom.addStretch()
            bottom.addWidget(label(tr("status_done") if lesson.id in done else tr("status_ready"), 12, ACCENT))
            bottom.addWidget(Moon(1 if lesson.id in done else 0, 55))
            card.box.addLayout(bottom)
            box.addWidget(card)
        if not lessons:
            box.addWidget(label(tr("project_empty"), 16, MUTED))
        box.addStretch()
