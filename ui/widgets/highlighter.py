"""QSyntaxHighlighter for the installed languages, including multiline state."""
import keyword
import re
from PySide6.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor, QFont
from ui.appearance import syntax_colors

KEYWORDS = {
    "python": set(keyword.kwlist) | {"self", "True", "False", "None"},
    "c": set("auto break case char const continue default do double else enum extern float for goto if int long register return short signed sizeof static struct switch typedef union unsigned void volatile while".split()),
    "cpp": set("alignas auto bool break case catch char class const constexpr continue default delete do double else enum explicit false float for friend if inline int long namespace new nullptr operator private protected public reference return short signed sizeof static std string struct switch template this throw true try typedef typename union unsigned using virtual void while".split()),
    "csharp": set("abstract async await base bool break byte case catch char class const continue decimal default delegate do double else enum event false finally float for foreach get if in int interface internal is LINQ lock long namespace new null object out override params private protected public readonly ref return sealed set short static string struct switch this throw true try using var virtual void while yield".split()),
    "rust": set("as async await break const continue crate dyn else enum extern false fn for if impl in let loop match mod move mut pub ref return self Self static struct super trait true type unsafe use where while".split()),
    "javascript": set("async await break case catch class const continue debugger default delete do else export extends false finally for from function if import in instanceof let new null of return static super switch this throw true try typeof undefined var void while yield".split()),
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
        self.refresh_theme()

    def refresh_theme(self):
        self.styles = {name: fmt(color, bold=name == "keyword", italic=name == "comment")
                       for name, color in syntax_colors().items()}
        self.rehighlight()

    def highlightBlock(self, text):
        language = self.language
        self.setCurrentBlockState(0)
        if language == "assembly":
            pattern = (r'(?P<string>"[^"]*"|\'[^\']*\')|(?P<comment>;[^\n]*)|'
                       r'(?P<number>\b(?:0x[\da-fA-F]+|\d+)\b)|'
                       r'(?P<word>%?[A-Za-z_.$][\w.$]*)')
            instructions = set("mov movzx movsx movsxd lea add sub imul idiv cqo xor and or not "
                               "shl shr sar cmp test jmp je jne jz jnz jl jle jg jge ja jb "
                               "inc dec neg ret call push pop loop cmovl cmovg cmovle cmovge "
                               "section global extern bits default rel dq db times".split())
            for match in re.finditer(pattern, text):
                kind, value = match.lastgroup, match.group()
                if kind == "word":
                    if value.lower() in instructions or value.startswith("%"):
                        kind = "keyword"
                    elif value.upper() in {"ARG_A", "ARG_B"} or re.fullmatch(
                            r"(?:r(?:ax|bx|cx|dx|si|di|sp|bp|[89]|1[0-5])|e(?:ax|bx|cx|dx)|cl|al)", value.lower()):
                        kind = "attr"
                    else:
                        continue
                self.setFormat(match.start(), len(value), self.styles[kind])
            return
        if language == "javascript":
            self._javascript(text)
            return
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

    def _javascript(self, text):
        # Tokenize in order so comment markers inside quotes/templates do not
        # accidentally start comments. Template interpolations share string color.
        state = self.previousBlockState()
        index = 0
        while index < len(text):
            start = index
            if state == 1 or text.startswith("/*", index):
                end = text.find("*/", index if state == 1 else index + 2)
                index = len(text) if end < 0 else end + 2
                self.setFormat(start, index - start, self.styles["comment"])
                state = 1 if end < 0 else 0
            elif state == 2 or text[index] in "\"'`":
                quote = "`" if state == 2 else text[index]
                index += 0 if state == 2 else 1
                closed = False
                while index < len(text):
                    if text[index] == "\\":
                        index += 2
                    elif text[index] == quote:
                        index += 1
                        closed = True
                        break
                    else:
                        index += 1
                self.setFormat(start, min(index, len(text)) - start, self.styles["string"])
                state = 2 if quote == "`" and not closed else 0
            elif text.startswith("//", index):
                self.setFormat(index, len(text) - index, self.styles["comment"])
                break
            else:
                token = re.match(r"\d+(?:\.\d+)?|[A-Za-z_$][\w$]*", text[index:])
                if token:
                    value = token.group()
                    kind = ("number" if value[0].isdigit() else
                            "keyword" if value in KEYWORDS["javascript"] else
                            "call" if re.match(r"\s*\(", text[index + len(value):]) else None)
                    if kind:
                        self.setFormat(index, len(value), self.styles[kind])
                    index += len(value)
                else:
                    index += 1
        self.setCurrentBlockState(state if state in {1, 2} else 0)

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
