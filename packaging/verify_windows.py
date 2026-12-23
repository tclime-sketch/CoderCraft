"""Verify an extracted portable Windows package in a path containing spaces."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def verify(package):
    root = Path(package).resolve()
    python = root / "runtime/python.exe"
    environment = {**os.environ, "CODERCRAFT_PYTHON": str(python),
                   "QT_QPA_PLATFORM": "offscreen", "PYTHONNOUSERSITE": "1"}
    for name in ("PYTHONHOME", "PYTHONPATH", "QT_PLUGIN_PATH", "QT_QPA_PLATFORM_PLUGIN_PATH"):
        environment.pop(name, None)
    with tempfile.TemporaryDirectory(prefix="codercraft-windows-") as directory:
        environment["XDG_DATA_HOME"] = directory
        code = """
import sys
sys.path.insert(0, sys.argv[1])
import shutil
import tkinter
preview = tkinter.Tk()
preview.withdraw()
preview.update_idletasks()
preview.destroy()
from pathlib import Path
from core.lesson_loader import discover
from core.checker import check, run_example
from core.runners.assembly import assembly_available
from config import PRESTIGE_COURSES
courses, errors = discover()
assert not errors, errors
assert {c.id for c in courses if c.installed} == set(PRESTIGE_COURSES) | {'javascript', 'assembly'}
assert sum(len(c.lessons) for c in courses) == 241
for course in courses:
    if course.language == 'assembly' and not assembly_available():
        print('Assembly content validated; execution skipped because optional NASM/GCC is absent.')
        continue
    if course.language == 'javascript' and not shutil.which('node'):
        print('JavaScript content validated; execution skipped because optional Node.js is absent.')
        continue
    if course.language not in {'python', 'html', 'css', 'javascript', 'assembly'}:
        continue  # Native exercise compilers remain optional, not bundled.
    for lesson in course.lessons:
        result = check(course.language, lesson, lesson.exercise['solution'])
        assert result.passed, (course.id, lesson.id, result)
        for example in lesson.examples:
            result = run_example(course.language, example['code'])
            assert result.status == 'example' and result.stdout.replace('\\r\\n', '\\n') == example['output'], (
                course.id, lesson.id, result)
print('Portable interpreter: Python/Tk, all 241 lessons, available runtime checks passed.')
"""
        subprocess.run([str(python), "-c", code, str(root / "app")],
                       env=environment, check=True, timeout=600)
        subprocess.run([str(root / "Codercraft.exe"), "--smoke-test"],
                       env=environment, check=True, timeout=60)


if __name__ == "__main__":
    verify(sys.argv[1])
