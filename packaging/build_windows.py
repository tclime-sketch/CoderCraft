#!/usr/bin/env python3
"""Build a Windows x64 portable ZIP on Windows, with real Python and Tcl/Tk.

Run using a normal 64-bit CPython installation (not the embeddable distribution).
Network access is only used to install the pinned app dependencies at build time.
"""
import hashlib
import os
from pathlib import Path
import runpy
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VERSION = runpy.run_path(str(ROOT / "config.py"))["VERSION"]


def build():
    if sys.platform != "win32" or struct.calcsize("P") != 8:
        raise SystemExit("Build on 64-bit Windows using 64-bit CPython 3.12.")
    base = Path(sys.base_prefix)
    if not (base / "pythonw.exe").is_file() or not (base / "tcl").is_dir():
        raise SystemExit("Use a full CPython installation with Tcl/Tk and pythonw.exe.")
    output = ROOT / "dist"
    output.mkdir(exist_ok=True)
    build_dir = ROOT / ".build"
    build_dir.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="windows build ", dir=build_dir) as temporary:
        package = Path(temporary) / f"Codercraft-{VERSION}"
        runtime = package / "runtime"
        shutil.copytree(base, runtime, ignore=shutil.ignore_patterns(
            "site-packages", "__pycache__", "Scripts", "Doc", "test", "*.pyc"))
        subprocess.run([sys.executable, "-m", "pip", "install", "--target",
                        str(runtime / "Lib/site-packages"), "-r",
                        str(ROOT / "requirements.txt")], check=True)
        app = package / "app"
        app.mkdir()
        for folder in ("core", "ui", "data", "assets"):
            shutil.copytree(ROOT / folder, app / folder,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        for name in ("main.py", "config.py", "strings.py"):
            shutil.copy2(ROOT / name, app / name)
        for name in ("README.md", "UPDATE_0.7.md", "THIRD_PARTY_NOTICES.md", "UI_REFRESH.md", "WALKTHROUGH.md"):
            shutil.copy2(ROOT / name, package / name)
        framework = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
        if not framework.is_file():
            raise SystemExit("The .NET Framework 4 C# compiler is required to build the launcher.")
        # Render the app's SVG to a PNG-backed multi-resolution Windows ICO.
        subprocess.run([sys.executable, str(ROOT / "packaging/render_icon.py"),
                        str(package / "codercraft.ico")], check=True)
        subprocess.run([str(framework), "/nologo", "/target:winexe", "/platform:x64",
                        "/reference:System.Windows.Forms.dll",
                        f"/win32icon:{package / 'codercraft.ico'}",
                        f"/out:{package / 'Codercraft.exe'}",
                        str(ROOT / "packaging/windows_launcher.cs")], check=True)
        # Use the actual relocated interpreter, not the build interpreter.
        subprocess.run([sys.executable, str(ROOT / "packaging/verify_windows.py"),
                        str(package)], check=True)
        archive = output / f"Codercraft-{VERSION}-windows-x86_64.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as destination:
            for path in sorted(package.rglob("*")):
                if path.is_file():
                    destination.write(path, path.relative_to(package.parent))
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix(".zip.sha256").write_text(f"{digest}  {archive.name}\n")
    print(f"Built and verified {archive}")


if __name__ == "__main__":
    build()
