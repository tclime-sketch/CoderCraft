"""DarkShadowShell role-based rose glass. No compositor blur is required."""
from PySide6.QtGui import QFont, QFontDatabase, QColor, QPalette, QPainter, QPen
from PySide6.QtWidgets import (QApplication, QLabel, QPushButton, QVBoxLayout, QWidget,
                               QScrollArea, QProgressBar, QStylePainter, QStyleOptionProgressBar, QStyle)
from PySide6.QtCore import Qt, Property, QPropertyAnimation, QEasingCurve, QRectF, QPointF
from config import (ASSETS, TEXT, MUTED, ACCENT, ACCENT_HOVER, ACCENT_CONTAINER,
                    BG, SURFACE, SURFACE_HIGH, SURFACE_LOW, BORDER, FAINT, INK, MOTION_MS)
from strings import tr
from ui.appearance import color as theme_color, is_light, set_style, themed_css

FONT = "Google Sans Flex"
MONO = "Google Sans Code"


def alpha(color, opacity):
    result = QColor(theme_color(color))
    result.setAlpha(max(0, min(255, int(opacity))))
    return result


def install_theme(app: QApplication, mode="dark"):
    app.setProperty("colorMode", mode if mode in ("light", "dark") else "dark")
    if not app.property("fontsLoaded"):
        for path in (ASSETS / "fonts").glob("*.ttf"):
            QFontDatabase.addApplicationFont(str(path))
        app.setProperty("fontsLoaded", True)
    app.setFont(QFont(FONT, 11))
    palette = QPalette()
    for role, color in [(QPalette.ColorRole.WindowText, TEXT), (QPalette.ColorRole.Text, TEXT),
                        (QPalette.ColorRole.Base, SURFACE_LOW), (QPalette.ColorRole.Window, SURFACE),
                        (QPalette.ColorRole.Button, SURFACE_HIGH), (QPalette.ColorRole.ButtonText, TEXT),
                        (QPalette.ColorRole.Highlight, ACCENT_CONTAINER),
                        (QPalette.ColorRole.HighlightedText, TEXT)]:
        palette.setColor(role, QColor(theme_color(color)))
    palette.setColor(QPalette.ColorRole.PlaceholderText, QColor(theme_color(FAINT)))
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(theme_color(SURFACE)))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor(theme_color(TEXT)))
    app.setPalette(palette)
    # Role substitution keeps every screen on the same palette. Translucent fills
    # sit over static layered haze: a simulated frosted feel, not native blur.
    sheet = """
        QWidget { color: @TEXT; }
        QLabel { background: transparent; }
        QPushButton {
            background: @SURFACE_HIGH; border: 1px solid @BORDER;
            border-radius: 12px; padding: 10px 17px; font-weight: 500;
        }
        QPushButton:hover { background: @ACCENT_CONTAINER; border-color: @ACCENT; }
        QPushButton:pressed { background: @ACCENT_CONTAINER; }
        QPushButton:focus { border: 1px solid @ACCENT; }
        QPushButton:disabled { color: @FAINT; background: @SURFACE; border-color: @BORDER; }
        QPushButton[primary="true"] { background: @ACCENT; color: @PRIMARY_TEXT; border: 1px solid transparent; }
        QPushButton[primary="true"]:hover { background: @ACCENT_HOVER; }
        QPushButton[primary="true"]:disabled { background: @ACCENT_CONTAINER; color: @MUTED; }
        QScrollArea { background: transparent; border: 0; }
        QScrollArea > QWidget > QWidget { background: transparent; }
        QScrollBar:vertical { width: 7px; background: transparent; margin: 6px 0; }
        QScrollBar::handle:vertical { background: @BORDER; border-radius: 3px; min-height: 30px; }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
        QScrollBar:horizontal { height: 7px; background: transparent; }
        QScrollBar::handle:horizontal { background: @BORDER; border-radius: 3px; min-width: 30px; }
        QSplitter::handle { background: @BORDER; width: 5px; border-radius: 2px; }
        QSplitter::handle:hover { background: @ACCENT; }
        QPlainTextEdit { background: @SURFACE_LOW; border: 1px solid @BORDER; border-radius: 14px; padding: 12px; selection-background-color: @ACCENT_CONTAINER; }
        QPlainTextEdit:focus { border-color: @ACCENT; }
        QLineEdit, QComboBox {
            background: @SURFACE_LOW; border: 1px solid @BORDER;
            border-radius: 12px; padding: 10px 14px; min-height: 22px;
            selection-background-color: @ACCENT_CONTAINER;
        }
        QLineEdit:focus, QComboBox:focus { border-color: @ACCENT; }
        QComboBox { padding-right: 28px; }
        QComboBox::drop-down { border: 0; width: 24px; }
        QComboBox::down-arrow { image: url("@CHEVRON"); width: 16px; height: 16px; }
        QComboBox QAbstractItemView { background: @SURFACE; color: @TEXT; selection-background-color: @ACCENT_CONTAINER; padding: 6px; }
        QPushButton[chip="true"] { border-radius: 12px; padding: 8px 14px; }
        QPushButton[chip="true"]:checked { background: @ACCENT_CONTAINER; border-color: @ACCENT; color: @TEXT; }
        QTextBrowser { background: transparent; border: 0; }
        QToolTip { background: @SURFACE_HIGH; color: @TEXT; border: 1px solid @BORDER; padding: 7px; }
        QMessageBox, QFileDialog, QDialog { background: @SURFACE; }
        QCheckBox { spacing: 12px; }
        QCheckBox::indicator { width: 20px; height: 20px; border: 1px solid @BORDER; border-radius: 7px; background: @SURFACE_LOW; }
        QCheckBox::indicator:checked { background: @ACCENT; border-color: @ACCENT; image: url("@CHECK"); }
        QCheckBox:focus { color: @ACCENT; }
        QProgressBar { background: @SURFACE_HIGH; border: 0; border-radius: 4px; min-height: 7px; max-height: 7px; }
        QProgressBar::chunk { background: @ACCENT; border-radius: 4px; }
        QSlider::groove:horizontal { height: 5px; background: @BORDER; border-radius: 2px; }
        QSlider::sub-page:horizontal { background: @ACCENT; border-radius: 2px; }
        QSlider::handle:horizontal { width: 18px; margin: -7px 0; background: @ACCENT; border: 2px solid @SURFACE; border-radius: 10px; }
        QSlider:focus { border: 1px solid @ACCENT; border-radius: 6px; }
        QListWidget { background: @SURFACE_LOW; border: 1px solid @BORDER; border-radius: 14px; padding: 8px; outline: 0; }
        QListWidget::item { padding: 12px 8px; border-radius: 9px; margin-bottom: 4px; }
        QListWidget::item:selected { background: @ACCENT_CONTAINER; color: @TEXT; }
        QListWidget::item:disabled { color: @FAINT; }
        QListWidget::item:hover { background: @SURFACE_HIGH; }
    """
    sheet = sheet.replace("@PRIMARY_TEXT", "#ffffff" if is_light() else INK)
    sheet = sheet.replace("@CHEVRON", (ASSETS / ("chevron-light.svg" if is_light() else "chevron.svg")).as_posix())
    sheet = sheet.replace("@CHECK", (ASSETS / ("check-light.svg" if is_light() else "check.svg")).as_posix())
    for name in ("TEXT", "MUTED", "FAINT", "INK", "ACCENT_CONTAINER", "ACCENT_HOVER",
                 "ACCENT", "SURFACE_HIGH", "SURFACE_LOW", "SURFACE", "BORDER"):
        sheet = sheet.replace("@" + name, theme_color(globals()[name]))
    app.setStyleSheet(sheet)
    for widget in app.allWidgets():
        template = widget.property("themeStyle")
        if template:
            widget.setStyleSheet(themed_css(template))
        refresh = getattr(widget, "refresh_theme", None)
        if callable(refresh):
            refresh()
        widget.update()


