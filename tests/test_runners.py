import json
import os
from pathlib import Path
import shutil
import threading
import time
import pytest
from core.runners import runner_for
from core.runners.process import execute
from core.toolchains import python_command


def test_timeout(tmp_path):
    start = time.monotonic()
    result = execute([python_command(), "-c", "while True: pass"], tmp_path, .25)
    assert result.status == "timeout"
    assert time.monotonic() - start < 3


def test_cancel(tmp_path):
    event = threading.Event()
    event.set()
    result = execute([python_command(), "-c", "while True: pass"], tmp_path, 10, cancel=event)
    assert result.status == "cancelled"


def test_output_flood_is_bounded(tmp_path):
    result = execute([python_command(), "-c", "while True: print('x'*8192)"], tmp_path, 3)
    assert result.status == "output_limit"
    assert len(result.stdout.encode()) <= 256 * 1024


def test_stdin(tmp_path):
    result = runner_for("python").run("print(input().upper())", tmp_path, stdin="moon\n")
    assert result.status == "ok" and result.stdout == "MOON\n"


def test_python_assertion_harness(tmp_path):
    result = runner_for("python").run("def double(x): return x*2", tmp_path,
                                      assertions="assert learner.double(4) == 8")
    assert result.status == "ok"


@pytest.mark.parametrize("language,tool,source", [
    ("c", "gcc", '#include <stdio.h>\nint main(void){puts("moon"); return 0;}'),
    ("cpp", "g++", '#include <iostream>\nint main(){std::cout << "moon\\n";}'),
    ("rust", "rustc", 'fn main(){println!("moon");}'),
])
def test_installed_compilers(language, tool, source, tmp_path):
    if not shutil.which(tool):
        pytest.skip(f"{tool} not installed")
    result = runner_for(language).run(source, tmp_path)
    assert result.status == "ok", result
    assert result.stdout == "moon\n"


@pytest.mark.parametrize("language", ["c", "cpp", "rust", "csharp"])
def test_missing_toolchain_is_a_result_not_an_exception(language, monkeypatch, tmp_path):
    monkeypatch.setattr(shutil, "which", lambda _: None)
    result = runner_for(language).run("anything", tmp_path)
    assert result.status == "missing" and result.tool


def test_compile_failure(tmp_path):
    if not shutil.which("gcc"):
        pytest.skip("gcc not installed")
    result = runner_for("c").run("not C", tmp_path)
    assert result.status == "compile_error" and result.stderr


def test_python_traceback(tmp_path):
    result = runner_for("python").run("print(misspelled_name)", tmp_path)
    assert result.status == "error"
    assert "NameError" in result.stderr


def test_markup_does_not_execute(tmp_path):
    for language in ("html", "css"):
        result = runner_for(language).run("raise Exception('never execute')", tmp_path)
        assert result.status == "ok"


@pytest.mark.skipif(os.name != "posix", reason="POSIX process groups")
def test_timeout_stops_a_child_process(tmp_path):
    code = "import subprocess,sys,time,pathlib\np=subprocess.Popen([sys.executable,'-c','import time; time.sleep(60)'])\npathlib.Path('child.pid').write_text(str(p.pid))\ntime.sleep(60)"
    result = execute([python_command(), "-c", code], tmp_path, .5)
    assert result.status == "timeout"
    pid = int((tmp_path / "child.pid").read_text())
    # A terminated process may briefly remain a zombie until init reaps it.
    stat = Path(f"/proc/{pid}/stat")
    assert not stat.exists() or stat.read_text().split()[2] == "Z"
