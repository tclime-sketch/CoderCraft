from core.runners.base import CompiledRunner


class CRunner(CompiledRunner):
    language, suffix = "c", ".c"

    def command(self, tool, source, binary):
        return [tool, "-std=c17", "-Wall", "-Wextra", "-fdiagnostics-color=never",
                str(source), "-o", str(binary), "-lm"]
