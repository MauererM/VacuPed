# VacuPed

VacuPed is an experimental robotics engineering project exploring how modern AI agents can engineer an entire robot.

The idea is a quadruped with vacuum-cleaner feet that can roam the entire house, climb complex staircases and vacuum the floors autonomously. Twelve maxon HEJ 50 QDD actuators drive the legs. To clean a step, the robot would shift its weight onto three legs and sweep with the fourth.

**Created by AI agents.** The robot up to revision L and all electronics were made with Astra 6.3. The N3 mechanical redesign was made with Claude Opus 5.6.

There are still quite a few open questions, but the mechanical and electrical engineering is already impressive, from the detailed leg assemblies to a custom eight-layer PCB.

**Is it perfect?** No. Not yet.<br>
**Can you vibe-engineer this into production?** Yes.

[![Simulated VacuPed, revision N3, climbs a spiral staircase, stands up from its resting pose and trots across a flat floor.](media/VacuPed-N3.gif)](media/VacuPed-N3.mp4)

Revision N3 in simulation: stair climb at 4× speed, then standing up and trotting in real time. [Watch the MP4 · 20 seconds](media/VacuPed-N3.mp4) · [Earlier film, revision K and L](media/VacuPed.mp4)

## Engineering gallery

### Revision N3 proposal

| Complete robot | Body |
| :--- | :--- |
| [![Revision N3 standing, with flat vacuum feet and a teal sheet metal cover](media/n3-robot.jpg)](media/n3-robot.jpg) | [![Folded aluminium tray with four hip drives bolted to its end walls, the cover and vacuum box lifted off](media/n3-body.jpg)](media/n3-body.jpg) |
| **N3** · Flat plate thighs, folded hip brackets, flat vacuum feet | **Folded body** · One 2 mm sheet carries the hip drives directly |

### Reference design L

| Mechanical design | Electronics |
| :--- | :--- |
| [![VacuPed on a winding flight of stairs](media/stairs.jpg)](media/stairs.jpg) | [![Open body with the controller and computers above the battery](media/open.jpg)](media/open.jpg) |
| **Spiral ascent** · 190 mm rise, 19 steps per turn | **Inside the tub** · Compute and power above the battery |
| [![Exploded front leg showing the actuators, linkage and suction foot](media/exploded.jpg)](media/exploded.jpg) | [![E1G circuit board with its top-mounted components](media/controller.png)](media/controller.png) |
| **Front leg** · Remote knee linkage and articulated suction foot | **E1G controller** · Eight layers and 425 components |

## Project status

**Engineering preview. Fabrication, power-up and physical operation remain on hold.** All motion is simulated. Physical stair climbing and cleaning have yet to be demonstrated.

Revision L is the reference design. Revision N3 is a mechanical proposal that awaits the chief system architect's approval. It keeps the drives, battery and E1G controller of L.

| | Reference L | Proposal N3 |
| :--- | :--- | :--- |
| Mechanics | Printed tub, milled hip parts, articulated foot on a ball joint | Folded aluminium body, flat plate thighs, folded hip brackets, flat foot on pinned ankles |
| Installed estimate | **16.391 kg** | **15.994 kg**, against a relaxed 15–16 kg budget |
| Planning cost | **CHF 13,663** installed, **CHF 13,813** with external charger | Not requoted |
| Spiral ascent, simulated | [Ten rises](docs/trial.json) | [Ten rises](docs/trial-n3.json), needs sole grip of about 0.8 |
| Controller | E1G, 238 × 176 mm carrier for the Jetson Orin NX with a top-mounted Raspberry Pi 5 | Unchanged |

Both trials use perfect localization and a known staircase. Highest priorities are battery headroom, independent protection, passive parking and physical tests of the foot. See the [N3 design notes](docs/revision-n3.md).

## Explore the engineering

- **Revision N3** · [Design notes](docs/revision-n3.md) · [Assembly STEP](hardware/mechanical/revision-N3/VacuPed-N3-assembly.step) · [Drawings](hardware/mechanical/revision-N3/VacuPed-N3-drawings.pdf) · [CadQuery source](hardware/mechanical/revision-N3/source)
- **FreeCAD, revision L** · [Complete assembly](hardware/mechanical/Robot-L-Review.FCStd) · [Lid removed](hardware/mechanical/Robot-L-Open.FCStd)
- **KiCad** · [Editable project](hardware/controller/E1.kicad_pro) · [Schematic](hardware/controller/E1.kicad_sch) · [Board layout](hardware/controller/E1.kicad_pcb) · [Engineering review](docs/controller.md)
- **MuJoCo** · [Spiral stair simulation](simulation/climb.py) · [Reproduction and telemetry guide](docs/verification.md)
- **Mass and cost** · [Detailed ledger](budgets/ledger.csv) · [Budget assumptions](budgets/assumptions.json)

## Continue the project

Start with the [design intent and open questions](docs/design.md), [requirements](docs/requirements.yaml) and [decision log](docs/decisions.md). Follow the [contribution guide](CONTRIBUTING.md) or give your engineering agent the [project handoff](AGENTS.md). The chief system architect approves changes to the reference architecture.

## Licensing

The [license map](LICENSE.md) permits commercial proprietary modifications to original project work. [Supplier files and library data](THIRD_PARTY.md) have separate terms.
