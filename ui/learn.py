"""Course detail: six connected waypoints, with a direct route back to coding."""
import math
from PySide6.QtCore import QPointF
from PySide6.QtGui import QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QWidget, QHBoxLayout
from config import ACCENT, MUTED
from strings import tr
from core.learning_path import level_unlocked, resume_target
from ui.theme import label, eyebrow, button, column, scroll_page, alpha, meter
from ui.widgets.card import Card
from ui.widgets.moon import Moon
from ui.widgets.language_logo import language_logo


class Roadmap(QWidget):
    def __init__(self, controller, course):
        super().__init__()
        self.nodes = []
        done = controller.store.completed(course.id)
        first_locked = True
        for index, level in enumerate(course.levels):
            unlocked = level_unlocked(course, level, controller.store)
            card = Card(self, interactive=unlocked, padding=18)
            if unlocked:
                card.clicked.connect(lambda item=level: controller.open_level(item))
            count = sum(lesson.id in done for lesson in level.lessons)
            row = QHBoxLayout()
            row.addWidget(Moon(count/len(level.lessons), 65))
            words = QWidget()
            text = column(words, 0, 5)
            text.addWidget(eyebrow(tr("level", number=index+1)))
            text.addWidget(label(level.title, 20, weight=500, wrap=True))
            text.addWidget(label(tr("level_summary", done=count, total=len(level.lessons)), 12, MUTED))
            row.addWidget(words, 1)
            action = button(tr("level_enter") if unlocked else tr("level_locked"),
                            lambda checked=False, item=level: controller.open_level(item))
            action.setEnabled(unlocked)
            row.addWidget(action)
            card.box.addLayout(row)
            if not unlocked and first_locked:
                card.set_hover(.3)
                first_locked = False
            self.nodes.append(card)
        self.setMinimumHeight(len(self.nodes)*160+20)

    def resizeEvent(self, event):
        width = min(660, self.width()-65)
        travel = max(0, self.width()-width-40)
        for index, node in enumerate(self.nodes):
            x = 20 + int(travel*(.5+.45*math.sin(index*1.35)))
            node.setGeometry(x, index*160+5, width, 143)
        super().resizeEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        for left, right in zip(self.nodes, self.nodes[1:]):
            a = QPointF(left.geometry().center().x(), left.geometry().bottom()-7)
            b = QPointF(right.geometry().center().x(), right.geometry().top()+7)
            path = QPainterPath(a)
            path.cubicTo(QPointF(a.x(), a.y()+35), QPointF(b.x(), b.y()-35), b)
            p.setPen(QPen(alpha(ACCENT, 18), 9))
            p.drawPath(path)
            p.setPen(QPen(alpha(ACCENT, 110), 1.3))
            p.drawPath(path)


class Learn(QWidget):
    def __init__(self, controller):
        super().__init__()
        outer = column(self, 0)
        scroll, _, box = scroll_page()
        outer.addWidget(scroll)
        course = controller.current_course
        if not course:
            box.addWidget(label(tr("empty"), 25))
            return
        hero = Card(hero=True)
        hero.box.addWidget(eyebrow(tr("trail_eyebrow")))
        title = QHBoxLayout()
        title.addWidget(language_logo(course, 52))
        title.addWidget(label(course.title, 32, weight=600, wrap=True), 1)
        hero.box.addLayout(title)
        hero.box.addWidget(label(course.outcome, 15, MUTED, wrap=True))
        done = len(controller.store.completed(course.id) & {l.id for l in course.lessons})
        hero.box.addWidget(label(tr("course_meta", levels=len(course.levels), lessons=len(course.lessons))
                                 + "  ·  " + tr("course_progress", done=done, total=len(course.lessons)),
                                 12, MUTED, wrap=True))
        hero.box.addWidget(meter(done, len(course.lessons)))
        target = resume_target(controller.courses, controller.store, course.id)
        if target:
            hero.box.addWidget(button(tr("next_thing", title=target.lesson.title),
                                      lambda: controller.resume(course.id), True))
        box.addWidget(hero)
        box.addWidget(label(tr("path_note"), 14, MUTED, wrap=True))
        self.roadmap = Roadmap(controller, course)
        box.addWidget(self.roadmap)
        box.addStretch()
