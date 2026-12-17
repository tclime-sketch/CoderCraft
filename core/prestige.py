"""Pure endgame rules. No Qt, network, random rewards, or external dependencies."""
from dataclasses import dataclass
from datetime import date

RANK_KEYS = ("rank_twilight", "rank_midnight", "rank_moonrise", "rank_eclipse", "rank_supernova")
WEEKLY_XP = 250
MASTERY_HINT_LIMIT = 1


def week_key(day: date | None = None) -> str:
    year, week, _ = (day or date.today()).isocalendar()
    return f"{year}-W{week:02d}"


def rank_threshold(index: int) -> int:
    # Rank costs: 250, 750, 1500, 2500, ...; no terminal rank or XP cap.
    return 250 * index * (index + 1) * (index + 2) // 6


@dataclass(frozen=True)
class Rank:
    index: int
    name_key: str
    generation: int
    earned: int
    needed: int


def rank_for_xp(xp: int) -> Rank:
    xp = max(0, xp)
    low, high = 0, 1
    while rank_threshold(high) <= xp:
        high *= 2
    while low + 1 < high:
        middle = (low + high) // 2
        if rank_threshold(middle) <= xp:
            low = middle
        else:
            high = middle
    return Rank(low, RANK_KEYS[low % len(RANK_KEYS)], low // len(RANK_KEYS) + 1,
                xp - rank_threshold(low), rank_threshold(low + 1) - rank_threshold(low))


def mastery_seconds(lesson) -> int:
    return max(60, min(600, lesson.minutes * 45))
