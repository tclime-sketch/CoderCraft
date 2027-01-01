<div align="center">

<img src="assets/codercraft.svg" width="128" alt="Codercraft — an engraved tortoise on a rose tile">

# Codercraft

**A little code. A little closer.**

A calm, local-first desktop school for learning to code by building real things.<br>
Nine complete courses · real checks · a gentle guide · no account required.

[![Latest release](https://img.shields.io/github/v/release/tclime-sketch/CoderCraft?style=for-the-badge&label=release&color=e8b3bd&labelColor=211d24)](https://github.com/tclime-sketch/CoderCraft/releases/latest)
![Windows · Linux](https://img.shields.io/badge/platform-Windows%20%7C%20Linux-e8b3bd?style=for-the-badge&labelColor=211d24)
![Nine courses](https://img.shields.io/badge/curriculum-9%20courses%20%C2%B7%20241%20lessons-e8b3bd?style=for-the-badge&labelColor=211d24)
![Tests](https://img.shields.io/badge/tests-1000%2B%20passing-e8b3bd?style=for-the-badge&labelColor=211d24)
![Local-first](https://img.shields.io/badge/local--first-offline%20%26%20private-e8b3bd?style=for-the-badge&labelColor=211d24)

</div>

---

<p align="center">
  <img src="assets/screenshots/home.png" width="100%" alt="Codercraft Home screen: rose-glass course cards for Python, C, C++, C#, Rust, HTML, CSS, JavaScript and Assembly on a dark moonlit background.">
</p>
<p align="center"><sub><strong>Home</strong> — nine complete courses, a one-click resume card, and progress that stays on your machine.</sub></p>

> *“You don't need to understand everything tonight. One small discovery is enough.”*

## Why Codercraft

- **Learn by building.** Every course ends in a real project you can run, export and keep — from a Tkinter desktop app and a native Assembly calculator to a responsive portfolio site.
- **Nine courses, one quiet workspace.** Python, C, C++, C#, Rust, HTML, CSS, JavaScript and x86-64 Assembly share the same calm, guided interface.
- **241 lessons · 54 levels · 482 annotated examples.** Every lesson bundles clear theory, two annotated examples, common mistakes, three hints, a reference solution and automatic checks.
- **Sable walks you through it.** When you're stuck, Sable offers ten gentle, predefined questions for the current exercise — then a redo check where you prove you got it on your own.
- **A real endgame.** Complete the seven core courses to light the constellation, then replay anything in Mastery mode, take on a fresh weekly challenge, and climb endless ranks.
- **Local-first by design.** No account, telemetry, AI, HTTP clients or runtime update checks. Progress lives in a local SQLite database; lessons, fonts, icons, logos, screenshots and checks are bundled with the app.
- **Made to feel calm.** Light and dark modes, smooth motion, optional UI sounds, and optional “Quiet Orbit” ambient music — all local, all opt-in where it matters.

## Gallery

<table align="center">
  <tr>
    <td width="50%"><img src="assets/screenshots/prestige.png" width="100%" alt="Constellation Prestige progress screen showing seven earned stars connected by a moonlit constellation."><br><sub><strong>Constellation Prestige</strong> — finish the seven core courses and light every star.</sub></td>
    <td width="50%"><img src="assets/screenshots/assembly-trail.png" width="100%" alt="The Assembly learning trail with six levels winding down a dark starry background."><br><sub><strong>Moonlit learning trails</strong> — six levels per course, one glowing next step at a time.</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="assets/screenshots/javascript-lesson.png" width="100%" alt="A JavaScript lesson with theory, an annotated example and a runnable console snippet."><br><sub><strong>Lessons that explain first</strong> — theory, annotated examples and common mistakes.</sub></td>
    <td width="50%"><img src="assets/screenshots/workspace.png" width="100%" alt="The Codercraft exercise workspace with a task panel, code editor and Run and check button."><br><sub><strong>The workspace</strong> — write code, run checks and reveal hints when you need them.</sub></td>
  </tr>
</table>

## New in 0.8.0 — Sable, atmosphere & polish

Version **0.8.0** is a comfort-and-guidance release: it makes Codercraft easier to learn in, easier to trust, and easier to come back to.

| What's new | What it means |
|---|---|
| **Sable, “I Walk You Through”** | A small moon-snake guide opens right beside the lesson. It offers 10 predefined, progressively revealing questions for the current exercise — from a small nudge to a fully worked explanation. |
| **Make Sure You Got It** | After the walkthrough, Sable asks you to rebuild the exercise yourself. You get 10 graded attempts with evidence-based feedback; if you need help, Sable offers 5 progressively clearer hints (the last is the most obvious). |
| **Light & dark mode** | Switch appearance from the header or About. The theme restyles live without rebuilding your page. |
| **Smooth motion** | Softer transitions, animated progress, and calmer UI movement. Reduced Motion is always available and disables/stops animations. |
| **UI sounds** | Optional, short, local interface sounds (off by default). No network, no music samples — just small cues. |
| **Quiet Orbit** | Optional original ambient background music, bundled locally and looped in-app with volume control. |
| **UI refresh** | Cleaner library/search flow, course switching, keyboard navigation, editor status/save cues, and layout refinements across the app. |

Sable is intentionally honest: its questions and hints are **authored ahead of time**, not generated at runtime. No AI, no network calls, no hidden solution leak during the redo check. See [WALKTHROUGH.md](WALKTHROUGH.md) for the full behavior.

## New in 0.7.0 — JavaScript & Assembly

Version **0.7.0** added two complete 24-lesson courses. Existing progress, seven-course prestige unlocks, stars, Mastery journeys, weekly rewards and all earlier courses are preserved.

| Course | What you learn | Capstone you build |
|---|---|---|
| **JavaScript** | Console output, values, conditions, loops, functions, arrays, objects, JSON, files, CommonJS modules, callbacks, promises, `async`/`await` and classes. | **Moon Tasks** — an exportable Node.js command-line organizer with `model.cjs`, `format.cjs` and `storage.cjs`, built across four checkpoints. |
| **Assembly (x86-64 NASM)** | Registers, `mov`, signed arithmetic, `imul`/`idiv`, flags, branches, loops, qword memory, bit masks, shifts, helpers, stack discipline, and Linux SysV / Windows x64 calling conventions. | **Moon Budget** — a native console calculator assembled with NASM and linked to a C caller, exported with build instructions for both Linux and Windows. |

Both courses ship with their own logos, syntax highlighting, exercise checks, weekly-challenge templates and exportable capstone projects. They award ordinary lesson XP and completion history but **do not add new prestige requirements**.

## Download & install

[![Open the latest release](https://img.shields.io/badge/GitHub%20Releases-latest%20downloads-e8b3bd?style=for-the-badge&logo=github&logoColor=white&labelColor=211d24)](https://github.com/tclime-sketch/CoderCraft/releases/latest)

The **latest release** contains desktop builds (when available), checksums, complete source, a nine-course curriculum backup, the README and release notes.

| File | What it is |
|---|---|
| `Codercraft-0.8.0-windows-x86_64.zip` | Windows 10/11 x64 portable app (Python, Qt, Tcl/Tk and all nine courses included). |
| `Codercraft-0.8.0-x86_64.AppImage` | Linux x86_64 desktop app (Python, Qt, Tcl/Tk and all nine courses included). |
| `Codercraft-0.8.0-source.zip` | Complete source, tests, exercises, curriculum, assets and packaging scripts. |
| `Codercraft-0.8.0-nine-course-curricula.zip` | Full content catalogs for review/backup — not an independently runnable update for older engines. |

Compare each platform download with its adjacent `.sha256` file.

### Windows 10/11 x64

1. Download `Codercraft-0.8.0-windows-x86_64.zip` from the release.
2. Extract **all** files to a writable folder.
3. Open `Codercraft.exe` beside the `runtime` and `app` folders.

The portable package needs no Python or pip on the target machine, no administrator access and no internet connection. Progress is stored under `%LOCALAPPDATA%\Codercraft`. The launcher uses the standard .NET Framework 4 included with Windows; if MSVC runtime DLLs are missing, install the official [Visual C++ x64 Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe).

> **Unsigned build:** SmartScreen may warn about an unrecognized publisher. No signing or external audit is claimed. Verify downloads you trust rather than treating the warning as proof of safety.

```powershell
Get-FileHash .\Codercraft-0.8.0-windows-x86_64.zip -Algorithm SHA256
```

### Linux x86_64

```bash
chmod +x Codercraft-0.8.0-x86_64.AppImage
./Codercraft-0.8.0-x86_64.AppImage
```

No Python, pip, Qt, Tkinter or internet connection is needed at runtime. On systems without usable FUSE, run `APPIMAGE_EXTRACT_AND_RUN=1 ./Codercraft-0.8.0-x86_64.AppImage`. To check the download:

```bash
sha256sum -c Codercraft-0.8.0-x86_64.AppImage.sha256
```

Target: **x86_64 Linux with glibc 2.34+**, a graphical desktop and the standard graphics/font libraries. Qt's X11 backend also needs XCB/XKB libraries such as `libxcb-cursor0` and `libxkbcommon-x11-0` on Debian/Ubuntu; Wayland uses Qt's bundled Wayland plugin. Testing on one machine does not guarantee coverage for every distribution.

## The nine courses

Every course has **six levels**, **24+ lessons**, two annotated examples per lesson, three hints and a final project.

| Course | Lessons | Capstone project | Local checks use |
|---|---:|---|---|
| **Python** | 36 | **Moon Notes** — a six-checkpoint Tkinter desktop application | Bundled Python + Tcl/Tk |
| **C** | 37 | **Moon Tasks** — a persistent terminal organizer, plus an optional GTK4 preview lesson | `gcc` (C17) |
| **C++** | 24 | **Moon Ledger** — a persistent console app with references, STL, classes and RAII | `g++` (C++17) |
| **C#** | 24 | **Moon Tasks** — an OOP/LINQ console organizer, with an optional WinForms lesson | .NET SDK 6+ or `mcs` + `mono` |
| **Rust** | 24 | **Moon Book** — a persistent CLI using ownership, borrowing, structs, enums and `Result` | `rustc` (2021) |
| **HTML** | 24 | **Moon Studio** — a three-page offline portfolio with local assets | Built-in structural checks |
| **CSS** | 24 | **Moon Studio** — a responsive portfolio with focus, reduced-motion and print styles | Built-in CSS parser |
| **JavaScript** | 24 | **Moon Tasks** — a Node.js command-line organizer with JSON persistence | Node.js 20+ (`node`) |
| **Assembly (x86-64)** | 24 | **Moon Budget** — a native calculator linked to a C caller | NASM + 64-bit GCC (MinGW-w64 on Windows) |

Lessons remain readable without optional toolchains; missing tools show clear setup guidance instead of a traceback.

## Learn by doing

1. **Resume or choose.** Use **Continue where you left off** for a one-click return to your next exercise, or explore the nine course cards.
2. **Follow the trail.** Each course winds through six levels. Future levels unlock one small step at a time, while Projects gives you non-linear access to checkpoints.
3. **Understand → Explore → Try.** Preview the task, predict what each example does, run it, and compare before editing your own starter code.
4. **Ask Sable.** Tap the snake at the bottom of a lesson to open a small in-app guide with 10 predefined questions for that exact exercise. It starts with a nudge and builds up to a fully worked explanation.
5. **Prove you got it.** After the walkthrough, rebuild the exercise on your own. Sable can still offer 5 progressive hints during the redo, but the full worked solution stays hidden.
6. **Check real behavior.** Python, JavaScript, C, C++, C#, Rust and Assembly exercises execute real code when their optional toolchain is present; HTML/CSS exercises are parsed structurally and never executed. Limitations are stated in the app — checks are not a full browser or accessibility audit.
7. **Keep what you build.** Press **Run & check** (`Ctrl+Enter`), then export your final project as source — including local companion files for multi-file JavaScript, Assembly, Python and web projects — and run it independently.

### Sable's walkthrough (honest by design)

- **10 predefined questions per exercise** (241 guides / 2,410 questions total), authored ahead of time — no generation, no model, no network.
- **Compact anchored panel** inside the app (not a separate window), closeable without losing lesson place.
- **Redo check:** 10 graded attempts, evidence-based feedback, and no full solution leak.
- **5 redo hints** available during the check, from small nudge to most obvious; revealed hints persist across attempts/restarts.
- **After 10 failures:** re-read the lesson and pass a fresh rebuild before reopening the guide.
- **Safe for progress:** walkthrough state is stored separately and never overwrites ordinary drafts or earned XP/completion.

See [WALKTHROUGH.md](WALKTHROUGH.md) for details.

### Exportable capstones at a glance

- **HTML/CSS — Moon Studio:** export a ZIP with your current editor text and local companion assets; extract everything and open `index.html`. Contact buttons are an honest offline demo: they do not submit or store data. Inspect keyboard access, narrow layouts, zoom, reduced motion and print manually; structural checks are not a visual audit.
- **C — Moon Tasks:** a local terminal organizer that adds, lists, completes, removes, saves and loads tasks with bounded input and transactional saves. Export `moon_tasks.c` and build with `gcc -std=c17 -Wall -Wextra moon_tasks.c -o moon_tasks`. The optional GTK4 lesson has a standard-C fallback for local checks; GTK itself is not required.
- **JavaScript — Moon Tasks:** CommonJS `.cjs` files for Node.js, not a browser. `document`, `window` and `prompt` do not exist. Export your `moon_tasks.cjs` with `model.cjs`, `format.cjs` and `storage.cjs`; create `commands.txt` with `ADD Read`, `LIST`, `SAVE`, `QUIT` on separate lines, then run `node moon_tasks.cjs my-tasks.json < commands.txt`. Input is buffered until end-of-input; files save only on `SAVE`.
- **Assembly — Moon Budget:** export `main.asm`, `caller.c` and plain build instructions for both platforms. Your assembly implements `int64_t solve(int64_t a, int64_t b)`; the C caller reads two integers and prints the signed 64-bit result in RAX. It clamps a balance to 0–1000, charges a one-unit fee and rejects unaffordable or negative requests with `-1`. It is a calculator, not a ledger or financial storage.

## Optional external toolchains

Everything except executing the optional native/console courses works out of the box. Lessons, logos, syntax highlighting, theory and examples remain available offline. Install only the tools you want; Codercraft never downloads packages, invokes package managers or fetches dependencies.

| Course | How checks run | Optional tools on PATH |
|---|---|---|
| Python | Local subprocess; stdout, AST and assertions | None in the AppImage |
| C | Compile C17, run native binary and assertion harness | `gcc` |
| C++ | Compile C++17, run native binary and assertion harness | `g++` |
| C# | Offline .NET console build and behavioral assertions | .NET SDK 6+ with local targeting packs, or `mcs` + `mono` |
| Rust | Compile Rust 2021, run native binary and assertion harness | `rustc` |
| HTML / CSS | Built-in structural parsing | None |
| JavaScript | Local Node.js subprocess; stdout and exported-function assertions | Node.js 20+ (`node`) |
| Assembly | NASM x86-64 function linked to a compiled C console/assertion harness | NASM + 64-bit GCC (`gcc`; MinGW-w64 GCC on Windows) |

### JavaScript notes

Install [Node.js](https://nodejs.org/) 20+ separately, verify `node --version`, then restart Codercraft. Exercises use CommonJS `.cjs` programs run by local Node.js; async assertions are awaited and never rely on npm packages. Standard input is supplied by the checker — use the provided `node:fs` boilerplate rather than a browser prompt. The capstone reads all commands before acting; it is not an interactive prompt. Saves overwrite the target directly on `SAVE` and are not crash-safe or multi-writer storage. Earlier checkpoint customizations aren't automatically merged into exported companion modules.

### Assembly notes

Assembly is **x86-64 NASM** — not ARM, 16-bit DOS, a browser simulator or MASM. Install NASM and a 64-bit GCC toolchain separately; verify `nasm -v` and `gcc -dumpmachine` (it must target x86_64). On Linux, exercises assemble as ELF64 and call the SysV ABI (`RDI`, `RSI`); on Windows they assemble as COFF64 and use the Windows x64 ABI (`RCX`, `RDX`). Both return the result in `RAX`; the visible `ARG_A` / `ARG_B` macros in the supplied ABI header select the right input registers. No Linux syscalls are reused on Windows and the app does not emulate another CPU. Native code runs with your permissions, outside a sandbox.

### Native compiler notes

- Debian/Ubuntu: `sudo apt install build-essential rustc` installs the C/C++/Rust tools. Install the .NET **SDK** (not only the runtime) separately if desired. Mono supports older C# syntax; exercises for it must use compatible syntax. .NET projects target the highest installed SDK.
- WinForms GUI execution requires Windows; Linux checks verify console logic and extracted logic, not WinForms.
- GTK, Qt, egui and iced are optional course topics, not Codercraft dependencies. Guarded GUI examples supply console fallbacks for local checks; running those fallbacks does not verify external GUI branches.
- C's optional GTK4 preview can be built separately with `gcc -std=c17 -DCODERCRAFT_USE_GTK gtk_preview.c $(pkg-config --cflags --libs gtk4) -o gtk_preview`. No GTK installation is required to finish Moon Tasks or use Codercraft.

## Constellation Prestige & the endgame

The required seven course IDs are `python`, `c`, `cpp`, `csharp`, `rust`, `html` and `css`. A placeholder or empty course never counts. Completing all seven earns permanent stars, connects the constellation, and unlocks **Mastery**, **weekly challenges** and **endless ranks**. Installing a course never grants completion or unlocks the endgame; extra or custom courses never replace the canonical seven or erase earned stars.

**JavaScript and Assembly** earn ordinary lesson XP and completion history and have weekly templates, but they are **not new prestige gates**. Existing seven-course unlocks, stars, rings and Mastery snapshots remain unchanged.

### Mastery replay

After prestige unlock, replay any completed lesson with one hint maximum and no in-mode solution reveal. Output matching is exact (final newline and trailing spaces matter; platform CRLF is normalized), and a 60–600 second budget based on lesson length includes compile/check time. Reward: **75 XP** with no hint (3× normal), **50 XP** with one hint (2×). Each lesson pays once per prestige journey, with duplicate-award protection; later replays can improve the best time without farming the same bonus. Mastery keeps its own draft and deadline, doesn't overwrite ordinary lesson drafts, and resets attempts after expiry or clock reversal. Offline local data is not an anti-cheat system.

### Weekly challenge

After prestige unlock, one challenge is generated per local ISO week (Monday boundary) from your local installation seed, using a completed course's audited template. Inputs, list order, expected results or the HTML/CSS text/spacing task are randomized with bounded parameters. The entire exercise is persisted for the week, so restarts, edits or newly installed courses cannot reroll it. Answer oracles are explicit arithmetic/collection logic — never `eval`, AI, reference-code execution or a network service. Winning awards **250 XP once** and lights a permanent trophy. The current week's reward cannot be claimed by an expired attempt. All nine courses have compatible templates, including the Assembly `assembly_sum` generator; arbitrary template code is never executed to compute expected answers.

### Endless ranks

XP earned after the seven-course unlock advances through **Twilight, Midnight, Moonrise, Eclipse and Supernova**, repeating in numbered generations. Successive rank costs grow (250, 750, 1500, 2500, ...); there is no final rank or XP cap. Home and Progress show your rank and progress bar. Every full Mastery journey across the seven courses adds a permanent ring and starts another.

## Progress, data & safety

- **Where progress lives:** Windows `%LOCALAPPDATA%\Codercraft`; Linux `$XDG_DATA_HOME/Codercraft` (normally `~/.local/share/Codercraft/progress.sqlite3`). Progress, drafts, hints, per-course completion, active course, XP, streak days, appearance preferences and walkthrough state live in transactional SQLite.
- **Backups:** Close the app and back up the entire `Codercraft` data folder, including any SQLite journal files. The app never writes progress into its installation.
- **Preserved history:** Ordinary checks never award repeat XP; bonuses use their own transactional idempotent ledger. A streak reflects new ordinary completions or successful Mastery/weekly activity on consecutive local days. Reopening yesterday's work doesn't rewrite history.
- **Existing data:** Earlier data directories migrate automatically to `Codercraft` on first launch, preserving progress and custom packs. If both old and new directories exist, the new one is used without merging or overwriting either. Additive database migrations preserve ordinary lesson rows and create backups; no completion, XP, draft or hint counter is reset.
- **No network runtime:** No accounts, telemetry, AI, HTTP clients or update checks. Fonts, icons, lessons, validation and diagnostics are local.
- **Code runs with your permissions, not inside a security sandbox.** Temporary folders and timeouts do not prevent code from reading or changing files, starting processes or using the network. Only run code you trust. Python/native runs are limited to 10 seconds; compilation to 45 seconds per test; output to 256 KiB; exercise source to 512 KiB. Cancellation and POSIX process-group termination clean up child processes; Windows uses `taskkill`. HTML/CSS are never executed.
- **Motion & sound:** Decorative motion uses brief Qt animations; Reduced Motion disables/stops animations. UI sounds and ambient music are opt-in, local, and can be turned off at any time.

## Run from source

Python **3.11+**:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

On Windows activate `.venv\Scripts\activate` (PowerShell: `.\.venv\Scripts\Activate.ps1`). Your source interpreter needs Tkinter for local GUI previews (often `python3-tk` on Debian/Ubuntu). The AppImage already includes Tcl/Tk.

## Tests & verification

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
QT_QPA_PLATFORM=offscreen python main.py --smoke-test --screenshot home.png
```

The suite covers reference solutions and examples, unfinished starters, malformed data, course discovery, missing tools, compile failures, timeouts, cancellation, output flooding, syntax/source checks, HTML/CSS rules, progress/streaks, prestige, Mastery, weekly variations, walkthroughs, UI behavior, packaging and GUI flows.

<details>
<summary><strong>Build desktop editions and verify artifacts</strong></summary>

### Windows portable edition

On Windows x64 with a complete CPython 3.12 installation (including Tcl/Tk) and the .NET Framework 4 C# compiler:

```powershell
python -m pip install -r requirements-dev.txt
python packaging/build_windows.py
```

The builder copies the Python runtime, installs pinned application dependencies, compiles the GUI launcher with the tortoise icon, verifies the relocated runtime and launcher, and creates the portable ZIP plus checksum in `dist/`. It must run on Windows; it does not cross-compile from Linux.

### Linux AppImage

On x86_64 Linux with Python 3.12+:

```bash
python3 packaging/build_appimage.py
python3 packaging/verify_appimage.py dist/Codercraft-0.8.0-x86_64.AppImage
```

Build-time internet access downloads checksum-verified standalone CPython, AppImage tooling and pinned Python dependencies; **the app itself makes no network requests**. Build tools run with extraction mode and don't require FUSE. `.build/` holds the build runtime; `dist/` holds artifacts and checksums. The builder refuses a changed upstream checksum rather than trusting it.

</details>

## Project layout

```text
main.py                    Entry point; smoke-test/screenshot mode
config.py, strings.py      Paths, constants, translatable interface strings
core/
  lesson_loader.py         Generic discovery and validation
  models.py                Course/lesson/result data objects
  runners/                 Python, C, C++, C#, Rust, markup, JS, NASM, processes
  checker.py               Source rules, tests, stdout diff
  walkthrough.py           Static Sable guides and evidence-based redo diagnostics
  source_checks.py         Python AST and comment-aware source requirements
  source_export.py         Safe project ZIP exports with authored companions
  markup_checks.py         HTML structure and parsed CSS requirements
  error_explainer.py       Beginner diagnostic explanations
  progress_store.py        Atomic/idempotent SQLite progress
  learning_path.py         Resume targets and legacy-aware unlock states
  prestige.py              Endless rank costs and challenge timing rules
  weekly.py                Persisted, rule-based weekly variation engine
ui/
  home.py, learn.py        Resume dashboard and winding course trail
  level.py                 Vertical lesson stepper with direct next actions
  lesson.py, exercise.py   Core reading/practice loop
  walkthrough.py           Sable's anchored in-app guide panel
  projects.py, progress.py Project checkpoints and learning history
  about.py, setup_guide.py Local help
  celebration.py           Full-moon finishing moment
  main_window.py           Navigation and background workers
  appearance.py            Light/dark theme resolution and live restyling
  sounds.py, music.py      Optional local UI sounds and ambient music
  widgets/                 Cards, moon, snake, editor, feedback, motion
assets/                    Original icon, fonts, logos, screenshots, music, sounds
data/lessons/<course>/     Course manifests, lesson JSON, weekly templates, guides
tests/                     Engine, curriculum, subprocess, packaging and UI tests
packaging/                 AppImage/Windows builders, verifiers, course authoring
```

<details>
<summary><strong>Author a custom course</strong></summary>

Create `data/lessons/my-course/course.json`; the folder name isn't special. Its `language` selects an adapter, so a course needs no new UI code. Course and lesson IDs are persistent progress keys — don't rename them casually.

On Linux, an AppImage is read-only. Add writable course packs under `$XDG_DATA_HOME/Codercraft/courses/<folder>/` (normally `~/.local/share/Codercraft/courses/`), then restart. A valid local course with the same ID overrides its bundled course; an invalid local pack is reported without erasing the bundled one. Course packs are trusted code because their behavioral assertions run locally.

Minimal manifest (a distinct lesson minimum of four is enforced):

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

Executable course tests can include `stdin`, `stdout`, `source`, `files` and `assertions` (also `sketch`/`sketch_png` for Python). HTML structure is checked in order and self-closing forms are normalized. CSS rule blocks use the same `{ ... }` format as the bundled course. Reference solutions and examples must pass the course's own checks. Re-validate after every edit.

</details>

## Contributing & license

- Open a **Course / Lesson issue** for bugs in lessons, hints, checks, examples, diagnostics or packaging.
- Keep lessons short, concrete and beginner-friendly. Every new/changed reference solution and example must pass local checks.
- External tools are optional; missing tools should produce clear guidance, not crashes.
- No proprietary art assets, trademarked logos or external services. HTML/CSS remain structural; export checks remain honest.

Licensed under **GPL-3.0-or-later** (`SPDX-License-Identifier: GPL-3.0-or-later`). See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for bundled fonts, the app icon and desktop/AppImage components. Codercraft is not affiliated with Python, Rust, Microsoft, Oracle, the C++ Standards Committee, the Qt Company, or any other language/tool vendor.

---
<div align="center"><sub>Made with care for people who like learning in small, quiet steps.</sub></div>
