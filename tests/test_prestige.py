import sqlite3
from dataclasses import replace
from datetime import date
import pytest
from config import PRESTIGE_COURSES
from core.lesson_loader import discover
from core.progress_store import ProgressStore
from core.prestige import rank_for_xp, rank_threshold, week_key
from core.checker import check


def small_courses(root):
    """Tiny synthetic curricula exercise seven-course rules, never user progress."""
    prototype = discover()[0][0]
    return [replace(prototype, id=cid, title=cid, levels=[
        replace(prototype.levels[0], lessons=[
            replace(prototype.lessons[0], path=root/cid/"lesson.json")])])
        for cid in PRESTIGE_COURSES]


def unlock(store, courses):
    for course in courses:
        for lesson in course.lessons:
            store.complete(course.id, lesson.id)
    store.sync_prestige(courses)


def test_v1_migration_preserves_every_original_field_and_creates_backup(tmp_path):
    path = tmp_path / "progress.sqlite3"
    with sqlite3.connect(path) as db:
        db.executescript("""
            CREATE TABLE lessons(course TEXT,lesson TEXT,completed TEXT,xp INTEGER,draft TEXT,hints INTEGER,
                                 PRIMARY KEY(course,lesson));
            CREATE TABLE activity(day TEXT PRIMARY KEY);
            CREATE TABLE settings(key TEXT PRIMARY KEY,value TEXT NOT NULL);
            INSERT INTO lessons VALUES('python','hello','2026-12-15',25,'print("draft")',2);
            INSERT INTO activity VALUES('2026-12-15');
            INSERT INTO settings VALUES('active_course','"python"');
            PRAGMA user_version=1;
        """)
    store = ProgressStore(tmp_path)
    assert store.xp == 25
    assert store.completed("python") == {"hello"}
    assert store.draft("python", "hello") == ('print("draft")', 2)
    assert store.get("active_course") == "python"
    assert store.streak(date(2026, 12, 16)) == 1
    assert not store.complete("python", "hello")
    assert store.db.execute("PRAGMA user_version").fetchone()[0] == 2
    with sqlite3.connect(tmp_path/"progress-v1-backup.sqlite3") as backup:
        assert backup.execute("SELECT xp,hints FROM lessons").fetchone() == (25, 2)
        assert backup.execute("PRAGMA user_version").fetchone()[0] == 1
    store.close()
    reopened = ProgressStore(tmp_path)
    assert reopened.xp == 25
    reopened.close()


def test_two_installed_courses_cannot_unlock_seven_course_prestige(tmp_path):
    store = ProgressStore(tmp_path)
    courses = discover()[0]
    unlock(store, [course for course in courses if course.id in {"python", "c"}])
    assert store.stars == {"python", "c"}
    assert store.prestige_state is None
    with pytest.raises(ValueError):
        store.start_mastery(courses[0], courses[0].lessons[0])
    assert store.rings == 0
    store.close()


def test_permanent_stars_rings_and_repeat_journeys(tmp_path):
    store = ProgressStore(tmp_path)
    courses = small_courses(tmp_path)
    unlock(store, courses)
    assert store.stars == set(PRESTIGE_COURSES)
    assert store.prestige_state == {"baseline_xp": 175, "cycle": 1}
    for cycle in (1, 2):
        assert store.mastery_progress() == (0, 7)
        for index, course in enumerate(courses):
            run = store.start_mastery(course, course.lessons[0], now=1000+cycle*100)
            result = store.finish_mastery(run["id"], courses, now=1005+cycle*100)
            assert result["xp"] == 75
            assert result["ring"] == (index == 6)
            assert store.finish_mastery(run["id"], courses, now=1006+cycle*100)["xp"] == 0
        assert store.rings == cycle
        assert store.prestige_state["cycle"] == cycle+1
    assert store.xp == 175+14*75
    store.sync_prestige([])
    assert store.stars == set(PRESTIGE_COURSES) and store.rings == 2
    assert all(store.completed(course.id) == {"hello"} for course in courses)
    store.close()


def test_deadline_hint_limit_resume_best_time_and_bonus_idempotency(tmp_path):
    store = ProgressStore(tmp_path)
    courses = small_courses(tmp_path)
    unlock(store, courses)
    course, lesson = courses[0], courses[0].lessons[0]
    store.save_draft(course.id, lesson.id, "ordinary draft", 3)
    run = store.start_mastery(course, lesson, now=1000)
    store.save_mastery(run["id"], "mastery draft", 1)
    resumed = store.start_mastery(course, lesson, now=1010)
    assert resumed["id"] == run["id"] and resumed["deadline"] == run["deadline"]
    assert resumed["draft"] == "mastery draft" and resumed["hints"] == 1
    store.save_mastery(run["id"], "still one hint", 0)
    assert store.mastery_run(run["id"])["hints"] == 1
    with pytest.raises(ValueError):
        store.save_mastery(run["id"], "no extra hint", 2)
    reward = store.finish_mastery(run["id"], courses, now=1020)
    assert reward["xp"] == 50 and store.best_time(course.id, lesson.id) == 20000
    replay = store.start_mastery(course, lesson, now=2000)
    reward = store.finish_mastery(replay["id"], courses, now=2005)
    assert reward["xp"] == 0
    assert store.best_time(course.id, lesson.id) == 5000
    late = store.start_mastery(course, lesson, now=3000)
    assert store.finish_mastery(late["id"], courses, now=late["deadline"]+1)["status"] == "expired"
    reopened = store.start_mastery(course, lesson, now=late["deadline"]+2)
    assert reopened["id"] == late["id"] and reopened["status"] == "expired"
    assert store.draft(course.id, lesson.id) == ("ordinary draft", 3)
    store.close()


def test_clock_reversal_and_restart_cannot_award_duplicate_bonus(tmp_path):
    store = ProgressStore(tmp_path)
    courses = small_courses(tmp_path)
    unlock(store, courses)
    course, lesson = courses[0], courses[0].lessons[0]
    run = store.start_mastery(course, lesson, now=1000)
    assert store.finish_mastery(run["id"], courses, now=999)["xp"] == 0
    new = store.start_mastery(course, lesson, now=1100)
    restarted = store.start_mastery(course, lesson, now=1101, restart=True)
    assert new["id"] != restarted["id"]
    assert store.finish_mastery(new["id"], courses, now=1102)["xp"] == 0
    assert store.finish_mastery(restarted["id"], courses, now=1102)["xp"] == 75
    store.close()


def test_rank_costs_increase_and_have_no_final_cap():
    costs = [rank_threshold(n+1)-rank_threshold(n) for n in range(50)]
    assert costs == sorted(set(costs))
    for n in range(30):
        rank = rank_for_xp(rank_threshold(n))
        assert rank.index == n and rank.earned == 0 and rank.needed == costs[n]
    assert rank_for_xp(10**30).index > 10000
    assert rank_for_xp(-10).index == 0
    assert rank_for_xp(rank_threshold(5)).generation == 2


def test_mastery_preserves_final_newlines_and_normal_mode_is_compatible():
    lesson = discover()[0][0].lessons[0]
    code = 'print("Hello, moon!\\nI can code.", end="")'
    assert check("python", lesson, code).passed
    result = check("python", lesson, code, strict=True)
    assert not result.passed and "\\n" in result.guidance[1]
    assert check("python", lesson, lesson.exercise["solution"], strict=True).passed


def test_iso_week_crosses_year_without_daily_rerolls():
    assert week_key(date(2027, 1, 1)) == week_key(date(2026, 12, 31))
    assert week_key(date(2027, 1, 4)) != week_key(date(2027, 1, 3))
