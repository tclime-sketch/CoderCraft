"""DarkShadowShell role-based rose glass. No compositor blur is required."""
from PySide6.QtGui import QFont, QFontDatabase, QColor, QPalette, QPainter, QPen
from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QVBoxLayout, QWidget, QScrollArea, QProgressBar
from PySide6.QtCore import Qt, Property, QPropertyAnimation, QEasingCurve, QRectF
from config import (ASSETS, TEXT, MUTED, ACCENT, ACCENT_HOVER, ACCENT_CONTAINER,
                    BG, SURFACE, SURFACE_HIGH, SURFACE_LOW, BORDER, FAINT, INK, MOTION_MS)

FONT = "Google Sans Flex"
MONO = "Google Sans Code"


def alpha(color, opacity):
    result = QColor(color)
    result.setAlpha(max(0, min(255, int(opacity))))
    return result


def install_theme(app: QApplication):
    for path in (ASSETS / "fonts").glob("*.ttf"):
        QFontDatabase.addApplicationFont(str(path))
    app.setFont(QFont(FONT, 11))
    palette = QPalette()
    for role, color in [(QPalette.ColorRole.WindowText, TEXT), (QPalette.ColorRole.Text, TEXT),
                        (QPalette.ColorRole.Base, SURFACE_LOW), (QPalette.ColorRole.Window, SURFACE),
                        (QPalette.ColorRole.Button, SURFACE_HIGH), (QPalette.ColorRole.ButtonText, TEXT),
                        (QPalette.ColorRole.Highlight, ACCENT_CONTAINER),
                        (QPalette.ColorRole.HighlightedText, TEXT)]:
        palette.setColor(role, QColor(color))
    app.setPalette(palette)
    # Role substitution keeps every screen on the same palette. Translucent fills
    # sit over static layered haze: a simulated frosted feel, not native blur.
    sheet = """
        QWidget { color: @TEXT; }
        QLabel { background: transparent; }
        QPushButton {
            background: rgba(246,245,244,20); border: 1px solid rgba(246,245,244,25);
            border-radius: 18px; padding: 10px 17px; font-weight: 500;
        }
        QPushButton:hover { background: rgba(232,179,189,35); border-color: rgba(232,179,189,100); }
        QPushButton:pressed { background: @ACCENT_CONTAINER; }
        QPushButton:focus { border: 1px solid @ACCENT; }
        QPushButton:disabled { color: @FAINT; background: rgba(246,245,244,7); border-color: rgba(246,245,244,10); }
        QPushButton[primary="true"] { background: @ACCENT; color: @INK; border: 1px solid transparent; }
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
        QSplitter::handle { background: rgba(232,179,189,25); width: 5px; border-radius: 2px; }
        QPlainTextEdit { background: @SURFACE_LOW; border: 1px solid @BORDER; border-radius: 14px; padding: 12px; selection-background-color: @ACCENT_CONTAINER; }
        QTextBrowser { background: transparent; border: 0; }
        QToolTip { background: @SURFACE_HIGH; color: @TEXT; border: 1px solid @BORDER; padding: 7px; }
        QMessageBox, QFileDialog, QDialog { background: @SURFACE; }
        QCheckBox { spacing: 12px; }
        QCheckBox::indicator { width: 20px; height: 20px; border: 1px solid @BORDER; border-radius: 7px; background: @SURFACE_LOW; }
        QCheckBox::indicator:checked { background: @ACCENT; border-color: @ACCENT; }
        QProgressBar { background: rgba(246,245,244,18); border: 0; border-radius: 4px; min-height: 7px; max-height: 7px; }
        QProgressBar::chunk { background: @ACCENT; border-radius: 4px; }
    """
    for name in ("TEXT", "MUTED", "FAINT", "INK", "ACCENT_CONTAINER", "ACCENT_HOVER",
                 "ACCENT", "SURFACE_HIGH", "SURFACE_LOW", "SURFACE", "BORDER"):
        sheet = sheet.replace("@" + name, globals()[name])
    app.setStyleSheet(sheet)


class GlowButton(QPushButton):
    """Short hover glow, shared with cards; no repeating idle animation."""
    def __init__(self, text):
        super().__init__(text.replace("&", "&&"))
        self._glow = 0.0
        self.animation = QPropertyAnimation(self, b"glow", self)
        self.animation.setDuration(MOTION_MS)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)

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
        if self._glow < .01 or not self.isEnabled():
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for inset, opacity in ((1, 100), (2, 35), (4, 12)):
            painter.setPen(QPen(alpha(ACCENT, opacity * self._glow), 1))
            painter.drawRoundedRect(QRectF(inset, inset, self.width()-2*inset, self.height()-2*inset), 18, 18)


def label(text: str, size=14, color=TEXT, weight=400, wrap=False) -> QLabel:
    widget = QLabel(text)
    font = QFont(FONT)
    font.setPixelSize(size)
    font.setWeight(QFont.Weight(weight))
    widget.setFont(font)
    widget.setStyleSheet(f"color: {color}; background: transparent;")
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


def meter(value, total=100):
    widget = QProgressBar()
    widget.setRange(0, max(1, total))
    widget.setValue(value)
    widget.setTextVisible(False)
    return widget


def column(widget: QWidget, margins=0, spacing=14) -> QVBoxLayout:
    layout = QVBoxLayout(widget)
    layout.setContentsMargins(margins, margins, margins, margins)
    layout.setSpacing(spacing)
    return layout


def scroll_page() -> tuple[QScrollArea, QWidget, QVBoxLayout]:
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    body = QWidget()
    layout = column(body, 4, 18)
    scroll.setWidget(body)
    return scroll, body, layout
