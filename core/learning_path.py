"""Navigation state is derived from existing completions; no legacy rows are reset."""
from dataclasses import dataclass


@dataclass(frozen=True)
class ResumeTarget:
    course: object
    level: object
    lesson: object


def lesson_state(course, level, lesson, store):
    done = store.completed(course.id)
    if lesson.id in done:
        return "done"
    # Old versions allowed free exploration. Keep existing drafts accessible.
    if store.draft(course.id, lesson.id)[0] is not None:
        return "current"
    first = next((item for item in level.lessons if item.id not in done), None)
    return "current" if level_unlocked(course, level, store) and lesson == first else "locked"


def level_unlocked(course, level, store):
    index = course.levels.index(level)
    if index == 0:
        return True
    done = store.completed(course.id)
    if any(item.id in done or store.draft(course.id, item.id)[0] is not None for item in level.lessons):
        return True
    return all(item.id in done for previous in course.levels[:index] for item in previous.lessons)


def resume_target(courses, store, course_id=None):
    installed = [course for course in courses if course.installed and course.lessons]
    saved = store.get("last_session", {})
    selected = course_id or saved.get("course") or store.get("active_course")
    ordered = sorted(installed, key=lambda course: course.id != selected)
    if store.prestige_state and all(
            {lesson.id for lesson in course.lessons} <= store.completed(course.id) for course in installed):
        for course in ordered:
            for level in course.levels:
                for lesson in level.lessons:
                    if store.required_this_cycle(course.id, lesson.id) and not store.mastered_this_cycle(course.id, lesson.id):
                        return ResumeTarget(course, level, lesson)
    for course in ordered:
        done = store.completed(course.id)
        if course.id == saved.get("course") and (not course_id or course_id == course.id):
            for level in course.levels:
                for lesson in level.lessons:
                    if lesson.id == saved.get("lesson") and lesson.id not in done:
                        return ResumeTarget(course, level, lesson)
        for level in course.levels:
            for lesson in level.lessons:
                if lesson.id not in done:
                    return ResumeTarget(course, level, lesson)
        if course_id and course.id == course_id:
            return ResumeTarget(course, course.levels[-1], course.lessons[-1])
    if ordered:
        course = ordered[0]
        return ResumeTarget(course, course.levels[-1], course.lessons[-1])
    return None
