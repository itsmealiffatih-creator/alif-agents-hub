#!/usr/bin/env python3
"""
Primary EHV/HV Substation & Power Plant Engineering Calculation Engine (Ir. Lead EE).

Verified against IEC 60071-1/-2, IEC 60815, IEC 60099-4/-5, IEC 60909-0, IEC 60865-1,
IEC 60076, IEEE 80-2013, IEEE 998, and IEC 62305-3.
Pure Python standard library (zero external packages required).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from typing import Any

SQRT2 = math.sqrt(2.0)
SQRT3 = math.sqrt(3.0)
MU0_OVER_2PI = 2.0e-7  # N / A^2


def _configure_stdio() -> None:
    for s in (sys.stdin, sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass


def _print_result(data: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return
    print(f"## {data['title']}")
    print(f"**Standards:** {', '.join(data['standards'])}\n")
    print("### Key Inputs")
    print("| Parameter | Value | Unit |")
    print("|---|---|---|")
    for k, (v, u) in data["inputs"].items():
        print(f"| {k} | {v} | {u} |")
    print("\n### Results & Compliance")
    print("| Item | Calculated | Limit / Basis | Status |")
    print("|---|---|---|---|")
    for row in data["results"]:
        print(f"| {row['item']} | {row['value']} | {row['limit']} | {row['status']} |")
    if data.get("notes"):
        print("\n### Engineering Notes & Warnings")
        for n in data["notes"]:
            print(f"- {n}")


# --- 1. Insulation Coordination, Altitude, Creepage & Surge Arrester ----------

POLLUTION_CLASSES = {
    # Legacy IEC 60815:1986 ph-ph (mm/kV) and Unified IEC TS 60815-1:2008 RUSCD ph-e (mm/kV)
    "very_light": ("Class a (Very Light)", 12.7, 22.0),
    "light": ("Class b / I (Light)", 16.0, 27.8),
    "medium": ("Class c / II (Medium)", 20.0, 34.7),
    "heavy": ("Class d / III (Heavy)", 25.0, 43.3),
    "very_heavy": ("Class e / IV (Very Heavy)", 31.0, 53.7),
}


def _siwv_altitude_exponent_m(ucw_kv: float) -> float:
    """Approximate IEC 60071-2 Fig. 9 phase-to-earth exponent m for switching impulse."""
    if ucw_kv <= 400.0:
        return 1.0
    if ucw_kv >= 1500.0:
        return 0.5
    # Smooth linear interpolation across 400..1500 kV (conservative approximation)
    return 1.0 - 0.5 * ((ucw_kv - 400.0) / (1500.0 - 400.0))


def calc_insulation(args: argparse.Namespace) -> dict[str, Any]:
    um = args.um_kv
    bil = args.bil_kv
    sil = args.sil_kv
    alt = args.altitude_m
    poll_key = args.pollution.lower()
    poll_name, scd_ph_ph, uscd_ph_e = POLLUTION_CLASSES[poll_key]

    # Altitude correction (IEC 60071-2 Clause 4.2.2)
    if alt > 1000.0:
        ka_li = math.exp((alt - 1000.0) / 8150.0)
        m_si = _siwv_altitude_exponent_m(sil) if sil > 0 else 1.0
        ka_si = math.exp(m_si * (alt - 1000.0) / 8150.0)
    else:
        ka_li = 1.0
        m_si = 1.0
        ka_si = 1.0

    bil_req_sl = bil * ka_li
    sil_req_sl = sil * ka_si if sil > 0 else 0.0

    # Creepage distance (IEC 60815-1/-2)
    diam = args.insulator_diam_mm
    if diam <= 300.0:
        kd = 1.0
    elif diam <= 500.0:
        kd = 1.1
    else:
        kd = 1.2
    creepage_mm = (um / SQRT3) * uscd_ph_e * kd

    # Surge arrester sizing (IEC 60099-4 / -5)
    v_ph_e = um / SQRT3
    if args.earthing == "solid":
        uc_min = 1.05 * v_ph_e
        ke_default = 1.40
    else:
        uc_min = 1.05 * um  # Non-effectively earthed: continuous line-to-line capability
        ke_default = SQRT3

    ke = args.tov_factor if args.tov_factor > 0 else ke_default
    u_tov = ke * v_ph_e
    ur_from_uc = uc_min / 0.80  # Typical Uc / Ur = 0.80 (verify vendor catalogue)
    ur_from_tov = u_tov / args.ktov  # Typical k_TOV (e.g. 1.10 for 1-10 s; verify vendor TOV curve)
    ur_min = max(ur_from_uc, ur_from_tov)

    # Round Ur up to standard IEC 60099-4 3 kV / 6 kV step
    step = 6.0 if um >= 245.0 else 3.0
    ur_suggested = math.ceil(ur_min / step) * step

    results = [
        {
            "item": "Altitude Correction Factor Ka (LIWV / PFWV)",
            "value": f"{ka_li:.4f}",
            "limit": "1.000 if H <= 1000 m (IEC 60071-2 Cl. 4.2.2)",
            "status": "INFO",
        },
        {
            "item": "Sea-Level Equivalent Required BIL (external)",
            "value": f"{bil_req_sl:.1f} kVp",
            "limit": f"Specified site BIL = {bil:.1f} kVp",
            "status": "CHECK NEXT STD BIL" if alt > 1000 else "PASS",
        },
        {
            "item": "Minimum Nominal Creepage Distance",
            "value": f"{creepage_mm:.0f} mm",
            "limit": f"{poll_name}: {scd_ph_ph} mm/kV (ph-ph) / {uscd_ph_e} mm/kV (USCD), kd={kd}",
            "status": "INFO",
        },
        {
            "item": "Minimum Surge Arrester MCOV (Uc)",
            "value": f"{uc_min:.2f} kV rms",
            "limit": f"Earthing={args.earthing}, Um/sqrt(3)={v_ph_e:.2f} kV",
            "status": "INFO",
        },
        {
            "item": "System TOV (Utov)",
            "value": f"{u_tov:.2f} kV rms",
            "limit": f"Earth fault factor ke = {ke:.2f}",
            "status": "INFO",
        },
        {
            "item": "Minimum Surge Arrester Rated Voltage (Ur)",
            "value": f"{ur_min:.2f} kV rms (Suggest >= {ur_suggested:.0f} kV)",
            "limit": f"max(Uc/0.80={ur_from_uc:.1f}, Utov/kTOV={ur_from_tov:.1f}; kTOV={args.ktov})",
            "status": "INFO",
        },
    ]

    if sil > 0:
        results.insert(
            2,
            {
                "item": f"Sea-Level Equivalent Required SIL (m={m_si:.2f})",
                "value": f"{sil_req_sl:.1f} kVp",
                "limit": f"Specified site SIWV = {sil:.1f} kVp",
                "status": "CHECK NEXT STD SIL" if alt > 1000 else "PASS",
            },
        )

    if args.upl_kv > 0:
        pm_li = ((bil / args.upl_kv) - 1.0) * 100.0
        l_max = (args.wave_velocity * (bil - args.upl_kv)) / (2.0 * args.steepness_kv_us)
        results.append(
            {
                "item": "Lightning Protective Margin (BIL / Upl - 1)",
                "value": f"{pm_li:.1f} %",
                "limit": ">= 20.0 % (IEEE C62.22 / IEC 60071-2 Ks=1.15 internal)",
                "status": "PASS" if pm_li >= 20.0 else "FAIL",
            }
        )
        results.append(
            {
                "item": "Estimated Max Arrester Protective Distance (Lmax)",
                "value": f"{l_max:.1f} m",
                "limit": f"v={args.wave_velocity} m/us, S={args.steepness_kv_us} kV/us",
                "status": "INFO",
            }
        )

    notes = [
        "[Standard requirement] Verify final arrester Uc, Ur, TOV duration curve, and energy class (IEC 60099-4 Ed3: SH/SM/SL) against OEM datasheet.",
        "[Engineering judgement] Protective distance Lmax is a first-order traveling wave screening estimate; confirm with EMTP/PSCAD for EHV transformers and GIS cable entries.",
    ]
    if alt > 1000.0:
        notes.append(
            f"[Standard requirement] Site altitude ({alt:.0f} m) > 1000 m ASL: external air insulation & bushings must be derated by Ka={ka_li:.3f} (internal oil/SF6 insulation is unaffected by altitude)."
        )

    return {
        "title": "Insulation Coordination, Creepage & Surge Arrester Sizing",
        "standards": ["IEC 60071-1/-2", "IEC TS 60815-1/-2", "IEC 60099-4/-5"],
        "inputs": {
            "Highest System Voltage (Um)": (f"{um:.1f}", "kV rms"),
            "Lightning Impulse Withstand (BIL / LIWV)": (f"{bil:.1f}", "kVp"),
            "Switching Impulse Withstand (SIL / SIWV)": (f"{sil:.1f}" if sil > 0 else "N/A", "kVp"),
            "Site Altitude (H)": (f"{alt:.0f}", "m ASL"),
            "Pollution Class": (poll_name, "IEC 60815"),
            "Insulator Average Diameter (Da)": (f"{diam:.0f}", "mm"),
            "System Earthing": (args.earthing, "-"),
            "Arrester Upl (if given)": (f"{args.upl_kv:.1f}" if args.upl_kv > 0 else "TBC", "kVp"),
        },
        "results": results,
        "notes": notes,
    }


# --- 2. Short-Circuit Duty & Rigid Busbar Forces (IEC 60909 / IEC 60865) ------

MAT_K_VALUES = {
    "cu_bare_300c": ("Bare Copper (40->300 C)", 159.0),
    "cu_xlpe_250c": ("Copper XLPE (90->250 C)", 143.0),
    "al_bare_200c": ("Bare Aluminum / ACSR (40->200 C)", 94.0),
    "al_xlpe_250c": ("Aluminum XLPE (90->250 C)", 94.0),
    "steel_300c": ("Galvanized Steel (40->300 C)", 52.0),
}


def calc_short_circuit(args: argparse.Namespace) -> dict[str, Any]:
    ik = args.ik_ka
    xr = args.xr
    freq = args.freq
    tk = args.tk_s

    rx = 1.0 / xr
    kappa = 1.02 + 0.98 * math.exp(-3.0 * rx)
    ip = kappa * SQRT2 * ik
    tau_ms = (xr / (2.0 * math.pi * freq)) * 1000.0

    # IEC 60909-0 Clause 4.8.1 thermal factor m (far-from-generator n = 1.0 unless overridden)
    if kappa > 1.021 and tk > 0:
        ln_k = math.log(kappa - 1.0)
        denom = 2.0 * freq * tk * ln_k
        exp_term = math.exp(max(-700.0, 4.0 * freq * tk * ln_k))
        m_factor = (exp_term - 1.0) / denom
    else:
        m_factor = 0.0
    n_factor = args.n_factor
    ith = ik * math.sqrt(m_factor + n_factor)

    mat_label, k_mat = MAT_K_VALUES[args.material]
    s_min_mm2 = (ith * 1000.0 * math.sqrt(tk)) / k_mat

    dc_std_ms = 45.0
    dc_ok = tau_ms <= dc_std_ms

    results = [
        {
            "item": "Peak Factor (kappa) [IEC 60909-0 Eq. 55]",
            "value": f"{kappa:.4f}",
            "limit": "1.02 <= kappa <= 2.00",
            "status": "INFO",
        },
        {
            "item": "Peak Short-Circuit Current (ip)",
            "value": f"{ip:.2f} kAp",
            "limit": f"Ratio ip/Ik'' = {ip / ik:.2f} (IEC std 2.50 @ 50Hz / 2.60 @ 60Hz)",
            "status": "PASS" if (ip / ik) <= (2.50 if freq == 50 else 2.60) else "CHECK SPECIAL CB",
        },
        {
            "item": "DC Decay Time Constant (tau = X/(wR))",
            "value": f"{tau_ms:.2f} ms",
            "limit": f"<= {dc_std_ms:.0f} ms standard CB (IEC 62271-100)",
            "status": "PASS" if dc_ok else "WARN: SPECIAL DC TIME CONSTANT",
        },
        {
            "item": "IEC 60909-0 Thermal Factors (m, n)",
            "value": f"m = {m_factor:.4f}, n = {n_factor:.2f}",
            "limit": f"Duration Tk = {tk:.2f} s",
            "status": "INFO",
        },
        {
            "item": "Thermal Equivalent Short-Circuit Current (Ith)",
            "value": f"{ith:.2f} kA rms",
            "limit": f"Ith = Ik'' * sqrt(m + n)",
            "status": "INFO",
        },
        {
            "item": f"Min Adiabatic Conductor Section ({mat_label})",
            "value": f"{s_min_mm2:.1f} mm2",
            "limit": f"k = {k_mat:.0f} A*s^0.5/mm2",
            "status": "INFO",
        },
    ]

    notes = []
    if not dc_ok:
        notes.append(
            f"⚠️ [Standard requirement] DC time constant ({tau_ms:.1f} ms) exceeds standard 45 ms per IEC 62271-100. "
            "Specify CB rated for 60 ms / 75 ms / 120 ms (or GCB per IEC/IEEE 62271-37-013) and check asymmetrical breaking capability!"
        )

    # Optional rigid tubular busbar check (IEC 60865-1)
    if args.bus_span_m > 0 and args.phase_spacing_m > 0:
        l_span = args.bus_span_m
        a_m = args.phase_spacing_m
        ip_a = ip * 1000.0
        # 3-phase coplanar peak force (IEC 60865-1 Eq. 7)
        fm_n = MU0_OVER_2PI * (SQRT3 / 2.0) * (ip_a**2) * (l_span / a_m)
        results.append(
            {
                "item": "3-Ph Electromagnetic Peak Busbar Force (Fm)",
                "value": f"{fm_n:.1f} N ({fm_n / 1000.0:.2f} kN)",
                "limit": f"IEC 60865-1 Cl. 5.2 (l={l_span} m, a={a_m} m)",
                "status": "INFO",
            }
        )
        if args.tube_od_mm > 0 and args.tube_id_mm >= 0 and args.tube_od_mm > args.tube_id_mm:
            do_m = args.tube_od_mm / 1000.0
            di_m = args.tube_id_mm / 1000.0
            area_mm2 = (math.pi / 4.0) * (args.tube_od_mm**2 - args.tube_id_mm**2)
            i_moment = (math.pi / 64.0) * (do_m**4 - di_m**4)  # m^4
            z_mod = i_moment / (do_m / 2.0)  # m^3
            beta = args.beta
            vs_vr = args.vsigma_vr
            sigma_pa = vs_vr * beta * (fm_n * l_span) / (8.0 * z_mod)
            sigma_mpa = sigma_pa / 1.0e6
            q_plast = 1.27  # IEC 60865-1 hollow circular tube plasticity factor (typical)
            allow_mpa = q_plast * args.rp02_mpa
            # Fundamental natural frequency (Al tube default E=70 GPa, rho=2700 kg/m3)
            e_pa = args.youngs_gpa * 1.0e9
            mass_per_m = (area_mm2 * 1.0e-6) * args.density_kg_m3
            gamma = 1.57 if abs(beta - 1.0) < 0.05 else 2.45  # simply supported vs 2-span
            fc_hz = (gamma / (l_span**2)) * math.sqrt((e_pa * i_moment) / mass_per_m)

            results.extend(
                [
                    {
                        "item": "Tubular Busbar Cross-Sectional Area",
                        "value": f"{area_mm2:.1f} mm2",
                        "limit": f">= {s_min_mm2:.1f} mm2 thermal min",
                        "status": "PASS" if area_mm2 >= s_min_mm2 else "FAIL",
                    },
                    {
                        "item": "Main Busbar Bending Stress (sigma_m)",
                        "value": f"{sigma_mpa:.2f} MPa",
                        "limit": f"<= q*Rp0.2 = {allow_mpa:.1f} MPa (q={q_plast}, Rp0.2={args.rp02_mpa} MPa)",
                        "status": "PASS" if sigma_mpa <= allow_mpa else "FAIL",
                    },
                    {
                        "item": "Busbar Fundamental Mechanical Frequency (fc)",
                        "value": f"{fc_hz:.2f} Hz",
                        "limit": f"Avoid resonance band near {freq:.0f} Hz / {2*freq:.0f} Hz",
                        "status": "WARN: CHECK RESONANCE"
                        if (0.8 * freq <= fc_hz <= 1.2 * freq or 1.8 * freq <= fc_hz <= 2.2 * freq)
                        else "PASS",
                    },
                ]
            )
            notes.append(
                "[Industry practice] Post insulator cantilever load Fd = Vf * Vr * alpha * Fm (add wind + ice/seismic loads per IEC 60865-1 & civil design basis). Confirm dynamic factors Vsigma/Vr/Vf with exact support stiffness."
            )

    return {
        "title": "Short-Circuit Duty & Busbar Mechanical/Thermal Check",
        "standards": ["IEC 60909-0", "IEC 60865-1", "IEC 62271-100"],
        "inputs": {
            "Initial Symmetrical Short-Circuit (Ik'')": (f"{ik:.2f}", "kA rms"),
            "System X/R Ratio": (f"{xr:.2f}", "-"),
            "Frequency (f)": (f"{freq:.0f}", "Hz"),
            "Fault Duration (Tk)": (f"{tk:.2f}", "s"),
            "Conductor Material": (mat_label, "-"),
            "Bus Span / Phase Spacing": (
                f"{args.bus_span_m} / {args.phase_spacing_m}" if args.bus_span_m > 0 else "N/A",
                "m",
            ),
        },
        "results": results,
        "notes": notes,
    }


# --- 3. Power Transformer Sizing, Duty & NER (IEC 60076 / IEC 60909) ----------


def calc_transformer(args: argparse.Namespace) -> dict[str, Any]:
    s_mva = args.mva
    u1 = args.hv_kv
    u2 = args.lv_kv
    uk = args.uk_pct
    ur = args.ur_pct
    if ur >= uk:
        raise ValueError("ur_pct must be smaller than uk_pct.")
    ux = math.sqrt(uk**2 - ur**2)

    i1_a = (s_mva * 1000.0) / (SQRT3 * u1)
    i2_a = (s_mva * 1000.0) / (SQRT3 * u2)

    # LV Base impedance and Transformer impedance
    z_base_lv = (u2**2) / s_mva
    z_t_lv = (uk / 100.0) * z_base_lv
    r_t_lv = (ur / 100.0) * z_base_lv
    x_t_lv = (ux / 100.0) * z_base_lv

    # IEC 60909-0 impedance correction factor KT (for two-winding network transformers)
    c_max = 1.10 if u2 > 1.0 else 1.05
    kt = 0.95 * c_max / (1.0 + 0.6 * (ux / 100.0))

    # Upstream grid impedance referred to LV
    if args.grid_sk_mva > 0:
        z_q_lv = (c_max * (u2**2)) / args.grid_sk_mva
        # Assume grid X/R = 10 -> r_q = 0.1*z_q, x_q = 0.995*z_q
        r_q_lv = z_q_lv / math.sqrt(1.0 + 10.0**2)
        x_q_lv = 10.0 * r_q_lv
    else:
        r_q_lv, x_q_lv = 0.0, 0.0

    r_tot = r_q_lv + kt * r_t_lv
    x_tot = x_q_lv + kt * x_t_lv
    z_tot = math.hypot(r_tot, x_tot)
    ik3_lv_ka = (c_max * u2) / (SQRT3 * z_tot)
    xr_lv = x_tot / r_tot if r_tot > 0 else 999.0

    # Voltage regulation at specified load factor & lagging PF (Kapp)
    beta = args.load_pu
    cosphi = args.pf
    sinphi = math.sqrt(max(0.0, 1.0 - cosphi**2))
    vreg_pct = beta * (ur * cosphi + ux * sinphi) + (beta**2 / 200.0) * (
        (ux * cosphi - ur * sinphi) ** 2
    )

    results = [
        {"item": "Rated HV Current (I1n)", "value": f"{i1_a:.2f} A", "limit": f"@ {u1} kV, {s_mva} MVA", "status": "INFO"},
        {"item": "Rated LV Current (I2n)", "value": f"{i2_a:.2f} A", "limit": f"@ {u2} kV, {s_mva} MVA", "status": "INFO"},
        {"item": "Transformer Reactance (ux) / Resistance (ur)", "value": f"ux={ux:.2f} %, ur={ur:.2f} %", "limit": f"uk={uk:.2f} % (Z_LV={z_t_lv:.4f} ohm)", "status": "INFO"},
        {"item": "IEC 60909-0 Correction Factor (KT)", "value": f"{kt:.4f}", "limit": f"c_max={c_max:.2f}", "status": "INFO"},
        {"item": "Max 3-Ph Fault Current on LV Bus (Ik3'')", "value": f"{ik3_lv_ka:.2f} kA (X/R={xr_lv:.1f})", "limit": "Compare vs LV switchgear Ik rating (with margin)", "status": "INFO"},
        {"item": f"Full-Load Voltage Regulation (beta={beta}, PF={cosphi} lag)", "value": f"{vreg_pct:.2f} %", "limit": "Check against OLTC tapping range (typ. +/-10% to +10%/-15%)", "status": "INFO"},
    ]

    notes = [
        "[Standard requirement] Short-circuit calculation above assumes single transformer feeding LV bus without motor back-feed; include parallel transformers & motor contributions in ETAP/PowerFactory.",
    ]

    if args.ner_if_a > 0:
        v_ph_lv = (u2 * 1000.0) / SQRT3
        r_ner = v_ph_lv / args.ner_if_a
        p_ner_kw = ((args.ner_if_a**2) * r_ner) / 1000.0
        e_ner_mj = (p_ner_kw * args.ner_time_s) / 1000.0
        results.extend(
            [
                {
                    "item": "Neutral Earthing Resistor (R_NER)",
                    "value": f"{r_ner:.2f} ohm",
                    "limit": f"Limits 1-ph fault to {args.ner_if_a:.0f} A @ {u2} kV",
                    "status": "INFO",
                },
                {
                    "item": f"NER Short-Time Power / Energy ({args.ner_time_s:.0f} s)",
                    "value": f"{p_ner_kw:.1f} kW / {e_ner_mj:.2f} MJ",
                    "limit": "Verify IEEE C57.32 temp rise (typ. 760 C stainless steel)",
                    "status": "INFO",
                },
            ]
        )
        notes.append(
            "[Industry practice] Verify REF (64/87N) and standby earth fault (51N) CT ratio & sensitivity against NER limited fault current (typically 10-20% of I_NER)."
        )

    if args.nll_kw > 0 or args.ll_kw > 0:
        toc_losses = args.nll_kw * args.cap_nll + args.ll_kw * args.cap_ll
        results.append(
            {
                "item": "Capitalized Cost of Losses (NLL*A + LL*B)",
                "value": f"{toc_losses:,.0f} (currency units)",
                "limit": f"NLL={args.nll_kw} kW (A={args.cap_nll}), LL={args.ll_kw} kW (B={args.cap_ll})",
                "status": "INFO",
            }
        )

    return {
        "title": "Power Transformer Quick Sizing, Fault Duty & NER Calculation",
        "standards": ["IEC 60076-1/-5/-7", "IEC 60909-0", "IEEE C57.32"],
        "inputs": {
            "Rated Power (Sn)": (f"{s_mva:.2f}", "MVA"),
            "HV / LV Nominal Voltage": (f"{u1:.2f} / {u2:.2f}", "kV"),
            "Impedance uk / ur": (f"{uk:.2f} / {ur:.2f}", "%"),
            "Upstream Grid Fault Level (Sk'')": (f"{args.grid_sk_mva:.0f}" if args.grid_sk_mva > 0 else "Infinite bus", "MVA"),
            "Load Factor / Power Factor": (f"{beta:.2f} / {cosphi:.2f} lag", "pu / -"),
        },
        "results": results,
        "notes": notes,
    }


# --- 4. Substation Earthing Grid Preliminary Design (IEEE 80-2013) ------------

EARTH_COND_PROPS = {
    # (label, alpha_r [/C], K0 [C], rho_r [uOhm-cm], TCAP [J/(cm^3-C)])
    "cu_annealed": ("Copper, annealed soft-drawn (100% IACS)", 0.00393, 234.0, 1.72, 3.42),
    "cu_hard": ("Copper, commercial hard-drawn (97% IACS)", 0.00381, 242.0, 1.78, 3.42),
    "cu_clad_40": ("Copper-clad steel wire (40% IACS)", 0.00378, 245.0, 4.40, 3.85),
    "steel_1020": ("Steel 1020 (10.8% IACS)", 0.00377, 245.0, 15.90, 3.85),
}


def calc_earthing(args: argparse.Namespace) -> dict[str, Any]:
    rho = args.rho
    rho_s = args.rho_s
    hs = args.hs_m
    tc = args.tc_s
    lx = args.lx_m
    ly = args.ly_m
    dx = args.dx_m
    dy = args.dy_m
    h = args.h_m
    n_rods = args.n_rods
    l_rod = args.l_rod_m

    # Fault current division & grid current
    if args.ig_ka > 0:
        ig_ka = args.ig_ka
        if_total_ka = args.if_total_ka if args.if_total_ka > 0 else ig_ka
    else:
        if_total_ka = args.if_total_ka
        ig_ka = if_total_ka * args.sf * args.df
    ig_a = ig_ka * 1000.0

    # Conductor sizing (IEEE 80-2013 Eq. 37)
    cond_label, alpha_r, k0, rho_r, tcap = EARTH_COND_PROPS[args.cond_mat]
    tm = args.tm_c
    ta = args.ta_c
    denom_sq = (tcap * 1.0e-4) / (tc * alpha_r * rho_r) * math.log((k0 + tm) / (k0 + ta))
    a_min_mm2 = if_total_ka / math.sqrt(denom_sq)
    # Standard metric bare Cu size recommendation (incl. mechanical min 70-120 mm2)
    std_sizes = [50, 70, 95, 120, 150, 185, 240, 300]
    a_sel_mm2 = next((s for s in std_sizes if s >= max(a_min_mm2, 70.0)), math.ceil(a_min_mm2))
    d_cond_m = args.d_cond_mm / 1000.0 if args.d_cond_mm > 0 else math.sqrt(4.0 * a_sel_mm2 / math.pi) / 1000.0

    # Surface layer derating factor Cs (IEEE 80-2013 Eq. 27)
    cs = 1.0 - (0.09 * (1.0 - rho / rho_s)) / (2.0 * hs + 0.09)

    # Tolerable voltages (IEEE 80-2013 Eqs. 29-33)
    e_touch_50 = (1000.0 + 1.5 * cs * rho_s) * (0.116 / math.sqrt(tc))
    e_step_50 = (1000.0 + 6.0 * cs * rho_s) * (0.116 / math.sqrt(tc))
    e_touch_70 = (1000.0 + 1.5 * cs * rho_s) * (0.157 / math.sqrt(tc))
    e_step_70 = (1000.0 + 6.0 * cs * rho_s) * (0.157 / math.sqrt(tc))

    # Grid geometry
    area = lx * ly
    lp = 2.0 * (lx + ly)
    nx = int(round(lx / dx)) + 1
    ny = int(round(ly / dy)) + 1
    lc = nx * ly + ny * lx
    lr_tot = n_rods * l_rod
    lt = lc + lr_tot

    # Sverak Grid Resistance (IEEE 80-2013 Eq. 57)
    rg = rho * (1.0 / lt + (1.0 / math.sqrt(20.0 * area)) * (1.0 + 1.0 / (1.0 + h * math.sqrt(20.0 / area))))
    gpr = ig_a * rg

    # Mesh voltage Em & Step voltage Es (IEEE 80-2013 Section 16.5)
    d_avg = 0.5 * (dx + dy)
    na = 2.0 * lc / lp
    nb = math.sqrt(lp / (4.0 * math.sqrt(area)))
    nc = 1.0  # Rectangular grid
    nd = 1.0  # Rectangular grid
    n_geom = na * nb * nc * nd

    kh = math.sqrt(1.0 + h / 1.0)  # h0 = 1.0 m
    if n_rods > 0:
        kii = 1.0
    else:
        kii = 1.0 / ((2.0 * n_geom) ** (2.0 / n_geom))

    km = (1.0 / (2.0 * math.pi)) * (
        math.log((d_avg**2) / (16.0 * h * d_cond_m) + ((d_avg + 2.0 * h) ** 2) / (8.0 * d_avg * d_cond_m) - h / (4.0 * d_cond_m))
        + (kii / kh) * math.log(8.0 / (math.pi * (2.0 * n_geom - 1.0)))
    )
    ki = 0.644 + 0.148 * n_geom
    if n_rods > 0:
        lm = lc + (1.55 + 1.22 * (l_rod / math.sqrt(lx**2 + ly**2))) * lr_tot
    else:
        lm = lc + lr_tot
    em = (rho * km * ki * ig_a) / lm

    ks = (1.0 / math.pi) * (1.0 / (2.0 * h) + 1.0 / (d_avg + h) + (1.0 / d_avg) * (1.0 - 0.5 ** (n_geom - 2.0)))
    ls = 0.75 * lc + 0.85 * lr_tot
    es = (rho * ks * ki * ig_a) / ls

    touch_limit = e_touch_50 if args.body_kg == 50 else e_touch_70
    step_limit = e_step_50 if args.body_kg == 50 else e_step_70

    results = [
        {
            "item": f"Min Earthing Conductor Size ({cond_label}, Tm={tm:.0f} C)",
            "value": f"{a_min_mm2:.1f} mm2 (Recommend >= {a_sel_mm2} mm2)",
            "limit": f"If={if_total_ka:.2f} kA, tc={tc:.2f} s, Ta={ta:.0f} C",
            "status": "INFO",
        },
        {
            "item": "Grid Total Buried Length (LT = Lc + Lr)",
            "value": f"{lt:.1f} m (Lc={lc:.0f} m, Lr={lr_tot:.0f} m)",
            "limit": f"Area={area:.0f} m2 ({lx}m x {ly}m), {nx}x{ny} conductors",
            "status": "INFO",
        },
        {
            "item": "Sverak Grid Resistance (Rg)",
            "value": f"{rg:.3f} ohm",
            "limit": "Typical HV target <= 1.0 ohm (verify client/utility spec)",
            "status": "PASS" if rg <= 1.0 else "CHECK UTILITY SPEC",
        },
        {
            "item": "Ground Potential Rise (GPR = Ig * Rg)",
            "value": f"{gpr:.1f} V",
            "limit": f"Ig={ig_ka:.2f} kA (check telecom transferred potential if > 650/1150 V)",
            "status": "WARN: CHECK TRANSFERRED POTENTIAL" if gpr > 1150.0 else "INFO",
        },
        {
            "item": "Surface Layer Derating Factor (Cs)",
            "value": f"{cs:.4f}",
            "limit": f"rho={rho} ohm-m, rho_s={rho_s} ohm-m, hs={hs} m",
            "status": "INFO",
        },
        {
            "item": f"Mesh / Touch Voltage (Em) [{args.body_kg} kg body]",
            "value": f"{em:.1f} V",
            "limit": f"<= Etouch({args.body_kg}kg) = {touch_limit:.1f} V (Margin: {(1 - em/touch_limit)*100:.1f}%)",
            "status": "PASS" if em <= touch_limit else "FAIL",
        },
        {
            "item": f"Step Voltage (Es) [{args.body_kg} kg body]",
            "value": f"{es:.1f} V",
            "limit": f"<= Estep({args.body_kg}kg) = {step_limit:.1f} V (Margin: {(1 - es/step_limit)*100:.1f}%)",
            "status": "PASS" if es <= step_limit else "FAIL",
        },
    ]

    notes = [
        "⚠️ [Standard requirement] IEEE 80 analytical equations assume uniform soil & rectangular grid. Final substation earthing design MUST be verified in CDEGS / ETAP / XGSLab using measured Wenner multi-layer soil resistivity.",
        "[Safety] If GPR exceeds tolerable touch voltage or telecom isolation threshold (typically 650 V / 1150 V / 2000 V per ITU-T K.33), evaluate transferred potentials on fences, pipes, rails, LV cables, and fiber-optic armor.",
    ]

    return {
        "title": "Substation Earthing Grid Preliminary Design (IEEE 80-2013)",
        "standards": ["IEEE Std 80-2013", "IEC 61936-1", "EN 50522"],
        "inputs": {
            "Grid Current (Ig) / Total Fault (If)": (f"{ig_ka:.2f} / {if_total_ka:.2f}", "kA"),
            "Fault Clearing Time (tc / ts)": (f"{tc:.2f}", "s"),
            "Soil / Crushed Rock Resistivity (rho / rho_s)": (f"{rho:.0f} / {rho_s:.0f}", "ohm-m"),
            "Surface Layer Thickness (hs) & Grid Depth (h)": (f"{hs:.2f} / {h:.2f}", "m"),
            "Grid Dimensions (Lx x Ly) & Mesh (Dx x Dy)": (f"{lx}x{ly} / {dx}x{dy}", "m"),
            "Vertical Rods (N x L)": (f"{n_rods} x {l_rod} m", "-"),
            "Body Weight Basis": (f"{args.body_kg}", "kg"),
        },
        "results": results,
        "notes": notes,
    }


# --- 5. Lightning Protection Rolling Sphere (IEC 62305-3 / IEEE 998) ----------

IEC_LPL_RADIUS = {"I": 20.0, "II": 30.0, "III": 45.0, "IV": 60.0}


def calc_lightning(args: argparse.Namespace) -> dict[str, Any]:
    if args.mode == "iec62305":
        r_sphere = IEC_LPL_RADIUS[args.lpl.upper()]
        is_ka = None
        basis = f"IEC 62305-3 Table 2 (LPL {args.lpl.upper()})"
    else:
        # IEEE 998 Mousa EGM
        if args.is_ka > 0:
            is_ka = args.is_ka
        else:
            is_ka = (2.2 * args.bil_kv) / args.surge_z
        k_egm = 1.2 if args.shield_type == "mast" else 1.0
        r_sphere = 8.0 * k_egm * (is_ka**0.65)
        basis = f"IEEE 998 EGM (k={k_egm}, Is={is_ka:.2f} kA)"

    hm = args.mast_h_m
    hx = args.object_h_m
    hm_eff = min(hm, r_sphere)
    if hx >= hm_eff:
        raise ValueError("Object height (hx) must be lower than effective mast height.")

    rp_mast = math.sqrt(hm_eff * (2.0 * r_sphere - hm_eff)) - math.sqrt(hx * (2.0 * r_sphere - hx))
    # Max spacing between two equal masts to protect object of height hx on line between them
    s_max_2mast = 2.0 * rp_mast

    results = [
        {"item": "Rolling Sphere Radius (S / R)", "value": f"{r_sphere:.2f} m", "limit": basis, "status": "INFO"},
        {"item": "Single Mast Protected Radius at Object Height hx", "value": f"{rp_mast:.2f} m", "limit": f"hm={hm} m (eff {hm_eff:.1f} m), hx={hx} m", "status": "INFO"},
        {"item": "Max 2-Mast Spacing Along Centerline for hx", "value": f"{s_max_2mast:.2f} m", "limit": "Zero penetration at midpoint", "status": "INFO"},
    ]

    if args.mast_spacing_m > 0:
        d = args.mast_spacing_m
        if d / 2.0 >= r_sphere:
            h_sag = 0.0
            status = "FAIL"
        else:
            # Sphere center height above ground when touching both mast tips (hm_eff)
            # Distance from midpoint to mast tip = d/2; vertical drop from mast tip to sphere sag point
            # Actually exact geometry: circle of radius R passing through (-d/2, hm) and (+d/2, hm):
            # Center is at (0, yc) where (yc - hm)^2 + (d/2)^2 = R^2 => yc = hm + sqrt(R^2 - (d/2)^2)
            # Wait: sphere rolls ABOVE the masts, so sphere bottom at midpoint is at yc - R = hm + sqrt(R^2 - (d/2)^2) - R?
            # Let's verify: if d=0, yc - R = hm + R - R = hm! If d=2*sqrt(hm(2R-hm)), sqrt(R^2 - d^2/4) = R - hm => yc - R = 0! EXACT!
            h_sag = hm_eff + math.sqrt(r_sphere**2 - (d / 2.0) ** 2) - r_sphere
            status = "PASS" if h_sag >= hx else "FAIL"
        results.append(
            {
                "item": f"Protected Clearance Height at Midpoint (spacing={d} m)",
                "value": f"{h_sag:.2f} m",
                "limit": f">= Object height hx = {hx:.2f} m",
                "status": status,
            }
        )

    notes = [
        "[Standard requirement] For 3- or 4-mast bays, check the diagonal / circumradius Rc of the rectangle/triangle (replace d/2 with Rc in the sphere sag equation) — midpoint of the bay is always the governing point!",
        "[Industry practice] Connect every lightning mast / gantry down-conductor to the main substation earthing grid with at least two separate paths and dedicated earth rods to reduce impulse impedance.",
    ]

    return {
        "title": "Direct Lightning Stroke Shielding (Rolling Sphere Method)",
        "standards": ["IEEE Std 998-2012", "IEC 62305-3"],
        "inputs": {
            "Method": (args.mode.upper(), "-"),
            "BIL / Surge Impedance (IEEE 998)": (f"{args.bil_kv} kV / {args.surge_z} ohm", "-"),
            "IEC 62305 LPL": (args.lpl.upper(), "-"),
            "Mast / Shield Wire Height (hm)": (f"{hm:.2f}", "m"),
            "Target Protected Equipment Height (hx)": (f"{hx:.2f}", "m"),
            "Mast Spacing Checked (d)": (f"{args.mast_spacing_m:.2f}" if args.mast_spacing_m > 0 else "N/A", "m"),
        },
        "results": results,
        "notes": notes,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Ir. Lead EE — Primary EHV/HV Calculation Engine")
    p.add_argument("--json", action="store_true", help="Output JSON instead of Markdown")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("insulation")
    sp.add_argument("--um-kv", type=float, required=True)
    sp.add_argument("--bil-kv", type=float, required=True)
    sp.add_argument("--sil-kv", type=float, default=0.0)
    sp.add_argument("--altitude-m", type=float, default=0.0)
    sp.add_argument("--pollution", default="heavy", choices=list(POLLUTION_CLASSES))
    sp.add_argument("--insulator-diam-mm", type=float, default=250.0)
    sp.add_argument("--earthing", default="solid", choices=["solid", "non_effective"])
    sp.add_argument("--tov-factor", type=float, default=0.0)
    sp.add_argument("--ktov", type=float, default=1.10)
    sp.add_argument("--upl-kv", type=float, default=0.0)
    sp.add_argument("--wave-velocity", type=float, default=300.0)
    sp.add_argument("--steepness-kv-us", type=float, default=1200.0)
    sp.set_defaults(func=calc_insulation)

    sp = sub.add_parser("short-circuit")
    sp.add_argument("--ik-ka", type=float, required=True)
    sp.add_argument("--xr", type=float, required=True)
    sp.add_argument("--freq", type=float, default=50.0)
    sp.add_argument("--tk-s", type=float, default=1.0)
    sp.add_argument("--n-factor", type=float, default=1.0)
    sp.add_argument("--material", default="al_bare_200c", choices=list(MAT_K_VALUES))
    sp.add_argument("--bus-span-m", type=float, default=0.0)
    sp.add_argument("--phase-spacing-m", type=float, default=0.0)
    sp.add_argument("--tube-od-mm", type=float, default=0.0)
    sp.add_argument("--tube-id-mm", type=float, default=0.0)
    sp.add_argument("--rp02-mpa", type=float, default=160.0)
    sp.add_argument("--beta", type=float, default=1.0, help="1.0 single-span, 0.73 continuous multi-span")
    sp.add_argument("--vsigma-vr", type=float, default=1.0)
    sp.add_argument("--youngs-gpa", type=float, default=70.0)
    sp.add_argument("--density-kg-m3", type=float, default=2700.0)
    sp.set_defaults(func=calc_short_circuit)

    sp = sub.add_parser("transformer")
    sp.add_argument("--mva", type=float, required=True)
    sp.add_argument("--hv-kv", type=float, required=True)
    sp.add_argument("--lv-kv", type=float, required=True)
    sp.add_argument("--uk-pct", type=float, required=True)
    sp.add_argument("--ur-pct", type=float, default=0.5)
    sp.add_argument("--grid-sk-mva", type=float, default=0.0)
    sp.add_argument("--load-pu", type=float, default=1.0)
    sp.add_argument("--pf", type=float, default=0.9)
    sp.add_argument("--ner-if-a", type=float, default=0.0)
    sp.add_argument("--ner-time-s", type=float, default=10.0)
    sp.add_argument("--nll-kw", type=float, default=0.0)
    sp.add_argument("--ll-kw", type=float, default=0.0)
    sp.add_argument("--cap-nll", type=float, default=0.0)
    sp.add_argument("--cap-ll", type=float, default=0.0)
    sp.set_defaults(func=calc_transformer)

    sp = sub.add_parser("earthing")
    sp.add_argument("--ig-ka", type=float, default=0.0, help="Grid current directly (else computed as If*Sf*Df)")
    sp.add_argument("--if-total-ka", type=float, required=True, help="Total 1-ph earth fault current (kA)")
    sp.add_argument("--sf", type=float, default=0.6, help="Fault current split factor")
    sp.add_argument("--df", type=float, default=1.0, help="Decrement factor")
    sp.add_argument("--tc-s", type=float, default=0.5, help="Clearing time (s)")
    sp.add_argument("--rho", type=float, required=True, help="Soil resistivity (ohm-m)")
    sp.add_argument("--rho-s", type=float, default=3000.0, help="Crushed rock resistivity (ohm-m)")
    sp.add_argument("--hs-m", type=float, default=0.15, help="Surface layer thickness (m)")
    sp.add_argument("--lx-m", type=float, required=True)
    sp.add_argument("--ly-m", type=float, required=True)
    sp.add_argument("--dx-m", type=float, required=True)
    sp.add_argument("--dy-m", type=float, required=True)
    sp.add_argument("--h-m", type=float, default=0.6)
    sp.add_argument("--n-rods", type=int, default=0)
    sp.add_argument("--l-rod-m", type=float, default=3.0)
    sp.add_argument("--cond-mat", default="cu_annealed", choices=list(EARTH_COND_PROPS))
    sp.add_argument("--tm-c", type=float, default=1083.0, help="Max temp: 1083 exothermic, 450 brazed, 250 bolted")
    sp.add_argument("--ta-c", type=float, default=40.0)
    sp.add_argument("--d-cond-mm", type=float, default=0.0)
    sp.add_argument("--body-kg", type=int, default=50, choices=[50, 70])
    sp.set_defaults(func=calc_earthing)

    sp = sub.add_parser("lightning")
    sp.add_argument("--mode", default="ieee998", choices=["ieee998", "iec62305"])
    sp.add_argument("--lpl", default="I", choices=["I", "II", "III", "IV"])
    sp.add_argument("--bil-kv", type=float, default=750.0)
    sp.add_argument("--surge-z", type=float, default=400.0)
    sp.add_argument("--is-ka", type=float, default=0.0)
    sp.add_argument("--shield-type", default="mast", choices=["mast", "wire"])
    sp.add_argument("--mast-h-m", type=float, required=True)
    sp.add_argument("--object-h-m", type=float, required=True)
    sp.add_argument("--mast-spacing-m", type=float, default=0.0)
    sp.set_defaults(func=calc_lightning)

    return p


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        data = args.func(args)
        _print_result(data, args.json)
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
