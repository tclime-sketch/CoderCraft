import random
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QRadialGradient
from PySide6.QtWidgets import QWidget
from config import BG, BG_DEEP, ACCENT, TEXT
from ui.theme import alpha
from ui.appearance import color


class NightSurface(QWidget):
    """Static procedural backdrop: zero animation timers while idle."""
    def __init__(self, parent=None):
        super().__init__(parent)
        generator = random.Random(37)
        self.stars = [(generator.random(), generator.random(), generator.uniform(.5, 1.2),
                       generator.randint(20, 66)) for _ in range(85)]

    def paintEvent(self, event):
        p = QPainter(self)
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0, QColor(color(BG)))
        gradient.setColorAt(1, QColor(color(BG_DEEP)))
        p.fillRect(self.rect(), gradient)
        haze = QRadialGradient(self.width()*.72, 0, self.width()*.62)
        haze.setColorAt(0, alpha(ACCENT, 25))
        haze.setColorAt(1, alpha(ACCENT, 0))
        p.fillRect(self.rect(), haze)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        for x, y, radius, star_alpha in self.stars:
            p.setBrush(alpha(TEXT, star_alpha))
            p.drawEllipse(QRectF(x*self.width(), y*self.height(), radius, radius))
