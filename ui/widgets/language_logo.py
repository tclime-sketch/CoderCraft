"""Local language logos with accessible names and custom-course fallbacks."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from config import ASSETS, ACCENT, SURFACE_HIGH, SURFACE_LIGHT
from ui.theme import label
from ui.appearance import set_style


def language_logo(course, size=46):
    badge = label("", 16, ACCENT, 500)
    badge.setFixedSize(size, size)
    badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
    badge.setAccessibleName(course.title)
    badge.setToolTip(course.title)
    background = SURFACE_LIGHT if course.language == "rust" else SURFACE_HIGH
    set_style(badge,
        f"color: {ACCENT}; background: {background}; border-radius: 12px;")
    # Only canonical names may select an asset; custom course IDs are not paths.
    if course.language in {"python", "c", "cpp", "csharp", "rust", "html", "css", "javascript", "assembly"}:
        icon = QIcon(str(ASSETS / "languages" / f"{course.language}.svg"))
        pixmap = icon.pixmap(size - 10, size - 10)
        if not pixmap.isNull():
            badge.setPixmap(pixmap)
            return badge
    badge.setText(course.symbol)
    return badge
