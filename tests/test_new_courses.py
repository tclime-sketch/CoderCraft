"""Verify course contracts, export safety and the newly executable checkpoints."""
from dataclasses import replace
from pathlib import Path
import shutil
import zipfile
import pytest
from core.checker import check, run_example
from core.lesson_loader import discover, load_lesson, LessonError
from core.source_export import validate_bundle, write_bundle
from core.markup_checks import check_html, check_css, Document
from core.toolchains import mono_tools
from core.progress_store import ProgressStore
from config import PRESTIGE_COURSES

COURSES = discover()[0]


@pytest.mark.parametrize("course", COURSES, ids=lambda c: c.id)
def test_each_course_is_complete_and_weekly_capable(course):
    from core.weekly import _templates
    assert course.installed and len(course.levels) == 6 and len(course.lessons) >= 24
    assert _templates(course)
    assert course.lessons[-1].project
    assert len({lesson.id for lesson in course.lessons}) == len(course.lessons)
    for lesson in course.lessons:
        assert len(lesson.theory.split()) <= 210
        assert len(lesson.examples) == 2
        assert len(lesson.exercise["hints"]) == 3


def test_actual_seven_course_gate_and_no_fabricated_completion(tmp_path):
    store = ProgressStore(tmp_path)
    required = [course for course in COURSES if course.id in PRESTIGE_COURSES]
    for course in COURSES:
        for lesson in course.lessons[:-1]:
            store.complete(course.id, lesson.id)
    store.sync_prestige(COURSES)
    assert store.prestige_state is None
    for course in required[:-1]:
        store.complete(course.id, course.lessons[-1].id)
    store.sync_prestige(COURSES)
    assert store.prestige_state is None
    final = required[-1]
    store.complete(final.id, final.lessons[-1].id)
    store.sync_prestige(COURSES)
    assert store.prestige_state and store.stars == set(PRESTIGE_COURSES)
    assert store.xp == (sum(len(c.lessons) - 1 for c in COURSES) + len(required))*25
    store.close()


@pytest.mark.parametrize("name", ["../escape", "/absolute", "C:/drive", "folder\\escape",
                                  "./alias", "a//b", ".", "a/", "a\0b"])
def test_zip_paths_are_portable_and_cannot_escape(name):
    with pytest.raises(ValueError):
        validate_bundle(dict(export_name="index.html", companion_files={name:"x"}))


def test_bundle_requires_main_name_and_rejects_file_directory_collisions():
    for exercise in [
        dict(companion_files={"styles.css":"body{}"}),
        dict(export_name="index.html",companion_files={"index.html":"x"}),
        dict(export_name="assets",companion_files={"assets/moon.svg":"x"}),
    ]:
        with pytest.raises(ValueError):
            validate_bundle(exercise)


@pytest.mark.parametrize("course_id", ["html", "css"])
def test_final_export_has_current_editor_text_and_all_local_assets(tmp_path, course_id):
    course = next(c for c in COURSES if c.id == course_id)
    exercise = course.lessons[-1].exercise
    archive_path = tmp_path / "site.zip"
    text = exercise["solution"] + "\n"
    write_bundle(archive_path, exercise, text)
    with zipfile.ZipFile(archive_path) as archive:
        assert archive.testzip() is None
        assert archive.read(exercise["export_name"]).decode() == text
        assert "index.html" in archive.namelist()
        assert "styles.css" in archive.namelist()
        assert "assets/moon.svg" in archive.namelist()
        for name in archive.namelist():
            if not name.endswith(".html"):
                continue
            doc = Document(archive.read(name).decode())
            for element in doc.root.walk():
                for attr in ("src", "href"):
                    target = element.attrs.get(attr, "")
                    if not target:
                        continue
                    assert not target.startswith(("http:", "https:", "//"))
                    if not target.startswith("#"):
                        assert target in archive.namelist(), (name, target)
            assert not any(e.tag == "script" for e in doc.root.walk())


def test_inline_lessons_have_same_validation_as_legacy_files(tmp_path):
    lesson = COURSES[2].lessons[0]
    import json
    catalog = json.loads(lesson.path.read_text())
    inline = catalog["levels"][0]["lessons"][0]
    assert load_lesson(tmp_path/"course.json", inline).id == lesson.id
    with pytest.raises(LessonError):
        load_lesson(tmp_path/"course.json", dict(inline, minutes=0))


def test_html_requires_every_control_label_and_checks_text_and_fragment_targets():
    rules = [dict(type="html",check="labels",description="all labels"),
             dict(type="html",check="links",description="valid targets"),
             dict(type="html",check="unique_ids",description="unique IDs")]
    assert check_html('<label for="a">A</label><input id="a"><input id="b">', rules)
    assert check_html('<a href="#missing">Link</a>', rules[1:])
    assert check_html('<p id="a"></p><p id="a"></p>', rules[2:])
    assert not check_html('<label for="a">A</label><input id="a"><a href="#a">A</a>', rules)
    assert check_html('<h1>Wrong</h1>', [dict(type="html",check="text",tag="h1",contains="Moon",description="Moon heading")])


def test_css_media_requirements_cannot_be_satisfied_outside_the_query():
    rules = [dict(type="css",selector=".card",property="transition",value="none",
                  at="prefers-reduced-motion",description="reduced motion")]
    assert check_css(".card{transition:none}",rules)
    assert not check_css("@media(prefers-reduced-motion:reduce){.card{transition:none}}",rules)


@pytest.mark.parametrize("language,source,assertions", [
    ("cpp", "int answer(){return 7;} int main(){return 0;}", "assert(answer()==8);"),
    ("rust", "fn answer()->i32{7} fn main(){}", "assert_eq!(answer(),8);"),
    ("csharp", "public class Program{public static int Answer(){return 7;}public static void Main(){}}",
     "Expect(Program.Answer()==8);"),
])
def test_native_assertions_really_reject_wrong_behavior(language, source, assertions):
    from core.toolchains import compiler
    if language in {"cpp","rust"} and not compiler(language):
        pytest.skip("Optional compiler absent")
    if language == "csharp" and not (shutil.which("dotnet") or mono_tools()):
        pytest.skip("Optional C# compiler absent")
    prototype = COURSES[0].lessons[0]
    varied = replace(prototype, exercise=dict(prototype.exercise, rules=[],
                      tests=[dict(assertions=assertions, stdout="")]))
    result = check(language, varied, source)
    assert not result.passed and result.status != "missing"


def test_markup_examples_never_execute_or_fetch():
    for language, source in [("html",'<script src="https://invalid.example/run.js"></script>'),
                             ("css",'body{background:url("https://invalid.example/image.png")}')]:
        result = run_example(language, source)
        assert result.status == "example" and result.stdout == ""
