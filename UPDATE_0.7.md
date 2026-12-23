# Codercraft 0.7.0 — JavaScript & Assembly

<p align="center">
  <img src="https://raw.githubusercontent.com/tclime-sketch/CoderCraft/v0.7.0/assets/screenshots/home.png" width="100%" alt="Codercraft 0.7.0 Home with nine complete courses">
</p>

**Nine courses · 241 lessons · 54 levels · 482 annotated examples**

Version 0.7.0 adds **JavaScript** and **x86-64 NASM Assembly** to the Windows and Linux desktop builds. Existing progress, seven-course prestige unlocks, stars, Mastery journeys, weekly rewards and all earlier courses are preserved.

## New courses

| Course | 24 lessons cover | Capstone you build |
|---|---|---|
| **JavaScript** | Console messages, values, conditions, loops, functions, arrays, objects, JSON, files, CommonJS modules, callbacks, promises, `async`/`await` and classes. | **Moon Tasks** — an exportable Node.js command-line organizer with `model.cjs`, `format.cjs` and `storage.cjs`, built across four checkpoints. |
| **Assembly (x86-64 NASM)** | Registers, signed arithmetic, `imul`/`idiv`, flags, branches, loops, qword memory, bit masks, shifts, helpers, stack discipline, and Linux SysV / Windows x64 calling conventions. | **Moon Budget** — a native console calculator assembled with NASM and linked to a C caller, exported with build instructions for Linux and Windows. |

Both courses include language logos, syntax highlighting, real exercise checks, weekly-challenge templates, exportable source projects and a completed-course celebration. They earn ordinary lesson XP and completion history but do **not** add new prestige requirements.

## Downloads

| Platform | Download | Start here |
|---|---|---|
| Windows 10/11 x64 | [`Codercraft-0.7.0-windows-x86_64.zip`](https://github.com/tclime-sketch/CoderCraft/releases/download/v0.7.0/Codercraft-0.7.0-windows-x86_64.zip) | Extract **all** files, keep `runtime` and `app` beside `Codercraft.exe`, then run `Codercraft.exe`. |
| Linux x86_64 | [`Codercraft-0.7.0-x86_64.AppImage`](https://github.com/tclime-sketch/CoderCraft/releases/download/v0.7.0/Codercraft-0.7.0-x86_64.AppImage) | `chmod +x` and run. Use `APPIMAGE_EXTRACT_AND_RUN=1` when FUSE is unavailable. |
| Complete source | [`Codercraft-0.7.0-source.zip`](https://github.com/tclime-sketch/CoderCraft/releases/download/v0.7.0/Codercraft-0.7.0-source.zip) | Full source, tests, curriculum, assets and packaging scripts. |
| Curriculum backup | [`Codercraft-0.7.0-nine-course-curricula.zip`](https://github.com/tclime-sketch/CoderCraft/releases/download/v0.7.0/Codercraft-0.7.0-nine-course-curricula.zip) | Full content catalogs for review/backup; not a standalone engine update. |

Each platform download has an adjacent `.sha256` file. The portable builds include Python, Qt, Tcl/Tk and all nine courses, but not Node.js, NASM or GCC.

### Windows notes

The Windows app is **unsigned** and may trigger SmartScreen. It uses the standard .NET Framework 4 launcher support and needs the Microsoft Visual C++ x64 runtime when not already installed. No signing or external audit is claimed. Progress is stored under `%LOCALAPPDATA%\Codercraft`.

### Linux notes

Target: x86_64 Linux with glibc 2.34+, a graphical desktop and standard graphics/font libraries (plus XCB/XKB libraries such as `libxcb-cursor0` for Qt's X11 backend). Progress is stored under `$XDG_DATA_HOME/Codercraft`.

## Required tools for the new exercises

- **JavaScript:** Node.js 20+ (`node`) installed separately. No npm packages or network calls are needed. Programs use CommonJS `.cjs` files, not a browser.
- **Assembly:** an x86-64 Linux or Windows host, **NASM**, and a **64-bit GCC** toolchain (**MinGW-w64 GCC** on Windows), all on `PATH`. Linux exercises use ELF64/SysV; Windows exercises use COFF64/Win64. The visible `ARG_A` / `ARG_B` macros select the ABI input registers and the result returns in `RAX`. No Linux syscalls are reused on Windows and there is no CPU emulator.

Lessons stay readable without optional tools. Native code and JavaScript run with your user permissions, **not inside a security sandbox**.

## Verification

The release workflow verifies Linux and Windows independently before publishing. Both jobs install Node.js, NASM and GCC **on the CI machine**, so all JavaScript and Assembly reference solutions and examples execute rather than being silently skipped. The Linux job runs the full test suite (934 tests), builds the AppImage, verifies all 241 solutions and 482 examples, and checks the packaged desktop. The Windows job runs the packaging/JavaScript/Assembly tests, builds the portable ZIP with the relocated runtime and launcher, and verifies available exercises on Windows. Release assets are published only after both platform jobs pass.
