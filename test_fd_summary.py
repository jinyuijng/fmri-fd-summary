import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from fd_summary import main, summarize


class SummaryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "run.tsv"

    def write(self, rows):
        self.path.write_text("other\tframewise_displacement\n" + rows, encoding="utf-8-sig")

    def test_demo_and_strict_threshold(self):
        row = summarize(Path(__file__).parent / "examples/demo_confounds.tsv", 0.5)
        self.assertEqual(row[1:], (5, 4, 1, "0.400000", "0.700000", 0.5, 1, "25.00"))

    def test_missing_and_zero(self):
        self.write("a\t\nb\tNaN\nc\tNA\nd\t0\n")
        self.assertEqual(summarize(self.path, 0)[1:5], (4, 1, 3, "0.000000"))

    def test_invalid_input(self):
        for rows in ("a\tn/a", "a\t-1", "a\tinf", "a\tbad", "a"):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                self.write(rows)
                summarize(self.path, 0.5)

    def test_missing_or_duplicate_column(self):
        for header in ("other", "framewise_displacement\tframewise_displacement"):
            self.path.write_text(header + "\n1\t1\n")
            with self.assertRaisesRegex(ValueError, "exactly one"):
                summarize(self.path, 0.5)

    def test_batch_threshold(self):
        self.write("a\t0.4")
        out = io.StringIO()
        with redirect_stdout(out):
            main(["--threshold", "0.3", str(self.path), str(self.path)])
        self.assertEqual(out.getvalue().count(",0.3,1,100.00\n"), 2)

    def test_no_partial_output(self):
        self.write("a\t0.4")
        for args in (["missing.tsv"], ["--threshold", "nan"], ["--threshold", "-1"]):
            out = io.StringIO()
            with redirect_stdout(out), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                main([str(self.path)] + args)
            self.assertEqual(out.getvalue(), "")
