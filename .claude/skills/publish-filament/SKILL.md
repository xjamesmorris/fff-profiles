---
name: publish-filament
description: Add a filament (or process) profile to the repo's profiles/ tree, which is the source of truth, by extracting it from a config bundle the author exported from PrusaSlicer. Use when the author wants to publish a new profile or replace a published one from PrusaSlicer.
---

# Publishing profiles

The repo's `profiles/<Vendor>/{filament,process}/*.ini` files are the **source of truth**.
Each is a small, importable PrusaSlicer config bundle; filenames encode printer+slicer and
contain no spaces, e.g. `profiles/3DXTech/filament/3DXLABS_EMI-ABS_HF0.4__PrusaCOREOne_Prusaslicer.ini`.
The repo has no slicer sync tool (removed 2026-12-06; a synchronized slicer/repo setup
against a separate PrusaSlicer 3 instance may come later). Nothing writes into
PrusaSlicer's directory: the author loads repo profiles there by hand (File → Import →
Import Config Bundle).

## Guardrails (read first)

- **Never author, tune, or flatten profile values.** The tooling only copies preset lines
  verbatim. Editing temperatures/speeds/flow etc. is the human author's job.
- Report validator findings to the author rather than editing profile values.
- Only commit/push when the author explicitly asks.

## Adding or replacing a profile

1. The author exports a config bundle from PrusaSlicer (File → Export → Export Config
   Bundle). Bundles stay local: `.gitignore` blocks `*config_bundle*.ini`.
2. Find the exact preset name: `python3 scripts/extract.py --source BUNDLE --list`. Skip
   scratch presets (`- Copy`, `Calibration`, `OLD …`) unless asked. Confirm the vendor and
   filename base with the author.
3. Extract it:
   `python3 scripts/extract.py --source BUNDLE --filament "Exact Name" --vendor V --base B`.
   It includes user-preset parents found in the bundle and prints a `note:` for each
   parent it assumes is a PrusaSlicer system preset. **It refuses to overwrite**: if the
   target exists it exits with an error and writes nothing. To replace a profile, `git rm`
   the old file first (only when the author asked for the replacement), then extract and
   show the author `git diff`.
4. Check the preset's `filament_vendor` matches the vendor directory (the validator warns
   otherwise). Changing it is a metadata edit the author must direct.
5. If its `filament_type` isn't a Core One built-in, it needs a worked example in
   `docs/CoreOne_custom_filament.md` and a `README__<profile>.md` beside the `.ini`, with
   printer-side values from the author (the validator flags this).
6. `make table` to regenerate the profile table at the top of the README (the validator
   fails while it's stale; this applies to removals and renames too).
7. `make validate-net` (confirms system parents exist) and `make check`.

## Don'ts

- `make publish` (batch mode from a local `manifest.json`) is disabled (author,
  2026-12-05): it regenerated every listed file and overwrote repo edits. Don't re-enable
  it or run `extract.py --manifest` in its place.
- Don't reintroduce a tool that writes into PrusaSlicer's config directory.
