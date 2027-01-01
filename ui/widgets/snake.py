"""Original vector snake badge and speech bubble; no remote art or speech service."""
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QPainterPath, QPen, QColor
from PySide6.QtWidgets import QWidget
from config import ACCENT, SURFACE_HIGH, SURFACE_LOW, TEXT
from strings import tr
from ui.appearance import color
from ui.theme import GlowButton, alpha, column


def paint_snake(painter, rect, glow=0.0):
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.save()
    painter.translate(rect.x(), rect.y())
    painter.scale(rect.width()/64, rect.height()/64)
    painter.setPen(QPen(alpha(ACCENT, 100 + 100*glow), 1.4))
    painter.setBrush(QColor(color(SURFACE_HIGH)))
    painter.drawEllipse(QRectF(2, 2, 60, 60))
    # A crescent, small stars, and a softly coiled, smiling snake.
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(alpha(ACCENT, 105))
    painter.drawEllipse(QRectF(12, 9, 15, 15))
    painter.setBrush(QColor(color(SURFACE_HIGH)))
    painter.drawEllipse(QRectF(17, 7, 14, 14))
    painter.setBrush(QColor(color(TEXT)))
    painter.drawEllipse(QRectF(46, 14, 2, 2))
    painter.drawEllipse(QRectF(39, 9, 1.5, 1.5))
    body = QPainterPath()
    body.moveTo(16, 46)
    body.cubicTo(42, 59, 56, 35, 29, 34)
    body.cubicTo(13, 33, 25, 50, 39, 43)
    body.cubicTo(52, 36, 36, 31, 37, 24)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor(color(ACCENT)), 7, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.drawPath(body)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(color(ACCENT)))
    painter.drawEllipse(QRectF(31, 19, 17, 13))
    painter.setBrush(QColor(color(SURFACE_LOW)))
    painter.drawEllipse(QRectF(41, 22, 3.2, 3.2))
    painter.setPen(QPen(QColor(color(SURFACE_LOW)), 1.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.drawArc(QRectF(38, 24, 7, 5), 185*16, 110*16)
    painter.restore()


class SnakeButton(GlowButton):
    def __init__(self, callback):
        super().__init__("")
        self.setFixedSize(64, 64)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAccessibleName(tr("guide_title"))
        self.setToolTip(tr("guide_open"))
        self.clicked.connect(callback)

    def paintEvent(self, event):
        painter = QPainter(self)
        if not self.isEnabled():
            painter.setOpacity(.45)
        paint_snake(painter, QRectF(self.rect()), self._glow if self.isEnabled() else 0)
        if self.hasFocus():
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(color(ACCENT)), 2, Qt.PenStyle.DashLine))
            painter.drawEllipse(QRectF(4, 4, self.width()-8, self.height()-8))


class SnakeAvatar(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(72, 72)
        self.setAccessibleName(tr("guide_snake"))

    def paintEvent(self, event):
        paint_snake(QPainter(self), QRectF(4, 4, 64, 64))


class SpeechBubble(QWidget):
    def __init__(self):
        super().__init__()
        self.box = column(self, 22, 12)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(alpha(ACCENT, 90), 1))
        painter.setBrush(QColor(color(SURFACE_HIGH)))
        path = QPainterPath()
        path.addRoundedRect(QRectF(10, 1, self.width()-12, self.height()-3), 22, 22)
        tail = QPainterPath()
        tail.moveTo(11, 25); tail.lineTo(1, 34); tail.lineTo(11, 43); tail.closeSubpath()
        painter.drawPath(path.united(tail))
