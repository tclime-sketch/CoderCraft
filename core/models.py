from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Lesson:
    id: str
    title: str
    minutes: int
    theory: str
    examples: list[dict]
    mistakes: str
    exercise: dict
    project: str = ""
    path: Path = Path()


@dataclass(frozen=True)
class Level:
    id: str
    title: str
    description: str
    lessons: list[Lesson]


@dataclass(frozen=True)
class Course:
    id: str
    title: str
    language: str
    symbol: str
    description: str
    outcome: str
    order: int
    levels: list[Level]
    installed: bool = True

    @property
    def lessons(self) -> list[Lesson]:
        return [lesson for level in self.levels for lesson in level.lessons]


@dataclass
class RunResult:
    status: str
    stdout: str = ""
    stderr: str = ""
    returncode: int = 0
    tool: str = ""


@dataclass
class CheckResult:
    status: str
    message: str
    stdout: str = ""
    stderr: str = ""
    expected: str | None = None
    diff: str = ""
    guidance: list[str] = field(default_factory=list)
    test_index: int | None = None

    @property
    def passed(self) -> bool:
        return self.status == "success"
