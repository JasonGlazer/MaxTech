"""Checks that hold before any measure is ported."""

import csv
import hashlib
import importlib
import pkgutil
import re
import unittest
from pathlib import Path

import maxtech

ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "legacy" / "2015"
PROTOTYPES = ROOT / "input_files" / "prototypes"


class RepositoryTests(unittest.TestCase):
    def test_legacy_files_are_unchanged(self):
        lines = (ROOT / "tests" / "legacy_2015.sha256").read_text().splitlines()
        self.assertEqual(len(lines), 7)
        for line in lines:
            expected, name = line.split(maxsplit=1)
            with self.subTest(name):
                actual = hashlib.sha256((LEGACY / name).read_bytes()).hexdigest()
                self.assertEqual(actual, expected)

    def test_prototypes_match_manifest(self):
        with open(PROTOTYPES / "manifest.csv", newline="", encoding="utf-8") as source:
            expected = {row["file"]: row["sha256"] for row in csv.DictReader(source)}
        actual = {
            path.relative_to(PROTOTYPES).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in PROTOTYPES.rglob("*.idf")
        }
        self.assertEqual(actual, expected)

    def test_all_modules_import(self):
        for module in pkgutil.walk_packages(maxtech.__path__, "maxtech."):
            with self.subTest(module.name):
                importlib.import_module(module.name)

    def test_porting_map_lists_every_legacy_function(self):
        source = (LEGACY / "allMeasures.py").read_text(encoding="ascii")
        functions = re.findall(r"^def (\w+)", source, re.MULTILINE)
        porting_map = (ROOT / "docs" / "porting-map.md").read_text(encoding="utf-8")
        listing = porting_map.split("## Every function, by new home")[1]
        listed = re.findall(r"`(\w+)` \(\d+\)", listing)
        self.assertCountEqual(listed, functions)


if __name__ == "__main__":
    unittest.main()
