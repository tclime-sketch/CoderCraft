from PySide6.QtWidgets import QDialog
from strings import tr
from ui.theme import column, label, button
from config import MUTED


class SetupGuide(QDialog):
    def __init__(self, language, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("toolchain_missing"))
        self.resize(540, 300)
        box = column(self, 28)
        box.addWidget(label(tr("toolchain_missing"), 24, wrap=True))
        box.addWidget(label(tr("setup_" + language), 15, MUTED, wrap=True))
        box.addWidget(button(tr("celebrate_close"), self.accept, True))
