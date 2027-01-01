"""Semantic color resolution; switching themes never rebuilds an active page.

Config's original dark colors remain stable tokens for existing UI callers.
Resolve them at paint/style time instead of mutating imported module globals.
"""
import re
from PySide6.QtWidgets import QApplication
import config

LIGHT = {
    "BG": "#f8f3f7", "BG_DEEP": "#ede6ef",
    "SURFACE": "#fcf8fb", "SURFACE_HIGH": "#eee5ee",
    "SURFACE_LOW": "#ffffff", "SURFACE_LIGHT": "#f3dfe7",
    "TEXT": "#302733", "MUTED": "#65596b", "FAINT": "#786a7d",
    "INK": "#2c2026", "ACCENT": "#85405d", "ACCENT_HOVER": "#9b5271",
    "ACCENT_CONTAINER": "#efdae4", "BORDER": "#cdbfce",
    "MOON_LIGHT": "#fff9ec", "MOON_MID": "#dfc8b3", "MOON_DARK": "#ae8e88",
}
LIGHT_SYNTAX = {
    "keyword": "#86405e", "string": "#326a51", "number": "#855c26",
    "comment": "#74677e", "call": "#65428e", "tag": "#86405e", "attr": "#485c86",
}
_LIGHT_COLORS = {getattr(config, role): value for role, value in LIGHT.items()}
_LIGHT_COLORS.update({"#a9d8bd": "#286647", "#edc58e": "#85561b"})


def is_light():
    app = QApplication.instance()
    return bool(app and app.property("colorMode") == "light")


def color(token):
    return _LIGHT_COLORS.get(token.lower(), token) if is_light() else token


def syntax_colors():
    return LIGHT_SYNTAX if is_light() else config.SYNTAX


def themed_css(template):
    return re.sub(r"#[a-fA-F0-9]{6}\b", lambda match: color(match.group()), template)


def set_style(widget, template):
    """Keep the unresolved template so existing widgets can be restyled in place."""
    widget.setProperty("themeStyle", template)
    widget.setStyleSheet(themed_css(template))
