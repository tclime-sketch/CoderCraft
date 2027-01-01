"""Antialiased vector moon with a physically shaped waxing terminator."""
import math
from PySide6.QtCore import Property, QPropertyAnimation, QEasingCurve, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QRadialGradient, QPen
from PySide6.QtWidgets import QWidget, QApplication
from strings import tr
from config import ACCENT, SURFACE_HIGH, MOON_LIGHT, MOON_MID, MOON_DARK
from ui.theme import alpha
from ui.appearance import color


class Moon(QWidget):
    def __init__(self, progress=0.0, size=90, parent=None):
        super().__init__(parent)
        self._phase = max(0.0, min(1.0, progress))
        self.setFixedSize(size, size)
        self.setAccessibleName(self.phase_name())
        self.setToolTip(self.phase_name())
        self.animation = QPropertyAnimation(self, b"phase", self)
        self.animation.setDuration(650)
        self.animation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    def phase_name(self):
        if self._phase == 0:
            return tr("new_moon")
        if self._phase < 0.45:
            return tr("crescent")
        if self._phase < 0.55:
            return tr("quarter")
        if self._phase < 1:
            return tr("gibbous")
        return tr("full_moon")

    def get_phase(self):
        return self._phase

    def set_phase(self, value):
        self._phase = value
        self.update()

    phase = Property(float, get_phase, set_phase)

    def set_progress(self, value, animate=True):
        value = max(0.0, min(1.0, value))
        self.animation.stop()
        if animate and not QApplication.instance().property("reducedMotion"):
            self.animation.setStartValue(self._phase)
            self.animation.setEndValue(value)
            self.animation.start()
        else:
            self.set_phase(value)
        self.setAccessibleName(self.phase_name())

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        size = min(self.width(), self.height())
        cx, cy, radius = self.width() / 2, self.height() / 2, size * 0.315
        glow = QRadialGradient(cx, cy, size * 0.5)
        glow.setColorAt(0, alpha(ACCENT, 40))
        glow.setColorAt(0.65, alpha(ACCENT, 14))
        glow.setColorAt(1, alpha(ACCENT, 0))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(glow)
        p.drawEllipse(QRectF(0, 0, self.width(), self.height()))
        circle = QRectF(cx - radius, cy - radius, 2 * radius, 2 * radius)
        p.setBrush(QColor(color(SURFACE_HIGH)))
        p.setPen(QPen(alpha(ACCENT, 36), 0.8))
        p.drawEllipse(circle)
        # Integrate horizontal slices of a projected lit hemisphere. At phase .5
        # the terminator is straight; at 0/1 it meets the limb on either side.
        terminator = math.cos(math.pi * self._phase)
        path = QPainterPath()
        for index in range(129):
            y = -1 + 2 * index / 128
            x = math.sqrt(max(0, 1 - y * y))
            if index == 0:
                path.moveTo(cx + radius * x, cy + radius * y)
            else:
                path.lineTo(cx + radius * x, cy + radius * y)
        for index in range(128, -1, -1):
            y = -1 + 2 * index / 128
            x = terminator * math.sqrt(max(0, 1 - y * y))
            path.lineTo(cx + radius * x, cy + radius * y)
        path.closeSubpath()
        light = QRadialGradient(cx + radius * 0.2, cy - radius * 0.35, radius * 1.8)
        light.setColorAt(0, QColor(color(MOON_LIGHT)))
        light.setColorAt(0.7, QColor(color(MOON_MID)))
        light.setColorAt(1, QColor(color(MOON_DARK)))
        p.setPen(Qt.PenStyle.NoPen)
        p.fillPath(path, light)
        p.save()
        p.setClipPath(path)
        p.setBrush(QColor(140, 119, 88, 30))
        for x, y, r in [(-0.25, -0.3, .17), (.35, .15, .12), (.05, .52, .21), (.5, -.43, .08), (-.43, .28, .09)]:
            p.drawEllipse(QRectF(cx + radius * (x-r), cy + radius * (y-r), 2*radius*r, 2*radius*r))
        p.restore()
        p.setPen(QPen(alpha(ACCENT, 26), .7))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QRectF(cx - radius*1.35, cy-radius*1.35, radius*2.7, radius*2.7))
