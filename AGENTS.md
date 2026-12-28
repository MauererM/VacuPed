# VacuPed handoff

Read README.md, docs/design.md, docs/requirements.yaml and docs/decisions.md before changing designs. Check git status and preserve the user's work. Use the source tree here as the shared engineering baseline. No private checkout is required.

- The chief system architect approves reference requirements, hardware choices, interfaces and release. Distinguish a request, a proposal and an approved decision. Preserve stable IDs, append supersessions with date and rationale, and keep open questions current.
- Start with the open work table. Scope each change to an issue and explain mass, cost, power, fit and verification impacts. Keep SI at simulation boundaries and explicit mm in CAD.
- Follow docs/verification.md. Report commands, versions, results, failures and untested assumptions. Do not claim physical qualification from a simulation or CAD screenshot.
- Keep original snapshots immutable. Add new revisions separately. Do not import external repository history, supplier bundles, correspondence, access credentials or private paths. Follow THIRD_PARTY.md. Review staged changes and run tools/review.py before committing.
- Keep fabrication and power-up on hold. Never publish, procure, contact suppliers or change repository visibility without explicit owner authorization.

## Tools by task

Start on Linux x86-64 with Python 3.12 and a C11 compiler. Run the first command block in [the verification guide](docs/verification.md) for the CPU-only baseline. Use the hashed Python lock for analysis and the separate Pixi lock for FreeCAD.

| Task | Tool and entry point |
|---|---|
| Mechanical geometry | FreeCAD 1.1.3. Open either L assembly for inspection. Run `tools/budget.py` before `tools/cad.py` to regenerate the mass-assigned assembly. The supplied part BReps preserve solids. Original feature histories are unavailable for those parts. |
| Revision N3 proposal | CadQuery 2.8.0 sources in `hardware/mechanical/revision-N3/source`. Run the simulations with `python tools/revision_n3.py`. Read docs/revision-n3.md first. Keep it separate from L until the architect approves it. |
| Schematic and PCB | KiCad 10.0.8. Open `hardware/controller/E1.kicad_pro`, refill and save zones, then run `bash tools/board.sh` for ERC, DRC and schematic parity. Refresh placement and models when passing edits to FreeCAD. |
| Mass, cost and inertia | Edit the inputs described in the verification guide. Run `python tools/budget.py` and inspect the ledger and MJCF under `build/`. |
| Stair dynamics | MuJoCo 3.3.7, CasADi, SciPy and NumPy. From the locked Python environment run `python simulation/climb.py 2` and `python tools/result.py 2` after generating the model. Use 10 for the full ascent. |
| Board supervision | Use the host C11 compiler through `python tools/check.py` to exercise the power-state logic. Physical STM32 bring-up is open work. |
| Historical analysis and media | ngspice was used for the earlier electrical sweeps. Blender rendered the showcase and FFmpeg encoded the media. The public snapshot supplies the findings and finished media. The original sweep and scene-generation scripts are outside this snapshot. |
