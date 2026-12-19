import importlib.util
from pathlib import Path
import struct
import sys
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load_script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "packaging" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_ico_contains_all_sizes(tmp_path):
    renderer = load_script("render_icon")
    destination = tmp_path / "icon.ico"
    renderer.render(destination)
    data = destination.read_bytes()
    reserved, kind, count = struct.unpack_from("<HHH", data)
    assert (reserved, kind, count) == (0, 1, 7)
    sizes = []
    for index in range(count):
        width, height, _, _, planes, bits, length, offset = struct.unpack_from(
            "<BBBBHHII", data, 6 + 16 * index)
        sizes.append(width or 256)
        assert width == height
        assert (planes, bits) == (1, 32)
        assert data[offset:offset + 8] == b"\x89PNG\r\n\x1a\n"
        assert offset + length <= len(data)
    assert sizes == [16, 24, 32, 48, 64, 128, 256]


@pytest.mark.skipif(sys.platform == "win32", reason="Non-Windows guard")
def test_windows_builder_rejects_cross_compile():
    builder = load_script("build_windows")
    with pytest.raises(SystemExit, match="64-bit Windows"):
        builder.build()


def test_windows_verifier_embedded_code_compiles(tmp_path, monkeypatch):
    verifier = load_script("verify_windows")
    calls = []
    monkeypatch.setattr(verifier.subprocess, "run",
                        lambda command, **kwargs: calls.append((command, kwargs)))
    verifier.verify(tmp_path / "Extracted app with spaces")
    command, options = calls[0]
    compile(command[2], "<portable verification>", "exec")
    assert "replace('\\r\\n', '\\n')" in command[2]
    assert options["env"]["CODERCRAFT_PYTHON"].endswith("python.exe")
    assert calls[1][0][0].endswith("Codercraft.exe")


def test_windows_local_data_and_older_source_migration(tmp_path, monkeypatch):
    import config
    home = tmp_path / "home"
    local = tmp_path / "local-app-data"
    old = home / ".local/share/Codercraft"
    old.mkdir(parents=True)
    (old / "draft.txt").write_text("Keep my work")
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    monkeypatch.setattr(config, "os", SimpleNamespace(name="nt",
                                                    environ={"LOCALAPPDATA": str(local)}))
    directory = config.data_dir()
    assert directory == local / "Codercraft"
    assert (directory / "draft.txt").read_text() == "Keep my work"
