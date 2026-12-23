from types import SimpleNamespace

import pytest
from PySide6.QtWidgets import QApplication

from config import data_dir
from core.progress_store import ProgressStore
from ui.widgets.language_logo import language_logo


def test_legacy_progress_and_courses_move_together(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    legacy = tmp_path / "Luar"
    store = ProgressStore(legacy)
    store.save_draft("python", "hello", "print('saved')", 2)
    store.complete("python", "hello")
    store.db.close()
    (legacy / "courses").mkdir()
    (legacy / "courses" / "custom.json").write_text("{}")
    migrated = data_dir()
    assert migrated == tmp_path / "Codercraft"
    reopened = ProgressStore(migrated)
    assert reopened.draft("python", "hello") == ("print('saved')", 2)
    assert reopened.completed("python") == {"hello"}
    assert (migrated / "courses/custom.json").exists()
    reopened.db.close()
    assert data_dir() == migrated


def test_existing_new_data_is_never_overwritten(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    (tmp_path / "Luar").mkdir()
    (tmp_path / "Codercraft").mkdir()
    assert data_dir() == tmp_path / "Codercraft"
    assert (tmp_path / "Luar").exists()


@pytest.mark.parametrize("language", ["python", "c", "cpp", "csharp", "rust", "html", "css", "javascript", "assembly"])
def test_language_logos_render(language):
    app = QApplication.instance() or QApplication([])
    course = SimpleNamespace(language=language, title=language, symbol="?")
    logo = language_logo(course)
    assert not logo.pixmap().isNull()
    assert logo.accessibleName() == language
    logo.close()


def test_unknown_language_keeps_symbol():
    app = QApplication.instance() or QApplication([])
    logo = language_logo(SimpleNamespace(language="../unknown", title="Custom", symbol="X"))
    assert logo.text() == "X"
    logo.close()
