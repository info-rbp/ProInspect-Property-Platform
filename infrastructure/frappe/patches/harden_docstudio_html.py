"""Patch exact DocStudio v1.0.1 rich text sanitisation for Frappe v16 nh3.

The upstream regex operates on serialized HTML, after nh3 normalizes CSS and
encodes quotes. It can corrupt declarations and cannot reliably validate CSS.
Use a restricted HTML grammar and validate each decoded CSS declaration instead.
"""
import ast
import hashlib
from pathlib import Path
import sys

FORMAT = "docstudio/engine/formatting.py"
TEST = "docstudio/tests/test_docx_export.py"
PRISTINE = {
    FORMAT: "de4a5f74931cf0470593b25e4638567644626c874781d412dc62f98d43b3ccfb",
    TEST: "9e3ef62745069ecf196edc3fa9ab47020b4e7cb4c5ea5a0ef8ea7e2a2c0a2c55",
}


NEW_FORMAT = r'''# PROINSPECT: allow only text formatting; no external resource-bearing tags,
# attributes, CSS properties or CSS values. nh3 parses and decodes the HTML.
import nh3

_RICH_TAGS = {
    "p", "div", "span", "br", "ul", "ol", "li", "strong", "b", "em", "i",
    "u", "s", "strike", "sub", "sup", "blockquote", "pre", "code", "a",
    "h1", "h2", "h3", "h4", "h5", "h6", "table", "thead", "tbody",
    "tr", "td", "th",
}
_COLOR = r"(?:#[0-9a-f]{3}(?:[0-9a-f]{3})?|[a-z]{1,24}|rgb\(\s*\d{1,3}\s*,\s*\d{1,3}\s*,\s*\d{1,3}\s*\))"
_STYLE_VALUES = {
    "color": _COLOR,
    "background-color": _COLOR,
    "font-weight": r"(?:normal|bold|[1-9]00)",
    "font-style": r"(?:normal|italic|oblique)",
    "text-decoration": r"(?:none|underline|line-through|overline)",
    "text-decoration-line": r"(?:none|underline|line-through|overline)",
    "text-align": r"(?:left|center|right|justify)",
}
_ALIGN_CLASSES = {"ql-align-left", "ql-align-center", "ql-align-right", "ql-align-justify"}


def _rich_attribute(tag, attr, value):
    if attr == "class":
        return " ".join(c for c in value.split() if c in _ALIGN_CLASSES) or None
    if attr != "style":
        return None
    safe = []
    for declaration in value.split(";"):
        prop, separator, val = declaration.partition(":")
        prop, val = prop.strip().lower(), val.strip()
        if separator and prop in _STYLE_VALUES and re.fullmatch(_STYLE_VALUES[prop], val, re.I | re.ASCII):
            safe.append(f"{prop}: {val}")
    return "; ".join(safe) or None


def clean_html(html):
    """Return restricted rich text; never admit resource-loading markup or CSS."""
    return nh3.clean(
        cstr(html), tags=_RICH_TAGS, attributes={"*": {"class", "style"}},
        attribute_filter=_rich_attribute, filter_style_properties=set(_STYLE_VALUES),
        clean_content_tags={"script", "style", "iframe", "object", "svg", "math"},
        strip_comments=True, link_rel=None,
    )
'''
OLD_TEST = '\t\tself.assertIn("color: red", out)'
NEW_TEST = '''\t\t# nh3 canonicalizes whitespace in inline CSS; assert the declaration, not serialization.
\t\tself.assertRegex(out, r'style="color:\\s*red;?"')
\t\tself.assertNotIn("background-image", out)

\tdef test_clean_html_rejects_resource_markup_and_escaped_css(self):
\t\tfrom docstudio.engine.formatting import clean_html

\t\tout = clean_html(
\t\t\t'<p class="ql-align-center arbitrary" style="font-weight:bold; color: #AA0000; '
\t\t\t'background-color: u&#114;l(https://example.invalid/a); text-align:center" onclick="evil()">'
\t\t\t'x<img src="https://example.invalid/b"><a href="https://example.invalid/c">link</a>'
\t\t\t'<style>@import "https://example.invalid/d";</style></p>'
\t\t)
\t\tself.assertNotIn("example.invalid", out)
\t\tself.assertNotIn("onclick", out)
\t\tself.assertNotIn("arbitrary", out)
\t\tself.assertNotIn("background-color", out)
\t\tself.assertIn("ql-align-center", out)
\t\tself.assertRegex(out, r'font-weight:\\s*bold')
\t\tself.assertRegex(out, r'color:\\s*#AA0000')
\t\tself.assertIn("link", out)'''


def digest(data):
    return hashlib.sha256(data).hexdigest()


def transform(name, source):
    if name == FORMAT:
        first = source.index("_UNSAFE_CSS =")
        last = source.index("\n\ndef json_safe", first)
        source = source[:first] + NEW_FORMAT + source[last:]
        source = source.replace("from frappe.utils.html_utils import sanitize_html\n", "")
    elif name == TEST:
        if source.count(OLD_TEST) != 1:
            raise ValueError("Unexpected DocStudio sanitisation test")
        source = source.replace(OLD_TEST, NEW_TEST)
    else:
        raise ValueError(name)
    ast.parse(source)
    return source.encode()


PATCHED = {
    FORMAT: '5b8d7ca9f2d586a14089c5f918a2958bb201f2ab6660ca70656e69648b1cca4a',
    TEST: '209cf44da64a03e55140d63a5f0d6124b4a3453884c65574930ab2cf86a51292',
}


def apply(root):
    states = {name: digest((root / name).read_bytes()) for name in PRISTINE}
    if states == PATCHED:
        return
    if states != PRISTINE:
        raise ValueError("Unexpected or partial DocStudio source; stop build")
    outputs = {name: transform(name, (root / name).read_text()) for name in PRISTINE}
    if {name: digest(data) for name, data in outputs.items()} != PATCHED:
        raise ValueError("DocStudio patch output differs from reviewed hashes")
    for name, data in outputs.items():
        (root / name).write_bytes(data)


if __name__ == "__main__":
    bench = Path(sys.argv[1]) if len(sys.argv) == 2 else Path("/home/frappe/frappe-bench")
    apply(bench / "apps/docstudio")
    print("DocStudio pinned rich text sanitisation patched")
