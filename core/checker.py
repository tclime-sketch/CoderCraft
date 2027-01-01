import difflib
import tempfile
import threading
from pathlib import Path
from config import SOURCE_LIMIT
from core.error_explainer import explain
from core.markup_checks import check_css, check_html
from core.models import CheckResult, Lesson
from core.runners import runner_for
from core.source_checks import check_source
from core.source_export import validate_bundle
from strings import tr


def normalize(text: str) -> str:
    """Ignore platform newlines and a final newline, but preserve meaningful spaces."""
    return text.replace("\r\n", "\n").rstrip("\n")


def run_failure(result, language):
    if result.status == "missing":
        message = tr("toolchain_body", tool=result.tool) + "\n\n" + tr("setup_" + language)
    elif result.status in {"timeout", "cancelled", "output_limit"}:
        message = tr(result.status)
    else:
        message = explain(result.stderr or result.stdout, result.returncode)
        if result.status == "compile_error":
            message = tr("compile_error") + "\n\n" + message
    return CheckResult(result.status, message, result.stdout, result.stderr)


def check(language: str, lesson: Lesson, source: str, cancel: threading.Event | None = None,
          strict: bool = False) -> CheckResult:
    if len(source.encode("utf-8")) > SOURCE_LIMIT:
        return CheckResult("error", tr("source_error", detail=tr("source_limit")))
    rules = lesson.exercise.get("rules", [])
    try:
        failures = check_source(source, language, rules)
        if language == "html":
            failures += check_html(source, rules)
        elif language == "css":
            failures += check_css(source, rules)
    except (SyntaxError, ValueError) as error:
        return CheckResult("error", explain(type(error).__name__), stderr=str(error))
    if failures:
        return CheckResult("structure", tr("structure"),
                           guidance=[tr("rule_missing", description=description) for description in failures])
    outputs = []
    with tempfile.TemporaryDirectory(prefix="codercraft-") as temporary:
        for index, test in enumerate(lesson.exercise["tests"]):
            if cancel and cancel.is_set():
                return CheckResult("cancelled", tr("cancelled"))
            directory = Path(temporary) / str(index)
            directory.mkdir()
            if language == "javascript":
                # Exported CommonJS projects use the same local companions during
                # checks. Validate paths before writing anything outside the editor.
                try:
                    validate_bundle(lesson.exercise)
                except ValueError as error:
                    return CheckResult("error", str(error))
                for name, content in lesson.exercise.get("companion_files", {}).items():
                    path = directory / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(content, encoding="utf-8")
            result = runner_for(language).run(
                source, directory, test.get("stdin", ""), test.get("assertions", ""), cancel)
            if result.status != "ok":
                failure = run_failure(result, language)
                failure.test_index = index + 1
                return failure
            outputs.append(result.stdout)
            # Mastery requires the exact output, including trailing whitespace and
            # the final newline. Only CRLF platform line endings are normalized.
            compare = (lambda text: text.replace("\r\n", "\n")) if strict else normalize
            if language not in {"html", "css"} and "stdout" in test and compare(result.stdout) != compare(test["stdout"]):
                difference = "".join(difflib.unified_diff(
                    [line + "\n" for line in normalize(test["stdout"]).splitlines()],
                    [line + "\n" for line in normalize(result.stdout).splitlines()],
                    fromfile=tr("expected"), tofile=tr("actual"), lineterm="\n"))
                return CheckResult("mismatch", tr("mismatch"), result.stdout, result.stderr,
                                   test["stdout"], difference,
                                   [tr("strict_output_note"),
                                    tr("escaped_expected", value=repr(test["stdout"])),
                                     tr("escaped_actual", value=repr(result.stdout))] if strict else [],
                                   test_index=index + 1)
    return CheckResult("success", lesson.exercise["why"], "".join(outputs))


def run_example(language: str, source: str, cancel=None) -> CheckResult:
    if language in {"html", "css"}:
        failures = check_html(source, []) if language == "html" else check_css(source, [])
        if failures:
            return CheckResult("structure", tr("structure"), guidance=failures)
        return CheckResult("example", tr("markup_output"), guidance=[tr("markup_example_note")])
    with tempfile.TemporaryDirectory(prefix="codercraft-example-") as temporary:
        result = runner_for(language).run(source, Path(temporary), cancel=cancel)
        if result.status != "ok":
            return run_failure(result, language)
        return CheckResult("example", tr("example_result"), result.stdout, result.stderr)
