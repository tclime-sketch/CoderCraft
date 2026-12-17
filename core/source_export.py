"""Export an exercise plus authored companion files without unsafe zip paths."""
from pathlib import PurePosixPath, Path
import zipfile
from config import SOURCE_LIMIT
from strings import tr


def safe_name(name):
    if not isinstance(name, str) or not name or any(char in name for char in "\\:\0"):
        return False
    path = PurePosixPath(name)
    return (not path.is_absolute() and not {".", ".."} & set(path.parts)
            and str(path) == name and name != "." and not name.endswith("/"))


def validate_bundle(exercise):
    files = exercise.get("companion_files", {})
    if not isinstance(files, dict) or len(files) > 10:
        raise ValueError(tr("invalid_bundle"))
    if files and "export_name" not in exercise:
        raise ValueError(tr("invalid_bundle"))
    source_name = exercise.get("export_name", "main.txt")
    if not safe_name(source_name) or source_name in files:
        raise ValueError(tr("invalid_bundle"))
    for name, content in files.items():
        if not safe_name(name) or not isinstance(content, str) or len(content.encode()) > SOURCE_LIMIT:
            raise ValueError(tr("invalid_bundle"))
    names = [source_name, *files]
    if any(a != b and b.startswith(a + "/") for a in names for b in names):
        raise ValueError(tr("invalid_bundle"))


def write_bundle(path: Path, exercise, source: str):
    validate_bundle(exercise)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(exercise["export_name"], source)
        for name, content in exercise.get("companion_files", {}).items():
            archive.writestr(name, content)
