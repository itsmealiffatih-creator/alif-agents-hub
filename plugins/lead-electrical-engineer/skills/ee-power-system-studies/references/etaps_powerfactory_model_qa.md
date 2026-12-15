# ETAP / DIgSILENT PowerFactory / PSCAD Model QA & Audit Checklist

Use this checklist when building models, reviewing subcontractor study reports, or preparing input data packages for commercial power system study tools.

---

## 1. Mandatory Input Data Package Before Modeling
1. **Utility Grid Infeed Letter**: Max & Min 3-phase and 1-phase fault levels ($S_{k,max}'', S_{k,min}'', I_{k3}'', I_{k1}'', X_1/R_1, Z_0/Z_1, X_0/R_0$) at PCC — current year AND 5–10 year horizon!
2. **Approved Key Single Line Diagram (SLD)** showing normal breaker states (`N/C` vs `N/O`), bus couplers, earthing connections, and interlocks.
3. **Transformer Datasheets**: Rated MVA (ONAN/ONAF), voltages, $u_k\%$ (at nominal, max, min taps!), $P_{cu}$ (to get $u_r\%$), vector group, $Z_0/Z_1$ (core-type vs shell-type vs tertiary delta!), OLTC tap range/step, NER ohms & time rating.
4. **Cable & OHL Data**: Type, size, parallel runs, route lengths, $R_1, X_1, C_1, R_0, X_0, C_0$, ampacity derated to actual site ambient/grouping/soil!
5. **Generators & Motors**: Rated MVA/kW, PF, efficiency, $X_d'', X_d', X_d, X_q'', X_2, X_0$, $T_{d0}'', T_{d0}'$, inertia $H$ (s), neutral earthing, AVR/Governor/PSS IEEE standard models (e.g., `ST1A/EXST1`, `GGOV1`, `PSS2B`), motor LRC, $X/R$, inertia ($GD^2/J$), and driven load torque-speed curve!
6. **Non-Linear / Inverter Loads**: Exact harmonic current spectrum (`h = 2..50`) from VSD/UPS/Inverter OEM, short-circuit contribution (IBR fault current limit typically `1.1–1.2 pu`!), and LVRT/FRT control model!
7. **Switchgear Ratings & Existing Relay Settings**: Rated $I_n, I_k, i_p, t_k$, DC time constant, CT/VT ratios, and existing upstream/downstream relay setting sheets (for protection coordination & arc flash!).

---

## 2. Top 10 Study Report Errors to Catch During Lead Engineer Review (`/review`)
1. **Missing or wrong transformer zero-sequence grounding / NER**: Modeling `Dyn11` without the `3 × R_NER` neutral path produces wildly wrong 1-phase earth fault currents (10× too high!).
2. **Using `N/C` on a Bus Tie Breaker that is actually `N/O` (or ignoring closed-transition parallel transfer!)**: Check BOTH normal N/O AND temporary parallel switching cases for short-circuit duty!
3. **Forgetting induction motor short-circuit contribution**: Large MV/LV motor groups contribute `4–6× FLC` subtransient current to initial peak $i_p$ and $I_k''$ (IEC 60909-0 Cl. 3.8)!
4. **Wrong cable resistance temperature**: Use `20°C` for **maximum** short-circuit (lowest $R$) and `90°C` / max operating temperature for **load flow, voltage drop, and minimum short-circuit**!
5. **Evaluating harmonics ONLY at full load & max grid**: Often the **worst resonance** occurs at **minimum grid fault level** with a capacitor step energized!
6. **Arc flash missing the 85% minimum arcing current case**: At 85% $I_{arc}$, an IDMT relay can drop off its instantaneous element (`50`) onto the slow curve (`51`), quadrupling incident energy!
7. **Arc flash clearing time capped blindly at 2.0 s** without verifying safe egress per IEEE 1584 Cl. 6.7!
8. **Load flow using nameplate motor kW instead of absorbed shaft power / operating duty factors**: Overstates demand and artificially collapses bus voltages.
9. **Transformer OLTC modeled on wrong winding side** or fixed at nominal tap during N-1 instead of evaluating actual tap range limits!
10. **Missing DC time constant ($\tau > 45\text{ ms}$) flag**: Switchgear passes symmetrical $I_k''$ check, yet standard 45 ms CB fails asymmetrical breaking duty near generators or EHV autotransformers!

---

## 3. ETAP Modeling Guide: `ZNyn11` Auxiliary / Earthing Transformer with NER / NGR

Standard ETAP 2-winding transformer libraries do not natively include the **`ZNyn11`** vector group. Use the verified **Composite Equivalent Model** below so Load Flow, 3-Phase SC, 1-Phase Earth Fault (SLG), Cable Sizing, Arc Flash, and `50/51/50N/51N/51G` Protection Coordination are mathematically exact.

### 3.1 Composite Topology (`Dyn11` + Independent Zig-Zag Transformer via Dummy Bus)

