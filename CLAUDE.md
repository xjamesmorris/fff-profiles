# CLAUDE.md — Session Handoff

Context for future Claude Code sessions working in this repo.

## What this project is

A collection of FFF (Fused Filament Fabrication) 3D printing profiles, authored/tuned by
James Morris. Currently targets the **Prusa CORE One+** using **PrusaSlicer**. Profiles are
published as small, individually importable PrusaSlicer config bundles (one filament each).

- GitHub remote: https://github.com/xjamesmorris/fff-profiles
- Default branch: `main`
- Latest release: **v1.2.0** (2026-10-18, tag on `4778e89`) — 8 new filament profiles
  (see TODO "Publish more filaments"), EMI-ABS/PET printer-side docs + readmes, EMI-ABS
  vendor 3DXTech, pre-commit validation suite, and the repo as source of truth
  (with a PrusaSlicer sync tool, since removed).
- Previous: **v1.1.0** (2026-10-17, tag on `cc5e7cc`) — 3DXTech CarbonX PEKK-A+CF HT0.6
  profile (+ per-profile readme) and `docs/CoreOne_custom_filament.md`. **v1.0.0**
  (2026-07-23) — first release; extraction tooling + 3DXTech 3DXLABS EMI-ABS.
- Unreleased on `main` since v1.2.0 (through `302af1e`): `install` removed from
  `sync.py` (nothing writes into PrusaSlicer); both PETG-CF profiles withdrawn for
  recalibration (2026-10-19); Creamelt COC HF0.4 profile added (2026-11-30), plus a Benchy
  photo the author uploaded via GitHub's web UI (`profiles/Creamelt/filament/IMG_6036.jpeg`,
  `9affa59`; not yet linked from any doc); 3DXTech 3DXSTAT EMI-PETG HF0.4 added
  (2026-12-05); 3DXLABS EMI-ABS replaced by 3DXLABS EMI-ABS HF0.4 and `make publish`
  disabled (2026-12-05, both in `bb42358`; that commit was reworded and `main`
  force-pushed at the author's request, replacing `cea18de`/`c92855a`); EMI-PETG preset
  renamed to `@COREONE HF0.4 OBX500` in the repo (`7f06b8f`); 3DXTech preset names
  normalized (2026-12-06, `0fb2c5b`): HIPS → 3DXMAX (file `3DXMAX_HIPS_HF0.4__…ini`, preset
  `3DXTech 3DXMAX HIPS @COREONE HF0.4`) and "CarbonX" added to the ezPC-CF and
  PEKK-A+CF presets (the author's live PrusaSlicer presets keep the old names until they
  rename them); the PrusaSlicer sync tool removed (2026-12-06, `abde358`, see
  "How publishing works"); `extract.py` refuses to overwrite existing files (2026-12-06,
  `df3c4db`); Zyltech ASA-GF preset renamed to `@COREONE HF0.4 OBX500` (`a8bca0a`); a
  generated profile table added at the top of the README, kept current by `make table`
  and the validator (`302af1e`).
  Validator is clean (0 errors, 0 warnings). The author sometimes commits on GitHub
  directly, so `git fetch` before pushing.
- Tags use semver (`vMAJOR.MINOR.PATCH`), annotated (`vX.Y.Z — summary`), each with a
  matching GitHub release (`gh release create`) whose notes follow the v1.0.0 layout.

## Repository layout

- `README.md` — at-a-glance profile table (generated; see below), usage (import, adapting
  to other printers), LLM-usage note, contributing, license.
- `profiles/<Vendor>/{filament,process}/` — published `.ini` bundles (the distributables
  and the source of truth). Filename convention:
  `<Base>__<Printer>_<Slicer>.ini` (no spaces; printer+slicer encoded in the name),
  e.g. `profiles/3DXTech/filament/3DXLABS_EMI-ABS_HF0.4__PrusaCOREOne_Prusaslicer.ini`.
- `docs/` — user-facing setup guides. `CoreOne_custom_filament.md`: creating a custom
  filament on the printer so a non-built-in `filament_type` (e.g. `PEKK-A`, `EMI-ABS`, `PET`)
  doesn't trigger a wrong-filament warning, with a worked example per such profile. Each
  of those profiles also has a `README__<profile>.md` beside its `.ini`. Printer-side
  values come from the author's slicer profile plus author choices (EMI-ABS: base ABS,
  max chamber 75 °C, filtration on, confirmed 2026-10-17; bed 115 °C and min chamber 46 °C
  from the HF0.4 slicer profile, confirmed 2026-12-05; not checked against the printer's
  screens yet: the author will supply printer-side EMI-ABS info, so transcribe it as given
  and note any difference from the slicer profile; PET: transcribed from photos of the
  author's printer screens, 2026-10-17 — those differ from the slicer profile on nozzle
  290 vs 320 °C and nominal chamber 45 vs 55 °C, and the screens show no Base Preset or
  Heatbreak field); don't invent them.
