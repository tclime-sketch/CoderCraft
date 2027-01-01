import json
from dataclasses import replace
import pytest
from core.checker import check
from core.lesson_loader import discover
from core.models import CheckResult
from core.progress_store import ProgressStore
from core.walkthrough import content_key, diagnose, load_guide, load_check_hints, reported_line

COURSES = discover()[0]
PYTHON = next(c for c in COURSES if c.id == "python")
LESSON = PYTHON.lessons[0]


def begin(store, course=PYTHON, lesson=LESSON):
    store.start_walkthrough(course.id, lesson.id, content_key(course.language, lesson), lesson.exercise["starter"])
    for question in range(1, 11):
        store.walkthrough_question(course.id, lesson.id, question)
    return store.start_walkthrough_check(course.id, lesson.id, lesson.exercise["starter"])


def outcome(store, status="mismatch"):
    token = store.reserve_walkthrough_attempt("python", LESSON.id)
    return store.finish_walkthrough_attempt("python", LESSON.id, token, status, {"message": "Test"})


@pytest.mark.parametrize("course", COURSES, ids=lambda c: c.id)
def test_every_exercise_has_ten_frozen_matching_questions(course):
    for lesson in course.lessons:
        guide = load_guide(course.language, lesson)
        assert guide, lesson.id
        questions = guide["questions"]
        assert len(questions) == 10
        assert questions[0]["answer"] == lesson.exercise["hints"][0]
        assert not questions[0]["code"]
        assert questions[-1]["code"] == lesson.exercise["solution"]
        assert lesson.exercise["task"] in questions[1]["answer"]
        assert all(q["reaction"] and q["question"] and q["answer"] for q in questions)
        hints = load_check_hints(course.language, lesson)
        assert len(hints) == 5
        assert hints[0]["answer"] == lesson.exercise["hints"][0]
        assert lesson.exercise["hints"][2] in hints[4]["answer"]
        assert lesson.exercise["why"] in hints[4]["answer"]
        assert all(not hint.get("code") for hint in hints)


def test_changed_exercise_never_receives_stale_walkthrough():
    changed = replace(LESSON, exercise=dict(LESSON.exercise, task="An unrelated task"))
    assert load_guide("python", changed) is None


@pytest.mark.parametrize("payload", [[], {}, {"lessons": []}, {"lessons": {"hello": []}}])
def test_malformed_custom_catalog_is_nonfatal(tmp_path, payload):
    (tmp_path / "guides.json").write_text(json.dumps(payload))
    assert load_guide("python", replace(LESSON, path=tmp_path / "lesson.json")) is None


def test_questions_are_sequential_and_survive_restart(tmp_path):
    store = ProgressStore(tmp_path)
    store.start_walkthrough("python", LESSON.id, content_key("python", LESSON), "starter")
    with pytest.raises(ValueError):
        store.walkthrough_question("python", LESSON.id, 10)
    store.walkthrough_question("python", LESSON.id, 1)
    store.close()
    store = ProgressStore(tmp_path)
    assert store.walkthrough("python", LESSON.id)["question"] == 1
    with pytest.raises(ValueError):
        store.start_walkthrough_check("python", LESSON.id, "starter")
    store.close()


def test_ten_failures_lock_and_reopening_does_not_reset(tmp_path):
    store = ProgressStore(tmp_path)
    begin(store)
    for attempt in range(1, 11):
        state = outcome(store)
        assert state["attempts"] == attempt
        assert state["phase"] == ("reread" if attempt == 10 else "check")
    with pytest.raises(ValueError):
        store.reserve_walkthrough_attempt("python", LESSON.id)
    store.close()
    store = ProgressStore(tmp_path)
    assert store.walkthrough("python", LESSON.id)["phase"] == "reread"
    with pytest.raises(ValueError):
        store.start_walkthrough("python", LESSON.id, content_key("python", LESSON), "starter")
    assert not store.complete("python", LESSON.id)
    store.acknowledge_walkthrough_read("python", LESSON.id, "fresh")
    state = store.walkthrough("python", LESSON.id)
    assert state["phase"] == "practice" and state["draft"] == "fresh" and state["attempts"] == 10
    with pytest.raises(ValueError):
        store.start_walkthrough("python", LESSON.id, content_key("python", LESSON), "starter")
    assert store.finish_walkthrough_practice("python", LESSON.id)
    state = store.start_walkthrough("python", LESSON.id, content_key("python", LESSON), "starter")
    assert state["phase"] == "guide" and state["attempts"] == 0 and state["question"] == 0
    store.close()


@pytest.mark.parametrize("status", ["missing", "cancelled", "internal_error"])
def test_environment_and_cancellation_do_not_spend_attempts(tmp_path, status):
    store = ProgressStore(tmp_path)
    begin(store)
    state = outcome(store, status)
    assert state["attempts"] == 0 and state["phase"] == "check"
    store.close()


def test_success_on_tenth_attempt_is_allowed(tmp_path):
    store = ProgressStore(tmp_path)
    begin(store)
    for _ in range(9):
        outcome(store)
    state = outcome(store, "success")
    assert state["phase"] == "passed" and state["attempts"] == 10
    assert store.complete("python", LESSON.id)
    assert not store.complete("python", LESSON.id)
    assert store.xp == 25
    store.close()


