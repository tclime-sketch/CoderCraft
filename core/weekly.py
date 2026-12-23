"""Seeded, persisted challenges from explicit course-owned exercise templates.

Expected answers use small audited arithmetic/collection oracles, never exec(),
eval(), a network service, or execution of a reference solution.
"""
import copy
import hashlib
import json
import random
import uuid
from pathlib import Path
from core.models import Lesson
from core.lesson_loader import LessonError, read_json
from core.prestige import week_key
from strings import tr

GENERATORS = {"range_sum", "study_planner", "unique_words", "threshold_count", "assembly_sum",
              "html_outline", "css_spacing"}


def _templates(course):
    if not course.lessons:
        return []
    path = course.lessons[0].path.parent / "weekly.json"
    if not path.exists():
        return []
    data = read_json(path)
    entries = data.get("templates")
    if not isinstance(entries, list):
        raise LessonError(path, tr("weekly_bad_templates"))
    result = []
    lessons = {lesson.id: lesson for lesson in course.lessons}
    for item in entries:
        if (not isinstance(item, dict) or item.get("lesson") not in lessons
                or item.get("generator") not in GENERATORS):
            raise LessonError(path, tr("weekly_bad_template"))
        result.append((lessons[item["lesson"]], item["generator"]))
    return result


def _tests(generator, rng):
    if generator == "assembly_sum":
        numbers = [0] + rng.sample(range(1, 81), 3)
        return [{"assertions": "\n".join(
            f"assert(solve({number}, 0) == {number * (number + 1) // 2});"
            for number in numbers), "stdout": ""}]
    if generator in {"html_outline", "css_spacing"}:
        # Markup is checked structurally, never executed for an output oracle.
        return [{"stdout": ""}]
    if generator == "range_sum":
        numbers = rng.sample(range(1, 81), 3)
        return [{"stdin": f"{number}\n", "stdout": f"{number*(number+1)//2}\n"} for number in numbers]
    if generator == "study_planner":
        numbers = rng.sample(range(0, 121), 3)
        numbers[0] = rng.randrange(0, 5)  # Keep the no-session boundary in every challenge.
        return [{"stdin": f"{number}\n",
                 "stdout": f"Sessions: {number//5}\nRemaining: {number%5}\n" +
                           ("Rest is welcome.\n" if number < 5 else "")} for number in numbers]
    if generator == "unique_words":
        pool = ["moon", "mist", "stars", "night", "orbit", "dawn", "sky"]
        tests = []
        for _ in range(3):
            words = [rng.choice(pool) for _ in range(rng.randint(4, 12))]
            rng.shuffle(words)
            unique = sorted(set(words))
            tests.append({"stdin": " ".join(words) + "\n", "stdout": f"{len(unique)}\n" + "\n".join(unique) + "\n"})
        return tests
    if generator != "threshold_count":
        raise ValueError(f"Unknown weekly generator: {generator}")
    assertions = []
    for index in range(3):
        values = [rng.randint(-12, 20) for _ in range(rng.randint(3, 8))]
        rng.shuffle(values)
        threshold = rng.randint(-5, 15)
        expected = sum(value >= threshold for value in values)
        assertions += [f"int values{index}[] = {{{', '.join(map(str, values))}}};",
                       f"assert(count_at_least(values{index}, {len(values)}, {threshold}) == {expected});"]
    return [{"assertions": "\n".join(assertions), "stdout": ""}]


def varied_exercise(lesson, generator, rng):
    """Keep instructions, reference answer and structural rules in agreement."""
    exercise = copy.deepcopy(lesson.exercise)
    if generator in {"html_outline", "css_spacing"}:
        old, new = (("Tonight", f"Orbit {rng.randrange(100, 1000)}")
                    if generator == "html_outline" else
                    ("1rem", rng.choice([".5rem", "1.25rem", "1.5rem", "2rem"])))

        def substitute(value):
            if isinstance(value, str):
                return value.replace(old, new)
            if isinstance(value, list):
                return [substitute(item) for item in value]
            if isinstance(value, dict):
                return {key: substitute(item) for key, item in value.items()}
            return value

        exercise = substitute(exercise)
    exercise["tests"] = _tests(generator, rng)
    return exercise


def ensure_weekly(store, courses, today=None):
    if not store.prestige_state:
        return None
    week = week_key(today)
    existing = store.weekly(week)
    if existing:
        return existing
    eligible = []
    for course in sorted(courses, key=lambda course: course.id):
        ids = {lesson.id for lesson in course.lessons}
        if course.installed and ids and ids <= store.completed(course.id):
            eligible.extend((course, lesson, generator) for lesson, generator in _templates(course))
    if not eligible:
        return None
    seed = store.get("weekly_seed")
    if not seed:
        seed = uuid.uuid4().hex
        store.set("weekly_seed", seed)
    digest = hashlib.sha256(f"{seed}:{week}:v1".encode()).digest()
    rng = random.Random(int.from_bytes(digest, "big"))
    course, lesson, generator = rng.choice(eligible)
    exercise = varied_exercise(lesson, generator, rng)
    exercise["task"] = tr("weekly_task_intro") + "\n\n" + exercise["task"]
    payload = {
        "course": course.id, "language": course.language, "course_title": course.title,
        "id": lesson.id, "title": tr("weekly_lesson", title=lesson.title),
        "minutes": lesson.minutes, "theory": lesson.theory, "examples": lesson.examples,
        "mistakes": lesson.mistakes, "exercise": exercise, "generator": generator,
    }
    return store.put_weekly(week, course.id, lesson.id, payload)


def challenge_lesson(challenge):
    data = challenge["payload"]
    return Lesson(data["id"], data["title"], data["minutes"], data["theory"], data["examples"],
                  data["mistakes"], data["exercise"], path=Path())