- `scripts/extract.py` — GPLv3 tool that extracts presets from an exported PrusaSlicer
  config bundle into per-profile files (`--list`, single `--filament`, batch `--manifest`).
  The way new profiles get into the repo now; see "How publishing works".
- `scripts/profile_table.py` — GPLv3 tool that rewrites the README's "Profiles" table
  (between `<!-- profile-table:start … -->` / `<!-- profile-table:end -->`) from
  `profiles/`: one row per profile (the leaf preset, not bundled parents) with vendor
  (`filament_vendor`), preset name, nozzle (parsed from the filename's `_HF0.4`/`_HT0.6`/
  `_0.6` suffix), `filament_type` (marked † with a setup-doc footnote if not a Core One
  built-in) and links to the `.ini` and its readme. `make table` runs it; `--check` exits
  1 if stale. The validator's `table` check (README.md only) errors when the table is
  stale or the markers are missing, so the hook forces regeneration after adding,
  removing or renaming a profile (author's request, 2026-12-06: keep it maintained).
- `scripts/validate.py` — GPLv3 pre-commit validator (report-only): profile layout/syntax/
  required keys/inherits cycles/condition syntax, non-built-in `filament_type` covered by
  docs, filament_vendor vs directory, Markdown links/anchors/backticked paths/fences/orphan
  profile readmes (`README__<profile>.md`), no master bundle or `manifest.json` tracked, `manifest.example.json`
  shape. `--check-system-presets` verifies external parents against Prusa's latest
  published bundle (PrusaSlicer-settings-prusa-fff, resolved via `index.idx`). The Core
  One built-in filament list (`BUILTIN_FILAMENT_TYPES`) comes from Prusa-Firmware-Buddy
  `src/common/filament_presets.cpp`; update it if the firmware adds materials.
- `.githooks/pre-commit` — exports the index to a temp dir and runs `validate.py` + the
  offline tests on exactly what's staged. Enabled per clone with `make hooks`
  (`core.hooksPath`); errors block, warnings don't.
- `tests/` — `test_extract.py`, `test_validate.py`, `test_profile_table.py` (stdlib `unittest`) +
  `fixtures/sample_bundle.ini`. Validator tests build throwaway repo snapshots in temp dirs.
- `manifest.example.json` — template for `extract.py`'s batch mode.
- `Makefile` — `test`, `test-net`, `validate`, `validate-net`, `check` (validate + test),
  `hooks`, `table`, `list`, and a disabled `publish` (prints a message, exits 1).
- `LICENSE` (CC BY-SA 4.0), `LICENSE-CODE` (GPLv3).

## How publishing works

**The repo's `profiles/` tree is the source of truth** (author's decision, 2026-10-18).
**Nothing writes into PrusaSlicer's directory** (author's decision, 2026-10-19, so
known-working presets there are never affected). The author loads repo profiles into
PrusaSlicer by hand (File → Import → Import Config Bundle).

**Sync tool removed (author, 2026-12-06).** The PrusaSlicer sync script (`status`, `pull`,
`add`; it read the live preset dir and copied PrusaSlicer → repo), its tests and the
`make status`/`make pull` targets were deleted from `main`. They are kept on the local,
unpushed branch `local/prusaslicer-sync` (at `3181929`; don't push it). The author will
return to a synchronized slicer/repo setup later, against a **separate PrusaSlicer
instance** from their everyday one, focused on **PrusaSlicer 3**. Until then:

1. A repo profile is a small config bundle: `[filament:Name]` + `key = value` lines (some
   carry leading `#` comments, e.g. the hand-supplied PEKK-A+CF file).
   `CARBONX_PEKK-A+CF_HT0.6__…ini` was hand-supplied (copied verbatim from the author's
   `~/stuff/src/misc/3DXTech_PEKK-A+CF_COREONE_HT0.6.ini`); it's now an ordinary repo file.
   Its preset name `3DXTech CarbonX PEKK-A+CF @COREONE HT0.6 experimental` is canonical
   (author, 2026-10-18; "CarbonX" added 2026-12-06).
2. New or replacement profile: the author exports a config bundle from PrusaSlicer, then
   `python3 scripts/extract.py --source BUNDLE --filament "Exact Name" --vendor V --base B`
   writes `profiles/<V>/filament/<B>__PrusaCOREOne_Prusaslicer.ini`, including user-preset
   parents found in the bundle and noting assumed system parents (verify with
   `make validate-net`). **It refuses to overwrite** (author, 2026-12-06): if any target
   exists it exits 1 and writes nothing (batch mode checks every target, including
   duplicates, before writing; writes use exclusive create). To replace a profile, remove
   the old file first, then review `git diff`.
3. **`make publish` disabled (author, 2026-12-05):** batch mode from a master bundle at
   `../PrusaSlicer_config_bundle.ini` (local-only; `.gitignore` blocks
   `*config_bundle*.ini` and `manifest.json`) + `manifest.json` regenerated every listed
   file, clobbering repo edits. The target prints a message and exits 1; don't re-enable
   it. The local `manifest.json` is stale (still lists the old `3DXLABS_EMI-ABS` file).
4. `make install` (removed 2026-10-19) once wrote into PrusaSlicer, with backups under
   `<config>/fff-profiles-backup/` (the one run, 2026-10-18 23:33, left a backup folder).
   Don't reintroduce writing into PrusaSlicer.

Whoever edits, technical values come from the author only. Claude runs the extraction when
asked and never changes values itself.

## Key decisions (do not silently reverse)

- **Distribution: per-profile config bundles** under `profiles/<Vendor>/{filament,process}/`,
  imported via `File → Import → Import Config Bundle…`. Not one big bundle. Filenames encode
  printer+slicer and contain no spaces (e.g. `3DXLABS_EMI-ABS_HF0.4__PrusaCOREOne_Prusaslicer.ini`).
- **Repo is the source of truth for published profiles** (2026-10-18); no sync tool for
  now (removed 2026-12-06, see above). The author's full PrusaSlicer setup (experiments,
  `- Copy` presets, master bundle) stays local/private.
