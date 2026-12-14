# VacuPed

A battery-powered quadruped that cleans stairs with its front feet. It walks to a cleaning position, shifts its weight onto three legs and sweeps with the fourth. Either front foot should work on flat floors and on winding stairs.

[![VacuPed on the spiral staircase](media/stairs.jpg)](media/VacuPed.mp4)

[Watch the 14-second concept film](media/VacuPed.mp4) · [Inspect the complete assembly](hardware/mechanical/Robot-L-Review.FCStd) · [Open the lid](hardware/mechanical/Robot-L-Open.FCStd) · [View the board](media/controller.png)

**Engineering preview. Hold fabrication, power-up and physical operation.** The film combines the earlier K trajectory with L packaging and a leg explosion. The updated mass trial is reported separately. No physical stair climb or cleaning performance has been demonstrated.

| Baseline | Current finding |
|---|---|
| Mechanical L | Twelve proximal HEJ 50 drives, linkage knees, ducted front shanks and printed tub |
| Controller E1G | [Editable KiCad project](hardware/controller/E1.kicad_pro), 238 × 176 mm, eight layers, 425 references |
| Installed estimate | **16.391 kg**, 4.391 kg above the 12 kg upper target |
| Planning cost | **CHF 13,663** installed, **CHF 13,813** including external charger |
| Spiral ascent | [Ten simulated rises](docs/trial.json) with perfect localization and a known staircase |
| Highest priorities | Mass reduction, battery headroom, independent protection and installed clearances |

## Start here

1. Read [design intent and open questions](docs/design.md), [requirements](docs/requirements.yaml) and the [decision log](docs/decisions.md).
2. Follow [reproduction instructions](docs/verification.md) to regenerate the ledger, CAD and MuJoCo model. Review the [board findings](docs/controller.md).
3. Consult [contribution rules](CONTRIBUTING.md) and [agent handoff](AGENTS.md). The chief system architect approves changes to the reference architecture.

The [license map](LICENSE.md) permits commercial proprietary modifications to original project work. [Supplier files and library data](THIRD_PARTY.md) have separate terms.
