# 3DXTech 3DXLABS EMI-ABS HF0.4 — Core One

Profile: [`3DXLABS_EMI-ABS_HF0.4__PrusaCOREOne_Prusaslicer.ini`](3DXLABS_EMI-ABS_HF0.4__PrusaCOREOne_Prusaslicer.ini)
(appears in PrusaSlicer as **3DXTech 3DXLABS EMI-ABS @COREONE HF0.4 OBX500**).
A print profile for baseline RF characterization. Per the author's notes, this filament needs
a higher chamber temperature than the Core One can provide when printing large models with
100% solid infill.

## Printer setup required

This profile tags prints with filament type `EMI-ABS`, which the Core One doesn't have built
in. **Before printing, create a custom filament named `EMI-ABS` on the printer**, or it will
show a wrong-filament warning when you start a print.

The settings to enter (name, base preset, temperatures, abrasive flag, etc.) are listed in
[Add an EMI-ABS custom filament on the printer](../../../docs/CoreOne_custom_filament.md#2-add-an-emi-abs-custom-filament-on-the-printer).

## Requirements

- Core One (or Core One L) with a 0.4 mm nozzle (calibrated with an ObXiDian 500 HF)
- Hardened (abrasion-resistant) nozzle

The filament is brittle: preheat the nozzle before loading, don't over-tighten the idler
screws, and turn off auto-retract. See the
[full EMI-ABS walkthrough](../../../docs/CoreOne_custom_filament.md#worked-example-3dxtech-3dxlabs-emi-abs).
