# Third-party notices

## Visual reference

DarkShadowShell, https://github.com/shadowww-dev/DarkShadowShell (MIT).
Source inspected at commit `b202838e85e805d6a591d3638de098ec00fb4d9b`.
Codercraft reimplements the visual concepts in original Python widgets, rather than
embedding the shell's QML or depending on Quickshell.

## Fonts

Google Sans Flex and Google Sans Code, Google Fonts.
SIL Open Font License 1.1. Full license text is included with each font under
`assets/fonts/GoogleSansFlex-OFL.txt` and `GoogleSansCode-OFL.txt`.
Sources: https://github.com/google/fonts/tree/main/ofl/googlesansflex and
https://github.com/google/fonts/tree/main/ofl/googlesanscode.

## Runtime

- CPython: Python Software Foundation License and included third-party notices.
  The standalone distribution and its licenses are bundled under `usr/python/`.
  Source: https://www.python.org/downloads/source/
- python-build-standalone: https://github.com/astral-sh/python-build-standalone
- Tcl/Tk: permissive Tcl/Tk licenses; notices are in the standalone runtime.
- PySide6, Shiboken6, and Qt 6: The Qt Company and contributors.
  LGPLv3/GPL/commercial licensing as applicable. Shared libraries and package
  notices are preserved under the bundled site-packages directory.
  Sources: https://download.qt.io/official_releases/QtForPython/ and
  https://code.qt.io/cgit/pyside/pyside-setup.git/ and
  https://code.qt.io/cgit/qt/qtbase.git/
  The AppImage can be extracted with `--appimage-extract` for library inspection
  and replacement. Codercraft does not restrict debugging or replacement of LGPL
  components.
  Full LGPLv3, LGPLv2.1, GPLv3, and Qt exception texts are also included under
  `assets/licenses/`. Exact corresponding upstream source releases:
  https://download.qt.io/official_releases/qt/6.10/6.10.2/single/ and
  https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.10.2-src/
- tinycss2: BSD 3-Clause; webencodings: BSD. Package metadata and notices are
  preserved in the runtime. Sources: https://github.com/Kozea/tinycss2 and
  https://github.com/gsnedders/python-webencodings.
- miniaudio 1.73 (Python bindings, miniaudio and stb_vorbis): MIT.
  Full notice: `assets/licenses/miniaudio-MIT.txt`.
  Source: https://github.com/irmen/pyminiaudio.
  CFFI and pycparser dependency notices are preserved in installed package metadata.
  Only local playback/decoding is used, not capture or network streaming.
- AppImage runtime / appimagetool: respective upstream licenses embedded in the
  distributed tools. Sources: https://github.com/AppImage/type2-runtime and
  https://github.com/AppImage/appimagetool.

The build environment also installs pytest and dependencies to run the test
suite. Their package metadata and licenses remain in this initial AppImage.

## Language logos

The bundled language logos in `assets/languages/` (except the original Assembly
chip badge) come from Devicon v2.17.0
(https://github.com/devicons/devicon), distributed under the MIT license.
The complete license is included in `assets/languages/LICENSE`. Language names
and logos belong to their respective owners; no endorsement is implied.

## Original audio

`assets/music/quiet-orbit.ogg` is an original synthesized ambient composition;
`assets/sounds/` contains original non-musical UI effects. Neither uses sampled
recordings or transcriptions of existing music. Reproduction scripts live in
`packaging/author_ambient_music.py` and `packaging/author_ui_sounds.py`.
