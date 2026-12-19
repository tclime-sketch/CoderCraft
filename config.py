"""Small, explicit defaults. Paths are relative to the app, never its launch directory."""
import os
from pathlib import Path

APP_NAME = "Codercraft"
VERSION = "0.6.0"
ROOT = Path(__file__).resolve().parent
LESSONS = ROOT / "data" / "lessons"
ASSETS = ROOT / "assets"
RUN_TIMEOUT = 10.0
COMPILE_TIMEOUT = 45.0
OUTPUT_LIMIT = 256 * 1024
SOURCE_LIMIT = 512 * 1024
# DarkShadowShell's theme is wallpaper-derived, not one universal palette.
# These roles use the rose seed from the supplied screenshot, with the shell's
# neutral surfaces, 26px glass cards, 10%-white edges and Material tonal accents.
BG = "#0e0b14"
BG_DEEP = "#080610"
SURFACE = "#211d24"
SURFACE_HIGH = "#393139"
SURFACE_LOW = "#17131c"
SURFACE_LIGHT = "#e8dfe0"
TEXT = "#f6f5f4"                 # WPal.qml's dark-widget foreground
MUTED = "#c8c0c6"
FAINT = "#92868f"
INK = "#2c2026"
ACCENT = "#e8b3bd"
ACCENT_HOVER = "#f1cbd2"
ACCENT_CONTAINER = "#5b3e4a"
BORDER = "#51434e"
MOON_LIGHT = "#f6eeef"
MOON_MID = "#d8c6ce"
MOON_DARK = "#a68d9c"
CARD_RADIUS = 26
MOTION_MS = 240
PRESTIGE_COURSES = ("python", "c", "cpp", "csharp", "rust", "html", "css")
SYNTAX = {
    "keyword": "#e8b3bd", "string": "#d8d1c9", "number": "#d8b8cd",
    "comment": "#92868f", "call": "#d3c7e4", "tag": "#e8b3bd", "attr": "#d8d1c9",
}


def data_dir() -> Path:
    default = (Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData/Local")))
               if os.name == "nt" else Path.home() / ".local/share")
    base = Path(os.environ.get("XDG_DATA_HOME", str(default)))
    # XDG specifies absolute paths; ignore an invalid relative override.
    if not base.is_absolute():
        base = default
    directory = base / APP_NAME
    # Compatibility only: move the complete previous data directory, including
    # SQLite journals and custom courses. Never merge or overwrite newer data.
    candidates = [base / "Luar"]
    if os.name == "nt" and "XDG_DATA_HOME" not in os.environ:
        # Older source versions used Unix-style paths even on Windows.
        candidates.extend((Path.home() / ".local/share/Codercraft",
                           Path.home() / ".local/share/Luar"))
    for legacy in candidates:
        if legacy.is_dir() and not directory.exists():
            directory.parent.mkdir(parents=True, exist_ok=True)
            legacy.rename(directory)
            break
    return directory
