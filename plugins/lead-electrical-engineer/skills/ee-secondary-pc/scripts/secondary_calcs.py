#!/usr/bin/env python3
"""
Secondary Electrical Engineering Calculation Engine (Ir. Lead EE).

Covers:
1. CT Burden, Actual ALF', Knee-Point Voltage (Vk) & Transient Dimensioning (IEC 61869-2)
2. High-Impedance Differential (87B / REF) Stabilizing Resistor, Vk & Metrosil Check
3. DC Trip & Close Circuit Cable Voltage Drop & IEC 62271-100 Min Operating Voltage Check
4. Protection IDMT Operating Time & Upstream Grading TMS Solver (IEC 60255-151 / IEEE C37.112)
5. Panel Thermal Dissipation (IEC 60890) & Wire Duct Fill Factor Check (<= 70%)
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from typing import Any

SQRT2 = math.sqrt(2.0)
RHO_CU_20 = 0.017241  # ohm * mm^2 / m (IEC 60228 / IACS annealed copper at 20 C)
ALPHA_CU = 0.00393    # /deg C


def _configure_stdio() -> None:
    for s in (sys.stdin, sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass


def _rho_cu(temp_c: float) -> float:
    return RHO_CU_20 * (1.0 + ALPHA_CU * (temp_c - 20.0))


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


def _parse_ratio(ratio_str: str) -> tuple[float, float]:
    parts = ratio_str.strip().split("/")
    if len(parts) != 2:
        raise ValueError("CT ratio must be in format 'primary/secondary', e.g. '2000/1' or '1200/5'.")
    ip, isec = float(parts[0]), float(parts[1])
    if ip <= 0 or isec <= 0:
        raise ValueError("CT primary and secondary ratings must be positive.")
    return ip, isec


# --- 1. CT Burden, Actual ALF' & Knee-Point Check (IEC 61869-2) ---------------


def calc_ct_check(args: argparse.Namespace) -> dict[str, Any]:
    i_pri_n, i_sec_n = _parse_ratio(args.ratio)
    n_ct = i_pri_n / i_sec_n

    rho = _rho_cu(args.temp_c)
    r_lead_1way = (rho * args.lead_len_m) / args.lead_area_mm2
    r_lead = args.loop_factor * r_lead_1way
    r_burden_ext = r_lead + args.relay_ohm + args.contact_ohm
    r_total = args.rct_ohm + r_burden_ext

    s_lead_va = (i_sec_n**2) * r_lead
    s_ext_va = (i_sec_n**2) * r_burden_ext
    s_int_va = (i_sec_n**2) * args.rct_ohm

    if_sec = (args.if_pri_ka * 1000.0) / n_ct

    # Steady-state required e.m.f.
    vk_ss = args.k_ss * if_sec * r_total

    # Transient dimensioning factor Ktd (IEC 61869-2 Annex 2D)
    tp_s = args.xr / (2.0 * math.pi * args.freq)
    omega = 2.0 * math.pi * args.freq
    tm_s = args.tm_ms / 1000.0
    if args.tm_ms > 0:
        ktd = 1.0 + omega * tp_s * (1.0 - math.exp(-tm_s / tp_s))
    else:
        ktd = 1.0 + omega * tp_s  # Full peak transient factor (1 + X/R)
    # Include remanence factor Kr = 1 / (1 - Kr_rem) if specified (e.g., 0.0 for TPY, 0.7-0.8 for closed-core PX)
    k_rem_mult = 1.0 / max(0.1, 1.0 - args.remanence)
    vk_trans = ktd * k_rem_mult * if_sec * r_total

    results = [
        {"item": f"Lead Loop Resistance ({args.loop_factor}x {args.lead_len_m}m, {args.lead_area_mm2}mm2 @ {args.temp_c}C)", "value": f"{r_lead:.3f} ohm ({s_lead_va:.2f} VA)", "limit": f"rho_Cu = {rho:.5f} ohm*mm2/m", "status": "INFO"},
        {"item": "Total External Connected Burden (R_ext / S_ext)", "value": f"{r_burden_ext:.3f} ohm / {s_ext_va:.2f} VA", "limit": f"Includes R_relay={args.relay_ohm}, R_contact={args.contact_ohm} ohm", "status": "INFO"},
        {"item": "Total Secondary Loop Resistance (Rct + R_ext)", "value": f"{r_total:.3f} ohm", "limit": f"Rct = {args.rct_ohm:.3f} ohm ({s_int_va:.2f} VA)", "status": "INFO"},
        {"item": "Max Fault Current Referred to Secondary (If_sec)", "value": f"{if_sec:.2f} A ({if_sec / i_sec_n:.1f} x Isn)", "limit": f"If_pri = {args.if_pri_ka} kA, ratio = {args.ratio}", "status": "INFO"},
        {"item": f"Required Steady-State Knee-Point (Kss={args.k_ss})", "value": f"{vk_ss:.1f} V", "limit": f"Available Vk = {args.vk_avail:.1f} V" if args.vk_avail > 0 else "Compare vs CT Vk", "status": ("PASS" if args.vk_avail >= vk_ss else "FAIL") if args.vk_avail > 0 else "INFO"},
        {"item": f"Transient Dimensioning Factor Ktd (tp={tp_s*1000:.1f} ms, tm={args.tm_ms:.0f} ms)", "value": f"Ktd = {ktd:.2f} (w/ rem mult {k_rem_mult:.2f})", "limit": f"Transient Vk_req = {vk_trans:.1f} V", "status": ("PASS" if args.vk_avail >= vk_trans else "CHECK RELAY OEM Ktd FORMULA") if args.vk_avail > 0 else "INFO"},
    ]

    if args.sn_va > 0 and args.alf > 0:
        alf_actual = args.alf * (args.sn_va + s_int_va) / (s_ext_va + s_int_va)
        req_alf = if_sec / i_sec_n
        results.append(
            {
                "item": "Actual Accuracy Limit Factor (ALF' for 5P/10P CT)",
                "value": f"{alf_actual:.1f} (Rated {args.alf:.0f} @ {args.sn_va:.1f} VA)",
                "limit": f">= If_sec/Isn = {req_alf:.1f} (steady-state non-saturation)",
                "status": "PASS" if alf_actual >= req_alf else "FAIL",
            }
        )

    notes = [
        "⚠️ [Safety] NEVER open-circuit a live CT secondary! Specify CT shorting-link terminal blocks, ring lugs, and single-point star earthing.",
        "[Standard requirement] Loop factor = 2 for single-phase-to-earth fault (return via neutral wire — governing worst case!); loop factor = 1 applies ONLY to balanced 3-phase faults.",
        "[Industry practice] Numerical differential/distance relays (Siemens SIPROTEC 5, GE UR, ABB Relion, SEL) have manufacturer-specific CT knee-point equations (often requiring much less than full theoretical 1+X/R thanks to saturation detection algorithms) — ALWAYS verify final Vk against the specific relay OEM manual!",
    ]

    return {
        "title": "Current Transformer (CT) Burden, Actual ALF' & Knee-Point Check",
        "standards": ["IEC 61869-2", "BS 3938", "IEEE C57.13"],
        "inputs": {
            "CT Ratio / Rct": (f"{args.ratio} / {args.rct_ohm} ohm", "-"),
            "Max Primary Fault / X/R / Freq": (f"{args.if_pri_ka} kA / {args.xr} / {args.freq} Hz", "-"),
            "Lead Length (1-way) / Area / Loop Factor": (f"{args.lead_len_m} m / {args.lead_area_mm2} mm2 / {args.loop_factor}x", "-"),
            "Relay + Contact Burden": (f"{args.relay_ohm} + {args.contact_ohm}", "ohm"),
            "Reference Temp / Remanence Factor": (f"{args.temp_c} C / {args.remanence*100:.0f}%", "-"),
        },
        "results": results,
        "notes": notes,
    }


# --- 2. High-Impedance Differential (87B / REF) Calculation -------------------


def calc_high_z(args: argparse.Namespace) -> dict[str, Any]:
    i_pri_n, i_sec_n = _parse_ratio(args.ratio)
    n_ct = i_pri_n / i_sec_n
    rho = _rho_cu(args.temp_c)
    r_lead_2way = 2.0 * (rho * args.lead_len_m) / args.lead_area_mm2
    if_sec = (args.if_max_ka * 1000.0) / n_ct

    # Stability voltage assuming worst-case 100% saturated external fault CT (zero magnetizing impedance)
    vs_min = args.safety_factor * if_sec * (args.rct_ohm + r_lead_2way)
    vk_min = 2.0 * vs_min
    r_stab = max(0.0, (vs_min / args.iset_a) - args.relay_ohm)
    p_stab_cont = (args.iset_a**2) * r_stab

    # Peak voltage during internal fault: Vp = 2 * sqrt(2 * Vk * (Vf - Vk))
    vk_used = args.vk_avail if args.vk_avail > 0 else vk_min
    vf_unlim = if_sec * (args.rct_ohm + r_lead_2way + r_stab + args.relay_ohm)
    if vf_unlim > vk_used:
        vp_peak = 2.0 * math.sqrt(2.0 * vk_used * (vf_unlim - vk_used))
    else:
        vp_peak = SQRT2 * vf_unlim
    need_metrosil = vp_peak > 3000.0

    # Effective primary sensitivity (approx, add magnetizing currents of all parallel CTs!)
    i_mag_total = args.n_parallel_cts * args.imag_at_vs
    i_pri_sens = (args.iset_a + i_mag_total + args.imetrosil_at_vs) * n_ct

    results = [
        {"item": "2-Way Max CT Lead Resistance (R_lead)", "value": f"{r_lead_2way:.3f} ohm", "limit": f"2 x {args.lead_len_m} m, {args.lead_area_mm2} mm2 @ {args.temp_c} C", "status": "INFO"},
        {"item": "Required Stability Voltage Setting (Vs)", "value": f"{vs_min:.1f} V rms", "limit": f"Ksf={args.safety_factor} * {if_sec:.1f}A * ({args.rct_ohm}+{r_lead_2way:.3f})", "status": "INFO"},
        {
            "item": "Minimum Required CT Knee-Point Voltage (Vk >= 2*Vs)",
            "value": f"{vk_min:.1f} V",
            "limit": f"Available Vk = {args.vk_avail:.1f} V" if args.vk_avail > 0 else "Verify all parallel CTs have identical ratio & Vk >= 2*Vs",
            "status": ("PASS" if args.vk_avail >= vk_min else "FAIL") if args.vk_avail > 0 else "INFO",
        },
        {"item": "Stabilizing Resistor (R_stab)", "value": f"{r_stab:.1f} ohm", "limit": f"At relay Iset={args.iset_a} A (cont. P={p_stab_cont:.1f} W; verify short-time thermal rating!)", "status": "INFO"},
        {
            "item": "Estimated Peak Voltage During Internal Fault (Vp)",
            "value": f"{vp_peak:.0f} V peak",
            "limit": "<= 3000 V peak (secondary insulation limit)",
            "status": "WARN: METROSIL REQUIRED" if need_metrosil else "PASS",
        },
        {
            "item": "Estimated Effective Primary Operating Current",
            "value": f"{i_pri_sens:.1f} A ({i_pri_sens / i_pri_n * 100:.1f}% of Ipn)",
            "limit": f"Includes {args.n_parallel_cts} parallel CTs * {args.imag_at_vs} A Imag + {args.imetrosil_at_vs} A Metrosil",
            "status": "INFO",
        },
    ]

    notes = [
        "⚠️ [Standard requirement] ALL CTs connected in parallel to a high-impedance 87B/REF zone MUST have the EXACT SAME turns ratio, Class PX/TPS, matched knee-point voltage (Vk >= 2*Vs), and dedicated cores (NO other relays/meters on the same core!).",
        "[Industry practice] Always install a voltage-limiting nonlinear resistor (Metrosil) whenever Vp > 3 kV (many utilities mandate Metrosil on ALL 87B/REF schemes regardless) and check stabilizing resistor short-time fault thermal dissipation!",
    ]

    return {
        "title": "High-Impedance Differential Protection (87B / REF) Sizing",
        "standards": ["IEC 61869-2", "IEEE C37.234 (Busbar Protection)", "BS 3938"],
        "inputs": {
            "CT Ratio / Rct / Available Vk": (f"{args.ratio} / {args.rct_ohm} ohm / {args.vk_avail} V", "-"),
            "Max Through-Fault Current (If_max)": (f"{args.if_max_ka:.2f}", "kA"),
            "Longest Lead (1-way) / Area": (f"{args.lead_len_m} m / {args.lead_area_mm2} mm2", "-"),
            "Relay Pickup (Iset) / Relay Resistance": (f"{args.iset_a} A / {args.relay_ohm} ohm", "-"),
        },
        "results": results,
        "notes": notes,
    }


# --- 3. DC Trip / Close Circuit Voltage Drop (IEC 62271-100) ------------------


def calc_dc_trip(args: argparse.Namespace) -> dict[str, Any]:
    vn = args.vn
    vbatt = args.vbatt_min
    i_coil = args.coil_a if args.coil_a > 0 else (args.coil_w / vn)
    if i_coil <= 0:
        raise ValueError("Provide either --coil-w (Watts) or --coil-a (Amps).")

    rho = _rho_cu(args.temp_c)
    r_loop = (2.0 * rho * args.length_m) / args.area_mm2
    dv = i_coil * r_loop
    dv_pct_vn = (dv / vn) * 100.0
    v_coil = vbatt - dv
    v_coil_pct_vn = (v_coil / vn) * 100.0

    # IEC 62271-100 Cl. 5.10.2: Opening (Trip) release >= 70% Vn (some utilities require 80%); Closing release >= 85% Vn
    min_pct = 70.0 if args.coil_type == "trip" else 85.0
    min_v = vn * (min_pct / 100.0)
    passed = v_coil >= min_v

    # Compute minimum copper area to meet limit
    max_dv_allow = vbatt - min_v
    if max_dv_allow > 0:
        a_min_mm2 = (2.0 * rho * args.length_m * i_coil) / max_dv_allow
    else:
        a_min_mm2 = float("inf")

    results = [
        {"item": f"{args.coil_type.title()} Coil Current (at nominal {vn:.0f} V)", "value": f"{i_coil:.2f} A", "limit": f"P_coil = {i_coil * vn:.0f} W", "status": "INFO"},
        {"item": f"2-Way DC Cable Loop Resistance ({args.length_m} m, {args.area_mm2} mm2 @ {args.temp_c} C)", "value": f"{r_loop:.3f} ohm", "limit": f"rho_Cu = {rho:.5f} ohm*mm2/m", "status": "INFO"},
        {"item": "Cable Voltage Drop (dV = I * R_loop)", "value": f"{dv:.2f} V ({dv_pct_vn:.2f}% of Vn)", "limit": "Typical utility cable V-drop budget <= 3-5%", "status": "PASS" if dv_pct_vn <= 5.0 else "WARN: HIGH CABLE DROP"},
        {
            "item": "Voltage Available at Coil Terminals (V_coil)",
            "value": f"{v_coil:.2f} V ({v_coil_pct_vn:.1f}% of Vn)",
            "limit": f">= {min_v:.2f} V ({min_pct:.0f}% Vn per IEC 62271-100 Cl. 5.10.2)",
            "status": "PASS" if passed else "FAIL",
        },
        {
            "item": "Minimum Theoretical Copper Area to Meet IEC Limit",
            "value": f"{a_min_mm2:.2f} mm2" if math.isfinite(a_min_mm2) else "IMPOSSIBLE (Vbatt < Vmin!)",
            "limit": f"Selected = {args.area_mm2:.2f} mm2 (min mechanical >= 1.5-2.5 mm2)",
            "status": "PASS" if args.area_mm2 >= a_min_mm2 else "FAIL",
        },
    ]

    notes = [
        "⚠️ [Safety] Always check worst-case simultaneous tripping (e.g., 87B busbar trip or 50BF breaker fail tripping ALL bay breakers simultaneously!) on the shared DC distribution feeder cable from battery board to marshalling/protection panels.",
        "[Industry practice] Segregate TC1 and TC2 completely across DC System 1 and DC System 2 (separate batteries, MCBs, panels, and multi-core control cables) with continuous Trip Circuit Supervision (74TCS) active in both CB open and closed states!",
    ]

    return {
        "title": f"DC {args.coil_type.title()} Circuit Cable Voltage Drop & Minimum Voltage Check",
        "standards": ["IEC 62271-100 Cl. 5.10.2", "IEC 60228"],
        "inputs": {
            "Nominal DC Voltage / Worst-Case Min Battery V": (f"{vn:.1f} V / {vbatt:.1f} V", "V DC"),
            "Coil Type & Power/Current": (f"{args.coil_type.upper()} / {i_coil:.2f} A ({i_coil*vn:.0f} W)", "-"),
            "1-Way Cable Length / Conductor Size": (f"{args.length_m:.1f} m / {args.area_mm2:.2f} mm2 Cu", "-"),
            "Conductor Operating Temp": (f"{args.temp_c:.0f}", "deg C"),
        },
        "results": results,
        "notes": notes,
    }


# --- 4. Protection IDMT Grading (IEC 60255-151 / IEEE C37.112) ----------------

IDMT_CURVES = {
    # (label, k, alpha, c_offset)
    "iec_si": ("IEC Standard Inverse (SI)", 0.14, 0.02, 0.0),
    "iec_vi": ("IEC Very Inverse (VI)", 13.5, 1.0, 0.0),
    "iec_ei": ("IEC Extremely Inverse (EI)", 80.0, 2.0, 0.0),
    "iec_lti": ("IEC Long-Time Inverse (LTI)", 120.0, 1.0, 0.0),
    "ieee_mi": ("IEEE Moderately Inverse (MI)", 0.0515, 0.02, 0.114),
    "ieee_vi": ("IEEE Very Inverse (VI)", 19.61, 2.0, 0.491),
    "ieee_ei": ("IEEE Extremely Inverse (EI)", 28.2, 2.0, 0.1217),
}


def _idmt_time(curve_key: str, psm: float, tms: float) -> float:
    if psm <= 1.0:
        raise ValueError(f"Plug Setting Multiplier (PSM = I/Is = {psm:.2f}) must be > 1.0 to operate.")
    _, k, alpha, c = IDMT_CURVES[curve_key]
    return tms * (k / (psm**alpha - 1.0) + c)


def calc_idmt(args: argparse.Namespace) -> dict[str, Any]:
    label, k, alpha, c = IDMT_CURVES[args.curve]
    psm_ds = args.i_fault / args.i_set
    t_ds = _idmt_time(args.curve, psm_ds, args.tms)

    results = [
        {"item": "Curve Characteristic", "value": label, "limit": f"k={k}, alpha={alpha}, c={c}", "status": "INFO"},
        {"item": "Downstream Relay PSM (I_fault / I_set)", "value": f"{psm_ds:.2f} x Is", "limit": f"If={args.i_fault} A, Is={args.i_set} A", "status": "INFO"},
        {"item": "Downstream Operating Time (t_ds)", "value": f"{t_ds:.3f} s ({t_ds * 1000:.0f} ms)", "limit": f"TMS = {args.tms:.3f}", "status": "INFO"},
    ]

    if args.up_iset > 0:
        psm_up = args.i_fault / args.up_iset
        t_up_target = t_ds + args.margin_s
        unit_time_up = k / (psm_up**alpha - 1.0) + c
        tms_up_exact = t_up_target / unit_time_up
        # Round up to 0.01 step (numerical relay standard)
        tms_up_set = math.ceil(tms_up_exact * 100.0) / 100.0
        t_up_actual = _idmt_time(args.curve, psm_up, tms_up_set)
        actual_margin = t_up_actual - t_ds
        results.extend(
            [
                {"item": "Upstream Relay PSM at Max Downstream Fault", "value": f"{psm_up:.2f} x Is_up", "limit": f"Is_up = {args.up_iset} A", "status": "INFO"},
                {"item": "Target Upstream Operating Time (t_ds + margin)", "value": f"{t_up_target:.3f} s", "limit": f"Grading margin = {args.margin_s:.2f} s", "status": "INFO"},
                {
                    "item": "Required Upstream TMS (rounded to 0.01 step)",
                    "value": f"TMS_up = {tms_up_set:.2f} (exact {tms_up_exact:.4f})",
                    "limit": f"Actual t_up = {t_up_actual:.3f} s, actual margin = {actual_margin:.3f} s",
                    "status": "PASS" if actual_margin >= args.margin_s else "FAIL",
                },
            ]
        )

    notes = [
        "[Industry practice] Typical grading margins: 0.25-0.30 s (numerical-to-numerical with fast CB <= 60 ms), 0.35-0.40 s (mixed/legacy CBs or CT error margin). Check coordination across the ENTIRE fault range (min and max fault currents) and plot full TCC curves in ETAP/PowerFactory!",
        "[Standard requirement] Ensure upstream pickup Is_up >= 1.25 * max load current (with cold-load pickup margin) and verify backup sensitivity for minimum remote-end fault (>= 1.5-2.0x pickup).",
    ]

    return {
        "title": "Protection IDMT Time-Current Operating Time & Grading Check",
        "standards": ["IEC 60255-151", "IEEE Std C37.112", "IEEE Std 242 (Buff Book)"],
        "inputs": {
            "Curve": (label, "-"),
            "Coordination Fault Current (If)": (f"{args.i_fault:.1f}", "A (pri or sec)"),
            "Downstream Pickup (Is) & TMS": (f"{args.i_set:.1f} A / TMS {args.tms}", "-"),
            "Upstream Pickup (Is_up) & Margin": (f"{args.up_iset:.1f} A / {args.margin_s} s" if args.up_iset > 0 else "N/A", "-"),
        },
        "results": results,
        "notes": notes,
    }


# --- 5. Panel Thermal Dissipation (IEC 60890) & Wire Duct Fill ----------------

# IEC 60890 effective cooling surface area coefficients (top, front, back, left, right)
MOUNTING_COEFFS = {
    "free_standing": ("Free-standing all sides", (1.4, 1.8, 1.8, 1.4, 1.4)),
    "wall_mounted": ("Wall-mounted (back blocked)", (1.4, 1.8, 0.0, 1.4, 1.4)),
    "end_suite": ("End of panel suite (1 side + back blocked)", (1.4, 1.8, 0.0, 1.4, 0.0)),
    "middle_suite": ("Middle of suite (both sides + back blocked)", (1.4, 1.8, 0.0, 0.0, 0.0)),
    "middle_free_back": ("Middle of suite (back free for rear access)", (1.4, 1.8, 1.8, 0.0, 0.0)),
}


def calc_panel_check(args: argparse.Namespace) -> dict[str, Any]:
    h, w, d = args.height_m, args.width_m, args.depth_m
    label, (c_top, c_front, c_back, c_left, c_right) = MOUNTING_COEFFS[args.mounting]
    ae = (c_top * w * d) + (c_front * h * w) + (c_back * h * w) + (c_left * h * d) + (c_right * h * d)
    dt_allow = args.tmax_c - args.tamb_c
    if dt_allow <= 0:
        raise ValueError("Max internal temp (--tmax-c) must exceed ambient temp (--tamb-c).")

    # Simplified IEC 60890 natural convection heat dissipation for painted sheet steel (k ~ 5.5 W/(m^2 * K) linearized)
    k_steel = 5.5
    p_nat_max = k_steel * ae * dt_allow
    dt_nat = args.heat_w / (k_steel * ae)
    t_internal_nat = args.tamb_c + dt_nat
    nat_ok = t_internal_nat <= args.tmax_c

    # Required forced fan airflow if natural convection insufficient (V_m3h = 3.1 * P_excess / dT_allow)
    p_excess = max(0.0, args.heat_w - p_nat_max)
    airflow_m3h = (3.1 * args.heat_w) / dt_allow  # Conservative: fan handles full load

    results = [
        {"item": f"Effective Enclosure Cooling Area (Ae — {label})", "value": f"{ae:.2f} m2", "limit": f"{w}W x {d}D x {h}H m", "status": "INFO"},
        {
            "item": "Estimated Internal Temp (Natural Convection Only)",
            "value": f"{t_internal_nat:.1f} C (dT = +{dt_nat:.1f} K)",
            "limit": f"<= {args.tmax_c:.1f} C (Ambient {args.tamb_c:.1f} C; max nat. {p_nat_max:.0f} W)",
            "status": "PASS" if nat_ok else "WARN: FORCED VENTILATION / COOLING NEEDED",
        },
        {
            "item": "Recommended Forced Fan Airflow (if ventilated)",
            "value": f"{airflow_m3h:.1f} m3/h (excess P={p_excess:.0f} W)",
            "limit": "Verify IP filter pressure drop & altitude air density derating",
            "status": "INFO",
        },
    ]

    # Optional wire duct fill factor check
    if args.duct_w_mm > 0 and args.duct_h_mm > 0 and args.wires:
        duct_area = args.duct_w_mm * args.duct_h_mm
        wire_area_tot = 0.0
        wire_count = 0
        for grp in args.wires.split(","):
            grp = grp.strip()
            if not grp:
                continue
            cnt_s, od_s = grp.split(":")
            cnt = int(cnt_s)
            od = float(od_s)
            wire_count += cnt
            wire_area_tot += cnt * (math.pi / 4.0) * (od**2)
        fill_pct = (wire_area_tot / duct_area) * 100.0
        if fill_pct <= 60.0:
            st = "PASS"
        elif fill_pct <= 70.0:
            st = "PASS (NEAR 70% LIMIT — LOW SPARE)"
        else:
            st = "FAIL (> 70% MAX FILL)"
        results.append(
            {
                "item": f"Wire Duct Fill Factor ({wire_count} wires in {args.duct_w_mm:g}x{args.duct_h_mm:g} mm duct)",
                "value": f"{fill_pct:.1f} % ({wire_area_tot:.0f} / {duct_area:.0f} mm2)",
                "limit": "<= 70.0 % max (<= 50-60% preferred for future spares)",
                "status": st,
            }
        )

    notes = [
        "[Standard requirement] IEC 60890 thermal check above is a screening estimate using k=5.5 W/(m2*K) painted steel sheet; verify final panel heat-rise against IEC 61439-1 Cl. 10.10 / vendor thermal calc (Rittal Therm / Schneider ProClima) and IED max ambient rating (typically 55 C).",
        "[Industry practice] In humid tropical substations (ASEAN), ALWAYS include an anti-condensation space heater (typically 50-150 W per cubicle controlled by hygrostat/thermostat at ~60% RH) to prevent moisture flashover and corrosion!",
    ]

    return {
        "title": "Protection/Control Panel Thermal & Wire Duct Fill Check",
        "standards": ["IEC 60890", "IEC 61439-1", "IEC 60529"],
        "inputs": {
            "Cubicle Dimensions (H x W x D)": (f"{h} x {w} x {d}", "m"),
            "Mounting Arrangement": (label, "-"),
            "Internal Heat Load / Ambient / Max Temp": (f"{args.heat_w} W / {args.tamb_c} C / {args.tmax_c} C", "-"),
            "Wire Duct & Wire List (count:OD_mm)": (f"{args.duct_w_mm}x{args.duct_h_mm} mm | {args.wires or 'N/A'}", "-"),
        },
        "results": results,
        "notes": notes,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Ir. Lead EE — Secondary P&C & Panel Calculation Engine")
    p.add_argument("--json", action="store_true")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("ct-check")
    sp.add_argument("--ratio", required=True, help="e.g. '2000/1' or '1200/5'")
    sp.add_argument("--rct-ohm", type=float, required=True)
    sp.add_argument("--if-pri-ka", type=float, required=True)
    sp.add_argument("--lead-len-m", type=float, required=True)
    sp.add_argument("--lead-area-mm2", type=float, default=4.0)
    sp.add_argument("--loop-factor", type=float, default=2.0, help="2 for earth fault (worst case), 1 for 3-ph")
    sp.add_argument("--relay-ohm", type=float, default=0.1)
    sp.add_argument("--contact-ohm", type=float, default=0.05)
    sp.add_argument("--temp-c", type=float, default=75.0)
    sp.add_argument("--k-ss", type=float, default=2.0, help="Steady-state safety factor (typ. 2.0)")
    sp.add_argument("--xr", type=float, default=14.0)
    sp.add_argument("--freq", type=float, default=50.0)
    sp.add_argument("--tm-ms", type=float, default=0.0, help="Time to saturation-free ms (0 = full 1+X/R)")
    sp.add_argument("--remanence", type=float, default=0.0, help="Remanence factor Kr (0..0.8)")
    sp.add_argument("--sn-va", type=float, default=0.0, help="Rated VA for 5P/10P ALF' check")
    sp.add_argument("--alf", type=float, default=0.0, help="Rated ALF for 5P/10P check")
    sp.add_argument("--vk-avail", type=float, default=0.0, help="Available CT knee-point voltage (V)")
    sp.set_defaults(func=calc_ct_check)

    sp = sub.add_parser("high-z")
    sp.add_argument("--ratio", required=True)
    sp.add_argument("--rct-ohm", type=float, required=True)
    sp.add_argument("--if-max-ka", type=float, required=True)
    sp.add_argument("--lead-len-m", type=float, required=True)
    sp.add_argument("--lead-area-mm2", type=float, default=4.0)
    sp.add_argument("--temp-c", type=float, default=75.0)
    sp.add_argument("--iset-a", type=float, default=0.1)
    sp.add_argument("--relay-ohm", type=float, default=0.2)
    sp.add_argument("--safety-factor", type=float, default=1.25)
    sp.add_argument("--vk-avail", type=float, default=0.0)
    sp.add_argument("--n-parallel-cts", type=int, default=4)
    sp.add_argument("--imag-at-vs", type=float, default=0.02)
    sp.add_argument("--imetrosil-at-vs", type=float, default=0.01)
    sp.set_defaults(func=calc_high_z)

    sp = sub.add_parser("dc-trip")
    sp.add_argument("--vn", type=float, default=110.0)
    sp.add_argument("--vbatt-min", type=float, required=True)
    sp.add_argument("--coil-type", default="trip", choices=["trip", "close"])
    sp.add_argument("--coil-w", type=float, default=0.0)
    sp.add_argument("--coil-a", type=float, default=0.0)
    sp.add_argument("--length-m", type=float, required=True)
    sp.add_argument("--area-mm2", type=float, default=2.5)
    sp.add_argument("--temp-c", type=float, default=70.0)
    sp.set_defaults(func=calc_dc_trip)

    sp = sub.add_parser("idmt")
    sp.add_argument("--curve", default="iec_si", choices=list(IDMT_CURVES))
    sp.add_argument("--i-fault", type=float, required=True)
    sp.add_argument("--i-set", type=float, required=True)
    sp.add_argument("--tms", type=float, required=True)
    sp.add_argument("--up-iset", type=float, default=0.0)
    sp.add_argument("--margin-s", type=float, default=0.30)
    sp.set_defaults(func=calc_idmt)

    sp = sub.add_parser("panel-check")
    sp.add_argument("--height-m", type=float, default=2.2)
    sp.add_argument("--width-m", type=float, default=0.8)
    sp.add_argument("--depth-m", type=float, default=0.8)
    sp.add_argument("--mounting", default="middle_suite", choices=list(MOUNTING_COEFFS))
    sp.add_argument("--heat-w", type=float, required=True)
    sp.add_argument("--tamb-c", type=float, default=40.0)
    sp.add_argument("--tmax-c", type=float, default=55.0)
    sp.add_argument("--duct-w-mm", type=float, default=0.0)
    sp.add_argument("--duct-h-mm", type=float, default=0.0)
    sp.add_argument("--wires", default="", help="Comma-separated 'count:OD_mm', e.g. '40:4.2,30:3.4'")
    sp.set_defaults(func=calc_panel_check)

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
