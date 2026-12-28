# Design intent and next experiments

The spiral staircase sets the mechanical problem. The inner tread narrows around a 350 mm column. At a 1 m outer radius, each of 19 sectors rises 190 mm. Front and rear knees fold inward. Keeping the three drives close to the hip reduces moving mass at the knee, at the expense of a difficult collision envelope near the tub. HAA controls abduction, HFE drives thigh pitch and KFE drives the remote knee through a rigid linkage. Preserve external wiring and the drive output bearings. Check folded legs together.

Use local metal reinforcement for concentrated loads, simple replaceable joint hardware and printable ducts. The front sole must articulate under load and slide without changing shoes. A hose must never serve as the structural joint. The stationary support triangle and vacuum drag matter as much as reach. Test on hard floor and low-pile carpet.

The proposed compute split puts policy inference, vision, mapping and planning on Jetson Orin NX 16 GB. The Pi 5 is the dedicated EtherCAT master with a separate compute link. STM32G474 supervises power, sensing and auxiliaries. The stop removes drive supply while retaining compute. Charging must inhibit both drive paths and vacuum independently of firmware. Loss of torque can cause collapse. See [controller review](controller.md).

## Installed estimate

| Group | kg | CHF |
|---|---:|---:|
| 12 drives | 6.360 | 6000 |
| Candidate 13S pack | 2.180 | 560 |
| Structural parts, services and remaining allowances | 6.463 | 4160 |
| E1G including computers, substrate, copper and solder | 0.906 | 2823.04 |
| Unplaced resistors, thermal hardware, fan and network lead | 0.482 | 120 |

The [ledger](../budgets/ledger.csv) replaces 905 g of legacy compute, power and IMU allowances. It adds about 483 g net to K. Component masses use package estimates and indicative placement centers. Unplaced rows affect inertia provisionally. PCB copper fill, printed densities, wiring, cooling and reserves need reconciliation with finished parts. Prices are planning estimates, excluding labor, tooling, shipping, tax and spares. The CHF 150 external charger adds no robot mass. The actuator amount is a budgeting assumption, with no supplier quote attached.

[Inputs](../budgets/assumptions.json) yield 468 Wh × 0.80 × 0.90 = 336.96 Wh usable. A 287.08 W assumed average gives about 70 minutes. The drive allowance is 150 W and suction averages 50 W. Measure the mission before claiming one hour. At 39 V, a 60 A drive pulse coinciding with full suction and auxiliaries implies 64.8 A total against a provisional 60 A pack rating. This is a stress case. Resolve trip curves, pulse duration, regeneration and source fuse coordination before choosing a pack.

## Open work in priority order

| IDs | Next evidence | Current disposition |
|---|---|---|
| SYS-01, SYS-03 | Weigh assemblies, review 4.39 kg reduction options and fatigue tests for joints, printed ducts and bearing loads | Mass target missed. Drives plus battery leave 3.46 kg for everything else at 12 kg |
| PWR-01–06, SYS-02 | Establish pack fault current, protection coordination, resistor thermal cutoff under MCU failure, real harness and cooler fit, SI and temperature rise | Fabrication hold. J18/J19 unfused. Review 58 HOLD placements |
| LOC-01–02 | Replay both directions and straight stairs, check KFE/tub distance, cables, deep folding and passive stop stability through power loss | Ascent regression only. Historical parking pose excluded |
| CLN-01–03 | Verify three-foot stability, floor contact, duct area, leakage, seal torque and tipping during a sweep on either side | Open |
| CTL-01, COM-01, NAV-01–02 | Benchmark 400 Hz loops with Wi-Fi traffic, EtherCAT jitter, learned policy and estimator against simulated truth | Current climb uses perfect pose and prescribed gait |
| VIS-01–04 | Test 2 mm targets, rolling versus global exposure, LED and real 30 fps models | Open |

### Effect of the revision N3 proposal

[Revision N3](revision-n3.md) changes the mechanics only. It closes none of the rows above.

| IDs | Change in N3 | Still open |
|---|---|---|
| SYS-01, SYS-03 | 15.994 kg estimate. Strength at a 100 mm drop and fatigue over 5.6 million cycles checked by analysis | Weighing, fatigue tests, fatigue at the body's drive holes |
| LOC-01 | Ten rises repeated with new geometry and mass | Needs sole grip of about 0.8 and stiffer tracking. Descent, straight stairs |
| LOC-02 | Lowering, rest and standing up simulated on knee pads | HAA drives must hold. Passive parking not met |
| CLN-01–03 | Flat sole, 3.1 cm² minimum passage | Carpet, leakage, bellows life, three-foot sweep |
| VIS-01–04 | Tilting pods front and rear | Camera selection and all optical tests |

Start with measured mass and a protection review. Present architecture tradeoffs for approval before changing baseline geometry.
