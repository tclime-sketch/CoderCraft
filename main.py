#!/usr/bin/env python3
"""Launch with `python main.py`; the AppImage invokes this same entry point."""
import argparse
import sys
from pathlib import Path
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QMessageBox
from config import VERSION
from strings import tr
from ui.theme import install_theme
from ui.main_window import MainWindow


def main():
    parser = argparse.ArgumentParser(description="Codercraft — a quiet place to learn to code")
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("--smoke-test", action="store_true", help="Render then exit without interaction")
    parser.add_argument("--screenshot", type=Path, help="Save a Home screenshot (test mode)")
    args = parser.parse_args()
    app = QApplication(sys.argv[:1])
    app.setApplicationName("Codercraft")
    app.setDesktopFileName("codercraft")
    app.setOrganizationName("Codercraft")
    install_theme(app)
    try:
        window = MainWindow(show_errors=not args.smoke_test)
    except Exception as error:
        QMessageBox.critical(None, tr("error_heading"), tr("error_body", detail=str(error)))
        return 1
    window.show()
    if args.smoke_test:
        def finish():
            if args.screenshot:
                args.screenshot.parent.mkdir(parents=True, exist_ok=True)
                window.grab().save(str(args.screenshot))
            window.close()
        QTimer.singleShot(650, finish)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
