# ELECTRICAL ENGINEERING CALCULATION SHEET

| Field | Value |
|---|---|
| **Document No.** | `{{PROJECT_CODE}}-E-CAL-{{NNN}}` |
| **Task ID** | `{{TASK_ID}}` |
| **Project Name** | `{{PROJECT_NAME}}` |
| **Client / End-User** | `{{CLIENT}}` |
| **Document Title** | `{{CALCULATION_TITLE}}` |
| **Revision** | `Rev {{X}}` — `{{IFR / IFA / IFC / Preliminary}}` |
| **Date** | `YYYY-MM-DD` |

---

## 1. Purpose & Scope
State clearly what this calculation determines, which equipment/circuits are covered, and what is explicitly **out of scope**.

## 2. Reference Documents & Standards
| Ref | Document / Standard No. | Title / Edition | Relevant Clause(s) |
|---|---|---|---|
| [1] | e.g., `IEC 60909-0:2016` | Short-circuit currents in three-phase a.c. systems | Cl. 4.3, 4.8 |
| [2] | `Project Data Sheet` | Active PDS for `{{PROJECT_CODE}}` | All |
| [3] | `Client Spec` | `{{Spec No. & Rev}}` | `{{Clauses}}` |

## 3. Input Data Table
| Parameter | Symbol | Value | Unit | Source (`Client Spec` / `PDS` / `Vendor` / `ASSUMPTION A-xx` / `TBC`) |
|---|---|---|---|---|
| `{{Param 1}}` | `$X_1$` | `{{Val}}` | `{{Unit}}` | `{{Source}}` |

## 4. Methodology & Formulas
Write every governing equation explicitly and define every symbol with its SI unit. Tag basis as `[Standard requirement]`, `[Industry practice]`, or `[Engineering judgement]`.

## 5. Step-by-Step Calculation
Show numbered intermediate steps with explicit numerical substitutions and SI units at every step. Confirm machine verification via Python script (`hv_calcs.py` / `mvlv_calcs.py` / `secondary_calcs.py`).

## 6. Results Table & Compliance Check
| Item | Calculated Value | Required / Allowable Limit | Safety Margin | Status |
|---|---|---|---|---|
| `{{Check 1}}` | `{{Calc}}` | `{{Limit}}` | `{{Margin}}` | **PASS** / **FAIL** |

## 7. Assumptions & Limitations
- **`A-001`**: `{{Assumption}}` — *Basis:* `{{Basis}}` — *Impact if wrong:* `{{Impact}}`
- **Software / Sign-off Limitation**: State explicitly which results require verification by specialized study software (ETAP / DIgSILENT PowerFactory / PSCAD / CDEGS / XGSLab / SKM) or OEM certified data and licensed PE sign-off.

## 8. Conclusion & Recommendations
- Clear engineering conclusion (compliant / non-compliant / actions required).
- ⚠️ **Safety & Site Constructability Checks** ("what could go wrong on site").
- Recommended next actions / RFIs to close any `TBC` or `Open` assumptions.

## 9. Revision Block
| Rev | Date | Description | Prepared By | Checked By | Approved By |
|---|---|---|---|---|---|
| `A` | `YYYY-MM-DD` | Issued for Review (IFR) | Ir. Lead EE (AI Draft) | `TBC (Licensed Eng.)` | `TBC` |
