"""Small structural validators, deliberately not a full browser/conformance checker."""
from dataclasses import dataclass, field
from html.parser import HTMLParser
import tinycss2
from strings import tr


@dataclass
class Element:
    tag: str
    attrs: dict
    children: list = field(default_factory=list)
    line: int = 0
    text: str = ""

    def walk(self):
        yield self
        for child in self.children:
            yield from child.walk()


class Document(HTMLParser):
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.root = Element("document", {})
        self.stack, self.errors = [self.root], []
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        element = Element(tag, dict(attrs), line=self.getpos()[0])
        self.stack[-1].children.append(element)
        if tag not in self.VOID:
            self.stack.append(element)

    def handle_data(self, data):
        self.stack[-1].text += data

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                self.stack = self.stack[:index]
                return
        self.errors.append(tr("html_tag_error", line=self.getpos()[0], tag=tag))


def check_html(source: str, rules: list[dict]) -> list[str]:
    document = Document(source)
    elements, failures = list(document.root.walk()), list(document.errors)
    for rule in (r for r in rules if r["type"] == "html"):
        kind, tag = rule["check"], rule.get("tag", "")
        candidates = [e for e in elements if e.tag == tag] if tag else elements
        if kind == "tag":
            ok = len(candidates) >= rule.get("count", 1)
        elif kind == "attribute":
            ok = any(rule["attribute"] in e.attrs and
                     ("value" not in rule or e.attrs[rule["attribute"]] == rule["value"])
                     for e in candidates)
        elif kind == "nested":
            ok = any(any(child.tag == rule["child"] for child in e.walk() if child is not e)
                     for e in candidates)
        elif kind == "label":
            forms = [e for e in elements if e.tag == "form"]
            ok = any(
                any(e.tag == "label" and (
                    any(child.tag in {"input", "select", "textarea"} for child in e.walk()) or
                    any(c.attrs.get("id") == e.attrs.get("for") and e.attrs.get("for")
                        for c in form.walk() if c.tag in {"input", "select", "textarea"}))
                    for e in form.walk())
                for form in forms)
        elif kind == "labels":
            controls = [e for e in elements if e.tag in {"input", "select", "textarea"}
                        and e.attrs.get("type") not in {"hidden", "submit", "button", "reset"}]
            labels = [e for e in elements if e.tag == "label"]
            ok = bool(controls) and all(any(
                (control.attrs.get("id") and item.attrs.get("for") == control.attrs["id"]) or
                any(child is control for child in item.walk()) for item in labels) for control in controls)
        elif kind == "text":
            ok = any(rule.get("contains", "").casefold() in " ".join(
                item.text for item in element.walk()).casefold()
                and any(item.text.strip() for item in element.walk()) for element in candidates)
        elif kind == "unique_ids":
            ids = [e.attrs["id"] for e in elements if "id" in e.attrs]
            ok = all(ids) and len(ids) == len(set(ids))
        elif kind == "links":
            ids = {e.attrs.get("id") for e in elements}
            anchors = [e.attrs.get("href", "") for e in elements if e.tag == "a"]
            ok = all(href and (not href.startswith("#") or href[1:] in ids) for href in anchors)
        else:
            headings = [int(e.tag[1]) for e in elements if e.tag in {"h1", "h2", "h3", "h4", "h5", "h6"}]
            ok = bool(headings) and headings[0] == 1 and all(b <= a + 1 for a, b in zip(headings, headings[1:]))
        if not ok:
            failures.append(rule["description"])
    return failures


def check_css(source: str, rules: list[dict]) -> list[str]:
    failures, declarations, at_rules = [], [], []

    def visit(nodes, context=""):
        for node in nodes:
            if node.type == "error":
                failures.append(tr("css_parse_error", line=node.source_line, message=node.message))
            elif node.type == "qualified-rule":
                selector = tinycss2.serialize(node.prelude).strip()
                for item in tinycss2.parse_declaration_list(node.content, skip_comments=True, skip_whitespace=True):
                    if item.type == "declaration":
                        declarations.append((selector, item.lower_name, tinycss2.serialize(item.value).strip(), context))
                    elif item.type == "error":
                        failures.append(tr("css_parse_error", line=item.source_line, message=item.message))
            elif node.type == "at-rule" and node.content:
                prelude = tinycss2.serialize(node.prelude).strip()
                at_rules.append((node.lower_at_keyword, prelude))
                visit(tinycss2.parse_rule_list(node.content, skip_comments=True, skip_whitespace=True),
                      context + " " + prelude)

    visit(tinycss2.parse_stylesheet(source, skip_comments=True, skip_whitespace=True))
    for rule in (r for r in rules if r["type"] == "css"):
        if rule.get("check") == "at_rule":
            ok = any(name == rule["name"] and rule.get("prelude_contains", "") in prelude
                     for name, prelude in at_rules)
        else:
            ok = any(prop == rule["property"] and
                     ("value" not in rule or value == rule["value"]) and
                     ("value_contains" not in rule or rule["value_contains"] in value) and
                     ("at" not in rule or rule["at"] in context) and
                     ("selector" not in rule or rule["selector"] in [s.strip() for s in selector.split(",")])
                     for selector, prop, value, context in declarations)
        if not ok:
            failures.append(rule["description"])
    return failures
