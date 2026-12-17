from PySide6.QtWidgets import QWidget, QCheckBox
from config import MUTED
from strings import tr
from ui.theme import label, eyebrow, column, scroll_page
from ui.widgets.card import Card


class About(QWidget):
    def __init__(self, controller):
        super().__init__()
        outer = column(self)
        scroll, _, box = scroll_page()
        outer.addWidget(scroll)
        box.addWidget(label(tr("about_heading"), 32, weight=500, wrap=True))
        box.addWidget(label(tr("about_body"), 16, MUTED, wrap=True))
        for title, body in [("privacy_title", "privacy_body"), ("safety_title", "safety_body"),
                            ("reference_title", "reference_body")]:
            card = Card()
            card.box.addWidget(label(tr(title), 23, weight=500))
            card.box.addWidget(label(tr(body), 15, MUTED, wrap=True))
            box.addWidget(card)
        motion = Card()
        toggle = QCheckBox(tr("reduce_motion"))
        toggle.setChecked(controller.store.get("reduced_motion", False))
        toggle.toggled.connect(controller.reduce_motion)
        motion.box.addWidget(toggle)
        motion.box.addWidget(label(tr("reduce_motion_note"), 13, MUTED))
        box.addWidget(motion)
        storage = Card()
        storage.box.addWidget(eyebrow(tr("storage_location").upper()))
        storage.box.addWidget(label(str(controller.store.directory), 14, MUTED, wrap=True))
        storage.box.addWidget(eyebrow(tr("course_path").upper()))
        storage.box.addWidget(label(str(controller.store.directory / "courses"), 14, MUTED, wrap=True))
        box.addWidget(storage)
        box.addStretch()