Place a **Dummy HV/MV Bus** *downstream* of the single physical HV CB, CT, and feeder cable, then connect **both** elements in parallel to that Dummy Bus:

```text
          [Main HV/MV Bus (e.g., 33 kV)]
                        |
               [HV CB + CT (50/51/51N)]
                        |
                [HV Feeder Cable]
                        |
               [Dummy Bus (33 kV)]
                 /             \
                /               \
   [Independent Zig-Zag (ZT)]  [2-Winding Xfmr: Dyn11]
   - HV Z0 = Z0_ZN (Ohm/ph)    - MVA/kVA (ONAN), HV/LV kV
   - Neutral -> HV/MV NGR      - Z1 = uk% (e.g., 4%), X/R
     (Type = Resistor, R_NGR)  - Zero Seq tab: LV Z0_LV
                               - LV Neutral -> Solid Earth
                                        |
                                [LV Bus (e.g., 0.4 kV)]
```

- **Why `Dyn11` + Independent Zig-Zag (`ZT`) works:**
  - `Dyn11` models **Load Flow, $Z_1/Z_2$, exact `+30°` (Clock 11) phase shift, and LV $Z_0$**, while its HV **Delta (`D`)** blocks HV zero-sequence current (`I0 = 0`) so there is **zero double-counting** with `ZT`.
  - Independent `ZT` models **100% of the HV/MV zero-sequence earthing path ($Z_{0,\text{ZN}} + 3 R_{\text{NGR}}$)** while carrying zero load current and zero positive-sequence fault current.
  - The **Dummy Bus** downstream of the HV CB/CT/cable ensures the single physical feeder cable and `50/51/50N/51N` relay see the **combined** load/LV-fault current + HV earth-fault neutral current.
- **What NOT to do:**
  - **Never substitute `YNyn0`** (wrong `0°` phase shift instead of `+30°`, and wrongly transfers $I_0$ across HV–LV).
  - **Never use `Dyn11` alone** for SLG / grounding / earth-fault protection studies when this transformer is the MV/HV earthing source.
  - **Limitation:** ETAP STAR **87T** differential cannot evaluate a split 2-element transformer; use DIgSILENT PowerFactory or manual/OEM calculations for native `ZNyn11` 87T verification.

### 3.2 How the NER / NGR Works Electrically (Critical Findings)

1. **Symmetrical Components & Rating Definition:**
   - For a bolted SLG fault: $I_1 = I_2 = I_0$ and total phase / neutral fault current $I_a = I_N = 3 I_0$.
   - The NER / NGR rating (e.g., **`1200 A, 10 s`**) is the **total neutral fault current ($I_N = 3 I_0$)** — **NOT** the individual sequence current $I_0$! At `1200 A` total fault current, each sequence current is $I_1 = I_2 = I_0 = 400\,\text{A}$ (or `~419–440 A` at IEC 60909 $c = 1.10$, giving $I_a \approx 1.25\text{–}1.32\,\text{kA}$).
2. **NGR Ohmic Resistance Formula:**
   $$R_{\text{NGR}} = \frac{V_{LL} / \sqrt{3}}{I_{\text{NGR}}}$$
   - Example (`33 kV`, `1200 A`): $V_{LN} = 19,052.6\,\text{V} \implies R_{\text{NGR}} = \mathbf{15.88\,\Omega}$, which acts as **$3 R_{\text{NGR}} = 47.63\,\Omega$** in the zero-sequence network.
   - **Unit Sanity Check:** Never confuse **Amps** vs **Ohms** (entering `1200 Ohm` instead of `1200 A` = `15.88 Ohm` at 33 kV reduces SLG current by **75×**, from `1200 A` down to `15.9 A` HRG!).
3. **Where the NGR Connects:**
   - Connect the HV/MV NGR **strictly on the independent Zig-Zag Grounding Transformer (`ZT`)** — **NEVER** on the `Dyn11` transformer (its HV side is Delta with no neutral, and its LV `yn` neutral keeps its own separate LV earthing, usually Solid).
4. **Upstream Zero-Sequence Isolation Rule (`U1` Power Grid Trap):**
   - A `ZNyn11 + NGR` only limits MV/HV SLG fault current when the MV/HV bus is fed via an **ungrounded / Delta-secondary source** (e.g., main transformer `YNd11`).
   - If a **solidly-earthed Wye utility grid (`U1`)** is connected directly to the same MV bus, its low inductive $Z_0$ **short-circuits the NGR** — producing high, purely inductive SLG fault current (`~ -86°`) with zero neutral shift (`Vb, Vc ≈ 110%`)!
   - If the real substation can operate both **grid-parallel** (solidly earthed utility) and **islanded / Delta-fed** (`ZT + NGR` only), run **both cases** (grid-parallel for max fault duty; `ZT + NGR` for minimum `51N/51G` relay sensitivity).
