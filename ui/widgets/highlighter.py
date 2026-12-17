"""QSyntaxHighlighter for all seven languages, including multiline lexical state."""
import keyword
import re
from config import SYNTAX
from PySide6.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor, QFont

KEYWORDS = {
    "python": set(keyword.kwlist) | {"self", "True", "False", "None"},
    "c": set("auto break case char const continue default do double else enum extern float for goto if int long register return short signed sizeof static struct switch typedef union unsigned void volatile while".split()),
    "cpp": set("alignas auto bool break case catch char class const constexpr continue default delete do double else enum explicit false float for friend if inline int long namespace new nullptr operator private protected public reference return short signed sizeof static std string struct switch template this throw true try typedef typename union unsigned using virtual void while".split()),
    "csharp": set("abstract async await base bool break byte case catch char class const continue decimal default delegate do double else enum event false finally float for foreach get if in int interface internal is LINQ lock long namespace new null object out override params private protected public readonly ref return sealed set short static string struct switch this throw true try using var virtual void while yield".split()),
    "rust": set("as async await break const continue crate dyn else enum extern false fn for if impl in let loop match mod move mut pub ref return self Self static struct super trait true type unsafe use where while".split()),
}


def fmt(color, bold=False, italic=False):
    result = QTextCharFormat()
    result.setForeground(QColor(color))
    if bold:
        result.setFontWeight(QFont.Weight.DemiBold)
    result.setFontItalic(italic)
    return result


class Highlighter(QSyntaxHighlighter):
    def __init__(self, document, language):
        super().__init__(document)
        self.language = language
        self.styles = {name: fmt(color, bold=name == "keyword", italic=name == "comment")
                       for name, color in SYNTAX.items()}

    def highlightBlock(self, text):
        language = self.language
        self.setCurrentBlockState(0)
        if language == "html":
            tokens = r'<!--[\s\S]*?-->|<\s*/?\s*[\w-]+|\b[\w-]+(?=\s*=)|"(?:\\.|[^"\\])*"|\'[^\']*\''
            for match in re.finditer(tokens, text):
                token = match.group()
                kind = "comment" if token.startswith("<!--") else "tag" if token.startswith("<") else "string" if token[0] in "\"'" else "attr"
                self.setFormat(match.start(), len(token), self.styles[kind])
            self._multiline(text, "<!--", "-->", 1, "comment")
            return
        if language == "css":
            for pattern, kind in [(r"[\w-]+(?=\s*:)", "attr"), (r"#[\da-fA-F]{3,8}\b|\b\d+(?:\.\d+)?(?:px|rem|em|%|s)?", "number"),
                                  (r'"[^"]*"|\'[^\']*\'', "string")]:
                for match in re.finditer(pattern, text):
                    self.setFormat(match.start(), len(match.group()), self.styles[kind])
            self._multiline(text, "/*", "*/", 1, "comment")
            return
        pattern = r'(?P<string>"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')|(?P<comment>\#[^\n]*|//[^\n]*)|(?P<number>\b\d+(?:\.\d+)?\b)|(?P<word>\b[A-Za-z_]\w*\b)'
        for match in re.finditer(pattern, text):
            kind = match.lastgroup
            value = match.group()
            if kind == "comment" and ((language == "python" and value.startswith("//")) or
                                      (language != "python" and value.startswith("#"))):
                continue
            if kind == "word":
                if value in KEYWORDS.get(language, set()):
                    kind = "keyword"
                elif re.match(r"\s*\(", text[match.end():]):
                    kind = "call"
                else:
                    continue
            self.setFormat(match.start(), len(value), self.styles[kind])
        if language == "python":
            self._multiline(text, '"""', '"""', 1, "string")
            self._multiline(text, "'''", "'''", 2, "string")
        else:
            self._multiline(text, "/*", "*/", 1, "comment")

    def _multiline(self, text, opening, closing, state, style):
        active = self.previousBlockState() == state
        start = 0 if active else text.find(opening)
        while start >= 0:
            search_from = start if active else start + len(opening)
            end = text.find(closing, search_from)
            if end < 0:
                self.setFormat(start, len(text)-start, self.styles[style])
                self.setCurrentBlockState(state)
                return
            end += len(closing)
            self.setFormat(start, end-start, self.styles[style])
            active = False
            start = text.find(opening, end)
