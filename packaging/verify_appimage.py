#!/usr/bin/env python3
"""Verify the shipped runtime, not the developer environment.

Extracts into an automatically cleaned temporary folder and executes installed
course solutions and annotated examples using the image's interpreter and any
available optional host toolchains.
Only the desktop smoke test uses Qt's offscreen backend.
"""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile


def verify(image: Path):
    with tempfile.TemporaryDirectory(prefix="codercraft-release-") as directory:
        temporary = Path(directory)
        subprocess.run([str(image.resolve()), "--appimage-extract"], cwd=temporary,
                       stdout=subprocess.DEVNULL, check=True)
        appdir = temporary / "squashfs-root"
        interpreter = appdir / "usr/python/bin/python3"
        application = appdir / "usr/share/codercraft"
        code = """
import sys
import shutil
sys.path.insert(0, sys.argv[1])
from core.lesson_loader import discover
from core.checker import check, run_example
from core.toolchains import compiler, mono_tools
from core.runners.assembly import assembly_available
from config import PRESTIGE_COURSES
courses, errors = discover()
assert not errors, errors
assert {course.id for course in courses if course.installed} == set(PRESTIGE_COURSES) | {'javascript', 'assembly'}
assert sum(len(course.lessons) for course in courses) == 241
def available(language):
    if language == 'assembly':
        return assembly_available()
    if language == 'javascript':
        return bool(shutil.which('node'))
    if language in {'c','cpp','rust'}:
        return bool(compiler(language))
    if language == 'csharp':
        return bool(shutil.which('dotnet') or mono_tools())
    return True
for course in (course for course in courses if course.installed):
    assert len(course.levels) == 6 and len(course.lessons) >= 24
    if not available(course.language):
        print(f'{course.title} content validated; execution skipped because optional compiler is absent.')
        continue
    count = 0
    for lesson in course.lessons:
        result = check(course.language, lesson, lesson.exercise['solution'])
        assert result.passed, (course.id, lesson.id, result)
        for example in lesson.examples:
            result = run_example(course.language, example['code'])
            assert result.status == 'example' and result.stdout == example['output'], (course.id, lesson.id, result)
            count += 1
    print(f'Packaged {course.title}: {len(course.lessons)} solutions and {count} examples passed.')
from dataclasses import replace
from pathlib import Path
import sqlite3
from core.progress_store import ProgressStore
from core.weekly import ensure_weekly, challenge_lesson
from config import PRESTIGE_COURSES
state = Path('endgame-fixture')
state.mkdir()
with sqlite3.connect(state/'progress.sqlite3') as db:
    db.executescript('''
        CREATE TABLE lessons(course TEXT,lesson TEXT,completed TEXT,xp INTEGER,draft TEXT,hints INTEGER,
                             PRIMARY KEY(course,lesson));
        CREATE TABLE activity(day TEXT PRIMARY KEY);
        CREATE TABLE settings(key TEXT PRIMARY KEY,value TEXT NOT NULL);
        INSERT INTO lessons VALUES('python','hello','2026-12-15',25,'legacy draft',2);
        PRAGMA user_version=1;
    ''')
store = ProgressStore(state)
assert store.xp == 25 and store.draft('python','hello') == ('legacy draft',2)
installed = [course for course in courses if course.id in {'python','c'}]
for course in installed:
    for lesson in course.lessons:
        store.complete(course.id, lesson.id)
store.sync_prestige(installed)
assert store.prestige_state is None, 'Two courses must never unlock seven-course prestige'
prototype = installed[0]
fixtures = courses
for course in fixtures:
    for lesson in course.lessons:
        store.complete(course.id, lesson.id)
store.sync_prestige(fixtures)
assert len(store.stars) == 7 and store.prestige_state
run = store.start_mastery(prototype, prototype.lessons[0], now=1000)
assert store.finish_mastery(run['id'], fixtures, now=1002)['xp'] == 75
assert store.finish_mastery(run['id'], fixtures, now=1003)['xp'] == 0
challenge = ensure_weekly(store, fixtures)
assert challenge == ensure_weekly(store, fixtures)
if available(challenge['payload']['language']):
    lesson = challenge_lesson(challenge)
    assert check(challenge['payload']['language'], lesson, lesson.exercise['solution']).passed
assert store.finish_weekly(challenge['week']) == 250
assert store.finish_weekly(challenge['week']) == 0
assert store.draft('python','hello') == ('legacy draft',2)
store.close()
print('Packaged endgame QA fixture: legacy migration, seven-course gate, Mastery and weekly rewards passed.')
"""
        subprocess.run([str(interpreter), "-I", "-c", code, str(application)],
                       cwd=temporary, check=True)
        env = {**os.environ, "QT_QPA_PLATFORM": "offscreen",
               "XDG_DATA_HOME": str(temporary / "data")}
        screenshot = temporary / "home.png"
        subprocess.run([str(appdir / "AppRun"), "--smoke-test", "--screenshot", str(screenshot)],
                       cwd=temporary, env=env, check=True)
        assert screenshot.stat().st_size > 10000
        print("Packaged desktop: rendered successfully.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("appimage", type=Path)
    verify(parser.parse_args().appimage)
