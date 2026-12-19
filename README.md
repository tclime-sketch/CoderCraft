# Codercraft

<img src="assets/codercraft.svg" alt="Codercraft — ArtCraft-style tortoise icon" align="right" width="128">

**A little code. A little closer.** A local-first Python/PySide6 learning desktop,
with DarkShadowShell-style rose glass, moonlit learning trails, and vector progress.

## This delivery

Version **0.6.0, Windows & clearer learning** adds a Windows x64 portable edition,
offline language logos, clearer lesson guidance, and a refined tortoise icon. The same
engine, all seven courses, and saved progress are preserved. This release includes the
rose-glass desktop, constellation endgame, all seven execution/validation
adapters, and seven complete courses:

- **Python:** 36 lessons across six levels, ending in the six-checkpoint Tkinter
  application **Moon Notes**.
- **C:** 37 lessons across six levels, from compilation and arrays to pointers,
  allocation, resource ownership, and the six-checkpoint **Moon Tasks** terminal
  application. The final level also offers an optional GTK4 introduction.
- **C++:** 24 lessons across six levels, ending in the persistent **Moon Ledger**
  console app; includes references, STL, classes, RAII, and an optional Qt introduction.
- **C#:** 24 lessons across six levels, ending in the persistent **Moon Tasks**
  OOP/LINQ console app; includes an optional Windows-only WinForms introduction.
- **Rust:** 24 lessons across six levels, ending in **Moon Book**, a persistent
  CLI using ownership, borrowing, structs, enums, and Result; optional egui horizon.
- **HTML:** 24 lessons across six levels, ending in an exportable three-page
  **Moon Studio** portfolio with local assets and an honest offline contact demo.
- **CSS:** 24 lessons across six levels, ending in a complete responsive
  **Moon Studio** portfolio with visible focus, reduced motion, and print styles.

**193 lessons, 42 levels, 386 annotated examples.** Every lesson has theory,
two annotated examples, common mistakes, a real
exercise, three hints, a reference solution, and automatic checks.
Programming examples run locally; HTML/CSS examples are parsed, not executed.

All seven Home cards now open installed curricula. Additional packs can be added
without changing the engine or losing progress. Existing Python/C course and
lesson IDs remain unchanged. The previous data directory is automatically moved
to `Codercraft` on first launch, preserving progress and custom course packs.
If both old and new directories exist, the new directory is used without merging
or overwriting either one.
The v1 → v2 database migration is additive, preserves every ordinary lesson row,
and creates `progress-v1-backup.sqlite3` before migrating an existing v1 database.
No course completion, XP, ordinary draft, or hint counter is reset.
See `UPDATE_0.6.md` for this release; `UPDATE_0.3.md` documents the historical
four-part visual update.

## Downloads

