from dataclasses import replace
from datetime import date, timedelta
import random
import shutil
import pytest
from core.lesson_loader import discover, LessonError
from core.progress_store import ProgressStore
from core.weekly import ensure_weekly, challenge_lesson, _templates, _tests, varied_exercise
from config import PRESTIGE_COURSES
from core.checker import check
from test_prestige import small_courses, unlock

DAY = date(2026, 12, 16)


def all_courses(root):
    return [course for course in discover()[0] if course.installed]


def test_challenge_is_persisted_stable_and_awards_once_per_week(tmp_path):
    store = ProgressStore(tmp_path)
    courses = all_courses(tmp_path)
    assert ensure_weekly(store, courses, DAY) is None
    unlock(store, courses)
    store.set("weekly_seed", "fixed-seed")
    challenge = ensure_weekly(store, courses, DAY)
    assert challenge["payload"]["course"] in {course.id for course in courses}
    store.set("weekly_seed", "cannot-reroll-a-created-week")
    assert ensure_weekly(store, courses, DAY+timedelta(days=1)) == challenge
    store.save_weekly(challenge["week"], "weekly draft", 2)
    before = store.xp
    assert store.finish_weekly(challenge["week"], DAY) == 250
    assert store.finish_weekly(challenge["week"], DAY) == 0
    assert store.xp == before+250 and store.trophies == 1
    store.close()
    reopened = ProgressStore(tmp_path)
    saved = ensure_weekly(reopened, courses, DAY)
    assert saved["completed"] == DAY.isoformat() and saved["draft"] == "weekly draft"
    assert saved["hints"] == 2
    later = ensure_weekly(reopened, courses, DAY+timedelta(days=7))
    assert later["week"] != challenge["week"]
    assert reopened.finish_weekly(challenge["week"], DAY+timedelta(days=7)) == 0
    reopened.close()


@pytest.mark.parametrize("course_id,generator", [
    ("python", "range_sum"), ("python", "study_planner"), ("python", "unique_words"),
    ("c", "range_sum"), ("c", "study_planner"), ("c", "threshold_count"),
    ("cpp", "range_sum"), ("cpp", "study_planner"),
    ("csharp", "range_sum"), ("csharp", "study_planner"),
    ("rust", "range_sum"), ("rust", "study_planner"),
    ("html", "html_outline"), ("css", "css_spacing"),
])
def test_every_audited_generator_matches_real_reference_behavior(course_id, generator):
    from core.toolchains import compiler, mono_tools
    if course_id in {"c", "cpp", "rust"} and not compiler(course_id):
        pytest.skip("Optional compiler isn't installed")
    if course_id == "csharp" and not (shutil.which("dotnet") or mono_tools()):
        pytest.skip("Optional C# SDK isn't installed")
    course = next(course for course in discover()[0] if course.id == course_id)
    lesson = next(lesson for lesson, kind in _templates(course) if kind == generator)
    for seed in range(3):
        exercise = varied_exercise(lesson, generator, random.Random(seed))
        varied = replace(lesson, exercise=exercise)
        result = check(course.language, varied, varied.exercise["solution"])
        assert result.passed, result
    assert (varied_exercise(lesson, generator, random.Random(1)) !=
            varied_exercise(lesson, generator, random.Random(2)))


def test_payload_is_a_full_snapshot_not_a_live_content_reference(tmp_path):
    store = ProgressStore(tmp_path)
    courses = all_courses(tmp_path)
    unlock(store, courses)
    challenge = ensure_weekly(store, courses, DAY)
    lesson = challenge_lesson(challenge)
    assert lesson.exercise is challenge["payload"]["exercise"]
    assert lesson.id == challenge["payload"]["id"]
    saved_payload = challenge["payload"]
    assert ensure_weekly(store, [], DAY)["payload"] == saved_payload
    store.close()


def test_template_validation_names_the_file(tmp_path):
    course = small_courses(tmp_path)[0]
    directory = course.lessons[0].path.parent
    directory.mkdir()
    (directory/"weekly.json").write_text('{"templates":[{"lesson":"missing","generator":"range_sum"}]}')
    with pytest.raises(LessonError) as error:
        _templates(course)
    assert error.value.path.name == "weekly.json"
