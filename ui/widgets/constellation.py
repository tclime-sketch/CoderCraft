"""Reusable seven-star vector artwork and rank card. Static between interactions."""
import math
from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import QPainter, QPainterPath, QPen, QColor, QFont, QRadialGradient
from PySide6.QtWidgets import QWidget
from config import ACCENT, TEXT, MUTED, PRESTIGE_COURSES
from strings import tr
from core.prestige import rank_for_xp
from ui.theme import alpha, label, eyebrow, meter, FONT
from ui.widgets.card import Card
from ui.appearance import color


class Constellation(QWidget):
    def __init__(self, store, courses, compact=False):
        super().__init__()
        self.store, self.courses, self.compact = store, courses, compact
        self.setMinimumHeight(190 if compact else 290)
        self.setAccessibleName(tr("constellation"))

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()-35
        positions = [(.09,.62), (.24,.22), (.4,.48), (.53,.13), (.68,.4), (.9,.23), (.81,.82)]
        points = [QPointF(30+x*(w-60), 10+y*(h-30)) for x,y in positions]
        stars, rings = self.store.stars, self.store.rings
        for a,b in [(0,1),(1,2),(2,3),(3,4),(4,5),(4,6),(6,0)]:
            lit = PRESTIGE_COURSES[a] in stars and PRESTIGE_COURSES[b] in stars
            p.setPen(QPen(alpha(ACCENT, 120 if lit else 28), 1.3,
                          Qt.PenStyle.SolidLine if lit else Qt.PenStyle.DashLine))
            p.drawLine(points[a], points[b])
        titles = {course.id: course.title for course in self.courses}
        font = QFont(FONT)
        font.setPixelSize(11)
        p.setFont(font)
        for course_id, point in zip(PRESTIGE_COURSES, points):
            lit = course_id in stars
            radius = 7 if lit else 4
            glow = QRadialGradient(point, 30)
            glow.setColorAt(0, alpha(ACCENT, min(160, 70+rings*12) if lit else 10))
            glow.setColorAt(1, alpha(ACCENT, 0))
            p.setBrush(glow)
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(point, 30, 30)
            for ring in range(min(rings, 4)):
                p.setPen(QPen(alpha(ACCENT, min(210, 70+rings*12)-ring*10), .8))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawEllipse(point, 12+ring*4, 12+ring*4)
            shape = QPainterPath()
            for i in range(10):
                angle = -math.pi/2 + i*math.pi/5
                r = radius if i % 2 == 0 else radius*.42
                q = QPointF(point.x()+math.cos(angle)*r, point.y()+math.sin(angle)*r)
                shape.moveTo(q) if i == 0 else shape.lineTo(q)
            shape.closeSubpath()
            p.setPen(QPen(alpha(ACCENT, 180 if lit else 60), .8))
            p.setBrush(QColor(color(TEXT)) if lit else alpha(ACCENT, 30))
            p.drawPath(shape)
            p.setPen(QColor(color(TEXT if lit else MUTED)))
            p.drawText(QRectF(point.x()-50, point.y()+15, 100, 25), Qt.AlignmentFlag.AlignCenter,
                       titles.get(course_id, course_id))
        # A small hand-drawn trophy, never an emoji or a platform-dependent glyph.
        trophy = self.store.trophies > 0
        x, y = w-45, self.height()-25
        p.setPen(QPen(alpha(ACCENT, 240 if trophy else 45), 1.8))
        p.setBrush(alpha(ACCENT, 65 if trophy else 6))
        cup = QPainterPath()
        cup.moveTo(x-8,y-10); cup.lineTo(x+8,y-10)
        cup.cubicTo(x+8,y+3,x-8,y+3,x-8,y-10)
        p.drawPath(cup)
        p.drawLine(QPointF(x,y+1), QPointF(x,y+7))
        p.drawLine(QPointF(x-5,y+7), QPointF(x+5,y+7))
        p.setPen(QColor(color(ACCENT if trophy else MUTED)))
        p.drawText(QRectF(10,self.height()-30,w-75,25), Qt.AlignmentFlag.AlignLeft,
                   tr("weekly_trophies", count=self.store.trophies))


class RankCard(Card):
    def __init__(self, store):
        super().__init__(padding=18)
        self.box.addWidget(eyebrow(tr("rank_eyebrow")))
        state = store.prestige_state
        if state:
            rank = rank_for_xp(store.xp-state["baseline_xp"])
            name = tr(rank.name_key)
            if rank.generation > 1:
                name = tr("rank_cycle", name=name, generation=rank.generation)
            self.box.addWidget(label(name, 25, weight=500))
            self.box.addWidget(meter(round(rank.earned/rank.needed*1000), 1000))
            self.box.addWidget(label(tr("rank_progress", earned=rank.earned, needed=rank.needed), 12, MUTED, wrap=True))
        else:
            self.box.addWidget(label(tr("constellation_stars", done=len(store.stars)), 23, weight=500))
            self.box.addWidget(meter(len(store.stars), 7))
            self.box.addWidget(label(tr("rank_locked"), 12, MUTED, wrap=True))
