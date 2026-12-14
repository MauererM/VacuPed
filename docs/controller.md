# E1G | Compact integrated controller
14 December 2026 · Engineering review only · **Hold fabrication and power-up**



## What changed

The eight-layer controller is **238 × 176 mm**. Moving the four leg fuses into the gaps beside the edge connectors freed 30 mm of board length. Compared with E1F, area falls from 47,168 to 41,888 mm² (11.2%). The ten affected fuse reservations occupied 4,740 mm². Their eight replacements occupy 1,496 mm² (68.4% less). The reference designators of the two deleted branches stay retired. All 425 components remain on the upper face, with through-hole leads, copper and service markings underneath.

| Circuit | E1F | E1G proposal | Verification still required |
|---|---|---|---|
| F2–F5, one three-drive cable per leg | 20 A photovoltaic | 20 A fast axial each | Check 14.1 A combined continuous input limit per leg against installed temperature, uneven gait peaks, cable and connector limits and total clearing energy |
| F6, 12 V module input | 15 A photovoltaic | 12.5 A fast axial | The axial 15 A variant lacks the selected 5 kA DC listing. Confirm the lower value with Murata and check worst cold start |
| F7, 5 V module input | 10 A photovoltaic | 10 A fast axial | Validate input surge and module recommendation |
| F8, standby input | 2 A photovoltaic | 2 A fast axial | Verify cold plug, cable and converter failure |
| F9, precharge | 30 A | Removed | J19.1 and D10 cathode connect directly to PACK |
| F10, brake chopper | 30 A | Removed | J18.1 and D11 cathode connect directly to DRIVE |
| F11, vacuum | 6 A photovoltaic | 6.3 A fast axial | Verify startup, stall and wire protection with actual load |

The large parts on E1F were selected for their DC fault interruption ratings. The ampere marking and the maximum current a device can safely interrupt are separate specifications. The SETsafe SCF520P data, pages 1–2 list 5 kA at 250 VDC under CQC/TÜV for the axial ratings used here. Confirm exact ordering codes, markings, certification scope, DC time constant and availability. The layout assumes a soldered 5 × 20 mm body with 30.48 mm pitch, 3.4 mm pads and 1.4 mm finished holes. Verify lead forming, hole fill, vibration restraint and local heating with samples. Replacement requires desoldering.

The fault sensitivity table uses 54.6 V divided by total source resistance. At 15 mΩ it gives 3.64 kA. At 10 mΩ it gives 5.46 kA, **above the proposed parts' rating**. The crossover is 10.92 mΩ. This battery-only estimate excludes discharge from parallel capacitors, contributions from drives and arc behavior. Obtain minimum pack and harness impedance, prospective current at each fuse, available energy, DC clearing curves and coordination with F0 and the BMS. Typical melting I²t at ten times rated current cannot establish total clearing energy or life under repeated pulses.

F0 remains the separate 50 A Littelfuse 526 candidate close to the pack. F1 (charger), F12 (Pi) and F13–15 (isolated supplies) retain their small UMT-H parts. Check the charger current limit and failed-short D1 case before accepting F1's lower breaking capacity.

## Unfused branches

- **Precharge.** J19 takes battery power upstream of the switched drive shunt. With 0.99 Ω and 54.6 V across the resistor, the 25 ms screen gives 55.15 A and 75.28 J. A hard fault with a stuck switch could dissipate 3.01 kW initially. Verify an independent time or thermal disconnect, failed-switch detection, external lead short protection and qualified pulse energy. The main drive trip does not measure all precharge current.
- **Brake.** A shorted Q9 at full charge and 1.9 Ω can sustain 28.74 A and 1.57 kW, below F0's current rating. The external resistor assembly requires an independent DC-rated overtemperature disconnect and loss-of-braking detection. Prove that isolation leaves a safe path for regenerative energy. Neither branch has a series PCB fuse. The thermal provisions remain external requirements.
- **Main switch.** At 250 nH and 15 mΩ the fault model reaches 479 A after 2 µs from a 75.52 A trip, above the provisional 400 A single-device screen. Confirm real trip latency, hot SOA, voltage overshoot and load sharing. The regeneration model still permits 31.62 A into an accepting battery. Resolve BMS reverse-current limits. Use independent isolation and a restrained, current-limited bench setup for any later authorized hardware tests.

## Review of saved copper

The reference planes on L2 and L7 remain dedicated to ground. On L1 and L8 the lowest priority GND fills extend to 0.6 mm from the outline with a 0.45 mm zone gap. The power regions take priority. Isolated copper islands are removed. Measured filled polygons cover 20,407 mm² on top (48.7%) and 24,157 mm² underneath (57.7%). These numbers include same-net overlaps with existing conductors. Actual etchant consumption depends on the fabrication process. E1F had no outer GND zones.

- KiCad 10.0.8 found zero DRC findings, zero open pads and zero parity issues and zero ERC messages under the configured checks. Clearance to the locating holes of J1 was corrected by increasing the routing keepout. L5 uses 0.32 mm minimum zone width to remove a sliver. No new test exclusions were added. The reports list the checks omitted by the project.
- The 1.6 mm stack assumes eight 35 µm copper layers. All 20 differential pairs retain matched via counts and modeled length mismatch below 0.001 mm. Maximum distance from a signal via to the nearest ground via is 1.864 mm. Verify impedance and return paths using the fabricator's stack and the added coplanar copper.
- The trace spacing screen found PACK within 0.201 mm of BIAS_1 on top. This passes the 0.15 mm general geometry floor. Review working and transient voltages, contamination, pad and via clearances and creepage with the fabricator. The trace screen excludes pours, lands and vias.
- Sampled gross copper widths reach minima of 13.65 mm at BAT_IN, 22.08 mm on PACK, 5.67 mm along PRE_IN and 63.19 mm across the leg branches. These sums use four layers over defined cuts. They cannot establish pad necks, via capacity, plane continuity under load, current sharing or temperature rise. Verify the precharge corridor on L5, shunt pickups, D10 and D11 return loops, Q10 gate clamp placement, bottom lead clearance and hot 30 A continuous / 60 A pulse conditions.
- Polarity matches the library markings for J1 and J3–J6. All connector assignments and the pin ledger reflect the new resistor feeds. The FreeCAD fit check detected no interference with retained Revision K solids after replacing the electronics reservations. K remained unchanged. The minimum separation between placement boxes is 0.55 mm. Confirm revised M3 support positions, mating plug access, lead protrusions, insulation above the battery and airflow. The placement list contains 58 provisional HOLD reservations.
- Electrical regression includes 68 ngspice cases, 16,384 permit combinations, 33 transitions and 96 startup guard cases. Host tests cover 510 inhibit combinations. These are reduced models and logic tests. They do not exercise a physical pack, short-circuit clearing or resistor thermal shutdown.