5. **Healthy-Phase Temporary Overvoltage (TOV) Design Check:**
   - Under an NGR-limited SLG fault (resistive $Z_0$ + inductive $Z_1/Z_2$), healthy phase-to-earth voltages shift asymmetrically up to **~165%–202%** of nominal $V_{LN}$ (e.g., `164.3%` and `201.7%` at $c = 1.10$). Confirm MV surge arresters ($U_r$/MCOV) and MV cables ($U_0/U$) are rated for a **non-effectively (impedance) earthed** system per IEC 60071-2.

### 3.3 How to Fill ETAP `Zigzag Grounding Transformer (ZT)` Data

> **Most Important Sections to Fill Correctly:** The **`Impedance`** section (`Ohm` & `X/R`) and the **`Grounding`** section (`Type = Resistor` & physical `Ohm`). Leaving `Impedance = 0` or `Grounding = Solid/Open` breaks the entire SLG model!

| ETAP `ZT` Section & Field | What to Enter | Key Rules & Pitfalls |
|---|---|---|
| **Bus Nominal `kV`** | Actual MV bus kV (e.g., **`33`**) | **Fix on the Dummy/Main Bus first** (do not leave ETAP's default `24 kV` if system is `33 kV`). |
| **Rating `kV`** | HV/MV rated voltage (e.g., **`33`**) | Must match Bus Nominal kV / winding rating. |
| **Rating `Continuous Amp`** | Vendor continuous neutral rating (A) | Typically `30–60 A` (`TBC` from datasheet); used for thermal rating checks. |
| **Rating `Fault Amp` / `Duration`** | NGR short-time rating (e.g., **`1200`** A, **`10`** s) | Ensure `51G` backup relay clears well inside `10 s` (typically `≤ 1.5–3 s`). |
| **Impedance `Ohm`** *(CRITICAL)* | Vendor **$Z_{0,\text{ZN}}$ ($\Omega$/phase)** — **must be `> 0`** | **Do NOT leave `0`** and **do NOT enter the aux transformer's `uk%` (e.g., `4%`) here** (`uk%` belongs in `Dyn11`). For LRG, $Z_{0,\text{ZN}}$ measurably lowers $I_{k1}''$ (if `TBC`, use conservative `5 Ω/ph` for max duty and verify vendor data for `51N/51G` pickup). |
| **Impedance `X/R`** *(CRITICAL)* | Vendor **$X_0/R_0$** (typically **`5–10`** for MV ONAN) | Replace ETAP's unrealistic default **`40`**. |
| **Grounding `Type`** *(CRITICAL)* | **`Resistor`** (change from default `Solid`) | Reveals the NGR `Ohm` input box. |
| **Grounding `Ohm`** *(CRITICAL)* | Physical **$R_{\text{NGR}}$ ($\Omega$)** (e.g., **`15.88`**) | **Enter physical $\Omega$ — NEVER pre-multiply by 3!** ETAP automatically applies `3 × R_NGR` in $Z_0$. |

**Companion `Dyn11` 2-Winding Transformer Inputs:** Rated kVA/MVA (ONAN), `HV / LV kV`, **`Z1 = uk%`** (e.g., `4%`), `X/R`, **Vector Group = `Dyn11`**, **LV Grounding = `Solid`** (or project LV earthing), and vendor **`Z0_LV`** in the `Zero Sequence` tab.

### 3.4 Mandatory 4-Test ETAP Verification Protocol (Pass/Fail Bench)

| Test | Fault / Study | Pass Criteria |
|---|---|---|
| **Test 1: MV Bus SLG** | Bolted SLG on Main/Dummy MV Bus (with upstream Delta/ungrounded $Z_0$) | • `Total`: $I_a = 3 I_0 \approx I_{\text{NGR}}$ (× `c = 1.1` if IEC max), resistive angle **`-5° to -20°`**, healthy voltages **`~165%–202%`**.<br>• `ZT -> Bus`: $I_a = I_b = I_c = I_0$ (equal in all 3 phases; $I_1 = I_2 = 0$; $I_N = 3 I_0$). *(If `ZT = 0.000 kA`, check `ZT` In-Service, `Ohm > 0`, `Grounding = Resistor`, and upstream $Z_0$ isolation!)*<br>• `Dyn11 HV`: **`I0 = 0.000 kA`** (no double-counting). |
| **Test 2: Load Flow** | Normal LV load | `ZT` draws **`0 kW / 0 kvar`**; LV bus voltage leads HV bus by **`+30.0°`** (Clock 11). |
| **Test 3: 3-Ph SC Toggle** | 3-Ph SC at HV & LV buses (`ZT` In-Service vs Out-of-Service) | $I_{k3}''$ identical (**`< 0.1%`** diff) — confirms `ZT` does not leak positive-sequence current. |
| **Test 4: LV Bus SLG** | Bolted SLG on LV Bus | `ZT` carries **`0.000 kA`** and HV bus **`I0 = 0.000 kA`** (confirms LV-to-HV zero-sequence decoupling). |