- **Preset naming:** `<Vendor> <product line> <material> @COREONE <nozzle>[ OBX500]`,
  e.g. `3DXTech 3DXLABS EMI-ABS @COREONE HF0.4 OBX500`. The nozzle part says HF or HT
  only when the profile is specifically for that nozzle; otherwise it's just the diameter
  (e.g. `3DXTech CarbonX ezPC-CF @COREONE 0.6`) (author, 2026-12-06). 3DXTech presets
  name the product line after the vendor (`3DXLABS`, `3DXSTAT`, `3DXMAX`, `CarbonX`), and
  filenames start with it (`CARBONX` in filenames) (author, 2026-12-06).
- **Compatible printers condition:** the author sometimes leaves it blank to load presets
  for experiments. Blank is allowed; the validator keeps its non-blocking warning
  (author's choice, 2026-10-18). A named `compatible_printers` list also only warns, but it
  breaks the preset for anyone else, so point it out.
- **Tooling is stdlib-only Python 3** (no third-party deps). Keep it that way.
- **Dual licensing:** profiles + docs → CC BY-SA 4.0 (`LICENSE`); code → GPLv3
  (`LICENSE-CODE`). CC is a poor fit for software, hence GPLv3 for scripts.
- **LLM-usage boundary:** LLMs handle admin, docs, and *tooling that only selects/copies
  presets* — never authoring, tuning, or flattening profile values. Keep the README's
  disclosure accurate. Do not have the LLM edit technical profile values.

## Conventions

- Commit messages end with the `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` trailer.
- Only commit/push when the author explicitly asks.
- **After every push, update this handoff (`CLAUDE.md`) to reflect the new state, then
  commit and push that update.** (Standing instruction from the author.)
- `make check` (validate + offline tests) must pass before committing; the pre-commit hook
  enforces it once `make hooks` has been run in the clone. `make test-net` / `make
  validate-net` additionally hit Prusa's GitHub (pristine bundle parse + parent-preset check).
- Never "fix" a validator finding by editing profile values; report it to the author.
- **The repo lives in OneDrive.** Operations that delete and recreate files (rebase,
  checkout, reset) can make OneDrive leave conflict copies named `<name> 2`. On
  2026-10-17 it renamed `.githooks/` to `.githooks 2/` during a rebase. That commit picked
  up the wrong path, and the hook silently didn't run. After such operations, run
  `find . -path ./.git -prune -o -name '* [0-9]*' -print` and check `ls .githooks`.

## Likely next steps / TODO

- **Validator gap (offered, not requested yet):** it doesn't catch an unterminated quoted
  value (e.g. notes ending `\"`) or a setting line deleted by a hand edit. Both happened in
  CarbonX PETG-CF on 2026-10-18 and were fixed at the author's request.
- **PETG-CF profiles withdrawn (2026-10-19, author: need recalibration):** 3DXTech CarbonX
  PETG-CF 0.4 and 3DXSTAT PETG-CF 0.4 were removed from `profiles/` after shipping in
  v1.2.0. Re-add with `extract.py --filament` once recalibrated (bases `CARBONX_PETG-CF_0.4`,
  `3DXSTAT_PETG-CF_0.4`).
- **EMI-ABS printer-side info (author will supply, said 2026-12-05):** update the EMI-ABS
  worked example in `docs/CoreOne_custom_filament.md` (and the HF0.4 readme if needed)
  exactly as given.
- **Phaetus aeForce PET-GF annealing info (author has it):** add it to
  `profiles/Phaetus/filament/README__AEFORCE_PET-GF_HT0.6__PrusaCOREOne_Prusaslicer.md`
  (an "Annealing" section) exactly as the author supplies it. Not received yet.
- **Move to the PrusaSlicer 3 series (requested 2026-10-18):** it adds plugins and some
  initial calibration support. Check what changes for these profiles (preset format/keys,
  the planned slicer/repo sync against a separate v3 instance (the old tool is on
  `local/prusaslicer-sync`), the system-preset check, docs that cite 2.9.6) and whether its calibration support can replace part of the
  OrcaSlicer step in the README's "Calibration workflow".
- **OrcaSlicer notes doc (requested):** a brief Markdown file expanding the README's
  "Calibration workflow" section — the author calibrated in OrcaSlicer (built-in tooling)
  then finished in PrusaSlicer. Document the CORE One gotchas: pressure advance is
  configured differently between the slicers, and OrcaSlicer needs custom G-code for the
  heatbreak (cooling) temperature and the filtration fan (if installed).
- **Slicer translation tool (requested):** a tool to port profiles between OrcaSlicer
  (and similar) and PrusaSlicer — in and out. Note the formats differ substantially:
  OrcaSlicer/Bambu use per-preset JSON with its own key names and inheritance (`from`,
  `inherits`), vs. PrusaSlicer's INI config bundles; a key-name mapping + unit/semantic
  reconciliation layer will be the bulk of the work (see the gotchas above).
- Publish more filaments. Published so far (generated unless noted), vendor set in the
  author's live presets (2026-10-17) so regeneration keeps it:
  3DXTech: 3DXLABS EMI-ABS HF0.4 (from live preset `3DXTech 3DXLABS EMI-ABS @COREONE
  HF0.4 OBX500`, 2026-12-05; a baseline RF-characterization print profile; replaced the
  old standard structural `3DXLABS_EMI-ABS` profile, which is still a live preset; the
  author set compatible printers/prints to All, condition = Core One/OAK/L with 0.4 nozzle;
  the older-named `… @COREONE 0.4 OBX500 HF` preset is still in PrusaSlicer), CarbonX ezPC-CF 0.6,
  3DXMAX HIPS HF0.4 (renamed from `3DXTech HIPS @COREONE HF0.4` 2026-12-06; the live
  preset still has the old name), CarbonX PEKK-A+CF
  HT0.6 (hand-supplied, experimental/uncalibrated), 3DXSTAT EMI-PETG HF0.4 (added
  2026-12-05 via the since-removed sync tool from live preset
  `3DXTech 3DXSTAT EMI-PETG @COREONE 0.4 OBX500 HF`, renamed in the repo the same day to
  `… @COREONE HF0.4 OBX500` (author's naming pattern: `@COREONE HF0.4 OBX500`); until the
  author renames the live preset to match, the names differ. Added after the author fixed its pressure
  advance, which hadn't carried over correctly from OrcaSlicer; printer-side type PETG.
  The preset used to be misnamed `3DXTech 3DXSTAT PETG-CF RF100 0.4 OBX500 HF`, and that old
  preset, the newer `… EMI-PETG RF100 …` copy without the PA fix, and the two withdrawn
  PETG-CF presets, whose start G-code mentions EMI-PETG, are all still in PrusaSlicer);
  Zyltech: ASA-GF HF0.4 (preset renamed 2026-12-06 from `Zyltech ASA-GF 0.4 OBX500 HF` to
  `Zyltech ASA-GF @COREONE HF0.4 OBX500`; the live preset keeps the old name), ASA-CF HF0.6; Phaetus: aeForce PET-GF HT0.6 (needs the `PET`
  printer-side filament); PushPlastic:
  PC-PBT-CF 0.6; Creamelt: COC HF0.4 (added 2026-11-30 via the sync tool; its notes call
  it an initial calibration, PA known for 0.4 HF only, flow ratio undetermined; printer-side
  type PETG). Its `filament_vendor` was changed to `Creamelt` at the author's direction;
  the live preset matched by 2026-12-05 (all 10 published presets matched then).
  Selection rule used: user presets with notes and shrinkage values that
  differ from the Prusa parent (shrinkage = author finished dimensional calibration).
  Remaining candidates from that shortlist include the 3D-Fuel PCTG family. The two other
  EMI-ABS variants (`3DXTech EMI-ABS … @COREONE`) were intentionally held back per the author, and so was the paired print
  profile `0.30mm High Temperature @COREONE HT0.6 - PEKK-A` (filament only for now).
- Consider paired custom **process** profiles per filament (manifest already supports it).
- Add CI (GitHub Actions) to run `make check` (and optionally `make validate-net`) on push.
