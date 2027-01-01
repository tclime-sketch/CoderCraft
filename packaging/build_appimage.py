#!/usr/bin/env python3
"""Reproducible inputs for an x86_64 AppImage. Network is used ONLY at build time.

A genuine standalone CPython distribution keeps Python exercise execution working
inside an AppImage and includes Tcl/Tk for the GUI capstone. No host Python needed.
"""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import urllib.request
import zipfile
import runpy

ROOT = Path(__file__).resolve().parents[1]
VERSION = runpy.run_path(str(ROOT / "config.py"))["VERSION"]
BUILD = ROOT / ".build"
APPDIR = BUILD / "Codercraft.AppDir"
PYTHON_URL = "https://github.com/astral-sh/python-build-standalone/releases/download/20261215/cpython-3.12.16%2B20261215-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz"
PYTHON_SHA = "482ab7e324d42b0701f9ae88a8a86e9591b84a9a89d69e91d760796474609aad"
TOOL_URL = "https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage"
TOOL_SHA = "e8c1169c4af66c3184d7ee110713d4be04befe671fa358e2c1591ee840553b03"
RUNTIME_URL = "https://github.com/AppImage/type2-runtime/releases/download/continuous/runtime-x86_64"
RUNTIME_SHA = "617aa77314d57c8b8e4fae9c3f0b35af7b30d5529cb69e98f64f92510ed98a46"


