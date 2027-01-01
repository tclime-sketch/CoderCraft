from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QHBoxLayout, QGridLayout, QLineEdit, QButtonGroup
from config import MUTED, INK
from strings import tr
from core.learning_path import resume_target
from ui.theme import label, eyebrow, button, column, scroll_page, meter
from ui.widgets.card import Card
from ui.widgets.moon import Moon
from ui.widgets.language_logo import language_logo
from ui.widgets.constellation import Constellation, RankCard


class Home(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        layout = column(self, 0)
        scroll, _, box = scroll_page()
        layout.addWidget(scroll)
        box.addWidget(label(tr("dashboard_heading"), 25, weight=600, wrap=True))
        target = resume_target(controller.courses, controller.store)
        hero = Card(hero=True, light=True, padding=20)
        row = QHBoxLayout()
        words = QWidget()
        text = column(words, 0, 7)
        text.addWidget(eyebrow(tr("resume_heading").upper(), INK))
        if target:
            completed = (target.lesson.id in controller.store.completed(target.course.id)
                         and controller.store.prestige_state)
            text.addWidget(label(target.lesson.title, 28, INK, 500, wrap=True))
            text.addWidget(label(tr("resume_path", course=target.course.title, level=target.level.title),
                                 15, INK, wrap=True))
            text.addWidget(button(tr("mastery_start") if completed else tr("resume_action"),
                                  lambda: controller.resume(), True), alignment=Qt.AlignmentFlag.AlignLeft)
            done = len(controller.store.completed(target.course.id) & {l.id for l in target.course.lessons})
            row.addWidget(words, 1)
            row.addWidget(Moon(done/len(target.course.lessons), 105))
        else:
            text.addWidget(label(tr("empty"), 30, INK, 500))
            row.addWidget(words, 1)
        text.addWidget(label(
            tr("xp_value", value=controller.store.xp) + "   ·   " +
            str(controller.store.streak()) + " " + tr("streak").lower(), 12, INK, wrap=True))
        hero.box.addLayout(row)
        box.addWidget(hero)
        stats = QHBoxLayout()
        completed = sum(len(controller.store.completed(c.id) & {l.id for l in c.lessons})
                        for c in controller.courses)
        explored = sum(bool(controller.store.completed(c.id)) for c in controller.courses)
        for value, title in ((completed, tr("stat_lessons")), (explored, tr("stat_courses")),
                             (controller.store.streak(), tr("stat_streak"))):
            stats.addWidget(label(f"{value}  ·  {title}", 12, MUTED, 500), 1)
        box.addLayout(stats)
        heading = QHBoxLayout()
        heading.addWidget(label(tr("courses"), 24, weight=500))
        heading.addStretch()
        heading.addWidget(label(tr("build_label"), 10, MUTED))
        box.addLayout(heading)
        tools = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("library_search"))
        self.search.setAccessibleName(tr("library_search_label"))
        self.search.setClearButtonEnabled(True)
        tools.addWidget(self.search, 1)
        self.filters = QButtonGroup(self)
        self.filter_buttons = []
        for index, key in enumerate(("library_all", "library_started")):
            chip = button(tr(key))
            chip.setProperty("chip", True)
            chip.setCheckable(True)
            chip.setChecked(index == 0)
            self.filters.addButton(chip, index)
            self.filter_buttons.append(chip)
            tools.addWidget(chip)
        box.addLayout(tools)
        self.result_label = label("", 12, MUTED, wrap=True)
        box.addWidget(self.result_label)
        self.grid = QGridLayout()
        self.grid.setSpacing(12)
        self.cards = []
        for index, course in enumerate(controller.courses):
            card = self.course_card(course)
            self.cards.append((course, card))
            self.grid.addWidget(card, index//3, index%3)
            self.grid.setColumnStretch(index%3, 1)
        box.addLayout(self.grid)
        self.search.textChanged.connect(self.filter_courses)
        self.filters.idClicked.connect(self.filter_courses)
        self.filter_courses()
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
        card.setAccessibleName(course.title)
        if course.installed:
            card.clicked.connect(lambda: self.controller.select_course(course.id))
        top = QHBoxLayout()
        top.addWidget(language_logo(course))
        top.addStretch()
        total = len(course.lessons)
        done = len(self.controller.store.completed(course.id) & {l.id for l in course.lessons})
        top.addWidget(Moon(done/total if total else 0, 58))
        card.box.addLayout(top)
        card.box.addWidget(label(course.title, 22, weight=500))
        card.box.addWidget(label(course.outcome, 13, MUTED, wrap=True))
        card.box.addWidget(label(tr("course_progress", done=done, total=total) if course.installed else
                                   tr("not_delivered"), 12, MUTED))
        card.box.addWidget(meter(done, total))
        card.box.addWidget(button(tr("open_course") if course.installed else tr("not_delivered"),
                                  lambda: self.controller.select_course(course.id)))
        return card

    def filter_courses(self, *_):
        query = self.search.text().strip().casefold()
        started = self.filters.checkedId() == 1
        visible = []
        for course, card in self.cards:
            self.grid.removeWidget(card)
            matches = query in f"{course.title} {course.outcome}".casefold()
            done = self.controller.store.completed(course.id) & {l.id for l in course.lessons}
            show = matches and (not started or 0 < len(done) < len(course.lessons))
            card.setVisible(show)
            if show:
                visible.append(card)
        columns = 2 if self.width() < 1100 else 3
        for index, card in enumerate(visible):
            self.grid.addWidget(card, index // columns, index % columns)
        for index in range(3):
            self.grid.setColumnStretch(index, 1 if index < columns else 0)
        self.result_label.setText(tr("library_count", count=len(visible)) if visible else tr("library_empty"))
        if _ and self.isVisible():
            from ui.widgets.transitions import reveal_cards
            reveal_cards(self)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.filter_courses()