def test_reservations_duplicate_results_and_interruption(tmp_path):
    store = ProgressStore(tmp_path)
    begin(store)
    outcome(store)
    token = store.reserve_walkthrough_attempt("python", LESSON.id)
    with pytest.raises(ValueError):
        store.reserve_walkthrough_attempt("python", LESSON.id)
    store.close()
    store = ProgressStore(tmp_path)
    state = store.walkthrough("python", LESSON.id)
    assert state["attempts"] == 1 and state["pending"] is None
    assert store.finish_walkthrough_attempt("python", LESSON.id, token, "mismatch", {}) is None
    token = store.reserve_walkthrough_attempt("python", LESSON.id)
    store.finish_walkthrough_attempt("python", LESSON.id, token, "mismatch", {})
    assert store.finish_walkthrough_attempt("python", LESSON.id, token, "mismatch", {}) is None
    assert store.walkthrough("python", LESSON.id)["attempts"] == 2
    # Opening the guide while the check is pending cannot reset its attempt count.
    state = store.start_walkthrough("python", LESSON.id, content_key("python", LESSON), "fresh")
    assert state["phase"] == "check" and state["attempts"] == 2
    store.close()


def test_guide_draft_is_separate_and_earned_completion_is_never_erased(tmp_path):
    store = ProgressStore(tmp_path)
    store.save_draft("python", LESSON.id, "ordinary draft", 2)
    store.complete("python", LESSON.id)
    begin(store)
    store.save_walkthrough_draft("python", LESSON.id, "independent redo")
    for _ in range(10):
        outcome(store)
    assert store.draft("python", LESSON.id) == ("ordinary draft", 2)
    assert store.xp == 25 and store.completed("python") == {LESSON.id}
    assert store.walkthrough("python", LESSON.id)["draft"] == "independent redo"
    store.close()


def test_guide_exposure_cannot_award_completion_before_independent_pass(tmp_path):
    store = ProgressStore(tmp_path)
    store.start_walkthrough("python", LESSON.id, content_key("python", LESSON), "starter")
    assert not store.complete("python", LESSON.id)
    assert store.xp == 0
    begin(store)
    assert not store.complete("python", LESSON.id)
    outcome(store, "success")
    assert store.complete("python", LESSON.id)
    store.close()


def test_diagnostics_report_syntax_line_but_not_harness_lines():
    source = "print('hello'\n"
    result = check("python", LESSON, source)
    detail = diagnose("python", LESSON, source, result)
    assert detail["line"] == 1 and detail["excerpt"] == "print('hello'"
    assert reported_line("python", source, 'File "checkpoint.py", line 8') is None
    assert reported_line("c", "a\nb\nc", "/tmp/main.c:2:4: error: x") == 2


def test_failed_behavior_has_test_contract_without_invented_source_line():
    result = check("python", LESSON, "print('wrong')")
    assert result.test_index == 1
    detail = diagnose("python", LESSON, "print('wrong')", result)
    assert detail["line"] is None and detail["test"] == 1
    assert detail["concept"] == "Input/output contract"


def test_native_assertion_location_is_not_treated_as_learner_code():
    result = CheckResult("error", "Assertion failed", stderr="checkpoint.c:7: assertion failed",
                         test_index=1)
    detail = diagnose("c", LESSON, "one\ntwo", result)
    assert detail["line"] is None


def test_five_redo_hints_are_sequential_and_survive_attempts_and_restart(tmp_path):
    store = ProgressStore(tmp_path)
    begin(store)
    with pytest.raises(ValueError):
        store.walkthrough_hint("python", LESSON.id, 5)
    for number in range(1, 6):
        state = store.walkthrough_hint("python", LESSON.id, number)
        assert state["check_hints"] == number
        assert state["attempts"] == 0
    with pytest.raises(ValueError):
        store.walkthrough_hint("python", LESSON.id, 6)
    outcome(store)
    assert store.walkthrough("python", LESSON.id)["check_hints"] == 5
    store.close()
    store = ProgressStore(tmp_path)
    assert store.walkthrough("python", LESSON.id)["check_hints"] == 5
    assert store.walkthrough("python", LESSON.id)["attempts"] == 1
    store.walkthrough_hint("python", LESSON.id, 2)
    assert store.walkthrough("python", LESSON.id)["check_hints"] == 5
    store.close()


def test_redo_hints_cannot_open_in_other_phases_or_while_grading(tmp_path):
    store = ProgressStore(tmp_path)
    store.start_walkthrough("python", LESSON.id, content_key("python", LESSON), "starter")
    with pytest.raises(ValueError):
        store.walkthrough_hint("python", LESSON.id, 1)
    begin(store)
    token = store.reserve_walkthrough_attempt("python", LESSON.id)
    with pytest.raises(ValueError):
        store.walkthrough_hint("python", LESSON.id, 1)
    store.finish_walkthrough_attempt("python", LESSON.id, token, "success", {})
    with pytest.raises(ValueError):
        store.walkthrough_hint("python", LESSON.id, 1)
    store.close()
