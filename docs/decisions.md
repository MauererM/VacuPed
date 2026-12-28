# Robot decision log

Concise backfill from the architect's design conversation through 2026-12-13. See requirements and open work. Record subsequent changes with date, source, affected IDs and supersession. Only the chief system architect approves product choices.

## Architect direction

- D01 · SYS-01 — Compact inward-folding legs, proximal HAA/HFE/KFE, remote linkage knee. No belts, chains, pulleys or knee motor. HAA front flange, integrated HEJ output bearings, external wiring.
- D02 · LOC-02 — Printed tub with local metal reinforcement allowed. Fixed battery inside, vacuum above and LiDAR above vacuum. Passive pads and stops on leg structure supersede parking struts.
- D03 · CLN-02/03 — One-piece polymer shank, removable pins, washers and bushings permitted. Sealed printed articulation or structural joint around an unloaded hose supersedes hose-only flexure and exposed springs. Nominal sole 110 × 60 mm, enlarge if needed. Rubber rear balls.
- D04 · SYS-01 — Fixed gland through body with detachable internal connections supersedes body M8 proposal. External harness to HFE then KFE, two HFE glands.
- D05 · LOC-01 — Permit 3 mm under front vacuum plenums on their own supporting tread at touchdown or stance. Keep 5 mm to adjacent edges and for remaining non-contact geometry. Pause gait search. Use existing poses for clip review and label unverified transitions.
- D06 · Review — Slight gloss black HEJs, distinct dark greys for shanks and feet, contrasting anodized aluminium links and thighs. Retain lit stair renders and exploded leg views for design reviews.
- D07 · 2026-12-13 · VIS-01–03 — Front 2 mm at 20–40 cm supersedes preliminary 3–5 mm assumption. Rear navigation and obstacle detection only. Budget both cameras and computer without CAD edits. Keep concise requirements, decisions and open questions.

- D08 · Architect, 2026-12-13 — 400 Hz neural policy and estimator, 30 fps vision, Wi-Fi, retained STL-27L, external charging and onboard BMS. HEJs cost CHF 500 each. Budget front LED without CAD integration.

## Engineering proposals only

- P01 · 2026-12-13 — Compute and vision allowance supersedes symmetric camera budget. No purchase, mounting geometry or control architecture approved.
- P02 · Revision G — Mechanical baseline for comparison. Keep cross-roller static factor ≥3 and flag below 5. Architect permits excursions above 11 Nm for up to 30 seconds as a design assumption pending drive and thermal checks.
- P03 · Supersede P01 compute selection with dedicated Pi 5 master and Jetson Orin NX 16 GB. Retain global-shutter allowances during comparative testing. See budget.
- P04 · 2026-12-14 · Revision H uses provisional installed envelopes wherever a carrier, cooler, power board or mount lacks a selected SKU, per architect direction. The front LED remains a budget-only mass. Use the H CAD-derived ledger for the MuJoCo bring-up baseline. Preserve Revision G as the mechanical comparison.
- D09 · 2026-12-14 · Architect permits modest excursions above 11 Nm up to 60 s for the stair trial, superseding the previous 30 s simulation assumption. The 13 Nm screening cap is an engineering assumption. Preserve the separate KFE socket torque envelope. See continuous trial.
- Battery study, 2026-12-14 — Architect requests centered 12S–14S off-the-shelf lithium pack with integral BMS, 1.5× peak margin, Swiss cost basis. Taller tub allowed for cost. Use simple full-cycle waveforms, 1.5 m/s for peak testing only. 60 A 13S2P candidate pending validation.
- Revision I — Keep the existing lateral offsets. The 118.364 s swing also intersects the HAA housing, so tub-only relief cannot work. Two vertical carrier options are for architect review. Neither is a released baseline.
- Revision J — Architect rejected the extended drop. Restore H leg geometry and try an outboard KFE with both housing faces supported by a fork. CAD and clearance review pending approval of width, mass and rear mounting.
- Revision K — Architect requested minimum width and bottom battery. Review and ten-step trial use a 50 mm inward shift and 412 mm tub. Previous parking pose is excluded. Mass, flexible routes and structural qualification remain open.
- E1 electrical · 2026-12-14 · Architect permits an emergency brake chopper and external resistor. Use STM32 supervision and hardwired inhibits. Carrier feasibility preserves mechanical K. Open items include BMS charge/load behavior, actual trip curve, idle current, emergency regeneration, connector ratings, cooling and layer count. No procurement or fabrication approval.
- E1 update · 2026-12-14 · Adopt top-side Jetson and major parts, small SMD only below. Replace vacuum relay with a high-side FET pair and illumination module with a custom buck. Cooling and switch qualification remain open. No K changes.
- E1 Pi placement · 2026-12-14 · Study the standard Pi 5 above the carrier on four removable standoffs. The old extraction notch is filled. Fit and service checks remain provisional pending physical cooler and harness checks.
- E1A · 2026-12-14 · First integrated KiCad design uses four layers for the connectivity trial. Keep K unchanged. Review high-speed routes, safety, power, pin maps and manufacturability before any order.
- E1D · Architect confirmed startup below 3 W per HEJ excluding inrush, paired power leads, switched power FETs, single-event brake resistor, fused Pi header power, STM32 IMU acquisition and independent battery measurement. Keep BMS telemetry reserved. Review records the provisional parts and open gates.
- E1E · 2026-12-14 · Architect allows assumed short-duration charging pending confirmation. Retain full rejection and mid-event BMS opening as required checks. A 5 A, 100 ms working case is an engineering assumption only. Layout review and test gates supersede the E1D start sequence. Hold final copper pending protection and interface closure. Preserve K.
- E1F · 2026-12-14 · Controller layout review. Proposed eight layers at 268 × 176 mm after 67 open connections in the four-layer trial. Top-mounted compute and passives, two ground references and separate shunt sense traces. K remains unchanged. Hold fabrication pending short-circuit interruption, dump thermal protection, charge return, SI, ampacity, land and connector checks. Chief architect retains acceptance.
- E1G · 2026-12-14 · Compact controller. Architect requested deletion of both precharge and brake branch fuses and ground pours on both outer layers. J19 now connects directly to PACK and J18 to DRIVE. Retain source fuse F0. The 238 × 176 mm study uses provisional fast axial 5 × 20 mm parts on eight branches. Open items include pack fault current, cable and converter coordination, resistor shutdown independent of firmware, actual PCB clearance and thermal validation. Keep K unchanged. Fabrication and power-up remain on hold.

