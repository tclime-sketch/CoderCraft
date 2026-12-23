"""NASM x86-64 functions linked with a tiny C console/assertion harness.

No OS syscalls or entry-point emulation: Linux uses ELF64/SysV and Windows uses
COFF64/Win64. Learners implement int64_t solve(int64_t a, int64_t b).
"""
import os
import platform
import shutil
import sys
from pathlib import Path
from threading import Event

from config import COMPILE_TIMEOUT, RUN_TIMEOUT
from core.models import RunResult
from core.runners.process import execute

ABI_HEADER = """bits 64
default rel
%ifidn __OUTPUT_FORMAT__,win64
    %define ARG_A rcx
    %define ARG_B rdx
%else
    %define ARG_A rdi
    %define ARG_B rsi
%endif
"""

CALLER = r"""#include <assert.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
extern int64_t solve(int64_t a, int64_t b);
int main(void) {
    int64_t a = 0, b = 0;
    int count = scanf("%" SCNd64 " %" SCNd64, &a, &b);
    if (count != 2 && count != EOF) {
        fputs("Expected two signed integers.\n", stderr);
        return 2;
    }
    printf("%" PRId64 "\n", solve(a, b));
    return 0;
}
"""


def assembly_available():
    return bool(shutil.which("nasm") and shutil.which("gcc")
                and platform.machine().lower() in {"x86_64", "amd64"}
                and (sys.platform.startswith("linux") or os.name == "nt"))


class AssemblyRunner:
    def run(self, source: str, directory: Path, stdin="", assertions="",
            cancel: Event | None = None):
        if not (platform.machine().lower() in {"x86_64", "amd64"} and
                (sys.platform.startswith("linux") or os.name == "nt")):
            return RunResult("missing", tool="an x86-64 Linux or Windows host")
        nasm, gcc = shutil.which("nasm"), shutil.which("gcc")
        if not nasm or not gcc:
            return RunResult("missing", tool="NASM and 64-bit GCC (MinGW-w64 on Windows)")
        path, obj = directory / "main.asm", directory / "main.o"
        binary = directory / ("program.exe" if os.name == "nt" else "program")
        path.write_text(source, encoding="utf-8")
        # A separate C harness calls the actual exported machine-code function.
        caller = directory / "caller.c"
        caller.write_text(CALLER if not assertions else
                          "#include <assert.h>\n#include <stdint.h>\n#include <stdio.h>\n"
                          "extern int64_t solve(int64_t a, int64_t b);\n"
                          "int main(void) {\n" + assertions + "\nreturn 0;\n}\n",
                          encoding="utf-8")
        commands = [
            [nasm, "-f", "win64" if os.name == "nt" else "elf64", str(path), "-o", str(obj)],
            [gcc, "-m64", "-std=c17", str(caller), str(obj), "-o", str(binary)]
            + ([] if os.name == "nt" else ["-no-pie", "-Wl,-z,noexecstack"]),
        ]
        for command in commands:
            result = execute(command, directory, COMPILE_TIMEOUT, cancel=cancel)
            if result.status != "ok":
                if result.status == "error":
                    result.status = "compile_error"
                return result
        return execute([str(binary)], directory, RUN_TIMEOUT, stdin, cancel)
