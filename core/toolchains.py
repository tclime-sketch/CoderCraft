import os
import shutil
import sys


def python_command() -> str:
    # The AppImage uses an actual relocatable interpreter, not a frozen executable.
    return os.environ.get("CODERCRAFT_PYTHON", sys.executable)


def compiler(language: str) -> str | None:
    return shutil.which({"c": "gcc", "cpp": "g++", "rust": "rustc"}[language])


def mono_tools() -> tuple[str, str] | None:
    mcs, mono = shutil.which("mcs"), shutil.which("mono")
    return (mcs, mono) if mcs and mono else None
