"""Static walkthrough catalogs and evidence-based redo diagnostics.

Nothing here generates questions at runtime or uses a model/network service.
"""
import ast
import hashlib
import json
import re
from functools import lru_cache
from config import SOURCE_LIMIT
from strings import tr

ATTEMPT_LIMIT = 10
UNCHARGED = {"missing", "cancelled", "internal_error"}


@lru_cache(maxsize=16)
def _read_catalog(path, modified, size):
    with open(path, encoding="utf-8") as stream:
        return json.load(stream)


def content_key(language, lesson):
    material = [language, lesson.id, lesson.theory, lesson.mistakes, lesson.exercise]
    return hashlib.sha256(json.dumps(material, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def load_guide(language, lesson):
    path = lesson.path.parent / "guides.json"
    try:
        stat = path.stat()
        catalog = _read_catalog(str(path), stat.st_mtime_ns, stat.st_size)
        if not isinstance(catalog, dict) or not isinstance(catalog.get("lessons"), dict):
            return None
        record = catalog["lessons"][lesson.id]
        if not isinstance(record, dict):
            return None
        questions = record["questions"]
        if (catalog.get("version") != 1 or catalog.get("language") != language or
                record.get("content_key") != content_key(language, lesson) or
                not isinstance(questions, list) or len(questions) != 10):
            return None
        for item in questions:
            if not isinstance(item, dict):
                return None
            for key in ("question", "answer", "reaction"):
                if not isinstance(item.get(key), str) or not item[key].strip():
                    return None
            if not isinstance(item.get("code", ""), str):
                return None
            if len(item.get("code", "").encode()) > SOURCE_LIMIT:
                return None
        return record
    except (OSError, ValueError, TypeError, KeyError):
        return None


def load_check_hints(language, lesson):
    guide = load_guide(language, lesson)
    hints = guide.get("check_hints") if guide else None
    if not isinstance(hints, list) or len(hints) != 5:
        return None
    for hint in hints:
        if (not isinstance(hint, dict) or hint.get("code") or
                any(not isinstance(hint.get(key), str) or not hint[key].strip()
                    for key in ("answer", "reaction"))):
            return None
    return hints


def reported_line(language, source, stderr):
    """Only trust learner filenames, never assertion harness line numbers."""
    names = {
        "python": r"main\.py", "javascript": r"main\.cjs", "c": r"main\.c",
        "cpp": r"main\.cpp", "rust": r"main\.rs", "assembly": r"main\.asm",
        "csharp": r"(?:Program|main)\.cs",
    }
    name = names.get(language)
    if not name:
        return None
    patterns = [rf'{name}", line (\d+)', rf"{name}:(\d+)(?::\d+)?",
                rf"{name}\((\d+),\d+\)"]
    lines = [int(match.group(1)) for pattern in patterns for match in re.finditer(pattern, stderr)]
    return next((line for line in reversed(lines) if 1 <= line <= len(source.splitlines())), None)


def diagnose(language, lesson, source, result):
    """Locate syntax/runtime failures when possible; don't invent a logic line."""
    diagnostic_output = result.stderr + ("\n" + result.stdout if result.status in {"compile_error", "error"} else "")
    line = None if result.status in UNCHARGED else reported_line(language, source, diagnostic_output)
    if language == "python" and result.status == "error":
        try:
            ast.parse(source)
        except SyntaxError as error:
            line = error.lineno if error.lineno and 1 <= error.lineno <= len(source.splitlines()) else None
    if result.status == "structure":
        concept = tr("guide_concept_requirements")
    elif result.status == "mismatch":
        concept = tr("guide_concept_output")
    elif "assert" in (result.stderr + result.message).lower():
        concept = tr("guide_concept_behavior")
    elif result.status == "compile_error":
        concept = tr("guide_concept_syntax")
    elif result.status in {"timeout", "output_limit"}:
        concept = tr("guide_concept_termination")
    else:
        concept = tr("guide_concept_runtime")
    detail = {
        "concept": concept, "line": line, "test": result.test_index,
        "message": result.message, "guidance": result.guidance[:8],
        "pitfall": lesson.mistakes,
        "uncharged": result.status in UNCHARGED,
    }
    if line and 1 <= line <= len(source.splitlines()):
        detail["excerpt"] = source.splitlines()[line - 1]
    if result.expected is not None:
        detail["expected"] = result.expected[:4000]
        detail["actual"] = result.stdout[:4000]
    if result.test_index and result.test_index <= len(lesson.exercise["tests"]):
        test = lesson.exercise["tests"][result.test_index - 1]
        detail["input"] = test.get("stdin", "")
        # A failed behavioral assertion is concrete evidence, not a guessed line.
        if test.get("assertions"):
            detail["assertions"] = test["assertions"][:4000]
    return detail
