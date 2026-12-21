"""Run: python3 -m unittest discover -s tests -v"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from contextfacts.cli import main
from contextfacts.core import (
    detect_allergens, estimate_tokens, extract_tools, label_from_tools,
    load_labels,
)
from contextfacts.render import render_compare, render_svg, render_text

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"


class TestCore(unittest.TestCase):
    def test_estimate_tokens(self):
        self.assertEqual(estimate_tokens(""), 0)
        self.assertEqual(estimate_tokens("abcd"), 1)
        self.assertEqual(estimate_tokens("a" * 401), 101)

    def test_extract_tools_shapes(self):
        tools = [{"name": "x"}]
        self.assertEqual(extract_tools(tools), tools)
        self.assertEqual(extract_tools({"tools": tools}), tools)
        self.assertEqual(extract_tools({"result": {"tools": tools}}), tools)
        self.assertIsNone(extract_tools({"mcpServers": {}}))

    def test_allergens(self):
        found = detect_allergens("delete_file: Delete a file. run shell command. send email.")
        self.assertIn("deletes", found)
        self.assertIn("runs shell commands", found)
        self.assertIn("sends messages", found)

    def test_no_false_allergen_for_plain_tool(self):
        self.assertEqual(detect_allergens("get_time: Get the current time in a timezone."), [])

    def test_grade_boundaries(self):
        def grade(tokens):
            label = label_from_tools("t", [{"name": "x", "description": "a" * (tokens * 4)}])
            return label.grade
        self.assertEqual(grade(100), "A")
        self.assertEqual(grade(2000), "B")
        self.assertEqual(grade(5000), "C")
        self.assertEqual(grade(10000), "D")
        self.assertEqual(grade(20000), "E")


class TestFixtures(unittest.TestCase):
    def test_heavy_label(self):
        label = load_labels(EXAMPLES / "heavy-server-tools.json")[0]
        self.assertEqual(len(label.ingredients), 24)
        self.assertGreater(label.total_tokens, 5_000)
        self.assertIn("deletes", label.allergens)
        self.assertGreater(label.percent_daily_value, 2)

    def test_light_label(self):
        label = load_labels(EXAMPLES / "light-server-tools.json")[0]
        self.assertEqual(label.grade, "A")
        self.assertLess(label.total_tokens, 500)

    def test_config_labels(self):
        labels = load_labels(EXAMPLES / "mcp.json")
        self.assertEqual({label.name for label in labels}, {"filesystem", "github"})
        self.assertTrue(all(label.note for label in labels))

    def test_skill_label(self):
        label = load_labels(EXAMPLES / "sample-skill")[0]
        self.assertEqual(label.kind, "skill")
        self.assertGreater(label.total_tokens, 0)

    def test_ingredients_sorted_heaviest_first(self):
        label = load_labels(EXAMPLES / "heavy-server-tools.json")[0]
        tokens = [i.tokens for i in label.ingredients]
        self.assertEqual(tokens, sorted(tokens, reverse=True))


class TestRender(unittest.TestCase):
    def test_text_label(self):
        label = load_labels(EXAMPLES / "heavy-server-tools.json")[0]
        text = render_text(label)
        self.assertIn("CONTEXT FACTS", text)
        self.assertIn("Serving size: 1 session", text)
        self.assertIn("estimates", text)

    def test_svg_label_is_valid_shape(self):
        label = load_labels(EXAMPLES / "heavy-server-tools.json")[0]
        svg = render_svg(label)
        self.assertTrue(svg.startswith("<svg"))
        self.assertIn("Context Facts", svg)
        self.assertIn("Contains:", svg)
        self.assertTrue(svg.rstrip().endswith("</svg>"))

    def test_compare(self):
        a = load_labels(EXAMPLES / "light-server-tools.json")[0]
        b = load_labels(EXAMPLES / "heavy-server-tools.json")[0]
        text = render_compare(a, b)
        self.assertIn("lighter per session", text)


class TestCli(unittest.TestCase):
    def test_label_exit_0(self):
        self.assertEqual(main(["label", str(EXAMPLES / "light-server-tools.json")]), 0)

    def test_shorthand(self):
        self.assertEqual(main([str(EXAMPLES / "light-server-tools.json")]), 0)

    def test_missing_path_exit_2(self):
        self.assertEqual(main(["label", "/nonexistent/xyz.json"]), 2)

    def test_json_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "label.json"
            code = main(["label", str(EXAMPLES / "heavy-server-tools.json"),
                         "--format", "json", "-o", str(out)])
            self.assertEqual(code, 0)
            data = json.loads(out.read_text())
            self.assertEqual(data[0]["grade"], "C")
            self.assertTrue(data[0]["token_estimate"])

    def test_svg_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "label.svg"
            main(["label", str(EXAMPLES / "heavy-server-tools.json"),
                  "--format", "svg", "-o", str(out)])
            self.assertIn("<svg", out.read_text())

    def test_compare_cli(self):
        self.assertEqual(main(["compare", str(EXAMPLES / "light-server-tools.json"),
                               str(EXAMPLES / "heavy-server-tools.json")]), 0)


if __name__ == "__main__":
    unittest.main()
