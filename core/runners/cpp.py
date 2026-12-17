from core.runners.base import CompiledRunner


class CppRunner(CompiledRunner):
    language, suffix = "cpp", ".cpp"

    def command(self, tool, source, binary):
        return [tool, "-std=c++17", "-Wall", "-Wextra", "-fdiagnostics-color=never",
                str(source), "-o", str(binary)]
