import pytest
from core.source_checks import check_source
from core.markup_checks import check_html, check_css
from core.checker import check, normalize
from core.lesson_loader import discover
from core.error_explainer import explain


def test_python_ast_does_not_accept_comments_or_strings():
    rule = {"type": "ast", "node": "For", "description": "a for loop"}
    assert check_source('# for x in range(3):\nprint("for x in values:")', "python", [rule])
    assert not check_source("for x in range(3):\n    pass", "python", [rule])


def test_c_regex_ignores_comments_strings():
    rule = {"type": "regex", "pattern": r"\bfor\s*\(", "description": "a for loop"}
    assert check_source('/* for (...) */ puts("for (");', "c", [rule])
    assert not check_source("for (int i=0;i<3;i++) {}", "c", [rule])


def test_output_comparison_preserves_meaningful_spaces():
    assert normalize("hello\r\n") == normalize("hello\n")
    assert normalize("hello \n") != normalize("hello\n")


def test_mismatch_diff_and_hint_friendly_message():
    lesson = discover()[0][0].lessons[0]
    result = check("python", lesson, 'print("almost")')
    assert result.status == "mismatch"
    assert result.expected is not None
    assert "Expected" in result.diff


def test_html_label_association_and_nesting():
    rule = {"type": "html", "check": "label", "description": "a form label associated with an input"}
    assert not check_html('<form><label for="name">Name</label><input id="name"></form>', [rule])
    assert not check_html('<form><label>Name<input></label></form>', [rule])
    assert check_html('<form><label for="other">Name</label><input id="name"></form>', [rule])
    assert check_html('<!-- <form><label>Name<input></label></form> -->', [rule])


def test_css_parser_does_not_match_comment_or_other_selector():
    rule = {"type": "css", "property": "display", "value": "flex", "selector": ".layout", "description": "flexbox on .layout"}
    assert not check_css(".layout { display: flex; }", [rule])
    assert not check_css("@media (min-width: 700px) { .layout { display: flex; } }", [rule])
    assert check_css("/* .layout {display:flex;} */ .other {display:flex}", [rule])


@pytest.mark.parametrize("error,needle", [("NameError", "typo"), ("IndexError", "index"),
                                         ("undefined reference", "definition"), ("E0382", "owner")])
def test_beginner_diagnostics(error, needle):
    assert needle in explain(error)
