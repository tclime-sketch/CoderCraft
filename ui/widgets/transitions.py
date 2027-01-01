"""Short, interruptible motion; nothing animates continuously while idle."""
from PySide6.QtCore import (QPropertyAnimation, QEasingCurve, Property, QParallelAnimationGroup,
                            QAbstractAnimation, QEvent, Qt, QSequentialAnimationGroup,
                            QPauseAnimation, QTimer)
from PySide6.QtWidgets import QApplication, QGraphicsOpacityEffect, QWidget, QScrollArea


def reduced_motion():
    app = QApplication.instance()
    return bool(app and app.property("reducedMotion"))


class EntranceEffect(QGraphicsOpacityEffect):
    """Translate the painted content, never a layout-managed widget's geometry."""
    def __init__(self, parent):
        super().__init__(parent)
        self._offset = 0.0

    def get_offset(self):
        return self._offset

    def set_offset(self, value):
        self._offset = value
        self.update()

    offset = Property(float, get_offset, set_offset)

    def draw(self, painter):
        painter.save()
        painter.translate(0, self._offset)
        super().draw(painter)
        painter.restore()


def finish_transition(widget):
    animation = getattr(widget, "_transition", None)
    if animation:
        animation.stop()
        animation.deleteLater()
        widget._transition = None
        widget.setGraphicsEffect(None)


def fade_in(widget: QWidget, delay=0, duration=280):
    finish_transition(widget)
    if reduced_motion():
        return
    effect = EntranceEffect(widget)
    widget.setGraphicsEffect(effect)
    tracks = QParallelAnimationGroup()
    for property_name, start, end in ((b"opacity", .18, 1.0), (b"offset", 10.0, 0.0)):
        track = QPropertyAnimation(effect, property_name, tracks)
        track.setDuration(duration)
        track.setStartValue(start)
        track.setEndValue(end)
        track.setEasingCurve(QEasingCurve.Type.OutCubic)
        tracks.addAnimation(track)
    animation = QSequentialAnimationGroup(widget)
    if delay:
        effect.setOpacity(0)
        effect.set_offset(10)
        animation.addAnimation(QPauseAnimation(delay))
    animation.addAnimation(tracks)
    widget._transition = animation

    def finished():
        if getattr(widget, "_transition", None) is animation:
            widget._transition = None
            widget.setGraphicsEffect(None)
            animation.deleteLater()
    animation.finished.connect(finished)
    animation.start()


def reveal_cards(page):
    """A bounded entrance cascade for visible, non-nested cards only."""
    from ui.widgets.card import Card
    timer = QTimer(page)
    timer.setSingleShot(True)

    def reveal():
        if not reduced_motion() and page.isVisible():
            cards = []
            for card in page.findChildren(Card):
                ancestor = card.parentWidget()
                nested = False
                while ancestor and ancestor is not page:
                    if isinstance(ancestor, Card):
                        nested = True
                        break
                    ancestor = ancestor.parentWidget()
                if not nested and not card.visibleRegion().isEmpty():
                    cards.append(card)
            for index, card in enumerate(cards[:6]):
                fade_in(card, delay=140 + index * 55, duration=380)
        timer.deleteLater()
    timer.timeout.connect(reveal)
    timer.start(0)


def stop_motion(root):
    """Apply reduced motion immediately, including animations already running."""
    for widget in [root, *root.findChildren(QWidget)]:
        finish_transition(widget)
    for animation in root.findChildren(QAbstractAnimation):
        if isinstance(animation, QPropertyAnimation) and animation.propertyName() in (
                b"value", b"phase", b"displayValue", b"ripple", b"selection"):
            target = animation.targetObject()
            if target and animation.endValue() is not None:
                target.setProperty(bytes(animation.propertyName()).decode(), animation.endValue())
        animation.stop()


class SmoothScrollArea(QScrollArea):
    """Ease mouse-wheel steps. Trackpads and scrollbar dragging remain native."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.scroll_animation = QPropertyAnimation(self.verticalScrollBar(), b"value", self)
        self.scroll_animation.setDuration(190)
        self.scroll_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.viewport().installEventFilter(self)
        self.verticalScrollBar().sliderPressed.connect(self.scroll_animation.stop)

    def eventFilter(self, watched, event):
        if watched is self.viewport() and event.type() == QEvent.Type.Wheel:
            animation, bar = self.scroll_animation, self.verticalScrollBar()
            delta = event.angleDelta().y()
            # Horizontal/modified scrolling and high-resolution gestures keep
            # their platform behavior instead of receiving a second easing pass.
            if (reduced_motion() or not event.pixelDelta().isNull() or
                    event.modifiers() != Qt.KeyboardModifier.NoModifier or not delta):
                animation.stop()
                return super().eventFilter(watched, event)
            target = animation.endValue() if animation.state() == QAbstractAnimation.State.Running else bar.value()
            target = max(bar.minimum(), min(bar.maximum(), target - delta / 120 * bar.singleStep() * 3))
            animation.stop()
            if target != bar.value():
                animation.setStartValue(bar.value())
                animation.setEndValue(round(target))
                animation.start()
                event.accept()
                return True
        return super().eventFilter(watched, event)

    def hideEvent(self, event):
        self.scroll_animation.stop()
        super().hideEvent(event)
