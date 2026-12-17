from core.runners.base import CompiledRunner


class RustRunner(CompiledRunner):
    language, suffix = "rust", ".rs"

    def command(self, tool, source, binary):
        return [tool, "--edition=2021", "--color=never", str(source), "-o", str(binary)]