## Current handoff · 2026-12-14

- D10 · SYS-01 / PWR-02. Preserve K as history. Integrate E1G in L. The two exact FreeCAD views are reference geometry. The regenerated ledger supersedes earlier electronics allowances for calculations. Unplaced components remain estimates.
- D11 · VIS-01 / VIS-02. Global shutter was reconsidered. Retain the existing budget assumption until exposure, motion blur, LED flicker and a rolling-shutter comparison are reviewed. The LED remains a mass allowance only.
- D12 · LOC-01. Retain the known-map ascent as a regression. The 28 Nm experimental ceiling is for simulation sensitivity only. Earlier clips and the 13 Nm screen do not establish a thermal operating envelope.
- D13 · Distribution. Architect authorized redistribution of the maxon STEP and exact assemblies, and CHF 500 per drive as a planning figure. Only these exceptions apply to supplier material in this release. Private review precedes publication.

## Revision N3 proposal · 2026-12-28

Directions given in the N3 design conversation. The chief system architect confirms them by merging. Until then L remains the reference.

- D14 · SYS-01. Mass budget relaxed from 10–12 kg to 15–16 kg for N3, with lightweight design still the aim. Requirement SYS-01 keeps its original text until this is confirmed.
- D15 · SYS-01. A 100 mm drop is the design load case. HEJ 50 housings may carry load between both faces.
- D16 · CLN-02. The foot must work on carpet and have a flat underside. The bellows is glued at both ends and carries no load. Supersedes the ball joint of L.
- D17 · LOC-02. The main body is one bent sheet of aluminium. HAA drives bolt directly to it, with no internal reinforcement. Supersedes the printed tub of D02.
- P05 · SYS-01. Proposed: flat laser or waterjet cut thigh plates, folded hip bracket with a flat doubler, one-piece printed front shank with a single open duct.
- P06 · LOC-02. Proposed: knee pads for the resting pose. The four HAA drives still have to hold, so passive parking with all drives off is not met.
- P07 · VIS-01, VIS-02. Proposed: one tilting camera pod design for front and rear. The camera itself is a placeholder of about 38 × 38 mm. No product is selected.
