"""Bounded subprocess execution without communicate()'s unbounded output buffering.

Reader threads drain both pipes to avoid deadlocks; only the first OUTPUT_LIMIT bytes
are kept. The worker waits on events, not a GUI timer. POSIX sessions / Windows
taskkill ensure timeouts stop child processes too. This is NOT a security sandbox.
"""
import os
import signal
import subprocess
import threading
import time
from pathlib import Path
from config import OUTPUT_LIMIT
from core.models import RunResult


def kill_tree(process: subprocess.Popen):
    if os.name == "posix":
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    else:
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                       capture_output=True, timeout=5, creationflags=subprocess.CREATE_NO_WINDOW)


def execute(command: list[str], cwd: Path, timeout: float,
            stdin: str = "", cancel: threading.Event | None = None,
            extra_env: dict | None = None) -> RunResult:
    env = os.environ.copy()
    # Host compilers must not see the AppImage's Qt/ELF search paths.
    for name in ("PYTHONPATH", "PYTHONHOME", "LD_LIBRARY_PATH", "QT_PLUGIN_PATH", "QT_QPA_PLATFORM_PLUGIN_PATH"):
        env.pop(name, None)
    env.update({"PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1",
                "DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_SKIP_FIRST_TIME_EXPERIENCE": "1",
                "DOTNET_NOLOGO": "1", "DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE": "true",
                "NUGET_XMLDOC_MODE": "skip"})
    env.update(extra_env or {})
    options = {"start_new_session": True} if os.name == "posix" else {
        "creationflags": subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW}
    try:
        process = subprocess.Popen(command, cwd=cwd, env=env, stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, **options)
    except OSError as error:
        return RunResult("error", stderr=str(error), returncode=1)
    streams = [bytearray(), bytearray()]
    overflow = threading.Event()
    total, lock = [0], threading.Lock()

    def drain(pipe, index):
        try:
            while chunk := pipe.read(4096):
                with lock:
                    room = max(0, OUTPUT_LIMIT - total[0])
                    streams[index].extend(chunk[:room])
                    total[0] += len(chunk)
                    if total[0] > OUTPUT_LIMIT:
                        overflow.set()
        except (OSError, ValueError):
            pass
        finally:
            pipe.close()

    def feed():
        try:
            process.stdin.write(stdin.encode("utf-8"))
            process.stdin.flush()
        except (BrokenPipeError, OSError):
            pass
        finally:
            process.stdin.close()

    threads = [threading.Thread(target=drain, args=(process.stdout, 0), daemon=True),
               threading.Thread(target=drain, args=(process.stderr, 1), daemon=True),
               threading.Thread(target=feed, daemon=True)]
    for thread in threads:
        thread.start()
    deadline, status = time.monotonic() + timeout, "ok"
    try:
        while process.poll() is None:
            if cancel and cancel.is_set():
                status = "cancelled"
                break
            if overflow.is_set():
                status = "output_limit"
                break
            if time.monotonic() >= deadline:
                status = "timeout"
                break
            try:
                process.wait(timeout=0.04)
            except subprocess.TimeoutExpired:
                pass
    finally:
        # Also remove children left behind by a parent that already exited.
        if os.name == "posix" or process.poll() is None:
            kill_tree(process)
        process.wait(timeout=5)
        for thread in threads:
            thread.join(timeout=1)
    if overflow.is_set() and status == "ok":
        status = "output_limit"
    out, err = (bytes(b).decode("utf-8", errors="replace") for b in streams)
    if status == "ok" and process.returncode:
        status = "error"
    return RunResult(status, out, err, process.returncode)
