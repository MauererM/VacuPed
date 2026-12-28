# Revision N3 mechanical proposal

2026-12-28. Proposal for the chief system architect. Nothing here has been built or tested. Fabrication and power-up stay on hold. Revision L remains the reference until this is approved. Controller, battery and drives are unchanged.

N3 was designed with Claude Opus 5.6. All results are simulations or calculations by the same agent. Have a qualified engineer check them before any part is made.

## Result

- Estimated mass 15.994 kg, against 16.391 kg for L and a relaxed budget of 15–16 kg. No reserve is left.
- Ten simulated rises: 1.900 m, no contact except the feet above the reporting filter, peak torque 19.5 Nm of 28 Nm, no samples at a limit. The climb needs stiffer tracking than L and a sole grip of about 0.8. It failed at 0.5 to 0.7.
- Not met: passive parking with all drives off (LOC-02).

## Design

| Area | N3 | Replaces |
|---|---|---|
| Body | One bent 5083-H32 sheet, 2 mm, 717 g. HAA drives bolt to its end walls. No internal reinforcement. A 0.8 mm cover closes it with 26 load-carrying screws | Printed tub with metal inserts |
| Hip | Bracket folded from one 5 mm 6082-T6 blank, plus a flat 4 mm 7075-T6 doubler | Milled bracket |
| Thigh | Two flat 7075-T6 plates, 6 and 5 mm, and a turned spacer | Milled thigh and fork |
| Front shank | One PA12 print, 189 g, one duct open at both ends. Hose outlet about 45 mm below the knee | Ducted shank of L |
| Foot | Flat 3 mm polyurethane sole, 110 × 72 mm. Metal ring with four pins carries the load | Ball joint in a printed cup |
| Bellows | 20 mm bore, glued 8 mm deep at both ends. Carries air only | Sealed ball joint |
| Rest | Knee pads hold the folded knees and the hose off the floor. Body height about 206 mm | Smaller stops of L |
| Cameras | One tilting pod design, front 36° and rear 16° down | Allowances only |

## Strength at a 100 mm drop

Peak and (99.8th percentile) in MPa. Loads come from MuJoCo landings and the ten-rise climb, taken at 15.79 kg. The stress solvers were written for this project and have not been checked against a commercial code. The scripts are not part of this repository.

| Part | 100 mm drop | Limit used |
|---|---:|---|
| Inner thigh plate | 296 (244) | 335 |
| Outer thigh plate | 259 (192) | 335 |
| Hip spacer | 251 (134) | 335 |
| Hip bracket | **256** (173) | 250 yield, exceeded at one spot |
| Hip doubler | 250 (197) | 335 |
| Ankle ring | 305 (179) | 335 |
| Front shank | **32 (26)** | target 24, strength 48 |
| Rear shank | **29** (22) | target 24, strength 48 |
| Foot body | **34** (19) | target 24, strength 48 |
| Body end wall | 173 (143) | 215 yield |

Bold values exceed the limit or target used. Lowest calculated fatigue margins over 5.6 million cycles: hip bracket 1.8, inner plate 2.3, front shank 2.7, doubler 2.8, spacer 3.1, rear shank 4.2, outer plate 4.6. Body bolt holes, screws, landings and the bellows are not covered.

## Assumptions

- 100 mm drop as the design case. HEJ 50 housings may carry load between both faces.
- 1560 h of walking at 1 Hz (SYS-03).
- M4 screws reach 6 mm into the HAA drives. Check this against the maxon drawing.
- Bend radius 4 mm and K factor 0.44 for the body blank. The shop must confirm both.
- The camera is a placeholder of about 38 × 38 mm with a 30 g allowance.

## Open

1. Parking with drives off. The HAA drives must hold about 1 to 5 Nm, otherwise the robot leans over sideways.
2. Tests on low-pile carpet and stair surfaces, including grip.
3. Bellows life at 35 to 58° of bend.
4. Fatigue at the body's drive holes.
5. Left and right HFE drives touch at about 18 to 20° of inward hip roll. This needs a software limit.
6. HFE drives reach about 85% of nominal torque (rms) in the climb.
7. Costs are not requoted. The ledger the tools produce for N3 uses fallback prices.
