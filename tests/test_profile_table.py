#!/usr/bin/env python3
# Tests for scripts/profile_table.py. Copyright (C) 2026 James Morris. GPLv3-or-later.
"""
Each test builds a throwaway repo snapshot (no .git, so every file on disk counts),
generates or checks the README profile table, and asserts on the result.
"""

import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import profile_table  # noqa: E402
import validate  # noqa: E402

PLA = "profiles/Acme/filament/Tuned_PLA_HF0.4__PrusaCOREOne_Prusaslicer.ini"
PLA_INI = """\
[filament:Acme Base PLA @COREONE]
filament_type = PLA
filament_vendor = Acme
inherits = Generic PLA @COREONE

[filament:Acme Tuned PLA @COREONE HF0.4]
filament_type = PLA
filament_vendor = Acme
inherits = Acme Base PLA @COREONE
"""

PEKK = "profiles/Bolt Co/filament/PEKK_HT0.6__PrusaCOREOne_Prusaslicer.ini"
PEKK_INI = """\
[filament:Bolt PEKK-A @COREONE HT0.6]
filament_type = PEKK-A
filament_vendor = Bolt Co
inherits = Generic PEKK @COREONE
"""
PEKK_README = "profiles/Bolt Co/filament/README__PEKK_HT0.6__PrusaCOREOne_Prusaslicer.md"

PROCESS = "profiles/Acme/process/Fast__PrusaCOREOne_Prusaslicer.ini"
PROCESS_INI = """\
[print:Acme Fast @COREONE]
inherits = 0.20mm SPEED @COREONE
"""

README = """\
# Repo

<!-- profile-table:start (generated) -->
stale
<!-- profile-table:end -->

## After
"""


class TableCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.write(PLA, PLA_INI)
        self.write(PEKK, PEKK_INI)
        self.write(PEKK_README, "# PEKK\n")
        self.write(PROCESS, PROCESS_INI)
        self.write("docs/CoreOne_custom_filament.md", "# Setup\n\n`PEKK-A`\n")
        self.write("README.md", README)

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, rel, text):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def table(self):
        return profile_table.build_table(self.root, validate.repo_files(self.root))

    def run_cli(self, *args):
        return profile_table.main(["--root", str(self.root), *args])

    def table_findings(self):
        return [f for f in validate.validate(self.root).findings if f.check == "table"]


class TestNozzle(unittest.TestCase):
    def test_variants(self):
        self.assertEqual(profile_table.nozzle("3DXLABS_EMI-ABS_HF0.4"), "0.4 HF")
        self.assertEqual(profile_table.nozzle("CARBONX_PEKK-A+CF_HT0.6"), "0.6 HT")
        self.assertEqual(profile_table.nozzle("PC-PBT-CF_0.6"), "0.6")
        self.assertEqual(profile_table.nozzle("Fast"), "—")


class TestBuildTable(TableCase):
    def test_one_row_per_profile_not_per_bundled_parent(self):
        table = self.table()
        self.assertIn("| Acme | Acme Tuned PLA @COREONE HF0.4 | 0.4 HF | PLA |", table)
        self.assertNotIn("Acme Base PLA", table)

    def test_custom_type_marked_and_explained(self):
        table = self.table()
        self.assertIn("| PEKK-A † |", table)
        self.assertIn("† Not a Core One built-in", table)
        self.assertIn("(docs/CoreOne_custom_filament.md)", table)

    def test_no_footnote_without_custom_types(self):
        (self.root / PEKK).unlink()
        self.assertNotIn("†", self.table())

    def test_readme_linked_when_present(self):
        table = self.table()
        self.assertIn(f"[readme]({PEKK_README})", table)
        pla_row = next(line for line in table.splitlines() if "Tuned PLA" in line)
        self.assertNotIn("readme", pla_row)

    def test_vendor_from_filament_vendor_and_rows_sorted(self):
        rows = [line for line in self.table().splitlines() if line.startswith("| ")][1:]
        rows = [r for r in rows if not r.startswith("| ---")]
        self.assertEqual([r.split(" | ")[0] for r in rows], ["| Acme", "| Acme", "| Bolt Co"])

    def test_process_profile_listed(self):
        self.assertIn("| Acme | Acme Fast @COREONE | — | (process profile) |", self.table())


class TestSplice(unittest.TestCase):
    def test_replaces_only_between_markers(self):
        out = profile_table.splice(README, "NEW\n")
        self.assertIn("<!-- profile-table:start (generated) -->\nNEW\n<!-- profile-table:end -->",
                      out)
        self.assertNotIn("stale", out)
        self.assertTrue(out.startswith("# Repo\n") and out.endswith("## After\n"))

    def test_missing_or_reversed_markers(self):
        self.assertIsNone(profile_table.splice("# no markers\n", "x\n"))
        self.assertIsNone(profile_table.splice(
            "<!-- profile-table:end -->\n<!-- profile-table:start -->\n", "x\n"))


class TestCliAndValidator(TableCase):
    def test_stale_table_fails_check_and_validator(self):
        self.assertEqual(self.run_cli("--check"), 1)
        self.assertIn("stale", (self.root / "README.md").read_text(encoding="utf-8"))
        hits = self.table_findings()
        self.assertTrue(hits and hits[0].level == "error" and "out of date" in hits[0].message)

    def test_update_then_clean(self):
        self.assertEqual(self.run_cli(), 0)
        self.assertEqual(self.run_cli("--check"), 0)
        self.assertEqual(self.table_findings(), [])

    def test_rename_makes_table_stale(self):
        self.run_cli()
        self.write(PEKK, PEKK_INI.replace("Bolt PEKK-A", "Bolt Max PEKK-A"))
        self.assertEqual(self.run_cli("--check"), 1)
        self.assertTrue(self.table_findings())

    def test_missing_markers_is_an_error(self):
        self.write("README.md", "# Repo\n")
        self.assertEqual(self.run_cli(), 2)
        self.assertIn("markers", self.table_findings()[0].message)

    def test_no_readme_no_finding(self):
        (self.root / "README.md").unlink()
        self.assertEqual(self.table_findings(), [])


class TestRealRepo(unittest.TestCase):
    def test_readme_table_is_current(self):
        self.assertEqual(profile_table.main(["--root", str(REPO), "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
