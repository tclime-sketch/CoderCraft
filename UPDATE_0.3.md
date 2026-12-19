# Codercraft 0.3 — full-file delivery, in requested order

Install the complete AppImage or extract the full source archive. The four part
archives contain full updated/new files, **not patches**. They have cross-part
imports; apply all four together rather than treating a part as a standalone app.
Requirements are unchanged. Existing Python/C lesson IDs/content are retained.

## 1. Color tokens and stylesheet

`config.py`, `ui/theme.py`, shared card/background/moon/sidebar/editor/highlighter/
feedback widgets, `ui/celebration.py`, and `assets/codercraft.svg`.

Rose `#e8b3bd` from the supplied visual reference, `WPal.qml`'s foreground roles,
26px glass cards, subtle white/rose edges, tonal filled buttons, finite hover
lift/glow, and alternating luminous/charcoal modules. Frosting is a local layered
RGBA simulation, not a claim of system blur.

## 2. Home, course detail, and level views

`ui/home.py`, `ui/learn.py`, `ui/level.py`, `ui/lesson.py`, `ui/main_window.py`,
`core/learning_path.py`, `strings.py`, and navigation tests.

Home resumes the actual course/level/lesson in one click. Course cards open a
winding trail; whole unlocked waypoints are clickable and keyboard-activatable.
Levels have vertical moon steppers, separate reading and exercise actions, and
always-visible next-action footers. The normal route is three clicks or less
from Home to editing. Legacy drafts/completions stay accessible beyond new locks.

## 3. Prestige, XP, Mastery, and constellation

`core/progress_store.py`, `core/prestige.py`, `core/checker.py`, `ui/exercise.py`,
`ui/progress.py`, `ui/widgets/constellation.py`, and prestige tests.

Additive schema v2 preserves base lesson rows and creates a v1 backup. Stars and
rings are permanent. All seven canonical courses are required; the two installed
curricula alone never unlock endgame. Each full snapshot Mastery journey earns
another ring. Endless rank costs increase without a terminal rank. Mastery has a
persisted deadline, one-hint cap, exact output, isolated drafts, best times, and
transactional duplicate-proof 2×/3× rewards.

## 4. Weekly challenge generator

`core/weekly.py`, `data/lessons/python/weekly.json`,
`data/lessons/c/weekly.json`, weekly tests, packaging/verification scripts, and docs.

Seeded once per ISO week after seven-course prestige unlock, from an installed
completed course's explicit existing template. Arithmetic/collection oracles
generate new expected results and shuffled values. The saved challenge doesn't
reroll on restart. A 250-XP award and permanent trophy are transactional and
idempotent. No AI, network, `eval`, new dependencies, or invented course completions.

## Compatibility and operational notes

- Progress remains in `$XDG_DATA_HOME/Codercraft/progress.sqlite3`.
- Before the first v1 migration, `progress-v1-backup.sqlite3` is created.
- Ordinary XP remains 25 per first lesson completion. Bonuses are separate.
- Normal completion/drafts/hints are never reset by replays or prestige cycles.
- The five unfinished course cards remain honestly marked pending.
- Local clock changes can invalidate timed attempts; this is not anti-cheat.
- Decorative pulses stop after three cycles; only visible Mastery has a countdown.
- The AppImage still bundles Python/PySide6/Tkinter; GCC remains optional.