def source_archive():
    output = ROOT / "dist" / f"Codercraft-{VERSION}-source.zip"
    output.parent.mkdir(exist_ok=True)
    folders = ("core", "ui", "data", "assets", "tests", "packaging", ".github")
    files = [ROOT / name for name in (
        "main.py", "config.py", "strings.py", "requirements.txt", "requirements-dev.txt",
        "README.md", "UPDATE_0.3.md", "UPDATE_0.4.md", "UPDATE_0.5.md", "UPDATE_0.6.md", "UPDATE_0.7.md",
        "THIRD_PARTY_NOTICES.md", "UI_REFRESH.md", "WALKTHROUGH.md", ".gitignore")]
    for folder in folders:
        files.extend(p for p in (ROOT / folder).rglob("*")
                     if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(files):
            archive.write(path, "Codercraft/" + str(path.relative_to(ROOT)))
    return output


def update_archives():
    """Full-file delivery groups, not diffs or partial runnable applications."""
    groups = {
        "1-colors-and-theme": [
            "config.py", "ui/theme.py", "ui/widgets/card.py", "ui/widgets/background.py",
            "ui/widgets/moon.py", "ui/widgets/sidebar.py", "ui/widgets/editor.py",
            "ui/widgets/highlighter.py", "ui/widgets/feedback.py", "ui/celebration.py", "assets/codercraft.svg"],
        "2-home-course-levels": [
            "ui/home.py", "ui/learn.py", "ui/level.py", "ui/lesson.py", "ui/main_window.py",
            "core/learning_path.py", "strings.py", "tests/test_learning_path.py", "tests/test_ui.py"],
        "3-prestige-and-xp": [
            "core/progress_store.py", "core/prestige.py", "core/checker.py", "ui/exercise.py",
            "ui/progress.py", "ui/widgets/constellation.py", "tests/test_prestige.py"],
        "4-weekly-challenges": [
            "core/weekly.py", "data/lessons/python/weekly.json", "data/lessons/c/weekly.json",
            "tests/test_weekly.py", "packaging/build_appimage.py", "packaging/verify_appimage.py",
            "packaging/codercraft.appdata.xml", "README.md"],
    }
    for group, files in groups.items():
        path = ROOT / "dist" / f"Codercraft-{VERSION}-part-{group}.zip"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
            for name in files + ["UPDATE_0.3.md"]:
                archive.write(ROOT/name, "Codercraft/"+name)


def curriculum_archive():
    """Portable data catalogs; updated engine comes from the full source/image."""
    output = ROOT / "dist" / f"Codercraft-{VERSION}-nine-course-curricula.zip"
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted((ROOT / "data/lessons").rglob("*.json")):
            archive.write(path, "Codercraft/" + str(path.relative_to(ROOT)))
        archive.write(ROOT/"UPDATE_0.7.md", "Codercraft/UPDATE_0.7.md")


def download(url, destination, digest):
    if not destination.exists() or hashlib.sha256(destination.read_bytes()).hexdigest() != digest:
        print(f"Downloading {destination.name}", flush=True)
        with urllib.request.urlopen(url, timeout=120) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise RuntimeError(f"Checksum mismatch: {url}. Refusing to run an unverified build tool.")
        destination.write_bytes(data)


def prepare():
    BUILD.mkdir(exist_ok=True)
    archive = BUILD / "python.tar.gz"
    download(PYTHON_URL, archive, PYTHON_SHA)
    interpreter = APPDIR / "usr" / "python" / "bin" / "python3"
    if not interpreter.exists():
        (APPDIR / "usr").mkdir(parents=True, exist_ok=True)
        with tarfile.open(archive) as tar:
            tar.extractall(APPDIR / "usr", filter="data")
    subprocess.run([str(interpreter), "-m", "pip", "install", "-r", str(ROOT / "requirements-dev.txt")],
                   check=True)
    return interpreter


def build():
    interpreter = prepare()
    app = APPDIR / "usr" / "share" / "codercraft"
    app.mkdir(parents=True, exist_ok=True)
    for folder in ("core", "ui", "data", "assets"):
        shutil.copytree(ROOT / folder, app / folder, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for name in ("main.py", "config.py", "strings.py", "README.md", "UPDATE_0.3.md", "UPDATE_0.4.md", "UPDATE_0.5.md", "UPDATE_0.6.md", "UPDATE_0.7.md", "THIRD_PARTY_NOTICES.md", "UI_REFRESH.md", "WALKTHROUGH.md"):
        shutil.copy2(ROOT / name, app / name)
    for name in ("AppRun", "codercraft.desktop"):
        shutil.copy2(ROOT / "packaging" / name, APPDIR / name)
    (APPDIR / "AppRun").chmod(0o755)
    shutil.copy2(ROOT / "assets" / "codercraft.svg", APPDIR / "codercraft.svg")
    # AppImage thumbnailers need PNG even though the app itself uses vector art.
    subprocess.run([str(interpreter), "-c",
        "import sys; from PySide6.QtGui import QGuiApplication,QImage,QPainter; "
        "from PySide6.QtSvg import QSvgRenderer; "
        "app=QGuiApplication([]); image=QImage(256,256,QImage.Format.Format_ARGB32); "
        "image.fill(0); p=QPainter(image); QSvgRenderer(sys.argv[1]).render(p); "
        "p.end(); image.save(sys.argv[2])",
        str(ROOT / "assets/codercraft.svg"), str(APPDIR / "codercraft.png")],
        env={**os.environ, "QT_QPA_PLATFORM": "offscreen"}, check=True)
    shutil.copy2(APPDIR / "codercraft.png", APPDIR / ".DirIcon")
    metainfo = APPDIR / "usr" / "share" / "metainfo"
    metainfo.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "packaging/codercraft.appdata.xml", metainfo / "codercraft.appdata.xml")
    tool, runtime = BUILD / "appimagetool.AppImage", BUILD / "runtime-x86_64"
    download(TOOL_URL, tool, TOOL_SHA)
    download(RUNTIME_URL, runtime, RUNTIME_SHA)
    tool.chmod(0o755)
    output = ROOT / "dist" / f"Codercraft-{VERSION}-x86_64.AppImage"
    output.parent.mkdir(exist_ok=True)
    env = {**os.environ, "ARCH": "x86_64", "APPIMAGE_EXTRACT_AND_RUN": "1"}
    # This local-first app has no published homepage/store identity yet. Preserve
    # its useful metadata without fabricating a URL to satisfy store validation.
    subprocess.run([str(tool), "--no-appstream", "--runtime-file", str(runtime), "--comp", "zstd",
                    str(APPDIR), str(output)], env=env, check=True)
    output.chmod(0o755)
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    output.with_suffix(".AppImage.sha256").write_text(f"{digest}  {output.name}\n")
    source_archive()
    curriculum_archive()
    print(f"Built {output}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare-only", action="store_true")
    options = parser.parse_args()
    prepare() if options.prepare_only else build()
