from pathlib import Path
from threading import Event
from config import COMPILE_TIMEOUT, RUN_TIMEOUT
from core.models import RunResult
from core.runners.process import execute
from core.toolchains import compiler


class CompiledRunner:
    language = ""
    suffix = ""

    def command(self, tool: str, source: Path, binary: Path) -> list[str]:
        raise NotImplementedError

    def run(self, source: str, directory: Path, stdin="", assertions="", cancel: Event | None = None):
        tool = compiler(self.language)
        if not tool:
            return RunResult("missing", tool={"c": "GCC", "cpp": "G++", "rust": "Rust"}[self.language])
        path, binary = directory / f"main{self.suffix}", directory / "program"
        path.write_text(source, encoding="utf-8")
        compile_path = path
        if assertions and self.language in {"c", "cpp"}:
            # Include the learner's translation unit in a trusted test harness.
            # Rename only main so helpers (even static ones) can be tested without
            # running an interactive loop. Both files stay in the temporary folder.
            compile_path = directory / f"checkpoint{self.suffix}"
            compile_path.write_text(
                '#include <assert.h>\n'
                '#define main codercraft_learner_main\n'
                f'#include "{path.name}"\n'
                '#undef main\n'
                'int main(void) {\n' + assertions + '\nreturn 0;\n}\n',
                encoding="utf-8")
        elif assertions and self.language == "rust":
            # Checks live in the same module as the included source, so private
            # helpers can be verified without changing their public API.
            compile_path = directory / "checkpoint.rs"
            compile_path.write_text(
                '#[allow(dead_code)] mod learner {\ninclude!("main.rs");\n'
                'pub fn checkpoints() {\n' + assertions +
                '\n}\n}\nfn main() { learner::checkpoints(); }\n', encoding="utf-8")
        built = execute(self.command(tool, compile_path, binary), directory, COMPILE_TIMEOUT, cancel=cancel)
        if built.status != "ok":
            if built.status == "error":
                built.status = "compile_error"
            return built
        return execute([str(binary)], directory, RUN_TIMEOUT, stdin, cancel)
