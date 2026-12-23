"""JavaScript runtime behavior, export interoperability, and stable prestige gate."""
from dataclasses import replace
from pathlib import Path
import shutil
import subprocess
from threading import Event
import zipfile

import pytest
from PySide6.QtGui import QTextDocument
from PySide6.QtWidgets import QApplication

from config import PRESTIGE_COURSES, SYNTAX
from core.checker import check, run_example
from core.lesson_loader import discover
from core.progress_store import ProgressStore
from core.runners.javascript import JavaScriptRunner
from core.source_export import write_bundle
from core.weekly import _templates, varied_exercise
from ui.widgets.highlighter import Highlighter

COURSE = next(course for course in discover()[0] if course.id == "javascript")
node = pytest.mark.skipif(not shutil.which("node"), reason="Optional Node.js runtime absent")


def test_missing_node_has_actionable_guidance(monkeypatch, tmp_path):
    monkeypatch.setattr("core.runners.javascript.shutil.which", lambda _: None)
    result = JavaScriptRunner().run("console.log(1)", tmp_path)
    assert result.status == "missing" and "Node.js" in result.tool
    result = check("javascript", COURSE.lessons[0], COURSE.lessons[0].exercise["solution"])
    assert result.status == "missing"
    assert "Node.js 20" in result.message and "npm" in result.message


@node
def test_commonjs_in_a_path_with_spaces_and_module_package(tmp_path):
    directory = tmp_path / "folder with spaces"
    directory.mkdir()
    (tmp_path / "package.json").write_text('{"type":"module"}')
    result = JavaScriptRunner().run("console.log(require('node:path').basename('a.cjs'));",
                                    directory)
    assert result.status == "ok" and result.stdout == "a.cjs\n"


@node
@pytest.mark.parametrize("source", ["const x = ;", "throw new Error('test');",
                                   "Promise.reject(new Error('later'));"])
def test_errors_and_async_rejections_do_not_pass(source, tmp_path):
    result = JavaScriptRunner().run(source, tmp_path)
    assert result.status == "error" and result.stderr


@node
def test_function_assertions_verify_returns(tmp_path):
    source = "module.exports = {double: n => n * 2};"
    assert JavaScriptRunner().run(source, tmp_path,
                                 assertions="assert.equal(learner.double(4), 8);").status == "ok"
    assert JavaScriptRunner().run(source, tmp_path,
                                 assertions="assert.equal(learner.double(4), 9);").status == "error"


@node
def test_async_assertions_wait_and_reject_wrong_answers(tmp_path):
    source = "module.exports = {answer: async () => 6};"
    good = "assert.equal(await learner.answer(), 6);"
    bad = "assert.equal(await learner.answer(), 7);"
    assert JavaScriptRunner().run(source, tmp_path, assertions=good).status == "ok"
    assert JavaScriptRunner().run(source, tmp_path, assertions=bad).status == "error"


@node
def test_unresolved_promise_is_a_timeout_not_a_pass(tmp_path, monkeypatch):
    monkeypatch.setattr("core.runners.javascript.RUN_TIMEOUT", .25)
    result = JavaScriptRunner().run(
        "module.exports = {answer: () => new Promise(() => {})};", tmp_path,
        assertions="assert.equal(await learner.answer(), 1);")
    assert result.status == "timeout"


@node
def test_timeout_cancel_and_output_limit(tmp_path, monkeypatch):
    monkeypatch.setattr("core.runners.javascript.RUN_TIMEOUT", .25)
    assert JavaScriptRunner().run("while (true) {}", tmp_path).status == "timeout"
    cancel = Event()
    cancel.set()
    assert JavaScriptRunner().run("while (true) {}", tmp_path, cancel=cancel).status == "cancelled"
    assert JavaScriptRunner().run("console.log('x'.repeat(300000));", tmp_path).status == "output_limit"


