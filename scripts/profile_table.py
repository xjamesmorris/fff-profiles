#!/usr/bin/env python3
# profile_table.py — generate the README's at-a-glance table of published profiles.
# Copyright (C) 2026 James Morris
#
# This program is free software: you can redistribute it and/or modify it under
# the terms of the GNU General Public License as published by the Free Software
# Foundation, either version 3 of the License, or (at your option) any later
# version.
#
# This program is distributed in the hope that it will be useful, but WITHOUT ANY
# WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A
# PARTICULAR PURPOSE. See the GNU General Public License for more details.
# You should have received a copy of the GNU General Public License along with
# this program. If not, see <https://www.gnu.org/licenses/>.
"""
Rewrite the table of published profiles in README.md, between the markers

    <!-- profile-table:start ... -->
    <!-- profile-table:end -->

from the files under profiles/. One row per profile: vendor, preset name (as shown in
PrusaSlicer), nozzle (from the filename), filament type, and links to the .ini and its
readme. The validator fails if the table is out of date, so run this after adding,
removing or renaming a profile.

It only reads profiles; it never edits them.

Usage:
  python3 scripts/profile_table.py           # update README.md (or: make table)
  python3 scripts/profile_table.py --check   # exit 1 if README.md's table is stale
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import extract
import validate

README = Path("README.md")
START_RE = re.compile(r"^<!-- profile-table:start\b.*-->\s*$", re.M)
END_RE = re.compile(r"^<!-- profile-table:end -->\s*$", re.M)
NOZZLE_RE = re.compile(r"(?:^|_)(?P<kind>HF|HT)?(?P<dia>\d+\.\d+)$")
NOZZLE_KIND = {"HF": "HF", "HT": "HT"}
SETUP_DOC = "docs/CoreOne_custom_filament.md"


def nozzle(base: str) -> str:
    """'3DXLABS_EMI-ABS_HF0.4' -> '0.4 HF'; 'PC-PBT-CF_0.6' -> '0.6'; else '—'."""
    m = NOZZLE_RE.search(base)
    if not m:
        return "—"
    return m["dia"] + (f" {NOZZLE_KIND[m['kind']]}" if m["kind"] else "")


def leaves(sections: list[extract.Section], kind: str) -> list[extract.Section]:
    """Presets of `kind` that no other preset in the file inherits from (the profile
    itself, as opposed to user-preset parents bundled with it)."""
    of_kind = [s for s in sections if s.kind == kind and s.name]
    parents = {p for s in of_kind for p in extract.parents_of(s)}
    return [s for s in of_kind if s.name not in parents]


def cell(text: str) -> str:
    return text.replace("|", "\\|")


def build_table(root: Path, files: list[Path]) -> str:
    """The Markdown that goes between the markers (without the markers)."""
    rows = []
    custom_type = False
    names = {f.as_posix() for f in files}
    for rel in files:
        parts = rel.parts
        if (len(parts) != 4 or parts[0] != "profiles" or rel.suffix.lower() != ".ini"
                or parts[2] not in validate.CATEGORY_KIND):
            continue
        m = validate.FILENAME_RE.match(rel.name)
        if not m:
            continue
        try:
            sections = extract.parse_bundle((root / rel).read_text(encoding="utf-8"))
        except UnicodeDecodeError:
            continue
        kind = validate.CATEGORY_KIND[parts[2]]
        readme = rel.with_name(f"{validate.PROFILE_README_PREFIX}{rel.stem}.md")
        links = f"[.ini]({rel.as_posix()})"
        if readme.as_posix() in names:
            links += f" · [readme]({readme.as_posix()})"
        for s in leaves(sections, kind):
            vendor = (s.get("filament_vendor") or "").strip('"') or parts[1]
            if kind == "filament":
                ftype = (s.get("filament_type") or "").strip('"') or "—"
                if ftype != "—" and ftype.upper() not in validate.BUILTIN_FILAMENT_TYPES:
                    ftype += " †"
                    custom_type = True
            else:
                ftype = "(process profile)"
            rows.append((vendor.casefold(), s.name.casefold(),
                         f"| {cell(vendor)} | {cell(s.name)} | {nozzle(m['base'])} | "
                         f"{cell(ftype)} | {links} |"))
    rows.sort()
    out = ["| Vendor | Preset (as named in PrusaSlicer) | Nozzle | Filament type | Files |",
           "| --- | --- | --- | --- | --- |"]
    out += [r[2] for r in rows] or ["| — | (no profiles published) | | | |"]
    out += ["",
            "Nozzle: HF = high-flow nozzle, HT = HT400 hotend; a bare diameter means a "
            "standard nozzle."]
    if custom_type:
        out.append("")
        out.append(f"† Not a Core One built-in filament type: set up a custom filament on the "
                   f"printer first (see [{Path(SETUP_DOC).name}]({SETUP_DOC})).")
    return "\n".join(out) + "\n"


def splice(readme_text: str, table: str) -> str | None:
    """README text with the table between the markers replaced; None if the markers are
    missing or out of order."""
    start, end = START_RE.search(readme_text), END_RE.search(readme_text)
    if not start or not end or end.start() < start.end():
        return None
    return readme_text[:start.end()] + "\n" + table + readme_text[end.start():]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent),
                    help="repository root (default: this repo)")
    ap.add_argument("--check", action="store_true", help="don't write; exit 1 if stale")
    args = ap.parse_args(argv)
    root = Path(args.root)
    text = (root / README).read_text(encoding="utf-8")
    new = splice(text, build_table(root, validate.repo_files(root)))
    if new is None:
        print(f"error: {README} has no profile-table markers", file=sys.stderr)
        return 2
    if new == text:
        print(f"{README}: profile table is up to date")
        return 0
    if args.check:
        print(f"{README}: profile table is out of date; run `make table`", file=sys.stderr)
        return 1
    (root / README).write_text(new, encoding="utf-8")
    print(f"{README}: profile table updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
