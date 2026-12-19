# Codercraft 0.6.0 — Windows & clearer learning

<img src="https://raw.githubusercontent.com/tclime-sketch/CoderCraft/main/assets/codercraft.svg" width="128" alt="Codercraft tortoise">

## What changed

- **Windows x64 portable edition:** extract the complete ZIP and launch
  `Codercraft.exe`. Includes Python, Qt, Tcl/Tk, fonts, and all course content.
- **Refined tortoise icon:** more natural proportions, curved shell plates,
  engraved details, four legs, and a smaller expressive eye on the rose tile.
- **Language logos:** all seven courses now have offline logos on their cards
  and course headers, with readable contrast and accessible names.
- **Clearer lessons:** Understand → Explore → Try, task previews, numbered
  examples, prediction prompts, and paired sample input/expected output.
- **Branding fixes:** Codercraft throughout the sidebar, window icon, launcher,
  packaging, course text, and documentation. Fixed the clipped sidebar title.
- **Progress compatibility:** the previous data folder is migrated without
  resetting drafts, hints, completions, XP, or custom course packs. Existing new
  data is never overwritten or merged automatically.

All **193 lessons, 42 levels, 386 examples, seven courses**, constellation
prestige, Mastery replays, and offline weekly challenges remain available.

## Downloads

- **Windows 10/11 x64:** `Codercraft-0.6.0-windows-x86_64.zip`
- **Linux x86_64:** `Codercraft-0.6.0-x86_64.AppImage`
- **Source:** `Codercraft-0.6.0-source.zip`
- **Content backup:** `Codercraft-0.6.0-seven-course-curricula.zip`

Windows: extract **all** files before launching `Codercraft.exe`; do not move
the executable away from its `runtime` and `app` folders. The launcher requires
.NET Framework 4 (included in Windows 10/11). If Windows reports missing MSVC
runtime DLLs, install Microsoft's official Visual C++ 2015–2022 x64 Redistributable.
This release is unsigned; Windows may show a SmartScreen warning. Verify the
download source and checksums; no signing or SmartScreen reputation is claimed.

Linux:

```bash
chmod +x Codercraft-0.6.0-x86_64.AppImage
./Codercraft-0.6.0-x86_64.AppImage
```

Verify each download against its adjacent `.sha256` file. On Windows,
`Get-FileHash .\Codercraft-0.6.0-windows-x86_64.zip -Algorithm SHA256` prints the
hash to compare. For Linux, use `sha256sum -c` from the download directory.

Native exercise compilers (`gcc`, `g++`, `rustc`, .NET SDK/Mono) remain optional
external dependencies. HTML/CSS need none. WinForms previews require Windows.
Code runs locally with your permissions, **not in a security sandbox**.

## Release checks

The release workflow publishes only after both platform builds succeed. Linux
verification checks the packaged desktop and course answers/examples. Windows
verification uses the relocated bundled Python for Python/HTML/CSS reference
solutions and examples, validates all 193 lessons, imports Tkinter, and smoke-tests
the GUI launcher. Windows native compiler execution is not claimed by those
portable-package checks.
