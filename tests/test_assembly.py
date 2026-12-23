"""NASM native behavior, platform formats, failure handling and portable exports."""
from dataclasses import replace
import os
from pathlib import Path
import random
import shutil
import subprocess
from threading import Event
from types import SimpleNamespace
import zipfile

import pytest
from PySide6.QtGui import QTextDocument
from PySide6.QtWidgets import QApplication

from core.checker import check, run_example
from core.lesson_loader import discover
from core.models import RunResult
from core.runners.assembly import ABI_HEADER, AssemblyRunner, assembly_available
from core.source_export import write_bundle
from core.weekly import _templates, varied_exercise
from ui.widgets.highlighter import Highlighter

COURSE = next(course for course in discover()[0] if course.id == "assembly")
native = pytest.mark.skipif(not assembly_available(), reason="Optional x86-64 NASM/GCC absent")


def asm(body):
    return ABI_HEADER + "global solve\nsection .text\nsolve:\n" + body + "\n"


def test_missing_tools_show_guidance(tmp_path, monkeypatch):
    monkeypatch.setattr("core.runners.assembly.shutil.which", lambda _: None)
    result = check("assembly", COURSE.lessons[0], COURSE.lessons[0].exercise["solution"])
    assert result.status == "missing"
    assert "NASM" in result.message and "MinGW" in result.message


def test_unsupported_host_does_not_execute_native_code(tmp_path, monkeypatch):
    monkeypatch.setattr("core.runners.assembly.platform.machine", lambda: "aarch64")
    assert not assembly_available()
    result = AssemblyRunner().run(asm("mov rax, 1\nret"), tmp_path)
    assert result.status == "missing" and "x86-64" in result.tool


@pytest.mark.parametrize("windows", [False, True])
def test_platform_specific_object_format_and_linker_flags(tmp_path, monkeypatch, windows):
    import core.runners.assembly as module
    calls = []
    monkeypatch.setattr(module, "os", SimpleNamespace(name="nt" if windows else "posix"))
    monkeypatch.setattr(module.platform, "machine", lambda: "AMD64")
    monkeypatch.setattr(module, "sys", SimpleNamespace(platform="win32" if windows else "linux"))
    monkeypatch.setattr(module.shutil, "which", lambda name: name)
    def execute(command, *args, **kwargs):
        calls.append(command)
        return RunResult("ok")
    monkeypatch.setattr(module, "execute", execute)
    assert module.AssemblyRunner().run(asm("mov rax, 1\nret"), tmp_path).status == "ok"
    assert calls[0][1:3] == ["-f", "win64" if windows else "elf64"]
    assert ("-no-pie" in calls[1]) is not windows
    assert calls[2][0].endswith("program.exe" if windows else "program")


@native
def test_signed_arguments_and_division_really_execute(tmp_path):
    lesson = next(item for item in COURSE.lessons if item.id == "division")
    result = AssemblyRunner().run(lesson.exercise["solution"], tmp_path, stdin="-10 3\n")
    assert result.status == "ok" and result.stdout.replace("\r\n", "\n") == "-3\n"
    result = AssemblyRunner().run(lesson.exercise["solution"], tmp_path,
                                 assertions="assert(solve(10, 3) == 4);")
    assert result.status == "error"


@native
def test_invalid_assembly_and_missing_symbol_are_compile_errors(tmp_path):
    assert AssemblyRunner().run("not_a_real_instruction", tmp_path).status == "compile_error"
    assert AssemblyRunner().run("bits 64\nsection .text\nret", tmp_path).status == "compile_error"


@native
def test_hang_and_cancel_are_bounded(tmp_path, monkeypatch):
    monkeypatch.setattr("core.runners.assembly.RUN_TIMEOUT", .2)
    source = asm(".again:\njmp .again")
    assert AssemblyRunner().run(source, tmp_path).status == "timeout"
    cancel = Event()
    cancel.set()
    assert AssemblyRunner().run(source, tmp_path, cancel=cancel).status == "cancelled"


@native
def test_exported_project_links_and_runs_from_path_with_spaces(tmp_path):
    exercise = COURSE.lessons[-1].exercise
    archive_path = tmp_path / "budget.zip"
    write_bundle(archive_path, exercise, exercise["solution"])
    directory = tmp_path / "export with spaces"
    with zipfile.ZipFile(archive_path) as archive:
        archive.extractall(directory)
    windows = os.name == "nt"
    subprocess.run([shutil.which("nasm"), "-f", "win64" if windows else "elf64",
                    "main.asm", "-o", "main.o"], cwd=directory, check=True, timeout=30)
    binary = directory / ("budget.exe" if windows else "budget")
    subprocess.run([shutil.which("gcc"), "-m64", "caller.c", "main.o", "-o", str(binary)]
                   + ([] if windows else ["-no-pie", "-Wl,-z,noexecstack"]),
                   cwd=directory, check=True, timeout=30)
    for text, expected in [("50 20\n", "29\n"), ("1200 20\n", "979\n"), ("0 0\n", "-1\n")]:
        result = subprocess.run([str(binary)], cwd=directory, input=text,
                                text=True, capture_output=True, timeout=5)
        assert result.returncode == 0, result.stderr
        assert result.stdout == expected


@native
def test_weekly_assembly_template_matches_reference():
    lesson, generator = _templates(COURSE)[0]
    for seed in range(3):
        exercise = varied_exercise(lesson, generator, random.Random(seed))
        assert check("assembly", replace(lesson, exercise=exercise), exercise["solution"]).passed


@pytest.mark.skipif(not shutil.which("nasm"), reason="NASM absent")
def test_all_reference_sources_assemble_as_win64_even_on_linux(tmp_path):
    for index, lesson in enumerate(COURSE.lessons):
        texts = [lesson.exercise["solution"], *(example["code"] for example in lesson.examples)]
        for variant, text in enumerate(texts):
            source = tmp_path / f"{index}-{variant}.asm"
            source.write_text(text, encoding="utf-8")
            result = subprocess.run([shutil.which("nasm"), "-f", "win64", str(source),
                                     "-o", str(source.with_suffix(".obj"))],
                                    text=True, capture_output=True, timeout=30)
            assert result.returncode == 0, (lesson.id, result.stderr)


def test_assembly_highlighter_keeps_semicolon_inside_string():
    app = QApplication.instance() or QApplication([])
    document = QTextDocument()
    highlighter = Highlighter(document, "assembly")
    document.setPlainText('mov rax, 42 ; comment\nlabel: db "not;a;comment"')
    highlighter.rehighlight()
    assert len(document.firstBlock().layout().formats()) >= 3
