"""Sable's fixed, anchored child panel. Never creates a native/top-level window."""
from PySide6.QtCore import Qt, QPoint, QEvent, QTimer, Signal
from PySide6.QtWidgets import QFrame, QWidget, QHBoxLayout, QComboBox, QApplication
from config import MUTED, ACCENT, SURFACE
from strings import tr
from ui.appearance import set_style
from ui.theme import label, eyebrow, button, column, scroll_page
from ui.widgets.snake import SnakeAvatar, SpeechBubble
from ui.widgets.editor import Editor
from ui.widgets.transitions import fade_in, finish_transition


class SablePopover(QFrame):
    closed = Signal()

    def __init__(self, controller, lesson, guide, anchor, hints_only=False):
        super().__init__(controller.centralWidget(), Qt.WindowType.Widget)
        self.controller, self.lesson, self.guide = controller, lesson, guide
        self.anchor, self.hints_only = anchor, hints_only
        self.course = controller.current_course
        self.state = controller.store.walkthrough(self.course.id, lesson.id)
        self.items = guide["check_hints"] if hints_only else guide["questions"]
        self._closed = False
        self.setObjectName("sablePopover")
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAccessibleName(tr("guide_hint_title" if hints_only else "guide_title"))
        set_style(self, f"QFrame#sablePopover {{ background: {SURFACE}; border: 1px solid {ACCENT}; border-radius: 20px; }}")
        outer = column(self, 12, 9)
        top = QHBoxLayout()
        top.addWidget(SnakeAvatar())
        words = QWidget()
        heading = column(words, 0, 5)
        heading.addWidget(label(tr("guide_hint_title" if hints_only else "guide_title"), 20, weight=600, wrap=True))
        heading.addWidget(label(lesson.title, 12, MUTED, wrap=True))
        top.addWidget(words, 1)
        outer.addLayout(top)
        self.questions = QComboBox()
        self.questions.setAccessibleName(self.accessibleName())
        self.questions.setPlaceholderText(tr("guide_hint_choose" if hints_only else "guide_choose_question"))
        self.questions.setMaxVisibleItems(len(self.items))
        self.questions.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.questions.setMinimumContentsLength(12)
        for index, item in enumerate(self.items):
            title = tr("guide_hint_item", number=index+1) if hints_only else item["question"]
            self.questions.addItem(title)
            self.questions.setItemData(index, title, Qt.ItemDataRole.ToolTipRole)
        self.questions.setCurrentIndex(-1)
        self.questions.currentIndexChanged.connect(self.choose)
        outer.addWidget(self.questions)
        scroll, _, box = scroll_page()
        outer.addWidget(scroll, 1)
        self.bubble = SpeechBubble()
        self.bubble.box.addWidget(eyebrow(tr("guide_snake")))
        self.counter = eyebrow("")
        self.bubble.box.addWidget(self.counter)
        self.reaction = label("", 14, ACCENT, 500, wrap=True)
        self.bubble.box.addWidget(self.reaction)
        self.answer = label("", 13, wrap=True)
        self.answer.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.bubble.box.addWidget(self.answer)
        self.code = Editor(self.course.language)
        self.code.setReadOnly(True)
        self.code.setMinimumHeight(110)
        self.code.setMaximumHeight(180)
        self.code.hide()
        self.bubble.box.addWidget(self.code)
        box.addWidget(self.bubble)
        if not hints_only:
            box.addWidget(label(tr("guide_start_notice"), 11, MUTED, wrap=True))
        box.addStretch()
        footer = QHBoxLayout()
        self.close_button = button(tr("guide_close"), self.close)
        footer.addWidget(self.close_button)
        self.next_button = button(tr("guide_next_hint" if hints_only else "guide_next_question"), self.next_question, True)
        footer.addWidget(self.next_button, 1)
        outer.addLayout(footer)
        self.refresh_questions()
        revealed = self.state["check_hints"] if hints_only else self.state["question"]
        if revealed:
            self.questions.setCurrentIndex(revealed-1)
        else:
            self.counter.setText(self.accessibleName())
            self.answer.setText(tr("guide_hint_intro" if hints_only else "guide_intro"))
        self.position_timer = QTimer(self)
        self.position_timer.setSingleShot(True)
        self.position_timer.timeout.connect(self.reposition)

    def refresh_questions(self):
        revealed = self.state["check_hints"] if self.hints_only else self.state["question"]
        for index in range(len(self.items)):
            self.questions.model().item(index).setEnabled(index <= revealed)

    def choose(self, index):
        if index < 0:
            return
        store = self.controller.store
        operation = store.walkthrough_hint if self.hints_only else store.walkthrough_question
        result = self.controller.safe_store(lambda: operation(self.course.id, self.lesson.id, index+1))
        if not result:
            return
        self.state = result
        self.refresh_questions()
        item = self.items[index]
        self.counter.setText(tr("guide_hint_counter" if self.hints_only else "guide_question_count", number=index+1))
        self.reaction.setText(item["reaction"])
        self.answer.setText(item["answer"])
        # A check hint cannot render any worked-source field, even in a custom pack.
        code = "" if self.hints_only else item.get("code", "")
        self.code.setPlainText(code)
        self.code.setVisible(bool(code))
        if self.hints_only:
            self.next_button.setText(tr("guide_hint_all" if index == 4 else "guide_next_hint"))
            self.next_button.setEnabled(index < 4)
        else:
            self.next_button.setText(tr("guide_finish") if index == 9 else tr("guide_next_question"))
        self.controller.sound_engine.play("tap")
        fade_in(self.bubble)

    def next_question(self):
        index = self.questions.currentIndex()
        if not self.hints_only and index == 9:
            self.close()
            self.controller.begin_walkthrough_check(self.lesson)
        elif index + 1 < len(self.items):
            self.questions.setCurrentIndex(index+1)

    def open(self):
        self.reposition()
        self.show()
        self.raise_()
        self.questions.setFocus()
        QApplication.instance().installEventFilter(self)

    def mousePressEvent(self, event):
        # Blank space inside the panel must not propagate as an outside click.
        event.accept()

    def mouseReleaseEvent(self, event):
        event.accept()

    def reposition(self):
        root = self.parentWidget()
        if self._closed or not root:
            return
        width, height = min(460, root.width()-24), min(440, root.height()-24)
        self.setFixedSize(width, height)
        point = self.anchor.mapTo(root, QPoint(0, 0))
        x = point.x() + self.anchor.width() + 8
        y = point.y() - height - 8
        if y < 12:
            y = point.y() + self.anchor.height() + 8
        self.move(max(12, min(x, root.width()-width-12)),
                  max(12, min(y, root.height()-height-12)))

    def eventFilter(self, watched, event):
        if self._closed:
            return False
        if watched in (self.parentWidget(), self.anchor):
            if event.type() in (QEvent.Type.Resize, QEvent.Type.Move):
                self.position_timer.start(0)
            elif watched is self.anchor and event.type() == QEvent.Type.Hide:
                self.close()
        if event.type() == QEvent.Type.KeyPress and event.key() == Qt.Key.Key_Escape:
            if QApplication.activePopupWidget() is None:
                self.close()
                return True
        if event.type() == QEvent.Type.MouseButtonPress and isinstance(watched, QWidget):
            combo_window = self.questions.view().window()
            in_panel = watched is self or self.isAncestorOf(watched) or watched.window() is combo_window
            in_anchor = watched is self.anchor or self.anchor.isAncestorOf(watched)
            if not in_panel and not in_anchor:
                self.close()
        return False

    def closeEvent(self, event):
        if not self._closed:
            self._closed = True
            QApplication.instance().removeEventFilter(self)
            self.position_timer.stop()
            finish_transition(self.bubble)
            self.closed.emit()
            if self.anchor.isVisible():
                self.anchor.setFocus(Qt.FocusReason.OtherFocusReason)
        super().closeEvent(event)
