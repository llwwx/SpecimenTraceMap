"""Regression cases for splits."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import specimentracemap as tool

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def load(name="splits"):
    return json.loads((EXAMPLES / (name + ".json")).read_text(encoding="utf8"))


def check(**changes):
    return tool.analyze({**load(), **changes}, EXAMPLES)


class SplitsTest(unittest.TestCase):
    def test_example_and_cli(self):
        payload = load()
        expected = load("splits.report")
        self.assertEqual(tool.analyze(payload, EXAMPLES), expected)
        self.assertEqual(payload, load())
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(tool.main([str(EXAMPLES / "splits.json"), "--json"]), 1)
        self.assertEqual(json.loads(output.getvalue()), expected)

    def test_unrepresentable_input(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            for invalid in ("1e999", "[" * 10000 + "0" + "]" * 10000):
                path.write_text(
                    json.dumps(load())[:-1] + ', "extra":' + invalid + "}", encoding="utf8"
                )
                stderr, stdout = io.StringIO(), io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    self.assertEqual(tool.main([str(path), "--json"]), 2)
                self.assertFalse(stdout.getvalue())
                self.assertIn("input error:", stderr.getvalue())

    def test_split_overlap(self):
        result = check()
        self.assertEqual(
            result["details"]["split_conflicts"],
            [{"collection": "A", "specimen": "1", "splits": ["test", "train"]}],
        )
        self.assertEqual(result["summary"]["duplicate_spectra"], 0)
        self.assertEqual(result["summary"]["label_conflicts"], 0)

    def test_collection_scope(self):
        with TemporaryDirectory() as tmp:
            text = (EXAMPLES / "splits.csv").read_text(encoding="utf8")
            (Path(tmp) / "splits.csv").write_text(
                text.replace("I2,test", "I2,train"), encoding="utf8"
            )
            self.assertTrue(tool.analyze(load(), Path(tmp))["ok"])

    def test_malformed_csv_and_blank_split(self):
        text = (EXAMPLES / "splits.csv").read_text(encoding="utf8")
        with TemporaryDirectory() as tmp:
            for bad in (
                text.replace("I2,test", "I2,  "),
                text.replace("partition", "partition,partition"),
                text.replace("I2,test", "I2,test,extra"),
                text + 'A,2,v,z,I1,"bad',
            ):
                (Path(tmp) / "splits.csv").write_text(bad, encoding="utf8")
                with self.assertRaises(ValueError):
                    tool.analyze(load(), Path(tmp))

    def test_column_and_path_contract(self):
        for name in ("", True, "material", "absent"):
            with self.assertRaises(ValueError):
                check(split_column=name)
        with self.assertRaises(ValueError):
            check(csv="../file.csv")
