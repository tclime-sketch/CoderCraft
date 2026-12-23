import pytest
import shutil
from core.lesson_loader import discover
from core.checker import check, run_example
from core.toolchains import compiler, mono_tools
from config import PRESTIGE_COURSES
from core.runners.assembly import assembly_available

COURSES, ERRORS = discover()
PYTHON = next(c for c in COURSES if c.id == "python")
C = next(c for c in COURSES if c.id == "c")
CASES = [
    pytest.param(course, lesson, id=f"{course.id}/{lesson.id}",
                 marks=pytest.mark.skipif(
                      (course.language in {"c", "cpp", "rust"} and not compiler(course.language)) or
                      (course.language == "javascript" and not shutil.which("node")) or
                      (course.language == "assembly" and not assembly_available()) or
                     (course.language == "csharp" and not (shutil.which("dotnet") or mono_tools())),
                     reason="Optional language compiler isn't installed"))
    for course in COURSES if course.installed for lesson in course.lessons
]


def test_curriculum_shape():
    assert ERRORS == []
    assert len(COURSES) == 9
    assert len(PYTHON.levels) == 6
    assert len(PYTHON.lessons) == 36
    assert all(4 <= len(level.lessons) <= 8 for level in PYTHON.levels)
    assert len(C.levels) == 6 and len(C.lessons) == 37
    assert all(4 <= len(level.lessons) <= 8 for level in C.levels)
    assert {course.id for course in COURSES if course.installed} == set(PRESTIGE_COURSES) | {"javascript", "assembly"}
    for course in COURSES:
        assert len(course.levels) == 6
        assert all(4 <= len(level.lessons) <= 8 for level in course.levels)
        if course.id not in {"python", "c"}:
            assert len(course.lessons) == 24
    assert len([lesson for lesson in C.lessons if lesson.project.startswith("Moon Tasks")]) == 6
    assert C.lessons[30].title.startswith("Optional")


@pytest.mark.parametrize("course,lesson", CASES)
def test_reference_solutions(course, lesson):
    result = check(course.language, lesson, lesson.exercise["solution"])
    assert result.passed, (result.message, result.stderr, result.guidance)


@pytest.mark.parametrize("course,lesson", CASES)
def test_starters_are_not_already_solutions(course, lesson):
    result = check(course.language, lesson, lesson.exercise["starter"])
    assert not result.passed


@pytest.mark.parametrize("course,lesson", CASES)
def test_runnable_examples(course, lesson):
    for example in lesson.examples:
        result = run_example(course.language, example["code"])
        assert result.status == "example", result
        assert result.stdout == example["output"]