class GlowButton(QPushButton):
    """Short hover glow, shared with cards; no repeating idle animation."""
    def __init__(self, text):
        super().__init__(text.replace("&", "&&"))
        self._glow = 0.0
        self.animation = QPropertyAnimation(self, b"glow", self)
        self.animation.setDuration(MOTION_MS)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._ripple = 1.0
        self.ripple_origin = QPointF()
        self.ripple_animation = QPropertyAnimation(self, b"ripple", self)
        self.ripple_animation.setDuration(420)
        self.ripple_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.pressed.connect(self.press_feedback)

    def get_ripple(self):
        return self._ripple

    def set_ripple(self, value):
        self._ripple = value
        self.update()

    ripple = Property(float, get_ripple, set_ripple)

    def press_feedback(self):
        self.ripple_animation.stop()
        if QApplication.instance().property("reducedMotion"):
            self.set_ripple(1)
            return
        self.ripple_origin = QPointF(self.rect().center())
        self.ripple_animation.setStartValue(0.0)
        self.ripple_animation.setEndValue(1.0)
        self.ripple_animation.start()

    def get_glow(self):
        return self._glow

    def set_glow(self, value):
        self._glow = value
        self.update()

    glow = Property(float, get_glow, set_glow)

    def transition(self, value):
        self.animation.stop()
        if QApplication.instance().property("reducedMotion"):
            self.set_glow(value)
        else:
            self.animation.setStartValue(self._glow)
            self.animation.setEndValue(value)
            self.animation.start()

    def enterEvent(self, event):
        self.transition(1)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.transition(0)
        super().leaveEvent(event)

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.isEnabled():
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self._ripple < 1:
            from PySide6.QtGui import QPainterPath
            clip = QPainterPath()
            clip.addRoundedRect(QRectF(self.rect()), 12, 12)
            painter.setClipPath(clip)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(alpha(INK if self.property("primary") else ACCENT, 65 * (1-self._ripple)))
            radius = self.width() * self._ripple
            painter.drawEllipse(self.ripple_origin, radius, radius)
        if self._glow < .01:
            return
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for inset, opacity in ((1, 100), (2, 35), (4, 12)):
            painter.setPen(QPen(alpha(ACCENT, opacity * self._glow), 1))
            painter.drawRoundedRect(QRectF(inset, inset, self.width()-2*inset, self.height()-2*inset), 12, 12)


