import json
import shutil
from config import LESSONS
from core.lesson_loader import discover, load_lesson, LessonError
import pytest


def test_new_folder_is_discovered_without_ui_changes(tmp_path):
    shutil.copytree(LESSONS / "python", tmp_path / "a-new-course")
    manifest = tmp_path / "a-new-course/course.json"
    data = json.loads(manifest.read_text())
    data["id"], data["title"] = "new", "New course"
    manifest.write_text(json.dumps(data))
    courses, errors = discover(tmp_path)
    assert not errors
    assert courses[0].id == "new"
    assert len(courses[0].lessons) == 36


def test_bad_file_names_itself_and_other_courses_survive(tmp_path):
    shutil.copytree(LESSONS / "python", tmp_path / "python")
    shutil.copytree(LESSONS / "c", tmp_path / "c")
    path = tmp_path / "python/01-hello.json"
    path.write_text("{ broken")
    courses, errors = discover(tmp_path)
    assert [c.id for c in courses] == ["c"]
    assert errors[0].path == path.resolve()


def test_path_traversal_is_rejected(tmp_path):
    shutil.copytree(LESSONS / "python", tmp_path / "python")
    path = tmp_path / "python/course.json"
    data = json.loads(path.read_text())
    data["levels"][0]["lessons"][0] = "../outside.json"
    path.write_text(json.dumps(data))
    courses, errors = discover(tmp_path)
    assert not courses
    assert "Unsafe" in errors[0].detail


def test_malformed_rule_fails_during_loading(tmp_path):
    data = json.loads((LESSONS / "python/01-hello.json").read_text())
    data["exercise"]["rules"] = [{"type": "regex", "description": "loop", "pattern": "["}]
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(data))
    with pytest.raises(LessonError):
        load_lesson(path)
