from PySide6.QtCore import QPropertyAnimation, QEasingCurve
from PySide6.QtWidgets import QApplication, QGraphicsOpacityEffect, QWidget


def fade_in(widget: QWidget):
    if QApplication.instance().property("reducedMotion"):
        return
    effect = QGraphicsOpacityEffect(widget)
    widget.setGraphicsEffect(effect)
    animation = QPropertyAnimation(effect, b"opacity", widget)
    animation.setDuration(220)
    animation.setStartValue(0.0)
    animation.setEndValue(1.0)
    animation.setEasingCurve(QEasingCurve.Type.OutCubic)
    # Keep a reference; Qt otherwise destroys a Python-local animation early.
    widget._transition = animation
    animation.finished.connect(lambda: widget.setGraphicsEffect(None))
    animation.start()
