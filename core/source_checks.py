"""Syntax requirements are inspected, never searched inside comments or strings."""
import ast
import re
import tokenize
from io import StringIO


def stripped_source(source: str, language: str) -> str:
    if language == "html":
        return re.sub(r"<!--[\s\S]*?-->", "", source)
    if language == "css":
        return re.sub(r"/\*[\s\S]*?\*/", "", source)
    if language == "python":
        try:
            return tokenize.untokenize(
                (t.type, t.string if t.type not in (tokenize.STRING, tokenize.COMMENT) else " ")
                for t in tokenize.generate_tokens(StringIO(source).readline))
        except (tokenize.TokenError, IndentationError):
            return source
    # Keep line breaks for diagnostics. String literals can't satisfy a loop rule.
    return re.sub(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
                  lambda m: "\n" * m.group().count("\n") or " ", source)


def check_source(source: str, language: str, rules: list[dict]) -> list[str]:
    failures, tree = [], None
    if language == "python":
        tree = ast.parse(source)
    clean = stripped_source(source, language)
    for rule in rules:
        found = True
        if rule["type"] == "ast":
            found = False
            if tree:
                for node in ast.walk(tree):
                    if type(node).__name__ != rule["node"]:
                        continue
                    if "name" in rule and getattr(node, "name", None) != rule["name"]:
                        continue
                    if "call" in rule:
                        func = getattr(node, "func", None)
                        name = func.id if isinstance(func, ast.Name) else getattr(func, "attr", "")
                        if name != rule["call"]:
                            continue
                    found = True
                    break
        elif rule["type"] == "regex":
            found = bool(re.search(rule["pattern"], clean, re.M))
        if not found:
            failures.append(rule["description"])
    return failures
