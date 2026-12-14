# VacuPed

VacuPed is an experimental robotics engineering project exploring how modern AI agents can engineer an entire robot.

The idea is a quadruped with vacuum-cleaner feet that can roam the entire house, climb complex staircases and vacuum the floors autonomously. Twelve maxon HEJ 50 QDD actuators drive the legs. To clean a step, the robot would shift its weight onto three legs and sweep with the fourth.

**Everything so far has been created with Astra 6.3.**

There are still quite a few open questions, but the mechanical and electrical engineering is already impressive, from the detailed leg assemblies to a custom eight-layer PCB.

**Is it perfect?** No. Not yet.<br>
**Can you vibe-engineer this into production?** Yes.

[![VacuPed climbs a simulated spiral staircase, its open body reveals the electronics, and a front leg separates into its components.](media/VacuPed.gif)](media/VacuPed.mp4)

[Watch the full-quality film · 14 seconds · 720p MP4](media/VacuPed.mp4)

## Engineering gallery

| Mechanical design | Electronics |
| :--- | :--- |
| [![VacuPed on a winding flight of stairs](media/stairs.jpg)](media/stairs.jpg) | [![Open body with the controller and computers above the battery](media/open.jpg)](media/open.jpg) |
| **Spiral ascent** · 190 mm rise, 19 steps per turn | **Inside the tub** · Compute and power above the battery |
| [![Exploded front leg showing the actuators, linkage and suction foot](media/exploded.jpg)](media/exploded.jpg) | [![E1G circuit board with its top-mounted components](media/controller.png)](media/controller.png) |
| **Front leg** · Remote knee linkage and articulated suction foot | **E1G controller** · Eight layers and 425 components |

## Project status

**Engineering preview. Fabrication, power-up and physical operation remain on hold.** The climb is simulated. Physical stair climbing and cleaning have yet to be demonstrated. The film uses the earlier Revision K trajectory with Revision L packaging. The trial below uses the updated mass model.

| Baseline | Current finding |
| :--- | :--- |
| Mechanical L | Twelve proximal HEJ 50 drives, linkage knees, ducted front shanks and printed tub |
| Controller E1G | 238 × 176 mm carrier for the Jetson Orin NX, with a top-mounted Raspberry Pi 5 |
| Installed estimate | **16.391 kg**, 4.391 kg above the 12 kg upper target |
| Planning cost | **CHF 13,663** installed, **CHF 13,813** including external charger |
| Spiral ascent | [Ten simulated rises](docs/trial.json) with perfect localization and a known staircase |
| Highest priorities | Mass reduction, battery headroom, independent protection and installed clearances |

## Explore the engineering

- **FreeCAD** · [Complete assembly](hardware/mechanical/Robot-L-Review.FCStd) · [Lid removed](hardware/mechanical/Robot-L-Open.FCStd)
- **KiCad** · [Editable project](hardware/controller/E1.kicad_pro) · [Schematic](hardware/controller/E1.kicad_sch) · [Board layout](hardware/controller/E1.kicad_pcb) · [Engineering review](docs/controller.md)
- **MuJoCo** · [Spiral stair simulation](simulation/climb.py) · [Reproduction and telemetry guide](docs/verification.md)
- **Mass and cost** · [Detailed ledger](budgets/ledger.csv) · [Budget assumptions](budgets/assumptions.json)

## Continue the project

Start with the [design intent and open questions](docs/design.md), [requirements](docs/requirements.yaml) and [decision log](docs/decisions.md). Follow the [contribution guide](CONTRIBUTING.md) or give your engineering agent the [project handoff](AGENTS.md). The chief system architect approves changes to the reference architecture.

## Licensing

The [license map](LICENSE.md) permits commercial proprietary modifications to original project work. [Supplier files and library data](THIRD_PARTY.md) have separate terms.
