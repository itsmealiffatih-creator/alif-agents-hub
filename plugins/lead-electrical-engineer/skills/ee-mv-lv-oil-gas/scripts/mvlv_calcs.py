#!/usr/bin/env python3
"""
MV/LV Distribution & Oil & Gas Facility Calculation Engine (Ir. Lead EE).

Covers:
1. MV/LV Cable Sizing (IEC 60364-5-52 / IEC 60502 / IEC 60287 / IEC 60949)
2. Motor Starting Voltage Dip & Torque Derating (IEC 60034 / IEEE 399)
3. DC Battery & Charger Sizing (IEEE 485 Lead-Acid / IEEE 1115 Ni-Cd / IEEE 946)
4. Load List Demand & UPS/Transformer/DG Sizing (O&G Continuous/Intermittent/Standby)
5. Intrinsic Safety (IS) Loop Entity Check (IEC 60079-14)
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from typing import Any

SQRT3 = math.sqrt(3.0)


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


# --- 1. MV/LV Cable Sizing (IEC 60364-5-52 / IEC 60502 / IEC 60949) -----------

# Typical IEC 60364-5-52 / IEC 60502 Cu XLPE 90C multicore/3-core reference values in air (30 C)
# Format: size_mm2: (Iz_air_30C_A, R_90C_ohm_per_km, X_50Hz_ohm_per_km)
# NOTE: Representative IEC catalogue averages — ALWAYS confirm against final vendor cable datasheet!
CU_XLPE_REF = {
    1.5: (23, 15.43, 0.115),
    2.5: (31, 9.45, 0.107),
    4.0: (42, 5.88, 0.101),
    6.0: (54, 3.93, 0.095),
    10.0: (75, 2.33, 0.090),
    16.0: (100, 1.47, 0.086),
    25.0: (127, 0.927, 0.085),
    35.0: (158, 0.668, 0.082),
    50.0: (192, 0.494, 0.081),
    70.0: (246, 0.342, 0.079),
    95.0: (298, 0.247, 0.078),
    120.0: (346, 0.196, 0.076),
    150.0: (399, 0.159, 0.076),
    185.0: (456, 0.128, 0.075),
    240.0: (538, 0.098, 0.074),
    300.0: (621, 0.080, 0.073),
    400.0: (720, 0.064, 0.072),
    500.0: (825, 0.052, 0.072),
    630.0: (945, 0.042, 0.071),
}

ADIABATIC_K = {
    "cu_xlpe": ("Copper / XLPE (90->250 C)", 143.0, 1.0, 1.0),
    "cu_epr": ("Copper / EPR (90->250 C)", 143.0, 1.0, 1.0),
    "cu_pvc": ("Copper / PVC (70->160 C)", 115.0, 0.82, 0.94),  # Iz scale ~0.82, R70/R90 ~0.94
    "al_xlpe": ("Aluminum / XLPE (90->250 C)", 94.0, 0.78, 1.64),
    "al_pvc": ("Aluminum / PVC (70->160 C)", 76.0, 0.64, 1.54),
}


def calc_cable(args: argparse.Namespace) -> dict[str, Any]:
    v_v = args.voltage_v
    pf = args.pf
    eff = args.eff
    length_km = args.length_m / 1000.0
    phases = args.phases

    if args.current_a > 0:
        ib = args.current_a
    else:
        if phases == 3:
            ib = (args.power_kw * 1000.0) / (SQRT3 * v_v * pf * eff)
        else:
            ib = (args.power_kw * 1000.0) / (v_v * pf * eff)

    k_tot = args.k_amb * args.k_grp * args.k_soil * args.k_depth
    mat_label, k_sc, iz_scale, r_scale = ADIABATIC_K[args.material]
    s_min_sc = (args.ik_ka * 1000.0 * math.sqrt(args.tk_s)) / k_sc if args.ik_ka > 0 else 0.0

    sin_phi = math.sqrt(max(0.0, 1.0 - pf**2))
    ph_mult = SQRT3 if phases == 3 else 2.0
    x_freq_scale = args.freq / 50.0

    # Candidate sizes to evaluate
    if args.size_mm2 > 0:
        candidates = [args.size_mm2]
    else:
        candidates = sorted(CU_XLPE_REF.keys())

    n_runs = args.runs
    chosen = None
    for sz in candidates:
        if args.iz_tab > 0 and args.r_ohm_km > 0:
            iz_base, r_km, x_km = args.iz_tab, args.r_ohm_km, args.x_ohm_km
        else:
            if sz not in CU_XLPE_REF:
                raise ValueError(f"Size {sz} mm2 not in built-in table; pass --iz-tab, --r-ohm-km, --x-ohm-km.")
            iz0, r0, x0 = CU_XLPE_REF[sz]
            iz_base = iz0 * iz_scale
            r_km = r0 * r_scale
            x_km = x0 * x_freq_scale

        iz_derated_tot = n_runs * iz_base * k_tot
        dv_run_v = (ph_mult * ib * length_km * (r_km * pf + x_km * sin_phi)) / n_runs
        dv_run_pct = (dv_run_v / v_v) * 100.0

        ok_amp = iz_derated_tot >= ib
        ok_vd = dv_run_pct <= args.vd_limit_pct
        ok_sc = (sz * n_runs) >= s_min_sc  # Note: verify per-run SC if single cable fault possible!
        ok_sc_per_run = sz >= s_min_sc

        dv_start_pct = 0.0
        ok_start = True
        if args.start_mult > 0:
            i_start = ib * args.start_mult
            sp = args.start_pf
            ss = math.sqrt(max(0.0, 1.0 - sp**2))
            dv_start_v = (ph_mult * i_start * length_km * (r_km * sp + x_km * ss)) / n_runs
            dv_start_pct = (dv_start_v / v_v) * 100.0
            ok_start = dv_start_pct <= args.start_vd_limit_pct

        chosen = {
            "size_mm2": sz,
            "iz_base": iz_base,
            "iz_derated_tot": iz_derated_tot,
            "r_km": r_km,
            "x_km": x_km,
            "dv_run_v": dv_run_v,
            "dv_run_pct": dv_run_pct,
            "dv_start_pct": dv_start_pct,
            "ok_amp": ok_amp,
            "ok_vd": ok_vd,
            "ok_sc_per_run": ok_sc_per_run,
            "ok_sc_total": ok_sc,
            "ok_start": ok_start,
        }
        if args.size_mm2 > 0 or (ok_amp and ok_vd and ok_sc_per_run and ok_start):
            break

    assert chosen is not None
    sz = chosen["size_mm2"]
    results = [
        {"item": "Design Load Current (Ib)", "value": f"{ib:.2f} A", "limit": f"{phases}-ph @ {v_v:.0f} V, PF={pf}", "status": "INFO"},
        {"item": "Total Derating Factor (K_total)", "value": f"{k_tot:.4f}", "limit": f"k_amb={args.k_amb}, k_grp={args.k_grp}, k_soil={args.k_soil}, k_depth={args.k_depth}", "status": "INFO"},
        {"item": "Selected / Checked Cable Configuration", "value": f"{n_runs} x {sz:g} mm2 ({mat_label})", "limit": f"R={chosen['r_km']:.4f}, X={chosen['x_km']:.4f} ohm/km", "status": "INFO"},
        {
            "item": "Derated Ampacity (Iz_derated)",
            "value": f"{chosen['iz_derated_tot']:.1f} A (tab {chosen['iz_base']:.1f} A/run)",
            "limit": f">= Ib = {ib:.2f} A (Util: {ib / chosen['iz_derated_tot'] * 100:.1f}%)",
            "status": "PASS" if chosen["ok_amp"] else "FAIL",
        },
        {
            "item": "Running Voltage Drop (dV_run)",
            "value": f"{chosen['dv_run_v']:.2f} V ({chosen['dv_run_pct']:.2f} %)",
            "limit": f"<= {args.vd_limit_pct:.2f} %",
            "status": "PASS" if chosen["ok_vd"] else "FAIL",
        },
    ]

    if args.start_mult > 0:
        results.append(
            {
                "item": f"Motor Starting Cable Voltage Drop ({args.start_mult}x Ib)",
                "value": f"{chosen['dv_start_pct']:.2f} %",
                "limit": f"<= {args.start_vd_limit_pct:.2f} %",
                "status": "PASS" if chosen["ok_start"] else "FAIL",
            }
        )

    if args.ik_ka > 0:
        results.append(
            {
                "item": "Min Adiabatic Short-Circuit Area (per faulted run)",
                "value": f"{s_min_sc:.1f} mm2 (Selected: {sz:g} mm2/run)",
                "limit": f"Ik={args.ik_ka} kA, tk={args.tk_s} s, k={k_sc:.0f}",
                "status": "PASS" if chosen["ok_sc_per_run"] else "FAIL",
            }
        )

    notes = [
        "[Industry practice] Built-in Iz, R, X tables are representative IEC 60364-5-52 / IEC 60502 air-installation averages (Method E/F @ 30 C). Always confirm final values against OEM vendor cable datasheet and actual installation method (buried/duct/tray) per IEC 60287!",
        "[Standard requirement] For parallel runs (N > 1), verify single-cable short-circuit withstand (fault occurring on one parallel cable before feeder breaker clears) AND symmetrical cable layout (trefoil / transposed flat) for equal current sharing.",
        "[Safety] For LV circuits, also verify Earth Fault Loop Impedance Zs against protective device disconnection time (0.4 s final / 5 s distribution per IEC 60364-4-41).",
    ]

    return {
        "title": "MV/LV Power Cable Sizing & Verification",
        "standards": ["IEC 60364-5-52", "IEC 60502-1/-2", "IEC 60287", "IEC 60949"],
        "inputs": {
            "Power / Current": (f"{args.power_kw} kW" if args.current_a <= 0 else f"{args.current_a} A", "-"),
            "Voltage / Phases / Freq": (f"{v_v:.0f} V / {phases}-ph / {args.freq:.0f} Hz", "-"),
            "Route Length (L)": (f"{args.length_m:.1f}", "m"),
            "Cable Type": (mat_label, "-"),
            "Fault Duty (Ik / tk)": (f"{args.ik_ka} kA / {args.tk_s} s" if args.ik_ka > 0 else "Not checked", "-"),
        },
        "results": results,
        "notes": notes,
    }


# --- 2. Motor Starting Voltage Dip (IEC 60034 / IEEE 399) ---------------------

STARTER_MULT = {
    "dol": ("Direct-On-Line (DOL)", 1.0),
    "star_delta": ("Star-Delta (Y-D)", 1.0 / 3.0),
    "soft_starter": ("Soft Starter (current limited)", None),
    "vsd": ("VSD / VFD", None),
}


def calc_motor_start(args: argparse.Namespace) -> dict[str, Any]:
    v_kv = args.voltage_kv
    v_v = v_kv * 1000.0
    i_flc = (args.motor_kw * 1000.0) / (SQRT3 * v_v * args.pf * args.eff)

    starter_label, mult_fixed = STARTER_MULT[args.starter]
    if args.starter == "soft_starter":
        eff_mult = args.starter_limit_mult if args.starter_limit_mult > 0 else 3.5
    elif args.starter == "vsd":
        eff_mult = args.starter_limit_mult if args.starter_limit_mult > 0 else 1.3
    else:
        assert mult_fixed is not None
        eff_mult = args.lrc_mult * mult_fixed

    i_start_nom = i_flc * eff_mult  # at 1.0 pu voltage
    # Motor locked-rotor impedance at nominal voltage
    z_m_mag = (v_v / SQRT3) / i_start_nom
    sp = args.start_pf
    ss = math.sqrt(max(0.0, 1.0 - sp**2))
    z_motor = complex(z_m_mag * sp, z_m_mag * ss)

    # Upstream grid impedance referred to motor bus (assume X/R = 10)
    if args.grid_sk_mva > 0:
        z_g_mag = (v_kv**2) / args.grid_sk_mva
        r_g = z_g_mag / math.sqrt(1.0 + 10.0**2)
        z_grid = complex(r_g, 10.0 * r_g)
    else:
        z_grid = 0j

    # Transformer impedance referred to motor bus
    if args.tx_mva > 0 and args.tx_uk_pct > 0:
        z_tx_mag = (args.tx_uk_pct / 100.0) * ((v_kv**2) / args.tx_mva)
        xr_tx = args.tx_xr
        r_tx = z_tx_mag / math.sqrt(1.0 + xr_tx**2)
        z_tx = complex(r_tx, xr_tx * r_tx)
    else:
        z_tx = 0j

    z_source = z_grid + z_tx
    z_cable = complex(args.cable_r_ohm, args.cable_x_ohm)

    z_total = z_source + z_cable + z_motor
    v_bus_pu = abs((z_cable + z_motor) / z_total)
    v_term_pu = abs(z_motor / z_total)
    dip_bus_pct = (1.0 - v_bus_pu) * 100.0
    dip_term_pct = (1.0 - v_term_pu) * 100.0
    i_start_actual = i_start_nom * v_term_pu
    torque_pu = v_term_pu**2

    results = [
        {"item": "Motor Full-Load Current (FLC)", "value": f"{i_flc:.1f} A", "limit": f"{args.motor_kw} kW @ {v_kv} kV", "status": "INFO"},
        {"item": f"Effective Starting Current @ 1.0 pu ({starter_label})", "value": f"{i_start_nom:.1f} A ({eff_mult:.2f}x FLC)", "limit": f"Actual depressed I_start = {i_start_actual:.1f} A", "status": "INFO"},
        {"item": "Source Impedance |Z_grid + Z_tx|", "value": f"{abs(z_source):.4f} ohm", "limit": f"Z_cable={abs(z_cable):.4f}, Z_motor={abs(z_motor):.4f} ohm", "status": "INFO"},
        {
            "item": "Switchgear Bus Voltage During Start (Dip %)",
            "value": f"{v_bus_pu * 100:.2f} % (Dip: {dip_bus_pct:.2f} %)",
            "limit": f"Dip <= {args.bus_dip_limit_pct:.1f} % (typ. 10-15% per IEC/Shell DEP)",
            "status": "PASS" if dip_bus_pct <= args.bus_dip_limit_pct else "FAIL",
        },
        {
            "item": "Motor Terminal Voltage During Start (Dip %)",
            "value": f"{v_term_pu * 100:.2f} % (Dip: {dip_term_pct:.2f} %)",
            "limit": f"Dip <= {args.term_dip_limit_pct:.1f} % (typ. 15-20% max)",
            "status": "PASS" if dip_term_pct <= args.term_dip_limit_pct else "FAIL",
        },
        {
            "item": "Available Motor Starting Torque Factor (V_term^2)",
            "value": f"{torque_pu * 100:.1f} % of rated locked-rotor torque",
            "limit": "Verify >= 1.10x driven load torque curve across 0-100% speed",
            "status": "PASS" if torque_pu >= 0.64 else "WARN: CHECK ACCELERATION TIME",
        },
    ]

    notes = [
        "[Industry practice] Verify contactor drop-out voltage (~70-75% Vn) on adjacent running motors and check thermal locked-rotor withstand time (tE / stall time) against acceleration time in ETAP/PowerFactory.",
        "[Engineering judgement] Existing pre-load on the bus increases voltage dip slightly (typically +1-3%); include dynamic load & generator AVR response in detailed motor starting study.",
    ]

    return {
        "title": "Motor Starting Voltage Dip & Torque Check",
        "standards": ["IEC 60034-1", "IEEE Std 399 (Brown Book)", "Shell DEP / O&G Practice"],
        "inputs": {
            "Motor Rating / Voltage": (f"{args.motor_kw} kW / {v_kv} kV", "-"),
            "Starter Type / LRC Ratio": (f"{starter_label} / {args.lrc_mult}x", "-"),
            "Transformer (MVA / uk%)": (f"{args.tx_mva} MVA / {args.tx_uk_pct}%" if args.tx_mva > 0 else "None", "-"),
            "Upstream Grid Sk''": (f"{args.grid_sk_mva} MVA" if args.grid_sk_mva > 0 else "Infinite", "-"),
            "Feeder Cable (R + jX)": (f"{args.cable_r_ohm} + j{args.cable_x_ohm}", "ohm"),
        },
        "results": results,
        "notes": notes,
    }


# --- 3. DC Battery & Charger Sizing (IEEE 485 / IEEE 1115 / IEEE 946) ---------

CHEM_PROPS = {
    # label, v_cell_nom, v_float, v_boost, v_eod_min, keff_charger, default_aging
    "lead_acid_vla": ("Lead-Acid VLA (Plante/Tubular)", 2.0, 2.23, 2.35, 1.80, 1.10, 1.25),
    "lead_acid_vrla": ("Lead-Acid VRLA (AGM/Gel)", 2.0, 2.27, 2.35, 1.80, 1.10, 1.25),
    "nicd": ("Nickel-Cadmium (Ni-Cd Pocket Plate)", 1.2, 1.42, 1.55, 1.05, 1.20, 1.25),
}


def _parse_periods(raw: str) -> list[tuple[float, float]]:
    out = []
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        dur_s, amp_s = part.split(":")
        out.append((float(dur_s), float(amp_s)))
    if not out:
        raise ValueError("Provide at least one period as 'minutes:amps', e.g. '1:85,59:35,420:20'.")
    return out


def _temp_factor(chem: str, temp_c: float) -> float:
    """IEEE 485 / IEEE 1115 representative temperature derating factor KT (baseline 25 C)."""
    if temp_c >= 25.0:
        return 1.0
    if chem.startswith("lead_acid"):
        # ~1% loss per deg C below 25 C -> KT approx 1 / (1 - 0.009*(25-T))
        return round(1.0 / max(0.5, 1.0 - 0.009 * (25.0 - temp_c)), 3)
    # Ni-Cd performs much better at cold temps (~0.4% per deg C below 20 C)
    if temp_c >= 20.0:
        return 1.0
    return round(1.0 / max(0.6, 1.0 - 0.005 * (20.0 - temp_c)), 3)


def calc_battery(args: argparse.Namespace) -> dict[str, Any]:
    periods = _parse_periods(args.periods)
    label, v_nom_c, v_flt_c, v_bst_c, v_eod_c, keff, _ = CHEM_PROPS[args.chem]

    total_min = sum(d for d, _ in periods)
    total_ah_raw = sum((d / 60.0) * a for d, a in periods)
    peak_a = max(a for _, a in periods)
    # Continuous steady load assumed as longest / final period current unless overridden
    i_cont = args.cont_load_a if args.cont_load_a > 0 else periods[-1][1]

    kt = args.kt_override if args.kt_override > 0 else _temp_factor(args.chem, args.temp_c)
    # Discharge rate screening factor when OEM Kt/Rt curve is not yet supplied
    rate_factor = args.rate_factor
    ah_uncorr = total_ah_raw * rate_factor
    ah_req = ah_uncorr * kt * args.design_margin * args.aging

    std_ah = [20, 30, 40, 50, 65, 80, 100, 125, 150, 180, 200, 250, 300, 350, 400, 500, 600, 800, 1000, 1200, 1500, 2000]
    ah_sel = next((c for c in std_ah if c >= ah_req), math.ceil(ah_req / 100.0) * 100)

    # Cell count & voltage window check (typical DC window: 85% - 110% Vn)
    v_min_sys = args.vn * (args.vmin_pct / 100.0)
    v_max_sys = args.vn * (args.vmax_pct / 100.0)
    n_cells_min = math.ceil(v_min_sys / v_eod_c)
    n_cells_max_flt = math.floor(v_max_sys / v_flt_c)
    n_cells_rec = min(max(n_cells_min, round(args.vn / v_nom_c)), n_cells_max_flt) if n_cells_max_flt >= n_cells_min else n_cells_min
    v_eod_bank = n_cells_rec * v_eod_c
    v_flt_bank = n_cells_rec * v_flt_c
    v_bst_bank = n_cells_rec * v_bst_c
    need_dropper = v_bst_bank > v_max_sys

    # Charger sizing (IEEE 946)
    i_chg_req = i_cont + (keff * ah_sel) / args.recharge_h
    # Include 10% charger margin
    i_chg_design = i_chg_req * 1.10
    std_chg = [10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 125, 150, 200, 250, 300]
    i_chg_sel = next((c for c in std_chg if c >= i_chg_design), math.ceil(i_chg_design / 50.0) * 50)

    results = [
        {"item": "Duty Cycle Total Autonomy / Raw Ah", "value": f"{total_min / 60.0:.2f} h / {total_ah_raw:.1f} Ah (Peak: {peak_a:.1f} A)", "limit": f"{len(periods)} load periods", "status": "INFO"},
        {"item": "Sizing Multipliers (Rate * KT * DM * Aging)", "value": f"{rate_factor:.2f} * {kt:.3f} * {args.design_margin:.2f} * {args.aging:.2f} = {rate_factor * kt * args.design_margin * args.aging:.3f}", "limit": f"Min Temp = {args.temp_c} C", "status": "INFO"},
        {"item": "Required Battery Capacity (C_req)", "value": f"{ah_req:.1f} Ah -> Select >= {ah_sel} Ah", "limit": f"{label}", "status": "INFO"},
        {
            "item": "Recommended Cell Count & Voltage Window",
            "value": f"{n_cells_rec} cells (EOD={v_eod_bank:.1f}V, Float={v_flt_bank:.1f}V, Boost={v_bst_bank:.1f}V)",
            "limit": f"System window: {v_min_sys:.1f} V to {v_max_sys:.1f} V",
            "status": "WARN: DROPPER DIODES NEEDED ON BOOST" if need_dropper else "PASS",
        },
        {
            "item": f"Required Battery Charger Output ({args.recharge_h:.0f} h recharge)",
            "value": f"{i_chg_req:.1f} A (+10% = {i_chg_design:.1f} A -> Select >= {i_chg_sel} A)",
            "limit": f"I_cont={i_cont:.1f} A, Keff={keff:.2f}",
            "status": "INFO",
        },
    ]

    notes = [
        "[Standard requirement] Final cell selection MUST run the exact IEEE 485 (Lead-Acid Kt) or IEEE 1115 (Ni-Cd Rt) multi-section table using the OEM manufacturer's cell discharge curves — especially if a high 1-minute CB tripping/inrush load occurs at the END of the autonomy period!",
        "⚠️ [Safety] Battery rooms require forced/natural hydrogen ventilation sizing per IEC 62485-2, eye-wash/safety shower, acid/alkali resistant flooring, and explosion-proof lighting/exhaust where applicable.",
    ]
    if need_dropper:
        notes.append(
            f"[Industry practice] Boost voltage ({v_bst_bank:.1f} V) exceeds max load bus limit ({v_max_sys:.1f} V) — specify automatic silicon voltage-dropping diodes or float-only charging per IEC/utility spec."
        )

    return {
        "title": f"DC Battery & Charger Sizing ({label})",
        "standards": ["IEEE Std 485-2020", "IEEE Std 1115-2014", "IEEE Std 946", "IEC 62485-2"],
        "inputs": {
            "Chemistry / Nominal DC Voltage": (f"{label} / {args.vn:.0f} V DC", "-"),
            "Duty Cycle Periods (min:A)": (args.periods, "-"),
            "Minimum Electrolyte Temp": (f"{args.temp_c:.1f}", "deg C"),
            "Design Margin / Aging / Rate Factor": (f"{args.design_margin} / {args.aging} / {rate_factor}", "-"),
            "Recharge Time": (f"{args.recharge_h:.1f}", "h"),
        },
        "results": results,
        "notes": notes,
    }


# --- 4. Load List Demand & UPS / Transformer / DG Sizing ----------------------


def calc_load_list(args: argparse.Namespace) -> dict[str, Any]:
    p_cont = args.cont_kw * args.df_cont
    p_int = args.int_kw * args.df_int
    p_stby = args.stby_kw * args.df_stby
    p_oper = p_cont + p_int + p_stby
    pf = args.pf
    s_oper_kva = p_oper / pf
    q_oper_kvar = math.sqrt(max(0.0, s_oper_kva**2 - p_oper**2))

    margin_mult = 1.0 + args.margin_pct / 100.0
    p_design = p_oper * margin_mult
    s_design_kva = s_oper_kva * margin_mult

    # Standard ratings (kVA)
    std_kva = [10, 15, 20, 30, 40, 50, 60, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000, 12500, 16000, 20000]
    if args.redundancy == "n":
        unit_req = s_design_kva
        cfg_desc = "1 x 100% (N)"
    elif args.redundancy == "n_plus_1":
        unit_req = s_design_kva / max(1, args.n_running)
        cfg_desc = f"{args.n_running + 1} x {100 / args.n_running:.0f}% (N+1)"
    else:  # 2n
        unit_req = s_design_kva
        cfg_desc = "2 x 100% (2N)"
    unit_sel = next((r for r in std_kva if r >= unit_req), math.ceil(unit_req / 500.0) * 500)

    results = [
        {"item": "Operating Active Power (P_oper)", "value": f"{p_oper:.1f} kW", "limit": f"Cont={p_cont:.1f} + Int={p_int:.1f} + Stby={p_stby:.1f} kW", "status": "INFO"},
        {"item": "Operating Reactive / Apparent Power", "value": f"{q_oper_kvar:.1f} kVAR / {s_oper_kva:.1f} kVA", "limit": f"Overall PF = {pf:.2f}", "status": "INFO"},
        {"item": f"Design Load (+{args.margin_pct:.0f}% growth/design margin)", "value": f"{p_design:.1f} kW / {s_design_kva:.1f} kVA", "limit": "Compare vs utility / plant supply basis", "status": "INFO"},
        {"item": f"Recommended Equipment Sizing ({cfg_desc})", "value": f"Unit >= {unit_req:.1f} kVA -> Select {unit_sel} kVA per unit", "limit": "Standard IEC/ISO kVA frame", "status": "INFO"},
    ]

    notes = [
        "[Industry practice] Typical O&G load factors (Shell DEP / Petronas PTS): Continuous = 0.85-1.0, Intermittent = 0.30-0.50, Standby = 0.0-0.10 (verify exact contract Electrical Design Basis!).",
        "[Engineering judgement] For UPS sizing, also verify active power kW rating (modern UPS PF=0.9 or 1.0, legacy PF=0.8), non-linear crest factor (<= 3:1), and largest branch fuse/MCB fault-clearing capability on inverter vs static bypass!",
    ]

    return {
        "title": "Electrical Load List Demand & Supply Equipment Sizing",
        "standards": ["IEC 60364", "Shell DEP / O&G Electrical Design Basis", "IEEE 141 / 399"],
        "inputs": {
            "Connected Loads (Cont / Int / Stby)": (f"{args.cont_kw} / {args.int_kw} / {args.stby_kw}", "kW"),
            "Duty/Diversity Factors (C / I / S)": (f"{args.df_cont} / {args.df_int} / {args.df_stby}", "-"),
            "Overall Power Factor / Design Margin": (f"{pf} / {args.margin_pct}%", "-"),
            "Redundancy Philosophy": (cfg_desc, "-"),
        },
        "results": results,
        "notes": notes,
    }


# --- 5. Intrinsic Safety (IS) Loop Entity Verification (IEC 60079-14) ---------


def calc_is_loop(args: argparse.Namespace) -> dict[str, Any]:
    c_cab = (args.length_m / 1000.0) * args.c_per_km  # uF
    l_cab = (args.length_m / 1000.0) * args.l_per_km  # mH

    c_tot = args.ci + c_cab
    l_tot = args.li + l_cab

    # IEC 60079-14 Clause 16.2.4.2 combined C & L 50% rule check
    both_significant = (args.ci > 0.01 * args.co) and (args.li > 0.01 * args.lo)
    co_limit = 0.5 * args.co if both_significant else args.co
    lo_limit = 0.5 * args.lo if both_significant else args.lo

    chk_u = args.uo <= args.ui
    chk_i = args.io <= args.ii
    chk_p = args.po <= args.pi
    chk_c = c_tot <= co_limit
    chk_l = l_tot <= lo_limit
    all_ok = chk_u and chk_i and chk_p and chk_c and chk_l

    results = [
        {"item": "Voltage Check (Uo <= Ui)", "value": f"Uo = {args.uo:.2f} V", "limit": f"<= Ui = {args.ui:.2f} V", "status": "PASS" if chk_u else "FAIL"},
        {"item": "Current Check (Io <= Ii)", "value": f"Io = {args.io:.2f} mA", "limit": f"<= Ii = {args.ii:.2f} mA", "status": "PASS" if chk_i else "FAIL"},
        {"item": "Power Check (Po <= Pi)", "value": f"Po = {args.po:.3f} W", "limit": f"<= Pi = {args.pi:.3f} W", "status": "PASS" if chk_p else "FAIL"},
        {
            "item": "Capacitance Check (Ci + Cc <= Co_eff)",
            "value": f"{args.ci:.4f} + {c_cab:.4f} = {c_tot:.4f} uF",
            "limit": f"<= {co_limit:.4f} uF ({'50% rule active!' if both_significant else 'full Co'})",
            "status": "PASS" if chk_c else "FAIL",
        },
        {
            "item": "Inductance Check (Li + Lc <= Lo_eff)",
            "value": f"{args.li:.4f} + {l_cab:.4f} = {l_tot:.4f} mH",
            "limit": f"<= {lo_limit:.4f} mH ({'50% rule active!' if both_significant else 'full Lo'})",
            "status": "PASS" if chk_l else "FAIL",
        },
        {
            "item": "OVERALL IS LOOP VERIFICATION",
            "value": "COMPLIANT" if all_ok else "NON-COMPLIANT",
            "limit": "All 5 IEC 60079-14 entity conditions must PASS",
            "status": "PASS" if all_ok else "FAIL",
        },
    ]

    notes = [
        "⚠️ [Standard requirement] Verify matching EPL / Zone (Ex ia for Zone 0, Ex ib for Zone 1) and Gas Group (IIC/IIB/IIA) on BOTH the barrier/isolator certificate and the field apparatus certificate!",
        "[Standard requirement] If both Ci > 1% Co AND Li > 1% Lo, IEC 60079-14 Cl. 16.2.4.2 mandates reducing permissible Co and Lo to 50% (unless the barrier certificate explicitly specifies combined Co/Lo tables for linear/trapezoidal sources).",
        "[Industry practice] If cable C/L parameters are unknown from vendor datasheet, IEC 60079-14 permits conservative defaults of 200 pF/m (0.20 uF/km) and 1 uH/m (1.0 mH/km).",
    ]

    return {
        "title": "Intrinsic Safety (IS) Loop Entity Parameter Verification",
        "standards": ["IEC 60079-14", "IEC 60079-11", "IEC 60079-25"],
        "inputs": {
            "Barrier / Associated Apparatus (Uo/Io/Po/Co/Lo)": (f"{args.uo}V / {args.io}mA / {args.po}W / {args.co}uF / {args.lo}mH", "-"),
            "Field Apparatus (Ui/Ii/Pi/Ci/Li)": (f"{args.ui}V / {args.ii}mA / {args.pi}W / {args.ci}uF / {args.li}mH", "-"),
            "Cable Length & Unit C / L": (f"{args.length_m} m | {args.c_per_km} uF/km | {args.l_per_km} mH/km", "-"),
        },
        "results": results,
        "notes": notes,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Ir. Lead EE — MV/LV & Oil & Gas Calculation Engine")
    p.add_argument("--json", action="store_true")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("cable")
    sp.add_argument("--power-kw", type=float, default=0.0)
    sp.add_argument("--current-a", type=float, default=0.0)
    sp.add_argument("--voltage-v", type=float, required=True)
    sp.add_argument("--phases", type=int, default=3, choices=[1, 3])
    sp.add_argument("--freq", type=float, default=50.0)
    sp.add_argument("--pf", type=float, default=0.85)
    sp.add_argument("--eff", type=float, default=0.95)
    sp.add_argument("--length-m", type=float, required=True)
    sp.add_argument("--material", default="cu_xlpe", choices=list(ADIABATIC_K))
    sp.add_argument("--size-mm2", type=float, default=0.0, help="Specific size to check (0 = auto-select)")
    sp.add_argument("--runs", type=int, default=1)
    sp.add_argument("--k-amb", type=float, default=1.0)
    sp.add_argument("--k-grp", type=float, default=1.0)
    sp.add_argument("--k-soil", type=float, default=1.0)
    sp.add_argument("--k-depth", type=float, default=1.0)
    sp.add_argument("--ik-ka", type=float, default=0.0)
    sp.add_argument("--tk-s", type=float, default=0.2)
    sp.add_argument("--vd-limit-pct", type=float, default=3.0)
    sp.add_argument("--start-mult", type=float, default=0.0)
    sp.add_argument("--start-pf", type=float, default=0.25)
    sp.add_argument("--start-vd-limit-pct", type=float, default=10.0)
    sp.add_argument("--iz-tab", type=float, default=0.0)
    sp.add_argument("--r-ohm-km", type=float, default=0.0)
    sp.add_argument("--x-ohm-km", type=float, default=0.0)
    sp.set_defaults(func=calc_cable)

    sp = sub.add_parser("motor-start")
    sp.add_argument("--motor-kw", type=float, required=True)
    sp.add_argument("--voltage-kv", type=float, required=True)
    sp.add_argument("--pf", type=float, default=0.88)
    sp.add_argument("--eff", type=float, default=0.95)
    sp.add_argument("--lrc-mult", type=float, default=6.0)
    sp.add_argument("--start-pf", type=float, default=0.20)
    sp.add_argument("--starter", default="dol", choices=list(STARTER_MULT))
    sp.add_argument("--starter-limit-mult", type=float, default=0.0)
    sp.add_argument("--tx-mva", type=float, default=0.0)
    sp.add_argument("--tx-uk-pct", type=float, default=0.0)
    sp.add_argument("--tx-xr", type=float, default=10.0)
    sp.add_argument("--grid-sk-mva", type=float, default=0.0)
    sp.add_argument("--cable-r-ohm", type=float, default=0.0)
    sp.add_argument("--cable-x-ohm", type=float, default=0.0)
    sp.add_argument("--bus-dip-limit-pct", type=float, default=15.0)
    sp.add_argument("--term-dip-limit-pct", type=float, default=20.0)
    sp.set_defaults(func=calc_motor_start)

    sp = sub.add_parser("battery")
    sp.add_argument("--chem", default="nicd", choices=list(CHEM_PROPS))
    sp.add_argument("--vn", type=float, default=110.0)
    sp.add_argument("--periods", required=True, help="Comma-separated 'minutes:amps', e.g. '1:85,59:35,420:20'")
    sp.add_argument("--cont-load-a", type=float, default=0.0)
    sp.add_argument("--temp-c", type=float, default=25.0)
    sp.add_argument("--kt-override", type=float, default=0.0)
    sp.add_argument("--rate-factor", type=float, default=1.10, help="Screening factor for discharge rate (verify vendor Kt/Rt)")
    sp.add_argument("--design-margin", type=float, default=1.15)
    sp.add_argument("--aging", type=float, default=1.25)
    sp.add_argument("--recharge-h", type=float, default=8.0)
    sp.add_argument("--vmin-pct", type=float, default=85.0)
    sp.add_argument("--vmax-pct", type=float, default=110.0)
    sp.set_defaults(func=calc_battery)

    sp = sub.add_parser("load-list")
    sp.add_argument("--cont-kw", type=float, required=True)
    sp.add_argument("--int-kw", type=float, default=0.0)
    sp.add_argument("--stby-kw", type=float, default=0.0)
    sp.add_argument("--df-cont", type=float, default=1.0)
    sp.add_argument("--df-int", type=float, default=0.4)
    sp.add_argument("--df-stby", type=float, default=0.1)
    sp.add_argument("--pf", type=float, default=0.85)
    sp.add_argument("--margin-pct", type=float, default=15.0)
    sp.add_argument("--redundancy", default="n_plus_1", choices=["n", "n_plus_1", "2n"])
    sp.add_argument("--n-running", type=int, default=2)
    sp.set_defaults(func=calc_load_list)

    sp = sub.add_parser("is-loop")
    sp.add_argument("--uo", type=float, required=True)
    sp.add_argument("--io", type=float, required=True)
    sp.add_argument("--po", type=float, required=True)
    sp.add_argument("--co", type=float, required=True)
    sp.add_argument("--lo", type=float, required=True)
    sp.add_argument("--ui", type=float, required=True)
    sp.add_argument("--ii", type=float, required=True)
    sp.add_argument("--pi", type=float, required=True)
    sp.add_argument("--ci", type=float, default=0.0)
    sp.add_argument("--li", type=float, default=0.0)
    sp.add_argument("--length-m", type=float, required=True)
    sp.add_argument("--c-per-km", type=float, default=0.20)
    sp.add_argument("--l-per-km", type=float, default=1.0)
    sp.set_defaults(func=calc_is_loop)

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
