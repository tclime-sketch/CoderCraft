from PySide6.QtCore import Qt, QRect, QSize
from PySide6.QtGui import QColor, QFont, QPainter, QTextCursor, QTextFormat
from PySide6.QtWidgets import QPlainTextEdit, QWidget, QTextEdit
from ui.theme import MONO, alpha
from ui.widgets.highlighter import Highlighter
from strings import tr
from config import SURFACE_LOW, SURFACE, FAINT
from ui.appearance import color


class LineNumbers(QWidget):
    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor

    def sizeHint(self):
        return QSize(self.editor.gutter_width(), 0)

    def paintEvent(self, event):
        self.editor.paint_gutter(event)


class Editor(QPlainTextEdit):
    def __init__(self, language="python", parent=None):
        super().__init__(parent)
        self.language = language
        self.error_line = None
        self.setFont(QFont(MONO, 11))
        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(" ") * 4)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.gutter = LineNumbers(self)
        self.blockCountChanged.connect(self.update_gutter)
        self.updateRequest.connect(self.scroll_gutter)
        self.cursorPositionChanged.connect(self.highlight_line)
        self.highlighter = Highlighter(self.document(), language)
        self.update_gutter()
        self.highlight_line()
        self.setAccessibleName(tr("editor_accessible"))

    def wheelEvent(self, event):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            font = self.font()
            delta = event.angleDelta().y()
            if delta:
                font.setPointSize(max(8, min(24, font.pointSize() + (1 if delta > 0 else -1))))
                self.setFont(font)
                self.setTabStopDistance(self.fontMetrics().horizontalAdvance(" ") * 4)
                self.update_gutter()
            event.accept()
            return
        super().wheelEvent(event)

    def gutter_width(self):
        return 20 + self.fontMetrics().horizontalAdvance("9") * max(2, len(str(self.blockCount())))

    def update_gutter(self, *_):
        self.setViewportMargins(self.gutter_width(), 0, 0, 0)

    def scroll_gutter(self, rectangle, dy):
        if dy:
            self.gutter.scroll(0, dy)
        else:
            self.gutter.update(0, rectangle.y(), self.gutter.width(), rectangle.height())

    def resizeEvent(self, event):
        super().resizeEvent(event)
        area = self.contentsRect()
        self.gutter.setGeometry(QRect(area.left()+3, area.top()+5, self.gutter_width()-4, area.height()-10))

    def paint_gutter(self, event):
        painter = QPainter(self.gutter)
        painter.fillRect(event.rect(), QColor(color(SURFACE_LOW)))
        block = self.firstVisibleBlock()
        number = block.blockNumber()
        top = int(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        while block.isValid() and top <= event.rect().bottom():
            height = int(self.blockBoundingRect(block).height())
            if block.isVisible():
                painter.setPen(QColor(color(FAINT)))
                painter.drawText(0, top, self.gutter.width()-9, self.fontMetrics().height(),
                                 Qt.AlignmentFlag.AlignRight, str(number+1))
            block, number, top = block.next(), number+1, top+height

    def highlight_line(self):
        selection = QTextEdit.ExtraSelection()
        selection.format.setBackground(QColor(color(SURFACE)))
        selection.format.setProperty(QTextFormat.Property.FullWidthSelection, True)
        selection.cursor = self.textCursor()
        selection.cursor.clearSelection()
        selections = [selection]
        if self.error_line:
            block = self.document().findBlockByNumber(self.error_line-1)
            if block.isValid():
                error = QTextEdit.ExtraSelection()
                error.format.setBackground(alpha("#edc58e", 60))
                error.format.setProperty(QTextFormat.Property.FullWidthSelection, True)
                error.cursor = QTextCursor(block)
                selections.append(error)
        self.setExtraSelections(selections)

    def show_error_line(self, line):
        block = self.document().findBlockByNumber(line-1)
        if block.isValid():
            self.error_line = line
            self.setTextCursor(QTextCursor(block))
            self.ensureCursorVisible()
            self.highlight_line()

    def clear_error_line(self):
        self.error_line = None
        self.highlight_line()

    def refresh_theme(self):
        self.highlighter.refresh_theme()
        self.highlight_line()
        self.gutter.update()

    def keyPressEvent(self, event):
        cursor = self.textCursor()
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            line = cursor.block().text()[:cursor.positionInBlock()]
            indent = line[:len(line) - len(line.lstrip())]
            if line.rstrip().endswith((":", "{")):
                indent += "    "
            super().keyPressEvent(event)
            self.insertPlainText(indent)
            return
        if event.key() in (Qt.Key.Key_Tab, Qt.Key.Key_Backtab):
            unindent = event.key() == Qt.Key.Key_Backtab or bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
            if cursor.hasSelection():
                start, end = cursor.selectionStart(), cursor.selectionEnd()
                cursor.beginEditBlock()
                cursor.setPosition(start)
                cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)
                while cursor.position() <= end:
                    position = cursor.position()
                    if unindent:
                        spaces = min(4, len(cursor.block().text()) - len(cursor.block().text().lstrip(" ")))
                        for _ in range(spaces):
                            cursor.deleteChar()
                        end -= spaces
                    else:
                        cursor.insertText("    ")
                        end += 4
                    if not cursor.movePosition(QTextCursor.MoveOperation.NextBlock) or cursor.position() <= position:
                        break
                cursor.endEditBlock()
            elif unindent:
                spaces = min(4, cursor.positionInBlock())
                for _ in range(spaces):
                    if cursor.block().text()[cursor.positionInBlock()-1:cursor.positionInBlock()] == " ":
                        cursor.deletePreviousChar()
            else:
                cursor.insertText(" " * (4-cursor.positionInBlock() % 4))
            return
        super().keyPressEvent(event)
