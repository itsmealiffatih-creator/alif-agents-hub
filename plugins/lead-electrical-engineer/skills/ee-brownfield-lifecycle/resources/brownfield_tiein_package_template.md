# BROWNFIELD TIE-IN, CUT-OVER & BACK-OUT PACKAGE

| Field | Value |
|---|---|
| **Document No.** | `{{PROJECT_CODE}}-E-BRF-{{NNN}}` |
| **Task ID** | `{{TASK_ID}}` |
| **Facility / Substation** | `{{EXISTING_FACILITY_NAME}}` |
| **Outage Window** | `{{DATE / DURATION (hours)}}` |
| **Point of No Return (PONR)** | `{{T + X hours}}` |
| **Revision** | `Rev {{X}}` |

---

## 1. Scope of Tie-In & Modification
State exact tie-in boundary (primary busbar/bay/cable/GIS flange + secondary P&C/DC/SCADA interfaces) and operating status of adjacent live plant during work.

## 2. Site Survey & As-Built Verification Summary
| Existing Asset / Panel | As-Built Drawing Ref | Physical Survey Finding | Discrepancy Flagged? | Action Required |
|---|---|---|---|---|
| `e.g., Existing 150kV Busbar Prot Panel` | `DWG-OLD-001 Rev 2` | `Spare terminals X3:21-30 occupied by undocumented alarm wires` | **YES** | Add sub-terminal rail + redline DWG-OLD-001 |

## 3. Existing System Impact & Compatibility Assessment
- **Fault Level Re-Assessment**: Existing Ik rating vs. new post-tie-in Ik / ip / X/R (`PASS / MITIGATION REQUIRED`).
- **Existing DC / AC Aux Capacity**: Existing load + added load vs. battery autonomy & charger rating (`PASS / UPGRADE`).
- **Affected Existing Circuits Cross-Reference**:
  - [ ] `87B` Busbar Protection (zone CT ratios, spare inputs, outage protection cover)
  - [ ] `50BF` Breaker Failure & Intertripping
  - [ ] Bay & Station Interlocking (hardwired + GOOSE)
  - [ ] SCADA / HMI / SCD / Utility Telecontrol
  - [ ] Earthing Grid Extension & Bonding

## 4. Safety Controls: PTW, LOTO & SIMOPS
- ⚠️ **Isolation Boundary (LOTO Points)**: List exact upstream/downstream CBs, disconnectors, earthing switches, VT fuses/MCBs, DC MCBs, and CT shorting links to be locked, tagged, and proven dead (`Test-Before-Touch`)!
- ⚠️ **Adjacent Live Hazards**: Physical barriers, red danger tape/screens, minimum approach distance, arc-flash PPE category, gas testing (if O&G classified area), SIMOPS matrix with civil/mechanical/operations.

## 5. Pre-Outage Off-Line Preparation (Zero Plant Impact)
1. Install new equipment/panels, pre-pull and test all new cables (IR + continuity).
2. Complete off-line secondary injection, panel FAT/SAT, and pre-label all tie-in wire ferrules.
3. Verify all spare parts, gaskets, SF₆ gas, crimp lugs, test gear, and approved redline drawings on site.

## 6. Outage Cut-Over Step-by-Step Sequence
| Step | Time (`T+h`) | Activity | Responsible | Verification / Hold Point |
|---|---|---|---|---|
| `1` | `T+0.0` | Execute approved Switching Program, apply LOTO & portable earths, issue PTW | Operations / SAP | Prove dead; sign PTW |
| `2` | `T+1.0` | Mechanical/primary tie-in & secondary wiring modification per redlines | Contractor / Lead EE | Torque marks + point-to-point check |
| `3` | `T+X.0` | **HOLD POINT — Pre-Energization SAT**: IR, CT polarity/stability, trip test, interlocks | Commissioning Lead | All SAT sheets signed |
| `4` | `T+Y.0` | Remove test earths/CT shorts, clear PTW/LOTO, execute Re-Energization Switching Program | Operations | Phasing & on-load directional check! |

## 7. Back-Out / Rollback Plan (Mandatory!)
- **Trigger Criteria**: Define exact defect or schedule slip at **PONR (`T+X h`)** triggering abort.
- **Rollback Steps**: Exact sequence to disconnect new tie-in, restore original jumpers/CT links/settings, verify original protection stability, clear LOTO, and safely re-energize existing plant within the outage window.

## 8. Redline & As-Built Closeout
- List every legacy drawing requiring redline markup and formal As-Built reissue within `{{N}}` days of energization.
