# Desktop UI refresh (source)

This refresh is local source work, not a new published release. Launch it with
`python main.py` from a configured environment. Existing 0.7.0 release downloads
have not been replaced.

## Across the app

- More restrained rose-glass panels, consistent button shapes and page headings,
  clearer focus borders, and visible checkbox and course-dropdown indicators.
- A persistent course switcher; switching saves the editor draft under the
  original course before navigating.
- Keyboard navigation: Alt+1 Home, Alt+2 Learn, Alt+3 Projects,
  Alt+4 Progress, Alt+5 About.
- Keyboard-focus highlighting for interactive cards. Project cards now open their
  checkpoint when activated, not just when their nested button is clicked.

## Home and learning

- A compact resume panel and a summary of completed lessons, explored courses
  and streak days.
- Search by course name or project outcome, an In progress filter, clear-search
  control and an explicit no-results state.
- Course cards include project outcomes and progress meters. The library uses
  two columns at narrower desktop widths and three when there is room.
- Course headers include lesson/level counts and a completion meter.
- Lesson theory can be selected and copied.

## Practice, progress and preferences

- Editor line/column position and local-save status, including a failure state
  rather than claiming unsuccessful saves worked.
- Ctrl+mouse-wheel zoom (8–24 pt); Tab/Shift+Tab and Ctrl+Enter remain intact.
- Success and guidance feedback use distinct colors while retaining text labels.
- Progress has summary tiles and per-course completion meters.
- About groups motion preferences, keyboard help, privacy/safety and selectable
  local storage locations.

## Light, dark, motion and sound

- Switch themes from the persistent header or choose Dark/Light in About.
  The choice is saved locally and restored on startup.
- Colors apply to existing widgets, vector art, feedback, code highlighting and
  the editor gutter. Switching does not recreate the current page or reset an
  editor's undo stack, selection, zoom, active job or timed session.
- Page entrances combine a short fade with a painted ten-pixel rise; geometry
  remains layout-managed. Mouse-wheel scrolling eases toward its target;
  trackpads, modified scrolling and scrollbar dragging keep native behavior.
- Reduced motion skips new entrances and immediately stops running transitions,
  smooth scrolls and decorative animations. No perpetual animation timer is added.
- UI sounds are **off by default**. Enable them in About and use Preview sound.
  They are short, original, non-musical filtered-noise textures for button/card
  presses and check results, not notes, melodies, typing sounds or background
  music. Reproduce the bundled PCM files with `packaging/author_ui_sounds.py`.
- Playback is asynchronous: Windows uses built-in `winsound`; Linux uses a
  separately available `paplay`, `pw-play` or `aplay`. No player is downloaded.
  A missing backend leaves the app silent with an explanation in About.
  Effects are throttled, native playback is bounded by a timeout, and muting
  stops playback and clears queued feedback.
- The optional sounds require no new Python dependency or Qt multimedia add-on.

## Richer motion and a local soundtrack

- Visible cards enter in a short, staggered fade/rise cascade. Progress meters
  ease their painted fill while still reporting the real completed count.
- Buttons show an expanding press ripple; navigation icons transition their
  tint/position, and result panels pulse briefly. Reduced motion skips all of it.
- The header now exposes Play/Pause music and Sounds on/off on every screen.
  About provides a separate music volume slider and sound preview.
- **Quiet Orbit** is a bundled, original 96-second ambient composition with slow,
  soft harmonies, no melody hook, percussion, vocals or sampled recordings.
  It plays offline and loops continuously, with gain ramps and pause/resume.
- Music uses the small `miniaudio` dependency, not Qt multimedia add-ons.
  No music or audio-device initialization happens until playback is requested.
  Playback and volume preferences persist; unavailable devices show a retry
  message without interrupting lessons.
- Fixed conflicting QProcess stderr settings that could prevent native UI
  effects from playing despite successful standalone sound tests.

## Guided learning

The circular snake opens **I Walk You Through** with ten static questions for
each bundled exercise. A separate **Make Sure You Got It** redo enforces ten
graded attempts, persistent recovery locks and a fresh re-read/rebuild after
exhaustion. See `WALKTHROUGH.md` for the workflow, catalog format, diagnostics
limits and progress isolation.

Sable now uses a non-movable, anchored **in-app child panel**, not a dialog or
separate OS window. During Make Sure You Got It the same badge opens only five
progressively clearer, predefined hints; the last is the most obvious. Hint
progress survives retries/restarts separately from the ten-attempt counter.

No course IDs, curriculum, progress schema, XP rules, seven-course prestige gate,
Mastery or weekly challenge behavior is changed. Nothing is published or pushed
by this refresh.
