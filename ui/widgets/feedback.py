from PySide6.QtWidgets import QPlainTextEdit
from config import ACCENT, MUTED
from strings import tr
from ui.theme import label, eyebrow
from ui.widgets.card import Card
from ui.theme import MONO
from PySide6.QtGui import QFont
from ui.appearance import set_style


class Feedback(Card):
    def __init__(self):
        super().__init__(padding=18)
        self.title = label(tr("idle_feedback"), 13, MUTED, wrap=True)
        self.box.addWidget(self.title)
        self.detail = label("", 13, MUTED, wrap=True)
        self.box.addWidget(self.detail)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setAccessibleName(tr("output"))
        self.output.setFont(QFont(MONO, 10))
        self.output.setMaximumHeight(165)
        self.output.hide()
        self.box.addWidget(self.output)
        self.detail.hide()

    def show_result(self, result):
        self.pulse()
        titles = {"success": "success", "mismatch": "mismatch", "structure": "structure",
                  "missing": "toolchain_missing"}
        self.title.setText(tr(titles[result.status]) if result.status in titles else result.message)
        color = "#a9d8bd" if result.status == "success" else "#edc58e" if result.status in {
            "mismatch", "structure", "missing"} else ACCENT
        set_style(self.title, f"color: {color}; background: transparent;")
        detail = "\n\n".join([result.message if result.status in titles else ""] + result.guidance).strip()
        self.detail.setText(detail)
        self.detail.setVisible(bool(detail))
        parts = []
        if result.diff:
            parts += [tr("diff"), result.diff]
        if result.expected is not None:
            parts += [tr("expected"), result.expected, tr("actual"), result.stdout]
        elif result.stdout:
            parts += [tr("output"), result.stdout]
        if result.stderr:
            parts += [result.stderr]
        self.output.setPlainText("\n".join(parts))
        self.output.setVisible(bool(parts))
