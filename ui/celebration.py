from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog
from config import MUTED, BG
from strings import tr
from ui.theme import label, button, column, eyebrow
from ui.widgets.moon import Moon
from ui.appearance import set_style


class Celebration(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("app"))
        set_style(self, f"QDialog {{ background: {BG}; }}")
        box = column(self, 60, 22)
        box.addStretch()
        box.addWidget(eyebrow(tr("full_moon").upper()), alignment=Qt.AlignmentFlag.AlignCenter)
        moon = Moon(.1, 300)
        box.addWidget(moon, alignment=Qt.AlignmentFlag.AlignCenter)
        box.addWidget(label(tr("celebrate_title"), 42, weight=500), alignment=Qt.AlignmentFlag.AlignCenter)
        message = label(tr("celebrate_body"), 18, MUTED, wrap=True)
        message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        box.addWidget(message)
        box.addWidget(button(tr("celebrate_close"), self.accept, True), alignment=Qt.AlignmentFlag.AlignCenter)
        box.addStretch()
        moon.set_progress(1.0)
