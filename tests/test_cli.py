# SPDX-License-Identifier: MIT
"""Tests for the command-line interface."""

import contextlib
import io
import json
import os
import tempfile
import unittest

from bangla_property_lead_agent.cli import main


def run_cli(argv, stdin_text=""):
    out = io.StringIO()
    old_stdin = io.StringIO(stdin_text)
    import sys
    saved = sys.stdin
    sys.stdin = old_stdin
    try:
        with contextlib.redirect_stdout(out):
            code = main(argv)
    finally:
        sys.stdin = saved
    return code, out.getvalue()


class TestCli(unittest.TestCase):
    def _transcript(self, lines):
        fd, path = tempfile.mkstemp(suffix=".txt")
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines))
        self.addCleanup(os.unlink, path)
        return path

    def test_simulate_text_output(self):
        path = self._transcript(["Lead: ami Mirpur e plot chai", "# comment", ""])
        code, output = run_cli(["--simulate", path])
        self.assertEqual(code, 0)
        self.assertIn("Agent:", output)
        self.assertIn("Band", output)

    def test_simulate_json_output(self):
        path = self._transcript([
            "Ami Purbachal e 5 katha plot kinte chai",
            "Budget 60 lakh, ei mashe, number 01712345678",
        ])
        code, output = run_cli(["--simulate", path, "--json"])
        self.assertEqual(code, 0)
        data = json.loads(output)
        self.assertEqual(data["fields"]["location"], "Purbachal")
        self.assertIn(data["band"], ("HOT", "WARM", "COLD"))

    def test_simulate_missing_file_exit_2(self):
        code, _ = run_cli(["--simulate", "/nonexistent/transcript.txt"])
        self.assertEqual(code, 2)

    def test_interactive_stdin(self):
        code, output = run_cli([], stdin_text="ami plot kinte chai\n")
        self.assertEqual(code, 0)
        self.assertIn("Agent:", output)


if __name__ == "__main__":
    unittest.main()
