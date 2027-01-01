from PySide6.QtWidgets import QWidget, QHBoxLayout
from config import MUTED, ACCENT
from strings import tr
from ui.theme import label, eyebrow, column, scroll_page, button, meter, page_heading
from ui.widgets.card import Card
from ui.widgets.moon import Moon
from ui.widgets.constellation import Constellation, RankCard


class Progress(QWidget):
    def __init__(self, controller):
        super().__init__()
        outer = column(self)
        scroll, _, box = scroll_page()
        outer.addWidget(scroll)
        page_heading(box, tr("progress_heading"), tr("progress_sub"))
        overview = QHBoxLayout()
        complete = sum(len(controller.store.completed(c.id) & {l.id for l in c.lessons})
                       for c in controller.courses)
        for value, title in ((complete, tr("stat_lessons")), (controller.store.xp, tr("xp")),
                             (controller.store.streak(), tr("stat_streak"))):
            tile = Card(padding=18)
            tile.box.addWidget(eyebrow(title))
            tile.box.addWidget(label(str(value), 28, weight=600))
            overview.addWidget(tile, 1)
        box.addLayout(overview)
        summary = Card(hero=True)
        summary.box.addWidget(eyebrow(tr("constellation")))
        summary.box.addWidget(label(tr("constellation_stars", done=len(controller.store.stars)), 26, weight=500))
        summary.box.addWidget(Constellation(controller.store, controller.courses))
        summary.box.addWidget(label(tr("constellation_note") if controller.store.prestige_state else
                                     tr("constellation_locked"), 14, MUTED, wrap=True))
        summary.box.addWidget(label(tr("constellation_rings", rings=controller.store.rings), 15, ACCENT))
        if controller.store.prestige_state:
            done, total = controller.store.mastery_progress()
            if total:
                summary.box.addWidget(label(tr("mastery_cycle", cycle=controller.store.prestige_state["cycle"],
                                              done=done, total=total), 14, wrap=True))
                summary.box.addWidget(meter(round(done/total*1000), 1000))
            else:
                summary.box.addWidget(label(tr("constellation_missing"), 14, MUTED, wrap=True))
        box.addWidget(summary)
        box.addWidget(RankCard(controller.store))
        totals = Card()
        totals.box.addWidget(label(tr("xp_value", value=controller.store.xp), 30, ACCENT, 500))
        totals.box.addWidget(label(tr("streak_note"), 13, MUTED, wrap=True))
        box.addWidget(totals)
        for course in controller.courses:
            if not course.installed:
                continue
            done = len(controller.store.completed(course.id) & {l.id for l in course.lessons})
            card = Card()
            row = QHBoxLayout()
            row.addWidget(Moon(done/len(course.lessons), 90))
            row.addWidget(label(course.title, 25, weight=500), 1)
            row.addWidget(label(tr("course_progress", done=done, total=len(course.lessons)), 14, MUTED))
            row.addWidget(button(tr("open_course"), lambda checked=False, cid=course.id: controller.select_course(cid)))
            card.box.addLayout(row)
            card.box.addWidget(meter(done, len(course.lessons)))
            times = [(lesson, controller.store.best_time(course.id, lesson.id)) for lesson in course.lessons]
            times = [(lesson, value) for lesson, value in times if value is not None]
            if times:
                card.box.addWidget(eyebrow(tr("mastery_times").upper()))
                for lesson, value in times:
                    card.box.addWidget(label(lesson.title + " · " + tr("mastery_best", seconds=f"{value/1000:.1f}"),
                                             12, MUTED, wrap=True))
            box.addWidget(card)
        box.addStretch()
