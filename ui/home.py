from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QHBoxLayout, QGridLayout
from config import ACCENT, MUTED, INK, SURFACE_HIGH
from strings import tr
from core.learning_path import resume_target
from ui.theme import label, eyebrow, button, column, scroll_page
from ui.widgets.card import Card
from ui.widgets.moon import Moon
from ui.widgets.constellation import Constellation, RankCard


class Home(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        layout = column(self, 0)
        scroll, _, box = scroll_page()
        layout.addWidget(scroll)
        target = resume_target(controller.courses, controller.store)
        hero = Card(hero=True, light=True, padding=27)
        row = QHBoxLayout()
        words = QWidget()
        text = column(words, 0, 10)
        text.addWidget(eyebrow(tr("resume_heading").upper(), INK))
        if target:
            completed = (target.lesson.id in controller.store.completed(target.course.id)
                         and controller.store.prestige_state)
            text.addWidget(label(target.lesson.title, 31, INK, 500, wrap=True))
            text.addWidget(label(tr("resume_path", course=target.course.title, level=target.level.title),
                                 15, INK, wrap=True))
            text.addWidget(button(tr("mastery_start") if completed else tr("resume_action"),
                                  lambda: controller.resume(), True), alignment=Qt.AlignmentFlag.AlignLeft)
            done = len(controller.store.completed(target.course.id) & {l.id for l in target.course.lessons})
            row.addWidget(words, 1)
            row.addWidget(Moon(done/len(target.course.lessons), 145))
        else:
            text.addWidget(label(tr("empty"), 30, INK, 500))
            row.addWidget(words, 1)
        text.addWidget(label(
            tr("xp_value", value=controller.store.xp) + "   ·   " +
            str(controller.store.streak()) + " " + tr("streak").lower(), 12, INK, wrap=True))
        hero.box.addLayout(row)
        box.addWidget(hero)
        heading = QHBoxLayout()
        heading.addWidget(label(tr("courses"), 24, weight=500))
        heading.addStretch()
        heading.addWidget(label(tr("build_label"), 10, MUTED))
        box.addLayout(heading)
        self.grid = QGridLayout()
        self.grid.setSpacing(12)
        for index, course in enumerate(controller.courses):
            self.grid.addWidget(self.course_card(course), index//3, index%3)
            self.grid.setColumnStretch(index%3, 1)
        box.addLayout(self.grid)
        weekly = Card(hero=True)
        weekly.box.addWidget(eyebrow(tr("weekly_heading").upper()))
        challenge = controller.weekly_challenge
        if challenge:
            weekly.box.addWidget(label(tr("weekly_done") if challenge["completed"] else tr(
                "weekly_ready", course=challenge["payload"]["course_title"], week=challenge["week"]),
                16, wrap=True))
            weekly.box.addWidget(button(tr("weekly_open"), controller.open_weekly))
        else:
            weekly.box.addWidget(label(tr("weekly_wait"), 14, MUTED, wrap=True))
        box.addWidget(weekly)
        endgame = Card(padding=23)
        endgame.box.addWidget(eyebrow(tr("constellation")))
        endgame.box.addWidget(label(tr("constellation_note") if controller.store.prestige_state else tr(
            "constellation_locked"), 14, MUTED, wrap=True))
        endgame.box.addWidget(Constellation(controller.store, controller.courses, compact=True))
        endgame.box.addWidget(RankCard(controller.store))
        endgame.box.addWidget(button(tr("constellation_open"), lambda: controller.navigate("progress")))
        box.addWidget(endgame)
        box.addStretch()

    def course_card(self, course):
        card = Card(interactive=course.installed, padding=19)
        if course.installed:
            card.clicked.connect(lambda: self.controller.select_course(course.id))
        top = QHBoxLayout()
        badge = label(course.symbol, 18, ACCENT, 500)
        badge.setStyleSheet(f"color: {ACCENT}; background: {SURFACE_HIGH}; border-radius: 14px;")
        badge.setFixedSize(46, 42)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top.addWidget(badge)
        top.addStretch()
        total = len(course.lessons)
        done = len(self.controller.store.completed(course.id) & {l.id for l in course.lessons})
        top.addWidget(Moon(done/total if total else 0, 58))
        card.box.addLayout(top)
        card.box.addWidget(label(course.title, 22, weight=500))
        card.box.addWidget(label(tr("course_progress", done=done, total=total) if course.installed else
                                  tr("not_delivered"), 12, MUTED))
        card.box.addWidget(button(tr("open_course") if course.installed else tr("not_delivered"),
                                  lambda: self.controller.select_course(course.id)))
        return card
