from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QPen
from PySide6.QtWidgets import QWidget, QHBoxLayout
from config import ACCENT, MUTED
from strings import tr
from core.learning_path import lesson_state, level_unlocked, resume_target
from ui.theme import label, eyebrow, button, column, scroll_page, alpha
from ui.widgets.card import Card
from ui.widgets.moon import Moon


class Stepper(QWidget):
    def __init__(self, controller, level):
        super().__init__()
        box = column(self, 2, 9)
        course = controller.current_course
        self.rows = []
        mastery_focus = next((lesson for lesson in level.lessons
                              if controller.store.prestige_state
                              and lesson.id in controller.store.completed(course.id)
                              and controller.store.required_this_cycle(course.id, lesson.id)
                              and not controller.store.mastered_this_cycle(course.id, lesson.id)), None)
        for index, lesson in enumerate(level.lessons):
            state = lesson_state(course, level, lesson, controller.store)
            card = Card(interactive=state != "locked", padding=16)
            if state != "locked":
                card.clicked.connect(lambda item=lesson, s=state:
                    controller.open_mastery(item) if s == "done" and controller.store.prestige_state
                    else controller.open_exercise(item))
            row = QHBoxLayout()
            row.addWidget(Moon(1 if state == "done" else .45 if state == "current" else 0, 60))
            words = QWidget()
            text = column(words, 0, 5)
            text.addWidget(eyebrow(tr("lesson", number=index+1)))
            text.addWidget(label(lesson.title, 19, MUTED if state == "locked" else ACCENT, 500, wrap=True))
            best = controller.store.best_time(course.id, lesson.id)
            state_text = tr("step_" + state)
            if controller.store.prestige_state and state == "done":
                state_text = tr("mastery_credited") if controller.store.mastered_this_cycle(
                    course.id, lesson.id) else tr("mastery_ready")
            if best is not None:
                state_text += " · " + tr("mastery_best", seconds=f"{best/1000:.1f}")
            text.addWidget(label(state_text, 12, MUTED, wrap=True))
            row.addWidget(words, 1)
            read = button(tr("read_lesson"), lambda checked=False, item=lesson: controller.open_lesson(item))
            read.setEnabled(state != "locked")
            row.addWidget(read)
            mastery = state == "done" and controller.store.prestige_state
            action = button(tr("mastery_start") if mastery else tr("do_exercise"),
                            lambda checked=False, item=lesson, s=state:
                            controller.open_mastery(item) if s == "done" and controller.store.prestige_state
                            else controller.open_exercise(item),
                            state == "current" or lesson == mastery_focus)
            action.setEnabled(state != "locked")
            row.addWidget(action)
            card.box.addLayout(row)
            if state == "current" or lesson == mastery_focus:
                card.pulse()
            self.rows.append(card)
            box.addWidget(card)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setPen(QPen(alpha(ACCENT, 80), 1))
        if self.rows:
            p.drawLine(47, 42, 47, self.height()-42)


class LevelScreen(QWidget):
    def __init__(self, controller, level):
        super().__init__()
        self.level = level
        outer = column(self, 0)
        scroll, _, box = scroll_page()
        outer.addWidget(scroll)
        box.addWidget(button(tr("back_trail"), lambda: controller.navigate("learn")),
                      alignment=Qt.AlignmentFlag.AlignLeft)
        box.addWidget(label(level.title, 30, weight=500, wrap=True))
        box.addWidget(label(level.description, 15, MUTED, wrap=True))
        self.stepper = Stepper(controller, level)
        box.addWidget(self.stepper)
        footer = Card(padding=18)
        course = controller.current_course
        current = next((lesson for lesson in level.lessons
                        if lesson_state(course, level, lesson, controller.store) == "current"), None)
        if current:
            footer.box.addWidget(button(tr("next_thing", title=current.title),
                                        lambda: controller.open_exercise(current), True))
        else:
            index = course.levels.index(level)
            if index+1 < len(course.levels) and level_unlocked(course, course.levels[index+1], controller.store):
                next_level = course.levels[index+1]
                footer.box.addWidget(button(tr("next_thing", title=next_level.title),
                                            lambda: controller.open_level(next_level), True))
            else:
                target = resume_target(controller.courses, controller.store, course.id)
                unfinished = target and target.lesson.id not in controller.store.completed(course.id)
                footer.box.addWidget(button(
                    tr("next_thing", title=target.lesson.title if unfinished else tr("next_progress")),
                    lambda: controller.resume(course.id) if unfinished else controller.navigate("progress"), True))
        outer.addWidget(footer)
        box.addStretch()
