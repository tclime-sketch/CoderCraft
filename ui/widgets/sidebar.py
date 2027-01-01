from PySide6.QtCore import Signal, Qt, QRectF, Property, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QPainter, QColor, QPen, QPainterPath, QIcon
from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QApplication
from strings import tr
from config import ACCENT, MUTED, ACCENT_CONTAINER, BORDER, SURFACE_HIGH, ASSETS
from ui.theme import label, eyebrow
from ui.widgets.card import Card
from ui.appearance import color, set_style


class NavIcon(QWidget):
    def __init__(self, kind, parent=None):
        super().__init__(parent)
        self.kind, self.active = kind, False
        self._selection = 0.0
        self.selection_animation = QPropertyAnimation(self, b"selection", self)
        self.selection_animation.setDuration(300)
        self.selection_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.setFixedSize(24, 24)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    def get_selection(self):
        return self._selection

    def set_selection(self, value):
        self._selection = value
        self.update()

    selection = Property(float, get_selection, set_selection)

    def select(self, active):
        if self.active == active:
            return
        self.active = active
        self.selection_animation.stop()
        if QApplication.instance().property("reducedMotion"):
            self.set_selection(float(active))
            return
        self.selection_animation.setStartValue(self._selection)
        self.selection_animation.setEndValue(float(active))
        self.selection_animation.start()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        base, selected = QColor(color(MUTED)), QColor(color(ACCENT))
        tint = QColor.fromRgbF(
            *[a + (b-a)*self._selection for a, b in zip(base.getRgbF()[:3], selected.getRgbF()[:3])])
        p.translate(0, -self._selection * 1.5)
        p.setPen(QPen(tint, 1.5 + .25*self._selection, Qt.PenStyle.SolidLine,
                      Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.setBrush(Qt.BrushStyle.NoBrush)
        if self.kind == "home":
            path = QPainterPath()
            path.moveTo(3, 10); path.lineTo(12, 3); path.lineTo(21, 10)
            path.moveTo(5, 9); path.lineTo(5, 21); path.lineTo(10, 21)
            path.lineTo(10, 14); path.lineTo(14, 14); path.lineTo(14, 21)
            path.lineTo(19, 21); path.lineTo(19, 9)
            p.drawPath(path)
        elif self.kind == "learn":
            p.drawRoundedRect(QRectF(3, 4, 18, 17), 3, 3)
            p.drawLine(12, 4, 12, 21); p.drawLine(6, 9, 9, 9); p.drawLine(15, 9, 18, 9)
        elif self.kind == "projects":
            p.drawRoundedRect(QRectF(3, 8, 18, 13), 3, 3)
            p.drawRoundedRect(QRectF(8, 3, 8, 5), 2, 2)
            p.drawLine(3, 13, 21, 13)
        elif self.kind == "progress":
            p.drawArc(QRectF(3, 3, 18, 18), 35*16, 280*16)
            p.drawLine(12, 12, 12, 5); p.drawLine(12, 12, 18, 15)
        else:
            p.drawEllipse(QRectF(3, 3, 18, 18)); p.drawLine(12, 11, 12, 17); p.drawPoint(12, 7)


class Sidebar(Card):
    picked = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent, padding=14)
        self.setFixedWidth(202)
        brand = QHBoxLayout()
        brand.setSpacing(6)
        logo = label("", 12)
        logo.setFixedSize(32, 32)
        logo.setPixmap(QIcon(str(ASSETS / "codercraft.svg")).pixmap(32, 32))
        logo.setAccessibleName(tr("app"))
        brand.addWidget(logo)
        self.brand_label = label("codercraft", 18, weight=500)
        brand.addWidget(self.brand_label)
        brand.addStretch()
        self.box.addLayout(brand)
        subtitle = label(tr("tagline"), 11, MUTED, wrap=True)
        subtitle.setContentsMargins(12, 0, 6, 16)
        self.box.addWidget(subtitle)
        self.box.addWidget(eyebrow(tr("nav_workspace")))
        self.buttons, self.icons = {}, {}
        for key in ("home", "learn", "projects", "progress", "about"):
            button = QPushButton()
            button.setFixedHeight(49)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setAccessibleName(tr(key))
            button.setToolTip(tr(key) + f" · Alt+{len(self.buttons)+1}")
            layout = QHBoxLayout(button)
            layout.setContentsMargins(16, 0, 12, 0)
            icon = NavIcon(key)
            layout.addWidget(icon)
            text = label(tr(key), 14, MUTED, 500)
            text.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            layout.addWidget(text)
            layout.addStretch()
            button.clicked.connect(lambda checked=False, k=key: self.picked.emit(k))
            self.buttons[key], self.icons[key] = (button, text), icon
            self.box.addWidget(button)
        self.box.addStretch()
        footer = Card(padding=14)
        footer.box.addWidget(label(tr("tip_title"), 8, ACCENT, 600, wrap=True))
        footer.box.addWidget(label(tr("tip_body"), 12, MUTED, wrap=True))
        self.box.addWidget(footer)
        self.box.addWidget(label(tr("nav_shortcut"), 10, MUTED, wrap=True))
        self.box.addWidget(label(tr("offline"), 8, MUTED, 500), alignment=Qt.AlignmentFlag.AlignCenter)

    def select(self, key):
        for name, (button, text) in self.buttons.items():
            active = name == key
            self.icons[name].select(active)
            set_style(text, f"color: {ACCENT if active else MUTED}; background: transparent;")
            set_style(button,
                "QPushButton { background: " + (ACCENT_CONTAINER if active else "transparent") +
                "; border: 1px solid " + (BORDER if active else "transparent") +
                "; border-radius: 19px; padding: 0; }"
                f"QPushButton:hover {{ background: {SURFACE_HIGH}; }} QPushButton:focus {{ border-color: {ACCENT}; }}")
