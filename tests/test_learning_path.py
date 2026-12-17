from core.lesson_loader import discover
from core.progress_store import ProgressStore
from core.learning_path import resume_target, level_unlocked, lesson_state


def test_resume_and_sequential_path_with_legacy_access(tmp_path):
    courses = discover()[0]
    course = courses[0]
    store = ProgressStore(tmp_path)
    first, second = course.levels[:2]
    assert level_unlocked(course, first, store)
    assert not level_unlocked(course, second, store)
    assert lesson_state(course, first, first.lessons[0], store) == "current"
    assert lesson_state(course, first, first.lessons[1], store) == "locked"
    store.complete(course.id, first.lessons[0].id)
    assert resume_target(courses, store).lesson == first.lessons[1]
    for lesson in first.lessons:
        store.complete(course.id, lesson.id)
    assert level_unlocked(course, second, store)
    last = course.levels[-1]
    store.save_draft(course.id, last.lessons[-1].id, "old-version draft", 2)
    assert level_unlocked(course, last, store)
    assert lesson_state(course, last, last.lessons[-1], store) == "current"
    store.set("last_session", {"course": course.id, "lesson": last.lessons[-1].id, "view": "exercise"})
    assert resume_target(courses, store).lesson == last.lessons[-1]
    store.close()


def test_switching_course_never_resumes_another_courses_lesson(tmp_path):
    courses = discover()[0]
    store = ProgressStore(tmp_path)
    store.set("last_session", {"course": "python", "lesson": courses[0].lessons[3].id})
    target = resume_target(courses, store, "c")
    assert target.course.id == "c" and target.lesson.id == "hello"
    store.close()
