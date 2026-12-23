"""Automated verification tests for Mini-Dora Squad Commander (index.html).

Uses only the Python standard library so it can run anywhere without
third-party dependencies.
"""

from html.parser import HTMLParser
from pathlib import Path
import re
import unittest


INDEX_PATH = Path(__file__).resolve().parent / "index.html"

VOID_ELEMENTS = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}

SVG_SELF_CLOSING_CAPABLE = {
    "circle",
    "ellipse",
    "line",
    "path",
    "polygon",
    "polyline",
    "rect",
}


class StructureParser(HTMLParser):
    """Parses index.html to inspect tags, attributes, IDs, and text blocks."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.unmatched_closes = []
        self.elements = []  # list of (tag, attrs_dict)
        self.ids = []
        self.labels_for = set()
        self.title_text = ""
        self._in_title = False
        self._in_script = False
        self._in_style = False
        self.scripts = []
        self.styles = []

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        self.elements.append((tag, attrs_dict))

        if "id" in attrs_dict:
            self.ids.append(attrs_dict["id"])
        if tag == "label" and "for" in attrs_dict:
            self.labels_for.add(attrs_dict["for"])

        if tag == "title":
            self._in_title = True
        elif tag == "script":
            self._in_script = True
            self.scripts.append("")
        elif tag == "style":
            self._in_style = True
            self.styles.append("")

        if tag not in VOID_ELEMENTS:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        attrs_dict = dict(attrs)
        self.elements.append((tag, attrs_dict))
        if "id" in attrs_dict:
            self.ids.append(attrs_dict["id"])
        if tag == "label" and "for" in attrs_dict:
            self.labels_for.add(attrs_dict["for"])

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "script":
            self._in_script = False
        elif tag == "style":
            self._in_style = False

        if tag in VOID_ELEMENTS:
            return

        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        else:
            self.unmatched_closes.append(tag)

    def handle_data(self, data):
        if self._in_title:
            self.title_text += data
        if self._in_script:
            self.scripts[-1] += data
        if self._in_style:
            self.styles[-1] += data


def strip_js_comments_and_strings(js_code: str) -> str:
    """Strips JS comments, single/double quoted strings, and template literals
    (preserving ${...} expressions only roughly) for delimiter balance checks.
    """
    out = []
    i = 0
    n = len(js_code)
    while i < n:
        ch = js_code[i]
        nxt = js_code[i + 1] if i + 1 < n else ""

        # Line comment
        if ch == "/" and nxt == "/":
            i += 2
            while i < n and js_code[i] != "\n":
                i += 1
            continue

        # Block comment
        if ch == "/" and nxt == "*":
            i += 2
            while i + 1 < n and not (js_code[i] == "*" and js_code[i + 1] == "/"):
                i += 1
            i += 2
            continue

        # Single or double quoted string
        if ch in ("'", '"'):
            quote = ch
            i += 1
            while i < n:
                if js_code[i] == "\\":
                    i += 2
                    continue
                if js_code[i] == quote:
                    i += 1
                    break
                i += 1
            continue

        # Template literal
        if ch == "`":
            i += 1
            while i < n:
                if js_code[i] == "\\":
                    i += 2
                    continue
                if js_code[i] == "`":
                    i += 1
                    break
                i += 1
            continue

        out.append(ch)
        i += 1
    return "".join(out)


class TestMiniDoraApp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not INDEX_PATH.exists():
            raise FileNotFoundError(f"Missing {INDEX_PATH}")
        cls.html_text = INDEX_PATH.read_text(encoding="utf-8")
        cls.parser = StructureParser()
        cls.parser.feed(cls.html_text)
        cls.parser.close()
        cls.js_code = "\n".join(cls.parser.scripts)
        cls.css_code = "\n".join(cls.parser.styles)

    def _find_elements(self, tag_name):
        return [attrs for tag, attrs in self.parser.elements if tag == tag_name]

    def _find_by_id(self, element_id):
        for tag, attrs in self.parser.elements:
            if attrs.get("id") == element_id:
                return tag, attrs
        return None

    # 1. File, well-formed HTML, and zero external dependencies
    def test_html_exists_and_has_doctype(self):
        self.assertTrue(INDEX_PATH.is_file())
        self.assertIn("<!DOCTYPE html>", self.html_text)

    def test_well_formed_tags(self):
        self.assertEqual(
            self.parser.unmatched_closes,
            [],
            f"Unexpected closing tags: {self.parser.unmatched_closes}",
        )
        self.assertEqual(
            self.parser.stack,
            [],
            f"Unclosed tags remaining: {self.parser.stack}",
        )

    def test_required_landmarks_and_title(self):
        self.assertTrue(self.parser.title_text.strip(), "<title> must not be empty")
        self.assertEqual(len(self._find_elements("main")), 1, "Expected exactly one <main>")
        self.assertEqual(len(self._find_elements("header")), 1, "Expected one <header>")
        self.assertEqual(len(self._find_elements("footer")), 1, "Expected one <footer>")

    def test_zero_external_dependencies(self):
        for attrs in self._find_elements("script"):
            self.assertNotIn("src", attrs, "External <script src=...> is not allowed")

        for attrs in self._find_elements("link"):
            rel = attrs.get("rel", "").lower()
            self.assertNotIn("stylesheet", rel, "External stylesheet <link> is not allowed")

        # Ensure no external http/https URLs in HTML, CSS, or JS
        external_urls = re.findall(r"https?://[^\s\"'<>]+", self.html_text, flags=re.IGNORECASE)
        self.assertEqual(external_urls, [], f"Found external URLs: {external_urls}")

    # 2. Required interactive element IDs and DOM/JS contracts
    def test_required_ids_exist_and_are_unique(self):
        required_ids = [
            "task-form",
            "task-input",
            "assignee-select",
            "add-task-btn",
            "task-list",
            "empty-state",
            "live-announcement",
            "filter-all",
            "filter-active",
            "filter-done",
            "total-count",
            "active-count",
            "done-count",
            "feed-red",
            "feed-blue",
            "feed-yellow",
            "energy-red",
            "energy-blue",
            "energy-yellow",
            "bar-red",
            "bar-blue",
            "bar-yellow",
            "bar-wrap-red",
            "bar-wrap-blue",
            "bar-wrap-yellow",
            "treats-red",
            "treats-blue",
            "treats-yellow",
            "mood-red",
            "mood-blue",
            "mood-yellow",
        ]
        id_set = set(self.parser.ids)
        self.assertEqual(len(self.parser.ids), len(id_set), "Duplicate IDs found in index.html")
        for req_id in required_ids:
            self.assertIn(req_id, id_set, f"Missing required element id='{req_id}'")

    def test_assignee_select_options(self):
        options = [
            attrs.get("value")
            for tag, attrs in self.parser.elements
            if tag == "option"
        ]
        self.assertEqual(options, ["red", "blue", "yellow"])

    def test_js_get_element_by_id_contracts(self):
        referenced_ids = re.findall(r'document\.getElementById\(["\']([^"\']+)["\']\)', self.js_code)
        self.assertGreater(len(referenced_ids), 0)
        id_set = set(self.parser.ids)
        for ref_id in referenced_ids:
            self.assertIn(ref_id, id_set, f"JS references missing ID: {ref_id}")

    # 3. JavaScript logic and security checks
    def test_js_balanced_delimiters(self):
        cleaned = strip_js_comments_and_strings(self.js_code)
        pairs = {"(": ")", "{": "}", "[": "]"}
        closing = {v: k for k, v in pairs.items()}
        stack = []
        for ch in cleaned:
            if ch in pairs:
                stack.append(ch)
            elif ch in closing:
                self.assertTrue(stack, f"Unmatched closing '{ch}' in JS")
                top = stack.pop()
                self.assertEqual(top, closing[ch], f"Mismatched '{top}' and '{ch}' in JS")
        self.assertEqual(stack, [], f"Unclosed delimiters in JS: {stack}")

    def test_safe_dom_rendering_no_unsafe_innerhtml(self):
        # innerHTML should only be used to clear taskList ("")
        inner_html_assignments = re.findall(r"\.innerHTML\s*=\s*([^\n;]+)", self.js_code)
        for rhs in inner_html_assignments:
            self.assertIn(
                rhs.strip(),
                {'""', "''"},
                f"Unsafe innerHTML assignment detected: {rhs}",
            )
        self.assertIn("titleSpan.textContent = task.title", self.js_code)

    def test_empty_input_validation(self):
        tag, attrs = self._find_by_id("task-input")
        self.assertEqual(tag, "input")
        self.assertIn("required", attrs, "#task-input should have required attribute")
        self.assertRegex(
            self.js_code,
            r"const\s+trimmed\s*=\s*title\.trim\(\);\s*if\s*\(!trimmed\)\s*\{[^}]*return;\s*\}",
        )

    def test_energy_cap_at_100(self):
        self.assertRegex(
            self.js_code,
            r"member\.energy\s*=\s*Math\.min\(\s*100\s*,\s*member\.energy\s*\+\s*10\s*\)",
        )

    def test_filter_handling(self):
        for filter_name in ("all", "active", "done"):
            btn = self._find_by_id(f"filter-{filter_name}")
            self.assertIsNotNone(btn)
            self.assertEqual(btn[1].get("data-filter"), filter_name)
        self.assertIn('currentFilter === "active"', self.js_code)
        self.assertIn('currentFilter === "done"', self.js_code)
        self.assertIn('setAttribute("aria-pressed"', self.js_code)

    # 4. Accessibility checks
    def test_html_has_lang_attribute(self):
        html_els = self._find_elements("html")
        self.assertEqual(len(html_els), 1)
        self.assertTrue(html_els[0].get("lang", "").strip(), "<html> must have non-empty lang attribute")

    def test_form_inputs_have_labels(self):
        for input_id in ("task-input", "assignee-select"):
            _, attrs = self._find_by_id(input_id)
            has_label = input_id in self.parser.labels_for
            has_aria = bool(attrs.get("aria-label") or attrs.get("aria-labelledby"))
            self.assertTrue(
                has_label or has_aria,
                f"Form control #{input_id} must have a <label for=...> or aria-label",
            )

    def test_aria_live_region_exists(self):
        _, attrs = self._find_by_id("live-announcement")
        self.assertIn(attrs.get("aria-live"), ("polite", "assertive"))

    def test_progressbars_have_aria_attributes(self):
        for member in ("red", "blue", "yellow"):
            _, attrs = self._find_by_id(f"bar-wrap-{member}")
            self.assertEqual(attrs.get("role"), "progressbar")
            self.assertEqual(attrs.get("aria-valuemin"), "0")
            self.assertEqual(attrs.get("aria-valuemax"), "100")
            self.assertIn("aria-valuenow", attrs)
            self.assertTrue(attrs.get("aria-label"))

    def test_feed_buttons_have_distinct_aria_labels(self):
        labels = set()
        for member in ("red", "blue", "yellow"):
            _, attrs = self._find_by_id(f"feed-{member}")
            label = attrs.get("aria-label", "").strip()
            self.assertTrue(label, f"#feed-{member} missing aria-label")
            labels.add(label)
        self.assertEqual(len(labels), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
