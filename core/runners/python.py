from pathlib import Path
from threading import Event
from config import RUN_TIMEOUT
from core.toolchains import python_command
from core.runners.process import execute


class PythonRunner:
    def run(self, source: str, directory: Path, stdin="", assertions="", cancel: Event | None = None):
        path = directory / "main.py"
        path.write_text(source, encoding="utf-8")
        if assertions:
            # A separate harness imports the learner file as a module. GUI lessons
            # guard their launch block, allowing pure logic to be checked headlessly.
            harness = directory / "checkpoint.py"
            harness.write_text(
                "import importlib.util\n"
                "spec = importlib.util.spec_from_file_location('learner', 'main.py')\n"
                "learner = importlib.util.module_from_spec(spec)\n"
                "spec.loader.exec_module(learner)\n" + assertions + "\n", encoding="utf-8")
            return execute([python_command(), "-I", "-B", str(harness)], directory, RUN_TIMEOUT, stdin, cancel)
        return execute([python_command(), "-I", "-B", str(path)], directory, RUN_TIMEOUT, stdin, cancel)
