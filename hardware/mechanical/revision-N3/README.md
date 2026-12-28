# Revision N3 mechanical files

Proposal under fabrication hold. Read the [design notes](../../../docs/revision-n3.md) first. Units are mm.

| Path | Content |
|---|---|
| `VacuPed-N3-assembly.step` | Whole robot in the standing pose. Drives are simplified envelopes, the controller is left out |
| `VacuPed-N3-drawings.pdf` | 22 sheets, A3 |
| `step/` | One file per made part, left-hand version where parts are handed |
| `dxf/` | Flat parts. `body_tray.dxf` is the unfolded blank with a BEND layer |
| `parts-made.csv`, `parts-bought.csv` | Quantities, materials and notes |
| `structure.json` | Mass, centre and inertia per part for `tools/budget.py` |
| `source/` | CadQuery source. See [verification](../../../docs/verification.md) for the commands |