@node
def test_host_node_options_are_not_executed(tmp_path, monkeypatch):
    preload = tmp_path / "preload.cjs"
    marker = tmp_path / "preloaded.txt"
    preload.write_text("require('node:fs').writeFileSync(" + repr(str(marker)) + ", 'bad');")
    monkeypatch.setenv("NODE_OPTIONS", f"--require={preload}")
    result = JavaScriptRunner().run("console.log('safe');", tmp_path)
    assert result.status == "ok" and result.stdout == "safe\n"
    assert not marker.exists()


@node
def test_stdin_unicode_and_commonjs_exports(tmp_path):
    result = JavaScriptRunner().run(
        "process.stdout.write(require('node:fs').readFileSync(0,'utf8'));",
        tmp_path, stdin="Olá, tortoise!\n")
    assert result.status == "ok" and result.stdout == "Olá, tortoise!\n"


@node
def test_capstone_export_is_independently_runnable(tmp_path):
    exercise = COURSE.lessons[-1].exercise
    archive_path = tmp_path / "project.zip"
    write_bundle(archive_path, exercise, exercise["solution"])
    with zipfile.ZipFile(archive_path) as archive:
        archive.extractall(tmp_path / "extracted")
    directory = tmp_path / "extracted"
    save = directory / "chosen path.json"
    first = subprocess.run([shutil.which("node"), "moon_tasks.cjs", str(save)],
                           cwd=directory, input="ADD Read\nDONE 1\nSAVE\nQUIT\nADD No\n",
                           text=True, capture_output=True, timeout=10)
    assert first.returncode == 0, first.stderr
    assert first.stdout == "Added 1\nCompleted.\nSaved.\n"
    second = subprocess.run([shutil.which("node"), "moon_tasks.cjs", str(save)],
                            cwd=directory, input="LOAD\nLIST\n", text=True,
                            capture_output=True, timeout=10)
    assert second.returncode == 0, second.stderr
    assert second.stdout == "Loaded.\n1. [x] Read\n"
    assert not (directory / "moon-tasks.json").exists()


@node
def test_unsafe_companion_path_rejected_before_execution(tmp_path):
    prototype = COURSE.lessons[-1]
    exercise = dict(prototype.exercise, companion_files={"../escape.cjs": "bad"})
    assert check("javascript", replace(prototype, exercise=exercise), exercise["solution"]).status == "error"


@node
def test_weekly_variations_use_compatible_javascript_contract():
    import random
    lesson, generator = _templates(COURSE)[0]
    for seed in range(5):
        exercise = varied_exercise(lesson, generator, random.Random(seed))
        varied = replace(lesson, exercise=exercise)
        assert check("javascript", varied, exercise["solution"]).passed


def test_extra_course_does_not_change_existing_prestige_requirements(tmp_path):
    courses = discover()[0]
    store = ProgressStore(tmp_path)
    for course in courses:
        if course.id in PRESTIGE_COURSES:
            for lesson in course.lessons:
                store.complete(course.id, lesson.id)
    store.sync_prestige(courses)
    assert store.prestige_state
    assert store.stars == set(PRESTIGE_COURSES)
    assert not store.completed("javascript")
    store.close()


def test_javascript_template_and_comment_highlighting():
    app = QApplication.instance() or QApplication([])
    document = QTextDocument()
    highlighter = Highlighter(document, "javascript")
    document.setPlainText("const text = `// not a comment\nstill string`;\n"
                          "/* comment\ncontinued */ const n = 1;\nconsole.log(n);")
    highlighter.rehighlight()
    assert document.firstBlock().userState() == 2
    assert document.findBlockByNumber(1).userState() == 0
    assert document.findBlockByNumber(2).userState() == 1
    assert document.findBlockByNumber(3).userState() == 0
    colors = {item.format.foreground().color().name()
              for item in document.firstBlock().layout().formats()}
    assert SYNTAX["keyword"] in colors and SYNTAX["string"] in colors
