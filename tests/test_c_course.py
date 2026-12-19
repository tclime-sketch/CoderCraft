import shutil
import subprocess
from pathlib import Path
import pytest
from core.checker import check, run_example
from core.lesson_loader import discover
from core.runners.c import CRunner

C = next(course for course in discover()[0] if course.id == "c")
pytestmark = pytest.mark.skipif(not shutil.which("gcc"), reason="GCC is optional")


def test_native_assertions_call_functions_not_the_sample_main(tmp_path):
    result = CRunner().run(
        'int doubled(int value) { return value * 2; }\nint main(void) { return 7; }\n',
        tmp_path, assertions="assert(doubled(4) == 8);")
    assert result.status == "ok", result
    result = CRunner().run(
        'int doubled(int value) { return value; }\nint main(void) { return 0; }\n',
        tmp_path, assertions="assert(doubled(4) == 8);")
    assert result.status == "error"
    assert "doubled" in result.stderr


def test_model_capacity_and_strict_parsing_in_final_program():
    lesson = C.lessons[-1]
    source = lesson.exercise["solution"]
    # Independent assertions protect against accidentally weakening later scaffolds.
    runner = CRunner()
    import tempfile
    with tempfile.TemporaryDirectory(prefix="codercraft-c-test-") as directory:
        result = runner.run(source, Path(directory), assertions=r"""
TaskList list = {0};
for (int i = 0; i < TASK_CAPACITY; ++i) {
    char title[32];
    snprintf(title, sizeof title, "Task %d", i);
    assert(add_task(&list, title) == 1);
}
assert(add_task(&list, "overflow") == 0);
assert(complete_task(&list, TASK_CAPACITY) == 1);
assert(remove_task(&list, 1) == 1);
assert(list.count == TASK_CAPACITY - 1);
assert(list.items[list.count - 1].done == 1);
size_t number = 91;
assert(parse_number("2junk", &number) == 0 && number == 91);
assert(parse_number("999999999999999999999999999999", &number) == 0);
assert(parse_number(" 2\t", &number) == 1 && number == 2);
""")
    assert result.status == "ok", result


def test_bad_files_preserve_model_and_existing_save(tmp_path):
    result = CRunner().run(C.lessons[-1].exercise["solution"], tmp_path, assertions=r"""
TaskList list = {0};
assert(add_task(&list, "Keep this"));
assert(save_tasks(&list, "tasks.txt"));
TaskList invalid = list;
invalid.items[0].done = 2;
assert(save_tasks(&invalid, "tasks.txt") == 0);
TaskList restored = {0};
assert(load_tasks(&restored, "tasks.txt"));
assert(restored.count == 1 && strcmp(restored.items[0].title, "Keep this") == 0);
const char *bad[] = {
    "MOON_TASKS_V1\n1\n0\t\n",
    "MOON_TASKS_V1\n1\nx\tBad\n",
    "MOON_TASKS_V1\n1\n0XBad\n",
    "MOON_TASKS_V1\n999999999999999999999999999999999\n",
    "MOON_TASKS_V1\n1\n0\tGood\nextra",
    "MOON_TASKS_V1\n1\n0\tunfinished"
};
for (size_t i = 0; i < sizeof bad / sizeof bad[0]; ++i) {
    FILE *file = fopen("bad.txt", "w");
    assert(file != NULL && fputs(bad[i], file) != EOF);
    assert(fclose(file) == 0);
    assert(load_tasks(&restored, "bad.txt") == 0);
    assert(restored.count == 1 && strcmp(restored.items[0].title, "Keep this") == 0);
}
char huge_path[1100];
memset(huge_path, 'x', sizeof huge_path - 1);
huge_path[sizeof huge_path - 1] = '\0';
assert(save_tasks(&list, huge_path) == 0);
""")
    assert result.status == "ok", result


def test_maximum_length_titles_and_overlong_commands(tmp_path):
    title = "a" * 63
    inputs = f"ADD {title}\nADD {'b' * 64}\n{'x' * 300}\nLIST\nQUIT\n"
    result = CRunner().run(C.lessons[-1].exercise["solution"], tmp_path, stdin=inputs)
    assert result.status == "ok"
    assert result.stdout == (
        "Moon Tasks ready. Type HELP for commands.\nAdded.\nCould not add task.\n"
        f"That command is too long.\n1. [ ] {title}\nGood night.\n")


@pytest.mark.parametrize("lesson", C.lessons, ids=lambda lesson: lesson.id)
def test_solutions_with_memory_and_undefined_behavior_sanitizers(lesson, monkeypatch):
    library = subprocess.check_output(["gcc", "-print-file-name=libasan.so"], text=True).strip()
    if not Path(library).is_file():
        pytest.skip("Optional GCC sanitizer runtime isn't installed")
    original = CRunner.command

    def sanitized(self, tool, source, binary):
        return original(self, tool, source, binary) + [
            "-fsanitize=address,undefined", "-fno-omit-frame-pointer", "-g"]

    monkeypatch.setattr(CRunner, "command", sanitized)
    result = check("c", lesson, lesson.exercise["solution"])
    assert result.passed, (lesson.id, result.message, result.stderr)


def test_optional_gtk_examples_only_build_standard_c_fallback():
    lesson = next(lesson for lesson in C.lessons if lesson.id == "optional-gtk")
    assert "-DCODERCRAFT_USE_GTK" in lesson.theory
    assert "pkg-config" in lesson.theory
    result = run_example("c", lesson.examples[1]["code"])
    assert result.status == "example" and result.stdout == lesson.examples[1]["output"]
