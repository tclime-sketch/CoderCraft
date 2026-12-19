from datetime import date
from core.progress_store import ProgressStore
from config import data_dir


def test_idempotent_xp_and_independent_courses(tmp_path):
    store = ProgressStore(tmp_path)
    assert store.complete("python", "hello")
    assert not store.complete("python", "hello")
    assert store.complete("c", "hello")
    assert store.xp == 50
    assert store.completed("python") == {"hello"}
    store.close()
    reopened = ProgressStore(tmp_path)
    assert reopened.xp == 50
    assert reopened.completed("c") == {"hello"}
    reopened.close()


def test_draft_does_not_undo_completion(tmp_path):
    store = ProgressStore(tmp_path)
    store.complete("python", "hello")
    store.save_draft("python", "hello", 'print("Olá")', 2)
    assert store.draft("python", "hello") == ('print("Olá")', 2)
    assert store.completed("python") == {"hello"}
    assert store.xp == 25
    store.set("active_course", "python")
    assert store.get("active_course") == "python"
    store.close()


def test_streak_dates(tmp_path):
    store = ProgressStore(tmp_path)
    store.complete("python", "a", date(2026, 12, 12))
    store.complete("python", "b", date(2026, 12, 13))
    assert store.streak(date(2026, 12, 13)) == 2
    assert store.streak(date(2026, 12, 14)) == 2
    assert store.streak(date(2026, 12, 15)) == 0
    store.complete("python", "c", date(2026, 12, 15))
    assert store.streak(date(2026, 12, 15)) == 1
    assert len(store.completed("python")) == 3
    store.close()


def test_xdg(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    assert data_dir() == tmp_path / "Codercraft"
    monkeypatch.setenv("XDG_DATA_HOME", "relative/path")
    assert data_dir().is_absolute()
