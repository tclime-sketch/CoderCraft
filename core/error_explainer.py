from strings import tr


def explain(stderr: str, returncode: int = 1) -> str:
    checks = [
        ("IndentationError", "indent_error"), ("TabError", "indent_error"),
        ("NameError", "name_error"), ("ReferenceError", "name_error"),
        ("SyntaxError", "syntax_error"),
        ("TypeError", "type_error"), ("ValueError", "value_error"),
        ("IndexError", "index_error"), ("KeyError", "key_error"),
        ("ZeroDivisionError", "zero_error"), ("AssertionError", "assert_error"),
        ("Assertion ", "assert_error"), ("assertion ", "assert_error"),
        ("undefined reference", "undefined_ref"), ("LNK2019", "undefined_ref"),
        ("E0502", "borrow_error"), ("E0499", "borrow_error"),
        ("E0382", "ownership_error"),
    ]
    if returncode in (-11, 139, -1073741819):
        return tr("segfault")
    for needle, key in checks:
        if needle in stderr:
            return tr(key)
    return tr("crash")
