from PySide6.QtCore import QEasingCurve, Property, QPropertyAnimation, QRectF, Qt, QSequentialAnimationGroup, Signal
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import QWidget, QApplication
from config import MOTION_MS, CARD_RADIUS, ACCENT, SURFACE_LIGHT, BG_DEEP
from ui.theme import column, alpha
from ui.appearance import color, is_light


class Card(QWidget):
    """Layered rose glass based on WPal.qml/Card.qml, with optional moon-white fill.

    All haze is painted locally. We don't claim compositor blur or redraw a moving
    backdrop. The short painted lift doesn't fight the layout's widget geometry.
    """
    clicked = Signal()

    def __init__(self, parent=None, interactive=False, hero=False, padding=23, light=False):
        super().__init__(parent)
        self.interactive, self.hero, self.light, self._hover = interactive, hero, light, 0.0
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.box = column(self, padding, 11)
        self.anim = QPropertyAnimation(self, b"hoverAmount", self)
        self.anim.setDuration(MOTION_MS)
        self.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.pulse_group = None
        if interactive:
            self.setCursor(Qt.CursorShape.PointingHandCursor)
            self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            self.clicked.connect(self.play_tap)

    def play_tap(self):
        engine = getattr(self.window(), "sound_engine", None)
        if engine:
            engine.play("tap")

    def mouseReleaseEvent(self, event):
        if self.interactive and event.button() == Qt.MouseButton.LeftButton and self.rect().contains(event.position().toPoint()):
            self.clicked.emit()
        super().mouseReleaseEvent(event)

    def keyPressEvent(self, event):
        if self.interactive and event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
            self.clicked.emit()
            event.accept()
        else:
            super().keyPressEvent(event)

    def get_hover(self):
        return self._hover

    def set_hover(self, value):
        self._hover = value
        self.update()

    hoverAmount = Property(float, get_hover, set_hover)

    def pulse(self):
        # A current step announces itself, then rests: no permanent animation tax.
        if QApplication.instance().property("reducedMotion"):
            self.set_hover(.3)
            return
        group = QSequentialAnimationGroup(self)
        for begin, end in ((.1, .8), (.8, .1)):
            animation = QPropertyAnimation(self, b"hoverAmount", group)
            animation.setDuration(700)
            animation.setStartValue(begin)
            animation.setEndValue(end)
            animation.setEasingCurve(QEasingCurve.Type.InOutSine)
            group.addAnimation(animation)
        group.setLoopCount(3)
        self.pulse_group = group
        group.start()

    def animate(self, value):
        if not self.interactive:
            return
        if self.pulse_group:
            self.pulse_group.stop()
        self.anim.stop()
        if QApplication.instance().property("reducedMotion"):
            self.set_hover(value)
            return
        self.anim.setStartValue(self._hover)
        self.anim.setEndValue(value)
        self.anim.start()

    def enterEvent(self, event):
        self.animate(1.0)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.animate(0.0)
        super().leaveEvent(event)

    def hideEvent(self, event):
        from ui.widgets.transitions import finish_transition
        finish_transition(self)
        self.anim.stop()
        if self.pulse_group:
            self.pulse_group.stop()
        super().hideEvent(event)

    def focusInEvent(self, event):
        self.update()
        super().focusInEvent(event)

    def focusOutEvent(self, event):
        self.update()
        super().focusOutEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(4, 5 - 2*self._hover, self.width()-8, self.height()-10)
        p.setPen(Qt.PenStyle.NoPen)
        for offset, opacity in ((5, 65), (3, 85)):
            p.setBrush(QColor(63, 35, 57, int(opacity * .12)) if is_light() else alpha(BG_DEEP, opacity))
            p.drawRoundedRect(rect.translated(0, offset), CARD_RADIUS, CARD_RADIUS)
        gradient = QLinearGradient(rect.topLeft(), rect.bottomRight())
        if self.light:
            gradient.setColorAt(0, QColor(color(SURFACE_LIGHT)))
            gradient.setColorAt(1, QColor("#ead0dd" if is_light() else "#cbbdc4"))
        elif is_light():
            gradient.setColorAt(0, QColor("#fffafd" if self.hero else "#ffffff"))
            gradient.setColorAt(1, QColor("#f2e8f0" if self.hero else "#faf6fa"))
        else:
            gradient.setColorAt(0, QColor(48 if self.hero else 36, 36 if self.hero else 30, 45 if self.hero else 39, 240))
            gradient.setColorAt(1, QColor(25, 21, 32, 240))
        p.setBrush(gradient)
        p.setPen(QPen(alpha(ACCENT, 38 + 85*max(self._hover, float(self.hasFocus()))), 1))
        p.drawRoundedRect(rect, CARD_RADIUS, CARD_RADIUS)
        p.save()
        from PySide6.QtGui import QPainterPath
        clip = QPainterPath()
        clip.addRoundedRect(rect, CARD_RADIUS, CARD_RADIUS)
        p.setClipPath(clip)
        haze = QRadialGradient(rect.right()*.8, rect.top(), max(1, rect.width()*.7))
        haze.setColorAt(0, alpha(ACCENT, 18 + self._hover*32))
        haze.setColorAt(1, alpha(ACCENT, 0))
        p.fillRect(rect, haze)
        shine = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        shine.setColorAt(0, QColor(246, 245, 244, 7))
        shine.setColorAt(.45, QColor(246, 245, 244, 0))
        p.fillRect(rect, shine)
        p.restore()
