"""Local CommonJS execution with Node.js; no npm installs or browser execution."""
import shutil
from threading import Event
from pathlib import Path

from config import RUN_TIMEOUT
from core.models import RunResult
from core.runners.process import execute


class JavaScriptRunner:
    def run(self, source: str, directory: Path, stdin="", assertions="",
            cancel: Event | None = None):
        tool = shutil.which("node")
        if not tool:
            return RunResult("missing", tool="Node.js (node)")
        # .cjs has unambiguous CommonJS semantics, independent of package.json.
        path = directory / "main.cjs"
        path.write_text(source, encoding="utf-8")
        if assertions:
            path = directory / "checkpoint.cjs"
            path.write_text(
                "'use strict';\n"
                "const assert = require('node:assert/strict');\n"
                "const learner = require('./main.cjs');\n"
                # Pending promises do not keep Node alive by themselves. Keep
                # the checkpoint alive until its awaited assertions settle so
                # an unfinished promise times out rather than falsely passing.
                "const keepAlive = setInterval(() => {}, 1000);\n"
                "(async () => {\n" + assertions + "\n})().then(\n"
                "  () => clearInterval(keepAlive),\n"
                "  error => { console.error(error); process.exitCode = 1; clearInterval(keepAlive); }\n"
                ");\n", encoding="utf-8")
        return execute([tool, "--unhandled-rejections=strict", str(path)],
                       directory, RUN_TIMEOUT, stdin, cancel,
                       extra_env={"NODE_OPTIONS": "", "NODE_PATH": "",
                                  "FORCE_COLOR": "0", "NO_COLOR": "1"})
