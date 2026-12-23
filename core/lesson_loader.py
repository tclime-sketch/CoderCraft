"""Data-only course discovery with actionable validation failures."""
import ast
import json
import re
from pathlib import Path
from config import LESSONS, data_dir
from core.models import Course, Lesson, Level
from strings import tr
from core.source_export import validate_bundle

LANGUAGES = {"python", "c", "cpp", "csharp", "rust", "html", "css", "javascript", "assembly"}
RULES = {"ast", "regex", "html", "css"}


class LessonError(ValueError):
    def __init__(self, path: Path, detail: str):
        self.path, self.detail = path, detail
        super().__init__(f"{path}: {detail}")


def read_json(path: Path) -> dict:
    try:
        result = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(result, dict):
            raise ValueError(tr("validation_root"))
        return result
    except (OSError, ValueError) as error:
        raise LessonError(path, str(error)) from error


def require(obj: dict, key: str, kind: type, path: Path):
    value = obj.get(key)
    if not isinstance(value, kind) or (kind in (str, list) and not value):
        raise LessonError(path, tr("validation_type", key=key, kind=kind.__name__))
    return value


def safe_path(root: Path, name: str) -> Path:
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()) or path.suffix != ".json":
        raise LessonError(root, tr("validation_path", name=name))
    return path


def validate_rules(rules: list, path: Path):
    if not isinstance(rules, list):
        raise LessonError(path, tr("validation_rules"))
    for rule in rules:
        if not isinstance(rule, dict) or rule.get("type") not in RULES:
            raise LessonError(path, tr("validation_rule_type"))
        require(rule, "description", str, path)
        if rule["type"] == "ast":
            node = require(rule, "node", str, path)
            if not isinstance(getattr(ast, node, None), type):
                raise LessonError(path, tr("validation_ast", node=node))
        elif rule["type"] == "regex":
            try:
                re.compile(require(rule, "pattern", str, path))
            except re.error as error:
                raise LessonError(path, str(error)) from error
        elif rule["type"] == "html":
            if rule.get("check") not in {"tag", "attribute", "label", "labels", "heading_order", "nested", "text", "unique_ids", "links"}:
                raise LessonError(path, tr("validation_html"))
            if rule["check"] in {"tag", "attribute", "nested"}:
                require(rule, "tag", str, path)
            if rule["check"] == "attribute":
                require(rule, "attribute", str, path)
            if rule["check"] == "nested":
                require(rule, "child", str, path)
        elif rule["type"] == "css":
            if rule.get("check", "property") == "at_rule":
                require(rule, "name", str, path)
            else:
                require(rule, "property", str, path)


def load_lesson(path: Path, data: dict | None = None) -> Lesson:
    # Inline lesson objects let a course ship as one portable JSON catalog.
    # Existing per-lesson JSON files and their persistent IDs are unchanged.
    data = read_json(path) if data is None else data
    for key in ("id", "title", "theory", "mistakes"):
        require(data, key, str, path)
    if len(data["theory"].split()) > 210:
        raise LessonError(path, tr("validation_theory"))
    minutes = require(data, "minutes", int, path)
    if minutes < 1:
        raise LessonError(path, tr("validation_minutes"))
    examples = require(data, "examples", list, path)
    if not 2 <= len(examples) <= 3:
        raise LessonError(path, tr("validation_examples"))
    for example in examples:
        if not isinstance(example, dict):
            raise LessonError(path, tr("validation_example_object"))
        require(example, "code", str, path)
        require(example, "annotation", str, path)
        if not isinstance(example.get("output"), str):
            raise LessonError(path, tr("validation_example_output"))
    exercise = require(data, "exercise", dict, path)
    for key in ("task", "starter", "solution", "why"):
        require(exercise, key, str, path)
    hints = require(exercise, "hints", list, path)
    if len(hints) != 3 or not all(isinstance(hint, str) and hint for hint in hints):
        raise LessonError(path, tr("validation_hints"))
    validate_rules(exercise.get("rules", []), path)
    tests = require(exercise, "tests", list, path)
    for test in tests:
        if not isinstance(test, dict):
            raise LessonError(path, tr("validation_test"))
        if not isinstance(test.get("stdin", ""), str):
            raise LessonError(path, tr("validation_stdin"))
        if not isinstance(test.get("stdout", ""), str):
            raise LessonError(path, tr("validation_stdout"))
        if "assertions" in test and not isinstance(test["assertions"], str):
            raise LessonError(path, tr("validation_assertions"))
    if exercise.get("mode", "console") not in {"console", "gui"}:
        raise LessonError(path, tr("validation_mode"))
    try:
        validate_bundle(exercise)
    except ValueError as error:
        raise LessonError(path, str(error)) from error
    return Lesson(data["id"], data["title"], minutes, data["theory"], examples,
                  data["mistakes"], exercise, data.get("project", ""), path)


def discover(root: Path = LESSONS) -> tuple[list[Course], list[LessonError]]:
    courses, errors, course_ids = [], [], set()
    if not root.exists():
        return courses, errors
    for folder in sorted(p for p in root.iterdir() if p.is_dir()):
        manifest = folder / "course.json"
        try:
            data = read_json(manifest)
            for key in ("id", "title", "language", "symbol", "description", "outcome"):
                require(data, key, str, manifest)
            if data["language"] not in LANGUAGES:
                raise LessonError(manifest, tr("validation_language"))
            if data["id"] in course_ids:
                raise LessonError(manifest, tr("validation_course_id"))
            installed = data.get("installed", True)
            if not isinstance(installed, bool):
                raise LessonError(manifest, tr("validation_installed"))
            levels, ids, level_ids = [], set(), set()
            if installed:
                for item in require(data, "levels", list, manifest):
                    if not isinstance(item, dict):
                        raise LessonError(manifest, tr("validation_level_object"))
                    for key in ("id", "title", "description"):
                        require(item, key, str, manifest)
                    if item["id"] in level_ids:
                        raise LessonError(manifest, tr("validation_level_id"))
                    level_ids.add(item["id"])
                    names = require(item, "lessons", list, manifest)
                    if not 4 <= len(names) <= 8:
                        raise LessonError(manifest, tr("validation_level_count"))
                    lessons = []
                    for name in names:
                        if isinstance(name, dict):
                            lesson = load_lesson(manifest, name)
                        elif isinstance(name, str):
                            lesson = load_lesson(safe_path(folder, name))
                        else:
                            raise LessonError(manifest, tr("validation_filename"))
                        if lesson.id in ids:
                            raise LessonError(lesson.path, tr("validation_lesson_id"))
                        ids.add(lesson.id)
                        lessons.append(lesson)
                    levels.append(Level(item["id"], item["title"], item["description"], lessons))
            order = data.get("order", 99)
            if not isinstance(order, int):
                raise LessonError(manifest, tr("validation_order"))
            courses.append(Course(data["id"], data["title"], data["language"], data["symbol"],
                                  data["description"], data["outcome"], order, levels, installed))
            course_ids.add(data["id"])
        except LessonError as error:
            errors.append(error)
    return sorted(courses, key=lambda c: (c.order, c.title)), errors


def discover_installed() -> tuple[list[Course], list[LessonError]]:
    """Writable course packs can extend a read-only AppImage without replacing it."""
    bundled, errors = discover(LESSONS)
    local, local_errors = discover(data_dir() / "courses")
    by_id = {course.id: course for course in bundled}
    for course in local:
        by_id[course.id] = course
    return sorted(by_id.values(), key=lambda c: (c.order, c.title)), errors + local_errors
