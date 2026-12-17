# SPDX-License-Identifier: MIT
"""CLI tests. All phone numbers are fictional samples."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from bangla_order_parser.cli import main


def run_cli(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class TestCli(unittest.TestCase):
    def test_text_argument_pretty_json(self):
        code, out, _ = run_cli(["2", "ta", "lal", "shirt", "01712345678"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["quantity"]["value"], 2)
        self.assertEqual(payload["phone"]["value"], "01712345678")

    def test_compact_json(self):
        code, out, _ = run_cli(["--compact", "akta nil shirt"])
        self.assertEqual(code, 0)
        self.assertEqual(len(out.strip().splitlines()), 1)
        self.assertEqual(json.loads(out)["colours"][0]["value"], "blue")

    def test_check_view(self):
        code, out, _ = run_cli(["--check", "lal shirt lagbe"])
        self.assertEqual(code, 0)
        self.assertIn("completeness", out)
        self.assertIn("Ask next (Banglish)", out)
        self.assertIn("Ask next (Bangla)", out)

    def test_batch_file_plain_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "orders.txt"
            path.write_text("akta lal shirt 01712345678\nduita nil panjabi 01812345678\n",
                            encoding="utf-8")
            code, out, _ = run_cli(["--file", str(path)])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(len(payload), 2)
        self.assertEqual(payload[1]["quantity"]["value"], 2)

    def test_batch_file_jsonl(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "orders.jsonl"
            path.write_text(
                json.dumps({"text": "akta kalo shirt"}) + "\n"
                + json.dumps({"message": "duita shada panjabi"}) + "\n",
                encoding="utf-8",
            )
            code, out, _ = run_cli(["--file", str(path), "--compact"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual([p["quantity"]["value"] for p in payload], [1, 2])

    def test_missing_file_is_error(self):
        code, _, err = run_cli(["--file", "/nonexistent/orders.txt"])
        self.assertNotEqual(code, 0)
        self.assertIn("error", err)

    def test_version(self):
        with self.assertRaises(SystemExit) as ctx:
            run_cli(["--version"])
        self.assertEqual(ctx.exception.code, 0)


if __name__ == "__main__":
    unittest.main()
