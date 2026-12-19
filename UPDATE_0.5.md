# Codercraft 0.5.0 — All Seven

Codercraft 0.5.0 is the first release under the Codercraft name (formerly Luar).

## New in 0.5.0

- Rebranded from Luar to Codercraft across the application, packaging, and docs.
- New original app icon: an ArtCraft-style engraved tortoise on a rose tile
  (inspired by the Craft Apps icon lineup at https://getartcraft.com/apps).
- Version bumped to 0.5.0. All seven courses, 193 lessons, saved progress,
  and endgame features are unchanged; existing progress data remains compatible.

All seven bundled curricula are installed and usable offline:

| Course | Levels | Lessons | Final project |
|---|---:|---:|---|
| Python | 6 | 36 | Moon Notes, Tkinter notebook |
| C | 6 | 37 | Moon Tasks, persistent terminal organizer |
| C++ | 6 | 24 | Moon Ledger, persistent expense CLI |
| C# | 6 | 24 | Moon Tasks, OOP/LINQ task CLI |
| Rust | 6 | 24 | Moon Book, owned/borrowed task CLI |
| HTML | 6 | 24 | Moon Studio, three-page offline portfolio |
| CSS | 6 | 24 | Moon Studio, responsive styled portfolio |

**193 lessons, 42 levels, 386 annotated examples.** Each lesson includes
short theory, common mistakes, an unfinished exercise, three hints, a reference
solution, and local checks. Python/C lesson IDs and content remain unchanged.

## What changed

- C++: streams, typed values, strings, vectors, maps, algorithms, references,
  const contracts, header/source organization, classes, RAII, smart pointers,
  checked parsing, and a three-checkpoint persistent ledger.
- C#: checked input, collections, LINQ, methods/out parameters, namespaces,
  exceptions/disposal, encapsulation, properties, interfaces, callbacks, and
  a three-checkpoint persistent organizer.
- Rust: ranges, strings/UTF-8, vectors/maps, Option/Result, modules/tests,
  moves, borrowing, structs/enums, and a three-checkpoint persistent CLI.
- Optional real guarded Qt, WinForms, and egui introductions. External GUI
  branches are instructional examples, not required dependencies or claims of
  cross-platform execution. WinForms is Windows-only.
- HTML: semantics, local navigation/assets, tables, labeled forms, keyboard
  access, media alternatives, and an exportable multi-page site.
- CSS: cascade, spacing/typography, flex/grid, focus states, tokens, responsive
  layout, reduced motion, progressive enhancement, and print presentation.
- Export web projects as ZIPs containing the **current editor text** and local
  companion pages/styles/SVG. Paths are validated before archive creation.
- Rust and C# now support behavioral assertion harnesses, in addition to
  stdout checks. HTML/CSS examples are parsed, never executed or network-loaded.
- Every course owns weekly templates. Compiled/Python exercises vary bounded
  inputs; HTML varies outline text; CSS varies the spacing requirement. Rules,
  instructions, and reference answers vary together and are snapshotted.

## Installation and compatibility

Use `Codercraft-0.5.0-x86_64.AppImage` or the complete source ZIP. The separate
`seven-course-curricula.zip` is a full-file content review/backup, **not an
independently runnable update for the older engine**. Inline catalogs, new
assertion harnesses, and bundled web exports require the 0.5 engine.
The 0.3 and 0.4 four-part visual-update ZIPs remain historical artifacts.

No new Python dependencies. The AppImage bundles Python/Qt/Tkinter. Native
exercise execution still needs optional host `gcc`, `g++`, `rustc`, or a .NET
SDK 6+ with local framework packs (alternatively compatible Mono). Missing
tools show setup guidance; Codercraft never fetches packages. HTML/CSS need no compiler.

Progress remains in the same SQLite database. Installation does not mark new
lessons complete, grant XP, or change ordinary drafts/hints. The existing additive
v1 migration/backup remains in effect. Constellation/Mastery/weekly unlocks still
require actual completion of **all seven** courses, not just installation.

Native code runs with your permissions, not in a security sandbox. Web checks
are instructional structure/declaration checks, not a full accessibility,
browser rendering, or HTML/CSS conformance audit. Open exported sites locally
for keyboard, narrow-screen, zoom, reduced-motion, and print review.

## Authoring

Existing per-lesson JSON catalogs still work. New course manifests may instead
embed full lesson objects in each level's `lessons` array; both formats use the
same validation and persistent IDs. `packaging/author_courses.py` reproduces the
curated C#/HTML/CSS catalogs for maintainers; the app only reads the shipped JSON. Running that authoring script deliberately replaces those three bundled catalogs.