[Latest release](https://github.com/tclime-sketch/CoderCraft/releases/latest)
contains the Linux AppImage, Windows portable ZIP, source, course backup,
and SHA-256 files.

### Windows 10/11 x64

1. Download `Codercraft-0.6.0-windows-x86_64.zip` from the release.
2. Extract **all** files to a writable folder.
3. Open `Codercraft.exe` inside the extracted folder.

Keep the executable beside its `runtime` and `app` folders. Python, Qt, Tcl/Tk,
language logos, fonts, and all seven courses are included; Python/pip are not
required on the target machine. Progress is stored separately under
`%LOCALAPPDATA%\Codercraft`. No administrator access is required.

The launcher uses .NET Framework 4, included in Windows 10/11. If MSVC runtime
DLLs are missing, install the official
[Visual C++ x64 Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe).
The app is **unsigned**: SmartScreen may warn about an unrecognized publisher.
Only use downloads you trust and verify the checksum rather than assuming
the warning means the build is signed or independently audited.

```powershell
Get-FileHash .\Codercraft-0.6.0-windows-x86_64.zip -Algorithm SHA256
```

Compare the result with the adjacent `.zip.sha256` file.

### Linux AppImage

The artifact is `dist/Codercraft-0.6.0-x86_64.AppImage`.

```bash
chmod +x dist/Codercraft-0.6.0-x86_64.AppImage
./dist/Codercraft-0.6.0-x86_64.AppImage
```

Or make the downloaded file executable in your file manager, then double-click.
No Python, pip, Qt, Tkinter, or internet connection is needed at runtime.
The SHA-256 checksum is next to the artifact:

```bash
cd dist
sha256sum -c Codercraft-0.6.0-x86_64.AppImage.sha256
```

On systems without usable FUSE, use the built-in extraction fallback:

```bash
APPIMAGE_EXTRACT_AND_RUN=1 ./dist/Codercraft-0.6.0-x86_64.AppImage
```

Target: **x86_64 Linux, glibc 2.34+**, with a working graphical desktop and the
standard desktop graphics/font libraries. Qt's X11 backend additionally needs
`libxcb-cursor` and XCB/XKB libraries; on Debian/Ubuntu these are supplied by
`libxcb-cursor0`, `libxkbcommon-x11-0`, and their dependencies. Wayland uses Qt's
bundled Wayland plugin. Distribution coverage is not implied by testing on a
single machine; test release artifacts on your target distributions.

## Run from source

Python **3.11+**:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

On Windows activate `.venv\Scripts\activate` instead (PowerShell:
`.\.venv\Scripts\Activate.ps1`). For Python GUI previews,
your source interpreter must include Tkinter (often `python3-tk` on Debian/Ubuntu).
The AppImage already includes Tcl/Tk.

### Optional external toolchains

Lessons remain readable without these tools. Missing tools produce friendly
guidance rather than a traceback.

| Course | Checks | Optional system tools |
|---|---|---|
| Python | Subprocess; stdout, AST, assertions | None in AppImage |
| C | Compile C17, run binary, native assertion harnesses | `gcc` |
| C++ | Compile C++17, run binary and assertion harness | `g++` |
| C# | Offline .NET console build and behavioral assertion harness | .NET SDK 6+ with local targeting packs; alternatively `mcs` + `mono` |
| Rust | Compile Rust 2021, run binary and assertion harness | `rustc` |
| HTML | Structural parsing, tag/attribute/form/accessibility rules | None |
| CSS | CSS parsing, selector/declaration rules | None |

Debian/Ubuntu: `sudo apt install build-essential rustc` installs the C/C++/Rust
tools. Install the .NET **SDK**, not only the runtime, separately if desired.
Codercraft does not install compilers, invoke a package manager, fetch packages, or
download NuGet dependencies. Mono supports older C# syntax; exercises for it
must use compatible syntax. .NET projects target the highest installed SDK.

WinForms GUI execution requires Windows. Linux checks can verify console code
and extracted logic, not run Windows Forms. GTK, Qt, egui, and iced are optional
course topics, not dependencies of Codercraft. Their guarded GUI examples supply
console fallbacks for local checks; running those fallbacks does not verify
external GUI branches.

### Exportable web projects

HTML/CSS project **Export source** creates a ZIP containing the current editor
text and authored companion HTML/CSS/SVG files. Extract the complete archive
and open `index.html` in a browser. All project assets are local, and demo
contact buttons intentionally do not submit or store data. Earlier checkpoint
customizations aren't automatically merged: preserve your own exported pages
when replacing reference companions. Inspect keyboard access, narrow layouts,
zoom, reduced motion, and print manually; structural checks aren't a visual audit.

### C's terminal capstone and optional GTK

The C course doesn't pretend that the standard library includes GUI widgets.
Its required project is **Moon Tasks**, a local terminal organizer. It supports
adding, listing, completing, removing, saving, and loading tasks. Titles and
counts are bounded, numeric input is fully parsed, overlong commands are drained,
and malformed save files leave current work untouched.

Six checkpoints verify the model, additions, completion/listing, removal,
transactional storage, and the final command loop. C assertion harnesses test
functions directly; stdin/stdout tests also exercise complete command sessions.
Developer tests additionally run all C reference solutions under AddressSanitizer
and UndefinedBehaviorSanitizer when those optional runtimes are installed.

Export the final solution and run it independently:

```bash
gcc -std=c17 -Wall -Wextra moon_tasks.c -o moon_tasks
./moon_tasks
```

By default it saves `moon-tasks.txt` relative to the working directory. Supply a
different writable path as the first argument if desired. Changes are saved
explicitly with `SAVE`; `LOAD` restores the saved version and `QUIT` exits.
The small file format assumes one writer per save path. POSIX rename atomically
replaces the old save after a completed temporary write; this isn't a backup or
a full power-loss guarantee. Platforms that refuse replacement report a save
failure instead of deleting the original.

The optional GTK lesson provides a real guarded GTK4 window example and local
installation/compilation instructions. Inside Codercraft, its standard-C fallback runs
without GTK. Enable and link the GTK branch only when building it separately:

```bash
gcc -std=c17 -DCODERCRAFT_USE_GTK gtk_preview.c $(pkg-config --cflags --libs gtk4) -o gtk_preview
./gtk_preview
```

No GTK installation is required to finish Moon Tasks or use Codercraft.

## Learning

Course cards and course headers show bundled language logos, available offline.
Lessons follow **Understand → Explore → Try**: preview the task, predict each
example's behavior, run it, and compare before editing your own starter.
Practice shows sample input beside expected output, and explains when functions
are tested directly rather than just comparing printed text.

1. Use **Continue where you left off** for one-click exercise resume, or select a course.
2. Follow its winding trail, open a level, then select a step: at most three clicks
   from the Home course card to the editor.
3. Optionally read the lesson/examples first, then **Run & check** (`Ctrl+Enter`).
4. Compare output or reveal one of three increasingly specific hints.
5. After the third hint, optionally reveal the solution.
6. Continue to the next lesson or choose any checkpoint from Projects.

The editor supports language-specific highlighting, line numbers, automatic
indentation, Tab indentation, and Shift+Tab outdentation. GUI checks exercise the
model and widget wiring with mocks; **Open my app** runs an actual ten-second
Tkinter preview. Export the `.py` source and run it independently for an
unlimited session. A complete course earns a full-screen full-moon celebration.

Completed lessons show filled moons; the next step has a short pulsing glow;
future steps are dimmed. Old completed lessons and existing drafts remain
accessible even if they are beyond the new guided path. The Projects explorer
keeps its existing non-linear access. Every level/practice footer has a direct
next action; normal exercise drafts resume in place.

## Constellation Prestige and endless ranks

The required seven course IDs are `python`, `c`, `cpp`, `csharp`, `rust`, `html`,
and `css`. A placeholder or empty course never counts. Completed courses earn
permanent stars; finishing **all seven** connects the constellation and unlocks
Mastery, weekly challenges, and endless ranks. All seven curricula now ship;
installation alone never grants completion or unlocks the endgame.
Extra/custom courses don't replace the
canonical seven or erase earned stars.

The first full completion is permanent. A Mastery journey snapshots the required
lessons across all seven courses. Master every snapshot lesson once to add a
permanent ring and begin another journey. Normal progress never resets. Content
updates cannot remove an earned star/ring; the next journey uses the current
installed curricula. If packs are removed, previously earned rewards remain,
but a new journey needs all seven non-empty packs installed.

Ranks use XP earned after the original seven-course unlock. Twilight, Midnight,
Moonrise, Eclipse, and Supernova repeat in numbered generations. Successive rank
costs grow (250, 750, 1500, 2500, ...); there is no final rank or application XP
cap. Both Home and Progress show a rank name and progress bar.

### Mastery replay

After prestige unlock, replay any completed lesson with:

- One hint maximum; no in-mode solution reveal.
- Exact stdout matching, including final newline/trailing whitespace. Platform
  CRLF line endings are normalized.
- A 60–600 second challenge budget based on lesson length. Compilation and checks
  count toward that time.
- 75 XP with no hint (3× the normal 25), or 50 XP with one hint (2×).
- One reward per lesson per prestige journey, with duplicate-award protection.
  Further replays can improve the best time without farming the same bonus.

Mastery has its own draft and persisted deadline. Closing/reopening doesn't
reset time or hint usage, and never overwrites the ordinary lesson draft.
Start a new attempt after expiry. Deadlines use the local clock; clock reversals
invalidate the attempt, and offline local data is not an anti-cheat system.
Best successful times are stored per course/lesson and shown in level steps
and Progress. Failed/expired attempts don't lose normal completions or XP.

### Weekly challenge

After prestige unlock, one challenge is generated per local ISO week (Monday
boundary). A local installation seed selects a completed-course template and
randomizes bounded inputs, list order, expected results, or the HTML/CSS task's
text/spacing requirement. All seven courses own compatible templates. The entire exercise
is persisted, so restarts, edits to installed packs, or newly installed courses
don't reroll the current week.

The answer oracle is explicit arithmetic/collection logic, not `eval`, AI,
reference-code execution, or a network service. Winning awards **250 XP once**
and lights a permanent trophy. An expired week's attempt cannot claim the new
week's reward. Weekly work has a separate draft/hint counter; it doesn't modify
ordinary completion records.

## Local data and safety

Windows uses `%LOCALAPPDATA%\Codercraft`. On Linux,
progress is transactional SQLite under `$XDG_DATA_HOME/Codercraft`, normally
`~/.local/share/Codercraft/progress.sqlite3`. This includes drafts, hints, per-course
completion, active course, XP, streak days, and reduced-motion preference.
Repeated ordinary checks do not award extra XP. Bonus XP has its own
transactional, idempotent ledger. A streak reflects new ordinary completions or
successful Mastery/weekly activity on consecutive local calendar days.
Reopening yesterday's work doesn't silently rewrite completion history.

Back up the entire `Codercraft` data folder while the app is closed, including any
SQLite journal files. The app never writes progress into its installation.

No accounts, telemetry, AI, HTTP clients, or runtime update checks. All fonts,
icons, lessons, validation, and diagnostics are local.

**Code runs with your permissions, not inside a security sandbox.** Temporary
directories and timeouts do not prevent code from reading or changing your
files, starting processes, or using the network. Only execute code you trust.
Python/native runs are limited to ten seconds; compilation to 45 seconds per
test; output to 256 KiB; exercise source to 512 KiB. Cancellation and POSIX process
group termination clean up child processes. HTML/CSS are never executed.

Decorative UI has no persistent animation timer. Stars and haze are static vector
painting; hover, phase changes, fades, and the current step's three-cycle pulse
use short-lived Qt animations. A visible active Mastery attempt updates its
countdown once per second; that timer stops on navigation or completion.
Reduced motion is available in About. Glass is simulated with layered RGBA,
static haze and top-edge sheen; it does not depend on native compositor blur.

## Project layout

```text
main.py                    Entry point; smoke-test/screenshot mode
config.py, strings.py      Paths, constants, translatable interface strings
core/
  lesson_loader.py         Generic discovery and validation
  models.py                Course/lesson/result data objects
  runners/                 Python, C, C++, C#, Rust, markup, process lifecycle
  checker.py               Source rules, tests, stdout diff
  source_checks.py          Python AST and comment-aware source requirements
  source_export.py          Safe project ZIP exports with authored companions
  markup_checks.py          HTML structure and parsed CSS requirements
  error_explainer.py        Beginner diagnostic explanations
  progress_store.py         Atomic/idempotent SQLite progress
  learning_path.py          Resume targets and legacy-aware unlock states
  prestige.py               Endless rank costs and challenge timing rules
  weekly.py                 Persisted, rule-based weekly variation engine
ui/
  home.py, learn.py         Resume dashboard and winding course trail
  level.py                 Vertical lesson stepper with direct next actions
  lesson.py, exercise.py    Core reading/practice loop
  projects.py, progress.py  Project checkpoints and learning history
  about.py, setup_guide.py  Local help
  celebration.py           Full-moon finishing moment
  main_window.py           Navigation and background workers
  widgets/                 Cards, vector moon, editor, feedback, motion
assets/                    Original vector icon, bundled fonts and licenses
data/lessons/<course>/     Course manifest and complete lesson JSON files
tests/                     Engine, curriculum, subprocess, and UI tests
packaging/                 Standalone-runtime AppImage builder and launcher
```

## Author a course

Create `data/lessons/my-course/course.json`. The folder name is not special.
Its `language` selects an existing adapter; a course does not need new UI code.
Course and lesson IDs are persistent progress keys: don't rename them casually.

An AppImage is read-only. Add writable course packs under
`$XDG_DATA_HOME/Codercraft/courses/<folder>/` (normally `~/.local/share/Codercraft/courses/`),
then restart. A valid local course with the same ID overrides its bundled course;
an invalid local pack is reported and does not erase the bundled one. Course
packs are trusted code because their behavior assertions run locally.

Minimal manifest (four distinct lessons is the minimum level):

```json
{
  "id": "my-course",
  "title": "My Python Course",
  "language": "python",
  "symbol": "Py",
  "order": 10,
  "description": "A tiny learning path.",
  "outcome": "Build a small program.",
  "levels": [{
    "id": "basics",
    "title": "First steps",
    "description": "Four small discoveries.",
    "lessons": ["hello.json", "names.json", "numbers.json", "messages.json"]
  }]
}
```

A complete minimal lesson, `hello.json`:

```json
{
  "id": "hello",
  "title": "Say hello",
  "minutes": 4,
  "theory": "print() displays a value. Text uses matching quotes.",
  "examples": [
    {"code": "print('Hi')", "output": "Hi\n", "annotation": "One greeting."},
    {"code": "print('Moon')", "output": "Moon\n", "annotation": "A different value."}
  ],
  "mistakes": "Remember the closing quote and parenthesis.",
  "exercise": {
    "task": "Use print() to display Hello.",
    "starter": "# Write your greeting.\n",
    "solution": "print('Hello')",
    "rules": [{"type": "ast", "node": "Call", "call": "print", "description": "print()"}],
    "tests": [{"stdout": "Hello\n"}],
    "hints": ["Display some text.", "Use print().", "Put 'Hello' inside print(...)."],
    "why": "print displays the supplied text."
  }
}
```

Author the other three lesson files with distinct IDs and genuine exercises.
Alternatively embed complete lesson objects directly in the manifest's `lessons`
array; the same validation applies. Don't mix renamed IDs into an existing course.
For a complete standard course, provide six levels, each containing 4–8 lessons.
Theory is limited to approximately 200 words; examples must number 2–3.
An optional lesson `project` string places it in Projects.

Weekly-compatible courses may provide `weekly.json` beside their lesson files:

```json
{
  "templates": [
    {"lesson": "for-loops", "generator": "range_sum"}
  ]
}
```

The referenced lesson must already implement the generator's contract. Available
audited generators: `range_sum` (stdin n, stdout sum 1..n), `study_planner`
(five-minute planner output), `unique_words` (sorted unique words and count),
`threshold_count` (C assertion tests for `count_at_least`), `html_outline`
(the shipped headings lesson contract), and `css_spacing` (the shipped spacing
lesson contract). Look at the shipped templates for exact task/output contracts.
Generation reuses the existing starter, solution, rules, and hints. Markup
variation updates instructions, reference answer, and structural rules together.
New generator kinds need a reviewed oracle; arbitrary template code
is never evaluated to compute expected answers. Courses without compatible
templates can earn stars but aren't weekly exercise candidates.

Checks:

- `{"type":"ast","node":"For","description":"a for loop"}` requires an actual
  Python syntax node, not text in a comment.
- `{"type":"regex","pattern":"\\bfor\\s*\\(","description":"a for loop"}` checks
  comment/string-stripped C-family source.
- Tests may provide `stdin` and exact `stdout`. Only platform newlines and a final
  newline are normalized; meaningful spaces remain significant.
- Python tests may provide `assertions`, with the imported module named
  `learner`. Use the main guard to avoid opening a GUI during import.
- C/C++ tests may provide `assertions` as native statements, for example
  `assert(full_sessions(12) == 2);`. The runner creates a separate translation
  unit that includes the learner's source with its demonstration `main` renamed,
  then runs the assertions in a fresh test main. The harness adds only the
  temporary learner file and the standard assertion header; normal C include
  permissions still apply, so this is not a security sandbox.
  Keep assertions read-only unless mutation is the behavior being tested.
- Rust assertions are statements in a wrapper module that includes the source;
  private helper functions remain testable and the demonstration main isn't run.
- C# assertions can call public helpers (e.g. `Expect(Program.Answer()==7);`).
  A generated checkpoint class is selected as the build's entry point.
- HTML rules support tags, attributes, text, nesting, labels for every control,
  unique IDs, same-page fragment targets, and heading order. CSS rules match
  parsed property/value/selector pairs and at-rule contexts.
  These are instructional checks, not full browser rendering, conformance
  certification, or proof of visual accessibility.

All interface copy belongs in `strings.py`; curriculum copy belongs in the
course JSON. A later Portuguese catalog won't require layout edits.

## Tests and screenshots

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
QT_QPA_PLATFORM=offscreen python main.py --smoke-test --screenshot home.png
```

Tests cover every reference solution and example, unfinished starters, malformed
data, course discovery, progress/streaks, process timeouts and cancellation,
missing compilers, output flooding, syntax checks, HTML/CSS rules, and GUI flows.

## Build the Windows portable edition

On Windows x64 with a complete CPython 3.12 installation (including Tcl/Tk) and
the .NET Framework 4 C# compiler:

```powershell
python -m pip install -r requirements-dev.txt
python packaging/build_windows.py
```

The builder copies the Python runtime, installs pinned application dependencies,
compiles the GUI launcher with the tortoise icon, verifies the relocated runtime
and launcher, and creates the portable ZIP plus checksum in `dist/`.
It must run on Windows; it does not pretend to cross-compile from Linux.

## Build the AppImage

On x86_64 Linux with Python 3.12+ available to run the build script:

```bash
python3 packaging/build_appimage.py
```

The build also creates `dist/Codercraft-0.6.0-source.zip` with the complete source,
curriculum, bundled font licenses, tests, and packaging scripts.
`dist/Codercraft-0.6.0-seven-course-curricula.zip` contains full content catalogs for
review/backup, not an independently runnable update for the old engine. The
0.3 four-part archives remain historical artifacts. Use the complete source
archive or AppImage to install the new engine and all courses together.

Verify the actual artifact's interpreter, installed-course answers/examples, and desktop:

```bash
python3 packaging/verify_appimage.py dist/Codercraft-0.6.0-x86_64.AppImage
```

Build-time internet access downloads checksum-verified standalone CPython,
AppImage tooling, and pinned Python dependencies. **It is not used by the app.**
The standalone runtime bundles Tcl/Tk, so learner GUI code doesn't depend on a
host Python. `.build/` contains the build runtime; `dist/` contains the artifact
and checksum. Build tools run with extraction mode and do not require FUSE.
Continuous upstream AppImage URLs can change: the builder refuses a checksum
mismatch rather than silently trusting a changed tool.
The official PySide6 Essentials package supplies all required Qt modules without
the unrelated WebEngine/multimedia add-ons. Store-specific AppStream validation
is skipped until the project has a real published homepage; none is fabricated.

CI builds Linux and Windows independently and uploads workflow artifacts.
On a version tag, it publishes a GitHub release only after both platform builds
and packaged checks pass. The release includes the matching README, release
notes, source/content archives, both platform downloads, and checksums.
A local build does not publish anything.

## Design and licenses

DarkShadowShell's actual QML (`Card.qml`, `WPal.qml`, `Rail.qml`, `Theme.qml`, and
`HomePage.qml`) informed the 26px rounded glass panels, subtle top-edge shine,
pill navigation, tonal groups, type hierarchy, and emphasized short motion.
Codercraft's QWidget implementation and moon art are original. The app icon is an
original engraved tortoise on a rose tile, styled after the ArtCraft Craft Apps
icon lineup (<https://getartcraft.com/apps>): a flat rounded-square color field
with a black-and-white copperplate-style animal engraving. The supplied screenshot's
rose accent now dominates tinted charcoal glass and luminous moon-white panels,
with saturated blue-purple shadows retaining Codercraft's night identity. DarkShadowShell
derives its colors from wallpaper, so there is no single universal exact palette.

See `THIRD_PARTY_NOTICES.md` and font licenses under `assets/fonts/`. PySide6/Qt
are dynamically linked and distributed under their applicable LGPL/GPL/commercial
terms; preserve the bundled notices when redistributing.