def label(text: str, size=14, color=TEXT, weight=400, wrap=False) -> QLabel:
    widget = QLabel(text)
    font = QFont(FONT)
    font.setPixelSize(size)
    font.setWeight(QFont.Weight(weight))
    widget.setFont(font)
    set_style(widget, f"color: {color}; background: transparent;")
    widget.setWordWrap(wrap)
    widget.setTextFormat(Qt.TextFormat.PlainText)
    if wrap:
        widget.setMinimumWidth(0)
    return widget


def eyebrow(text: str, color=ACCENT) -> QLabel:
    widget = label(text, 10, color, 600)
    font = widget.font()
    font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 1.5)
    widget.setFont(font)
    return widget


def button(text: str, callback=None, primary=False) -> QPushButton:
    widget = GlowButton(text)
    widget.setCursor(Qt.CursorShape.PointingHandCursor)
    widget.setProperty("primary", primary)
    widget.setMinimumHeight(40)
    if callback:
        widget.clicked.connect(callback)
    return widget


class AnimatedMeter(QProgressBar):
    """Animate only the painted fill; value() always reports actual progress."""
    def __init__(self):
        super().__init__()
        self._display_value = 0.0
        self.fill_animation = QPropertyAnimation(self, b"displayValue", self)
        self.fill_animation.setDuration(650)
        self.fill_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.valueChanged.connect(self.animate_fill)

    def get_display(self):
        return self._display_value

    def set_display(self, value):
        self._display_value = value
        self.update()

    displayValue = Property(float, get_display, set_display)

    def animate_fill(self, value):
        self.fill_animation.stop()
        if QApplication.instance().property("reducedMotion") or not self.isVisible():
            self.set_display(value)
            return
        self.fill_animation.setStartValue(self._display_value)
        self.fill_animation.setEndValue(float(value))
        self.fill_animation.start()

    def showEvent(self, event):
        super().showEvent(event)
        self.set_display(0)
        self.animate_fill(self.value())

    def hideEvent(self, event):
        self.fill_animation.stop()
        super().hideEvent(event)

    def paintEvent(self, event):
        option = QStyleOptionProgressBar()
        self.initStyleOption(option)
        option.progress = round(self._display_value)
        painter = QStylePainter(self)
        painter.drawControl(QStyle.ControlElement.CE_ProgressBar, option)


def meter(value, total=100):
    widget = AnimatedMeter()
    widget.setRange(0, max(1, total))
    widget.setValue(value)
    widget.setTextVisible(False)
    widget.setAccessibleName(tr("percent", value=round(value / max(1, total) * 100)))
    return widget


def page_heading(box, title, subtitle=None):
    """Consistent page hierarchy, without another oversized decorative panel."""
    box.addWidget(label(title, 30, weight=600, wrap=True))
    if subtitle:
        box.addWidget(label(subtitle, 14, MUTED, wrap=True))


def column(widget: QWidget, margins=0, spacing=14) -> QVBoxLayout:
    layout = QVBoxLayout(widget)
    layout.setContentsMargins(margins, margins, margins, margins)
    layout.setSpacing(spacing)
    return layout


def scroll_page() -> tuple[QScrollArea, QWidget, QVBoxLayout]:
    from ui.widgets.transitions import SmoothScrollArea
    scroll = SmoothScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    body = QWidget()
    layout = column(body, 4, 18)
    scroll.setWidget(body)
    return scroll, body, layout
