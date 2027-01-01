#!/usr/bin/env python3
"""Freeze ten exercise-specific questions/answers into each course's data pack.

Run at authoring time only. Uses the course's authored hints, worked source,
examples, task, pitfalls and checks; the desktop reads the resulting JSON as-is.
"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core.lesson_loader import discover
from core.walkthrough import content_key

CONTRACTS = {
    "python": "Trace names and values from top to bottom. Keep indentation consistent; separate computation from what you print.",
    "c": "Check the declared types, initialization and array/input bounds. Keep the requested function signatures and exact console format.",
    "cpp": "Track object lifetimes, values and references. Preserve the requested interface and avoid assuming an unchecked index is valid.",
    "csharp": "Check method signatures and access levels. Validate values before changing state; keep console formatting separate from logic.",
    "rust": "Track ownership, borrowing and the concrete value type. Handle the task's bounds and Result/Option cases explicitly.",
    "javascript": "Use the supplied Node.js/CommonJS contract. Track each value, and distinguish a function's return value from console output.",
    "assembly": "Keep the ABI header. Read ARG_A/ARG_B, use volatile scratch registers carefully, and return the signed result in RAX.",
    "html": "Build the required document relationships, then inspect attributes, text, labels and link targets. A visual resemblance alone does not satisfy structure.",
    "css": "Match the required selector and property in the right context. Check units, cascade order and media-query scope.",
}


def authored_questions(language, lesson):
    exercise = lesson.exercise
    first, second, third = exercise["hints"]
    lines = exercise["solution"].splitlines()
    prefix = "\n".join(lines[:max(1, len(lines)//3)])
    almost = "\n".join(lines[:max(1, len(lines)*3//4)]) if len(lines) > 2 else ""
    rules = "\n".join("• " + rule["description"] for rule in exercise.get("rules", []))
    examples = []
    for index, test in enumerate(exercise["tests"][:3], 1):
        if test.get("assertions"):
            examples.append(f"Check {index} calls your functions and verifies their behavior; printing a sample is not enough.")
        elif "stdout" in test:
            examples.append(f"Check {index}: input {test.get('stdin', '')!r}; expected output {test['stdout']!r}.")
    intro = lesson.theory.split("\n\n")[0]
    def q(question, answer, reaction, code=""):
        return dict(question=question, answer=answer, reaction=reaction, code=code)
    return [
        q(f"1. A tiny nudge for “{lesson.title}”?", first,
          "A tiny nudge, not the answer. You can do one small thing first."),
        q("2. What exactly am I trying to make?", exercise["task"],
          "Good question. Let's make the finish line clear before writing more."),
        q("3. Which idea from the lesson should I use?", intro + "\n\n" + CONTRACTS[language],
          "That is the connection: the lesson's idea becomes your next action."),
        q("4. How should I begin?", second,
          "Start with this one decision. You don't need the entire program in your head."),
        q("5. How can I tell whether my approach is right?",
          ("\n".join(examples) or "The checker verifies the authored exercise requirements.") +
          ("\n\nRequired structure:\n" + rules if rules else "") +
          "\n\nTrace one case by hand before trying the boundary cases.",
          "Predict, run, compare. Those three steps make a useful compass."),
        q("6. Can you show the first part of the worked approach?",
          "This is the opening portion of the reference approach, not a complete submission. "
          "Read each line and connect it to the task. For a very short exercise this may already be one complete statement.",
          "Now we are making the plan concrete, a line at a time.", prefix),
        q("7. What should happen next?", third + "\n\n" + exercise["why"],
          "You're connecting the pieces. Say what changes after each step."),
        q("8. What mistake should I watch out for?", lesson.mistakes,
          "A mistake is information, not a verdict. Check this part deliberately."),
        q("9. Can we put most of the approach together?",
          ("This longer reference excerpt is still incomplete. Work out the remaining part and test the contract."
           if almost else "This is a short exercise: use the detailed hint below to reconstruct its statement(s).") +
          "\n\n" + third,
          "Nearly there. Explain the missing step to yourself before looking at the last answer.", almost),
        q("10. Walk me through the full worked answer.",
          exercise["why"] + "\n\nThis is one reference solution, not the only valid way to solve the task. "
          "When you finish, I will hide the guide and give you a fresh starter for Make Sure You Got It.",
          "We built it together. Next, you get to prove you can build it yourself.", exercise["solution"]),
    ]


def authored_check_hints(language, lesson):
    exercise = lesson.exercise
    requirements = [rule["description"] for rule in exercise.get("rules", [])]
    tests = []
    for test in exercise["tests"][:2]:
        if test.get("assertions"):
            tests.append("Your functions are called directly: make their returned values and state match the task, not just a printed example.")
        elif "stdout" in test:
            tests.append(f"For input {test.get('stdin', '')!r}, the required output is {test['stdout']!r}.")
    return [
        dict(answer=exercise["hints"][0], reaction="One small nudge. Try an idea before opening another hint."),
        dict(answer=CONTRACTS[language] + ("\n\nRequired structure: " + "; ".join(requirements) if requirements else ""),
             reaction="Keep the contract in view. This is the shape your solution needs."),
        dict(answer=exercise["hints"][1], reaction="Here is a more concrete approach. Trace one change at a time."),
        dict(answer="\n\n".join(tests + [lesson.mistakes]),
             reaction="Check this example and this common trap before your next attempt."),
        dict(answer=exercise["hints"][2] + "\n\n" + exercise["why"],
             reaction="This is my most direct hint. Put the pieces together yourself; I won't open the worked solution here."),
    ]


def build():
    courses, errors = discover()
    assert not errors, errors
    for course in courses:
        path = course.lessons[0].path.parent / "guides.json"
        previous = json.loads(path.read_text(encoding="utf-8")).get("lessons", {}) if path.exists() else {}
        records = {}
        for lesson in course.lessons:
            old = previous.get(lesson.id, {})
            key = content_key(course.language, lesson)
            records[lesson.id] = dict(
                content_key=key,
                questions=old["questions"] if old.get("content_key") == key else authored_questions(course.language, lesson),
                check_hints=authored_check_hints(course.language, lesson))
        path.write_text(json.dumps(dict(version=1, language=course.language, lessons=records),
                                   ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Authored {sum(len(c.lessons) for c in courses)} static walkthroughs.")


if __name__ == "__main__":
    build()
