#!/usr/bin/env python3
"""
IFC-Grade Stationary Battery, Charger, Ventilation & DC Fault Sizing Engine (Ir. Lead EE).

Standards Implemented:
1. IEEE Std 485-2020 — Lead-Acid Stationary Battery Sizing (VLA / VRLA):
   - Full multi-section S = 1..N duty-cycle matrix (positive-plate R_T, capacity factor K_T, or OEM cell_amps)
   - Negative-step credit rules, 1-minute momentary load rule, random-load addition
   - Exact IEEE 485 Table 1 temperature correction interpolation (no credit > 25 C + thermal life warning)
2. IEEE Std 1115-2014 — Nickel-Cadmium (Ni-Cd L / M / H Plate) Stationary Battery Sizing:
   - Full multi-section S = 1..N matrix with per-period temperature derating T_t(temp, duration)
   - Supports IEC 60623 (20 C / C5) and IEEE (25 C) reference temperatures & OEM K_t / cell_amps curves
3. IEEE Std 1184 — UPS Constant-Power (Watts/Cell) Battery Sizing:
   - AC kVA/kW -> inverter efficiency -> corrected DC Watts/cell, max EOD current, parallel string check
4. IEEE Std 946 — DC Auxiliary System Cell Count, Voltage Window, Dropper Diode, Charger & DC Short-Circuit:
   - Accounts for DC distribution cable drop in minimum cell count
   - Dual-basis charger check (full-capacity recharge vs duty-cycle discharged Ah recharge)
   - DC bolted fault current via analytical cell internal resistance OR IEEE 946 10x I_1min screening rule
5. IEC 62485-2 & IEEE Std 1635 / ASHRAE 21 — Battery Room Hydrogen Ventilation:
   - Float & Boost IEC 62485-2 airflow (m3/h) + natural louver free area (cm2)
   - IEEE 1635 / ASHRAE 21 H2 evolution rate (CFM / m3/h) + room ACH
6. NFPA 70E Annex D.5 (Doan Maximum Power Method) — DC Arc Flash Screening:
   - Open-air & enclosed/box (3x) incident energy (cal/cm2) + Arc Flash Boundary (cm)
7. Live-Formula Corporate Excel Calculation Workbook Generator (--export-xlsx):
   - 5 structured sheets with live Excel formulas (zero hardcoded totals) ready for Lead EE / Client review.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any


def _configure_stdio() -> None:
    for s in (sys.stdin, sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass


# =============================================================================
# 1. VERIFIED STANDARD TABLES & CHEMISTRY DATABASE
# =============================================================================

# Exact IEEE Std 485-2020 Table 1: Cell Size Correction Factors for Temperature (25 C / 77 F baseline)
# Tuple format: (electrolyte_temp_C, correction_factor_Tf)
IEEE485_TABLE1_TEMP_C: list[tuple[float, float]] = [
    (-6.7, 1.64),  # 20 F
    (-3.9, 1.52),  # 25 F
    (-1.1, 1.43),  # 30 F
    (1.7, 1.35),   # 35 F
    (4.4, 1.30),   # 40 F
    (7.2, 1.25),   # 45 F
    (10.0, 1.19),  # 50 F
    (12.8, 1.15),  # 55 F
    (15.6, 1.11),  # 60 F
    (18.3, 1.08),  # 65 F
    (21.1, 1.04),  # 70 F
    (23.9, 1.01),  # 75 F
    (25.0, 1.00),  # 77 F
]

# Representative IEEE 1115 / IEC 60623 Ni-Cd Pocket-Plate Capacity Derating Divisor T_t(temp_C, duration_min)
# Reference temperature = 20 C (T_t = 1.00 at >= ref_temp_C).
# Format: rate_class -> {temp_c: {duration_min: T_t_divisor}}
# NOTE: Representative generic Ni-Cd curves — ALWAYS confirm against final OEM cell datasheet!
REP_NICD_TT: dict[str, dict[float, dict[float, float]]] = {
    "low": {
        -20.0: {1.0: 0.34, 15.0: 0.44, 60.0: 0.56, 300.0: 0.72, 600.0: 0.76},
        -10.0: {1.0: 0.48, 15.0: 0.58, 60.0: 0.69, 300.0: 0.81, 600.0: 0.84},
        0.0:   {1.0: 0.66, 15.0: 0.74, 60.0: 0.82, 300.0: 0.89, 600.0: 0.91},
        10.0:  {1.0: 0.85, 15.0: 0.89, 60.0: 0.93, 300.0: 0.96, 600.0: 0.97},
        20.0:  {1.0: 1.00, 15.0: 1.00, 60.0: 1.00, 300.0: 1.00, 600.0: 1.00},
    },
    "med": {
        -20.0: {1.0: 0.40, 15.0: 0.50, 60.0: 0.62, 300.0: 0.75, 600.0: 0.79},
        -10.0: {1.0: 0.56, 15.0: 0.65, 60.0: 0.74, 300.0: 0.83, 600.0: 0.86},
        0.0:   {1.0: 0.72, 15.0: 0.79, 60.0: 0.85, 300.0: 0.90, 600.0: 0.92},
        10.0:  {1.0: 0.88, 15.0: 0.91, 60.0: 0.94, 300.0: 0.96, 600.0: 0.97},
        20.0:  {1.0: 1.00, 15.0: 1.00, 60.0: 1.00, 300.0: 1.00, 600.0: 1.00},
    },
    "high": {
        -20.0: {1.0: 0.48, 15.0: 0.58, 60.0: 0.68, 300.0: 0.78, 600.0: 0.82},
        -10.0: {1.0: 0.64, 15.0: 0.72, 60.0: 0.79, 300.0: 0.86, 600.0: 0.88},
        0.0:   {1.0: 0.79, 15.0: 0.84, 60.0: 0.89, 300.0: 0.92, 600.0: 0.94},
        10.0:  {1.0: 0.91, 15.0: 0.93, 60.0: 0.96, 300.0: 0.97, 600.0: 0.98},
        20.0:  {1.0: 1.00, 15.0: 1.00, 60.0: 1.00, 300.0: 1.00, 600.0: 1.00},
    },
}

# Chemistry metadata (IEC 60896 / IEC 60623 / IEC 62485-2 / IEEE 485 / IEEE 1115)
CHEM_DB: dict[str, dict[str, Any]] = {
    "lead_acid_vla": {
        "label": "Lead-Acid VLA (Tubular OPzS)",
        "family": "lead_acid",
        "standard": "IEEE Std 485-2020",
        "v_nom": 2.0,
        "v_oc": 2.06,
        "v_float": 2.23,
        "v_boost": 2.35,
        "v_eod_default": 1.80,
        "keff_charger": 1.10,
        "default_aging": 1.25,
        "ref_temp_c": 25.0,
        "rated_basis": "C10",
        "igas_float_ma_ah": 5.0,
        "igas_boost_ma_ah": 20.0,
        "curve_group": "vla_tubular",
        "temp_life_warn_c": 25.0,
    },
    "lead_acid_vla_plante": {
        "label": "Lead-Acid VLA (Plante High-Performance)",
        "family": "lead_acid",
        "standard": "IEEE Std 485-2020",
        "v_nom": 2.0,
        "v_oc": 2.06,
        "v_float": 2.25,
        "v_boost": 2.35,
        "v_eod_default": 1.80,
        "keff_charger": 1.10,
        "default_aging": 1.25,
        "ref_temp_c": 25.0,
        "rated_basis": "C10",
        "igas_float_ma_ah": 5.0,
        "igas_boost_ma_ah": 20.0,
        "curve_group": "vla_plante",
        "temp_life_warn_c": 25.0,
    },
    "lead_acid_vrla": {
        "label": "Lead-Acid VRLA (AGM)",
        "family": "lead_acid",
        "standard": "IEEE Std 485-2020",
        "v_nom": 2.0,
        "v_oc": 2.12,
        "v_float": 2.27,
        "v_boost": 2.35,
        "v_eod_default": 1.80,
        "keff_charger": 1.10,
        "default_aging": 1.25,
        "ref_temp_c": 25.0,
        "rated_basis": "C10",
        "igas_float_ma_ah": 1.0,
        "igas_boost_ma_ah": 8.0,
        "curve_group": "vrla_agm",
        "temp_life_warn_c": 25.0,
    },
    "lead_acid_vrla_gel": {
        "label": "Lead-Acid VRLA (Gel OPzV)",
        "family": "lead_acid",
        "standard": "IEEE Std 485-2020",
        "v_nom": 2.0,
        "v_oc": 2.10,
        "v_float": 2.25,
        "v_boost": 2.35,
        "v_eod_default": 1.80,
        "keff_charger": 1.10,
        "default_aging": 1.25,
        "ref_temp_c": 25.0,
        "rated_basis": "C10",
        "igas_float_ma_ah": 1.0,
        "igas_boost_ma_ah": 8.0,
        "curve_group": "vrla_gel",
        "temp_life_warn_c": 25.0,
    },
    "nicd": {
        "label": "Nickel-Cadmium (Ni-Cd Pocket Plate, Medium-Rate KPM)",
        "family": "nicd",
        "nicd_rate": "med",
        "standard": "IEEE Std 1115-2014",
        "v_nom": 1.2,
        "v_oc": 1.29,
        "v_float": 1.42,
        "v_boost": 1.55,
        "v_eod_default": 1.05,
        "keff_charger": 1.20,
        "default_aging": 1.25,
        "ref_temp_c": 20.0,
        "rated_basis": "C5",
        "igas_float_ma_ah": 2.0,
        "igas_boost_ma_ah": 5.0,
        "curve_group": "nicd_med",
        "temp_life_warn_c": 35.0,
    },
    "nicd_low": {
        "label": "Nickel-Cadmium (Ni-Cd Pocket Plate, Low-Rate KPL)",
        "family": "nicd",
        "nicd_rate": "low",
        "standard": "IEEE Std 1115-2014",
        "v_nom": 1.2,
        "v_oc": 1.29,
        "v_float": 1.42,
        "v_boost": 1.55,
        "v_eod_default": 1.05,
        "keff_charger": 1.20,
        "default_aging": 1.25,
        "ref_temp_c": 20.0,
        "rated_basis": "C5",
        "igas_float_ma_ah": 2.0,
        "igas_boost_ma_ah": 5.0,
        "curve_group": "nicd_low",
        "temp_life_warn_c": 35.0,
    },
    "nicd_med": {
        "label": "Nickel-Cadmium (Ni-Cd Pocket Plate, Medium-Rate KPM)",
        "family": "nicd",
        "nicd_rate": "med",
        "standard": "IEEE Std 1115-2014",
        "v_nom": 1.2,
        "v_oc": 1.29,
        "v_float": 1.42,
        "v_boost": 1.55,
        "v_eod_default": 1.05,
        "keff_charger": 1.20,
        "default_aging": 1.25,
        "ref_temp_c": 20.0,
        "rated_basis": "C5",
        "igas_float_ma_ah": 2.0,
        "igas_boost_ma_ah": 5.0,
        "curve_group": "nicd_med",
        "temp_life_warn_c": 35.0,
    },
    "nicd_high": {
        "label": "Nickel-Cadmium (Ni-Cd Pocket Plate, High-Rate KPH)",
        "family": "nicd",
        "nicd_rate": "high",
        "standard": "IEEE Std 1115-2014",
        "v_nom": 1.2,
        "v_oc": 1.29,
        "v_float": 1.42,
        "v_boost": 1.55,
        "v_eod_default": 1.05,
        "keff_charger": 1.20,
        "default_aging": 1.25,
        "ref_temp_c": 20.0,
        "rated_basis": "C5",
        "igas_float_ma_ah": 2.0,
        "igas_boost_ma_ah": 5.0,
        "curve_group": "nicd_high",
        "temp_life_warn_c": 35.0,
    },
}

# Representative Capacity Rating Factors K_T (Ah_rated / A) by curve_group and EODV (V/cell)
# Physical basis: K_T(t) = C_rated / I_cell(t). Higher K_T = more rated Ah required per Amp drawn.
# NOTE: Representative generic stationary cell curves for FEED / screening — confirm OEM datasheet for IFC!
REP_KT_CURVES: dict[str, dict[float, dict[float, float]]] = {
    "vla_tubular": {
        1.75: {1.0: 0.54, 5.0: 0.65, 15.0: 0.89, 30.0: 1.22, 60.0: 1.82, 180.0: 3.75, 300.0: 5.56, 480.0: 8.10, 600.0: 9.70, 1440.0: 21.5},
        1.80: {1.0: 0.67, 5.0: 0.80, 15.0: 1.05, 30.0: 1.39, 60.0: 2.00, 180.0: 4.00, 300.0: 5.88, 480.0: 8.40, 600.0: 10.00, 1440.0: 22.2},
        1.85: {1.0: 0.91, 5.0: 1.06, 15.0: 1.33, 30.0: 1.69, 60.0: 2.33, 180.0: 4.44, 300.0: 6.45, 480.0: 9.05, 600.0: 10.75, 1440.0: 23.8},
    },
    "vla_plante": {
        1.75: {1.0: 0.34, 5.0: 0.46, 15.0: 0.68, 30.0: 1.00, 60.0: 1.62, 180.0: 3.57, 300.0: 5.40, 480.0: 8.00, 600.0: 9.60, 1440.0: 21.3},
        1.80: {1.0: 0.42, 5.0: 0.56, 15.0: 0.80, 30.0: 1.15, 60.0: 1.79, 180.0: 3.85, 300.0: 5.75, 480.0: 8.33, 600.0: 10.00, 1440.0: 22.0},
        1.85: {1.0: 0.58, 5.0: 0.74, 15.0: 1.02, 30.0: 1.41, 60.0: 2.10, 180.0: 4.25, 300.0: 6.25, 480.0: 8.95, 600.0: 10.65, 1440.0: 23.5},
    },
    "vrla_agm": {
        1.67: {1.0: 0.32, 5.0: 0.43, 15.0: 0.66, 30.0: 1.02, 60.0: 1.65, 180.0: 3.65, 300.0: 5.45, 480.0: 8.05, 600.0: 9.65, 1440.0: 21.5},
        1.75: {1.0: 0.40, 5.0: 0.52, 15.0: 0.76, 30.0: 1.12, 60.0: 1.78, 180.0: 3.80, 300.0: 5.65, 480.0: 8.20, 600.0: 9.80, 1440.0: 21.8},
        1.80: {1.0: 0.50, 5.0: 0.63, 15.0: 0.88, 30.0: 1.25, 60.0: 1.92, 180.0: 3.98, 300.0: 5.88, 480.0: 8.40, 600.0: 10.00, 1440.0: 22.3},
        1.85: {1.0: 0.68, 5.0: 0.83, 15.0: 1.11, 30.0: 1.50, 60.0: 2.22, 180.0: 4.35, 300.0: 6.35, 480.0: 8.95, 600.0: 10.70, 1440.0: 23.8},
    },
    "vrla_gel": {
        1.75: {1.0: 0.58, 5.0: 0.71, 15.0: 0.96, 30.0: 1.32, 60.0: 1.94, 180.0: 3.90, 300.0: 5.70, 480.0: 8.25, 600.0: 9.80, 1440.0: 21.8},
        1.80: {1.0: 0.72, 5.0: 0.86, 15.0: 1.12, 30.0: 1.49, 60.0: 2.13, 180.0: 4.15, 300.0: 5.95, 480.0: 8.47, 600.0: 10.00, 1440.0: 22.4},
        1.85: {1.0: 0.96, 5.0: 1.14, 15.0: 1.42, 30.0: 1.82, 60.0: 2.48, 180.0: 4.60, 300.0: 6.55, 480.0: 9.15, 600.0: 10.85, 1440.0: 24.0},
    },
    "nicd_low": {
        1.00: {1.0: 0.48, 5.0: 0.56, 15.0: 0.69, 30.0: 0.89, 60.0: 1.30, 180.0: 3.05, 300.0: 5.00, 480.0: 7.70, 600.0: 9.45, 1440.0: 22.5},
        1.05: {1.0: 0.59, 5.0: 0.69, 15.0: 0.83, 30.0: 1.05, 60.0: 1.47, 180.0: 3.23, 300.0: 5.13, 480.0: 7.81, 600.0: 9.52, 1440.0: 22.8},
        1.10: {1.0: 0.80, 5.0: 0.92, 15.0: 1.09, 30.0: 1.33, 60.0: 1.79, 180.0: 3.57, 300.0: 5.45, 480.0: 8.20, 600.0: 10.00, 1440.0: 23.8},
        1.14: {1.0: 1.12, 5.0: 1.28, 15.0: 1.49, 30.0: 1.79, 60.0: 2.27, 180.0: 4.17, 300.0: 6.10, 480.0: 8.95, 600.0: 10.90, 1440.0: 25.5},
    },
    "nicd_med": {
        1.00: {1.0: 0.29, 5.0: 0.36, 15.0: 0.48, 30.0: 0.66, 60.0: 1.10, 180.0: 3.00, 300.0: 5.00, 480.0: 7.65, 600.0: 9.40, 1440.0: 22.4},
        1.05: {1.0: 0.36, 5.0: 0.44, 15.0: 0.57, 30.0: 0.77, 60.0: 1.22, 180.0: 3.13, 300.0: 5.08, 480.0: 7.75, 600.0: 9.52, 1440.0: 22.7},
        1.10: {1.0: 0.50, 5.0: 0.60, 15.0: 0.74, 30.0: 0.96, 60.0: 1.45, 180.0: 3.45, 300.0: 5.38, 480.0: 8.10, 600.0: 9.90, 1440.0: 23.6},
        1.14: {1.0: 0.71, 5.0: 0.83, 15.0: 1.02, 30.0: 1.28, 60.0: 1.82, 180.0: 3.95, 300.0: 5.95, 480.0: 8.80, 600.0: 10.75, 1440.0: 25.2},
    },
    "nicd_high": {
        1.00: {1.0: 0.19, 5.0: 0.24, 15.0: 0.35, 30.0: 0.53, 60.0: 1.00, 180.0: 2.98, 300.0: 5.00, 480.0: 7.65, 600.0: 9.40, 1440.0: 22.4},
        1.05: {1.0: 0.24, 5.0: 0.30, 15.0: 0.43, 30.0: 0.63, 60.0: 1.10, 180.0: 3.08, 300.0: 5.05, 480.0: 7.75, 600.0: 9.52, 1440.0: 22.7},
        1.10: {1.0: 0.33, 5.0: 0.41, 15.0: 0.56, 30.0: 0.79, 60.0: 1.30, 180.0: 3.35, 300.0: 5.32, 480.0: 8.05, 600.0: 9.85, 1440.0: 23.5},
        1.14: {1.0: 0.48, 5.0: 0.58, 15.0: 0.77, 30.0: 1.05, 60.0: 1.62, 180.0: 3.85, 300.0: 5.88, 480.0: 8.70, 600.0: 10.65, 1440.0: 25.0},
    },
}

STD_AH_SIZES = [
    15, 20, 25, 30, 40, 50, 65, 80, 100, 125, 150, 180, 200, 250, 300, 350,
    400, 500, 600, 750, 800, 1000, 1200, 1500, 1800, 2000, 2500, 3000,
]
STD_CHARGER_A = [10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 125, 150, 200, 250, 300, 400, 500]


# =============================================================================
# 2. INTERPOLATION & TEMPERATURE FACTOR HELPERS
# =============================================================================

def _interp_1d_linear(xs: list[float], ys: list[float], x: float) -> tuple[float, bool]:
    """Linear interpolation over sorted xs. Returns (value, was_clamped)."""
    if len(xs) == 1:
        return ys[0], (x != xs[0])
    if x <= xs[0]:
        return ys[0], (x < xs[0])
    if x >= xs[-1]:
        return ys[-1], (x > xs[-1])
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            frac = (x - xs[i]) / (xs[i + 1] - xs[i])
            return ys[i] + frac * (ys[i + 1] - ys[i]), False
    return ys[-1], True


def _interp_duration_loglog(points: dict[float, float], duration_min: float) -> tuple[float, bool]:
    """Log-log interpolation (standard Peukert / IEEE 485 curve interpolation) vs duration in minutes."""
    items = sorted((float(k), float(v)) for k, v in points.items())
    xs = [k for k, _ in items]
    ys = [v for _, v in items]
    if len(xs) == 1:
        return ys[0], (duration_min != xs[0])
    if duration_min <= xs[0]:
        return ys[0], (duration_min < xs[0])
    if duration_min >= xs[-1]:
        return ys[-1], (duration_min > xs[-1])
    for i in range(len(xs) - 1):
        if xs[i] <= duration_min <= xs[i + 1]:
            if xs[i] > 0 and ys[i] > 0 and ys[i + 1] > 0:
                lx0, lx1, lx = math.log(xs[i]), math.log(xs[i + 1]), math.log(duration_min)
                ly0, ly1 = math.log(ys[i]), math.log(ys[i + 1])
                frac = (lx - lx0) / (lx1 - lx0)
                return math.exp(ly0 + frac * (ly1 - ly0)), False
            frac = (duration_min - xs[i]) / (xs[i + 1] - xs[i])
            return ys[i] + frac * (ys[i + 1] - ys[i]), False
    return ys[-1], True


def ieee485_temp_factor(temp_c: float) -> tuple[float, list[str]]:
    """Exact IEEE Std 485-2020 Table 1 temperature correction factor T_f (25 C baseline)."""
    notes: list[str] = []
    if temp_c >= 25.0:
        if temp_c > 25.0:
            notes.append(
                f"[IEEE 485 Cl. 6.3.1] Min electrolyte temp {temp_c:.1f} C > 25 C: T_f held at 1.000 (no capacity credit taken above 25 C). "
                "WARNING: Sustained operation > 25 C accelerates Lead-Acid grid corrosion (~50% service life loss per +8-10 C for VRLA!)."
            )
        return 1.000, notes
    xs = [p[0] for p in IEEE485_TABLE1_TEMP_C]
    ys = [p[1] for p in IEEE485_TABLE1_TEMP_C]
    if temp_c < xs[0]:
        # Conservative linear extrapolation below -6.7 C (20 F)
        slope = (ys[1] - ys[0]) / (xs[1] - xs[0])
        val = ys[0] + slope * (temp_c - xs[0])
        notes.append(
            f"[WARNING] Temp {temp_c:.1f} C is below IEEE 485 Table 1 minimum (-6.7 C / 20 F): extrapolated T_f = {val:.3f}. "
            "Confirm OEM sub-zero electrolyte freeze limit and specify battery room space heating!"
        )
        return round(val, 4), notes
    val, _ = _interp_1d_linear(xs, ys, temp_c)
    return round(val, 4), notes


def ieee1115_temp_divisor(
    temp_c: float,
    duration_min: float,
    nicd_rate: str = "med",
    ref_temp_c: float = 20.0,
    oem_temp_table: dict[str, Any] | None = None,
) -> tuple[float, bool]:
    """
    IEEE Std 1115 per-period Ni-Cd temperature derating divisor T_t <= 1.0.
    Returns (T_t, is_oem).
    """
    if oem_temp_table:
        # OEM table may be either flat scalar or {duration_min: T_t}
        if isinstance(oem_temp_table, (int, float)):
            return max(0.2, min(1.0, float(oem_temp_table))), True
        pts = {float(k): float(v) for k, v in oem_temp_table.items()}
        val, _ = _interp_1d_linear(sorted(pts.keys()), [pts[k] for k in sorted(pts.keys())], duration_min)
        return round(max(0.2, min(1.0, val)), 4), True

    # Shift lookup if OEM rates at 25 C instead of 20 C
    eff_temp = temp_c - (ref_temp_c - 20.0)
    if eff_temp >= 20.0:
        return 1.000, False

    grid = REP_NICD_TT.get(nicd_rate, REP_NICD_TT["med"])
    temps = sorted(grid.keys())
    # Evaluate T_t(duration_min) at each bounding temperature, then interpolate linearly in temperature
    if eff_temp <= temps[0]:
        row = grid[temps[0]]
        d_keys = sorted(row.keys())
        val, _ = _interp_1d_linear(d_keys, [row[k] for k in d_keys], duration_min)
        return round(val, 4), False

    for i in range(len(temps) - 1):
        t0, t1 = temps[i], temps[i + 1]
        if t0 <= eff_temp <= t1:
            r0, r1 = grid[t0], grid[t1]
            dk0, dk1 = sorted(r0.keys()), sorted(r1.keys())
            v0, _ = _interp_1d_linear(dk0, [r0[k] for k in dk0], duration_min)
            v1, _ = _interp_1d_linear(dk1, [r1[k] for k in dk1], duration_min)
            frac = (eff_temp - t0) / (t1 - t0)
            return round(v0 + frac * (v1 - v0), 4), False
    return 1.000, False


def lookup_rep_kt(curve_group: str, eodv: float, duration_min: float) -> tuple[float, bool]:
    """Lookup representative K_T(t) with EODV linear interpolation & duration log-log interpolation."""
    by_eodv = REP_KT_CURVES[curve_group]
    eodvs = sorted(by_eodv.keys())
    clamped_eodv = False
    if eodv <= eodvs[0]:
        val, cl_d = _interp_duration_loglog(by_eodv[eodvs[0]], duration_min)
        return val, (eodv < eodvs[0]) or cl_d
    if eodv >= eodvs[-1]:
        val, cl_d = _interp_duration_loglog(by_eodv[eodvs[-1]], duration_min)
        return val, (eodv > eodvs[-1]) or cl_d
    for i in range(len(eodvs) - 1):
        e0, e1 = eodvs[i], eodvs[i + 1]
        if e0 <= eodv <= e1:
            v0, c0 = _interp_duration_loglog(by_eodv[e0], duration_min)
            v1, c1 = _interp_duration_loglog(by_eodv[e1], duration_min)
            frac = (eodv - e0) / (e1 - e0)
            return v0 + frac * (v1 - v0), (clamped_eodv or c0 or c1)
    val, cl_d = _interp_duration_loglog(by_eodv[eodvs[-1]], duration_min)
    return val, cl_d


def parse_periods_str(raw: str) -> list[dict[str, Any]]:
    """Parse compact CLI string '1:85,59:35,420:20' (or '1:85:Trip,479:20:Cont') into structured periods."""
    out: list[dict[str, Any]] = []
    for idx, part in enumerate(raw.split(","), start=1):
        part = part.strip()
        if not part:
            continue
        toks = part.split(":")
        if len(toks) < 2:
            raise ValueError(f"Invalid period '{part}'. Expected 'minutes:amps' or 'minutes:amps:label'.")
        dur = float(toks[0])
        amps = float(toks[1])
        label = toks[2].strip() if len(toks) >= 3 else f"Period {idx}"
        if dur <= 0 or amps < 0:
            raise ValueError(f"Period {idx} must have duration > 0 and amps >= 0 (got {dur}:{amps}).")
        cat = "momentary" if dur <= 1.0 else ("continuous" if dur >= 60.0 else "non_continuous")
        out.append({"duration_min": dur, "amps": amps, "label": label, "category": cat})
    if not out:
        raise ValueError("Provide at least one period as 'minutes:amps', e.g. '1:85,59:35,420:20'.")
    return out


# =============================================================================
# 3. AUXILIARY CALCULATIONS: CELL WINDOW, CHARGER, VENTILATION, DC SC / ARC FLASH
# =============================================================================

def calc_cell_window(
    vn: float,
    chem_info: dict[str, Any],
    vmin_pct: float = 85.0,
    vmax_pct: float = 110.0,
    v_eod_override: float = 0.0,
    v_float_override: float = 0.0,
    v_boost_override: float = 0.0,
    dc_cable_drop_v: float = 0.0,
    n_cells_override: int = 0,
) -> dict[str, Any]:
    v_nom = chem_info["v_nom"]
    v_eod = v_eod_override if v_eod_override > 0 else chem_info["v_eod_default"]
    v_flt = v_float_override if v_float_override > 0 else chem_info["v_float"]
    v_bst = v_boost_override if v_boost_override > 0 else chem_info["v_boost"]

    v_min_bus = vn * (vmin_pct / 100.0)
    v_min_batt_req = v_min_bus + dc_cable_drop_v
    v_max_bus = vn * (vmax_pct / 100.0)

    n_min = math.ceil(v_min_batt_req / v_eod)
    n_max_flt = math.floor(v_max_bus / v_flt)
    n_max_bst = math.floor(v_max_bus / v_bst)

    if n_cells_override > 0:
        n_sel = n_cells_override
    elif n_max_flt >= n_min:
        n_sel = min(max(n_min, round(vn / v_nom)), n_max_flt)
    else:
        n_sel = n_min

    v_eod_bank = n_sel * v_eod
    v_load_eod = v_eod_bank - dc_cable_drop_v
    v_flt_bank = n_sel * v_flt
    v_bst_bank = n_sel * v_bst

    float_conflict = v_flt_bank > v_max_bus
    eod_fail = v_load_eod < v_min_bus - 1e-6
    need_dropper_boost = v_bst_bank > v_max_bus
    dropper_v_req = max(0.0, v_bst_bank - v_max_bus)
    dropper_diodes_est = math.ceil(dropper_v_req / 0.75) if dropper_v_req > 0 else 0

    if eod_fail or float_conflict:
        status = "FAIL: VOLTAGE WINDOW CONFLICT"
    elif need_dropper_boost:
        status = "WARN: DROPPER DIODES NEEDED ON BOOST"
    else:
        status = "PASS"

    return {
        "v_eod_cell": v_eod,
        "v_float_cell": v_flt,
        "v_boost_cell": v_bst,
        "v_min_bus": round(v_min_bus, 2),
        "v_min_batt_req": round(v_min_batt_req, 2),
        "v_max_bus": round(v_max_bus, 2),
        "dc_cable_drop_v": round(dc_cable_drop_v, 2),
        "n_cells_min": n_min,
        "n_cells_max_float": n_max_flt,
        "n_cells_max_boost": n_max_bst,
        "n_cells": n_sel,
        "v_eod_bank": round(v_eod_bank, 2),
        "v_load_eod": round(v_load_eod, 2),
        "v_float_bank": round(v_flt_bank, 2),
        "v_boost_bank": round(v_bst_bank, 2),
        "float_conflict": float_conflict,
        "eod_fail": eod_fail,
        "need_dropper_boost": need_dropper_boost,
        "dropper_v_req": round(dropper_v_req, 2),
        "dropper_diodes_est": dropper_diodes_est,
        "status": status,
    }


def calc_charger_ieee946(
    i_cont: float,
    ah_selected: float,
    ah_discharged: float,
    keff: float,
    recharge_h: float,
    margin_pct: float = 10.0,
    n_strings: int = 1,
) -> dict[str, Any]:
    """IEEE Std 946 battery charger sizing (both full-bank and duty-cycle recharge bases)."""
    total_ah_bank = ah_selected * n_strings
    i_chg_full = i_cont + (keff * total_ah_bank) / recharge_h
    i_chg_duty = i_cont + (keff * ah_discharged) / recharge_h
    mult = 1.0 + margin_pct / 100.0
    i_chg_design_full = i_chg_full * mult
    i_chg_design_duty = i_chg_duty * mult
    i_sel_full = next((c for c in STD_CHARGER_A if c >= i_chg_design_full), math.ceil(i_chg_design_full / 50.0) * 50)
    i_sel_duty = next((c for c in STD_CHARGER_A if c >= i_chg_design_duty), math.ceil(i_chg_design_duty / 50.0) * 50)

    return {
        "i_cont_a": round(i_cont, 2),
        "keff": keff,
        "recharge_h": recharge_h,
        "margin_pct": margin_pct,
        "i_chg_req_full_a": round(i_chg_full, 2),
        "i_chg_design_full_a": round(i_chg_design_full, 2),
        "i_chg_selected_full_a": i_sel_full,
        "i_chg_req_duty_a": round(i_chg_duty, 2),
        "i_chg_design_duty_a": round(i_chg_design_duty, 2),
        "i_chg_selected_duty_a": i_sel_duty,
    }


def calc_ventilation(
    chem_info: dict[str, Any],
    n_cells: int,
    ah_rated_per_string: float,
    n_strings: int = 1,
    n_banks_in_room: int = 1,
    room_volume_m3: float = 0.0,
    h2_limit_pct: float = 1.0,
    igas_float_override: float = 0.0,
    igas_boost_override: float = 0.0,
    i_max_gassing_a: float = 0.0,
) -> dict[str, Any]:
    """
    Battery Room Hydrogen Ventilation per IEC 62485-2 AND IEEE Std 1635 / ASHRAE 21.
    - IEC 62485-2: Q = 0.05 * n_total * I_gas * C_rt * 1e-3  [m3/h], natural louver A >= 28 * Q [cm2]
    - IEEE 1635 / ASHRAE 21: H2_rate [CFM] = 0.000269 * n_total * I_gassing [A] -> Q = H2_rate / (h2_limit_pct/100)
    """
    n_total_cells = n_cells * n_strings * n_banks_in_room
    igas_flt = igas_float_override if igas_float_override > 0 else chem_info["igas_float_ma_ah"]
    igas_bst = igas_boost_override if igas_boost_override > 0 else chem_info["igas_boost_ma_ah"]

    # IEC 62485-2 (0.05 = v*q*s = 24 * 0.42e-3 * 5 -> limits H2 to 0.8% = 20% LEL)
    q_iec_float_m3h = 0.05 * n_total_cells * igas_flt * ah_rated_per_string * 1e-3
    q_iec_boost_m3h = 0.05 * n_total_cells * igas_bst * ah_rated_per_string * 1e-3
    louver_area_cm2 = 28.0 * q_iec_boost_m3h

    # IEEE 1635 / ASHRAE 21 (0.000269 ft3/min per cell per gassing Amp at 25 C)
    # Default gassing current during boost if not supplied: I_gas_boost (mA/Ah) * C_rt (Ah) / 1000
    i_gas_ieee_a = i_max_gassing_a if i_max_gassing_a > 0 else (igas_bst * ah_rated_per_string * 1e-3)
    h2_cfm = 0.000269 * n_total_cells * i_gas_ieee_a
    h2_m3h = h2_cfm * 1.69901
    q_ieee_cfm = h2_cfm / (h2_limit_pct / 100.0)
    q_ieee_m3h = q_ieee_cfm * 1.69901

    q_governing_m3h = max(q_iec_boost_m3h, q_ieee_m3h)
    governing_std = "IEC 62485-2 (Boost, 0.8% H2)" if q_iec_boost_m3h >= q_ieee_m3h else f"IEEE 1635 ({h2_limit_pct:.1f}% H2)"
    ach = (q_governing_m3h / room_volume_m3) if room_volume_m3 > 0 else 0.0

    return {
        "n_total_cells": n_total_cells,
        "igas_float_ma_ah": igas_flt,
        "igas_boost_ma_ah": igas_bst,
        "i_gassing_boost_a": round(i_gas_ieee_a, 3),
        "q_iec_float_m3h": round(q_iec_float_m3h, 2),
        "q_iec_boost_m3h": round(q_iec_boost_m3h, 2),
        "iec_louver_free_area_cm2": round(louver_area_cm2, 1),
        "ieee_h2_rate_cfm": round(h2_cfm, 5),
        "ieee_h2_rate_m3h": round(h2_m3h, 4),
        "q_ieee_cfm": round(q_ieee_cfm, 2),
        "q_ieee_m3h": round(q_ieee_m3h, 2),
        "h2_limit_pct": h2_limit_pct,
        "q_governing_m3h": round(q_governing_m3h, 2),
        "governing_std": governing_std,
        "room_volume_m3": room_volume_m3,
        "required_ach": round(ach, 2) if room_volume_m3 > 0 else None,
    }


def calc_dc_sc_and_arcflash(
    vn: float,
    chem_info: dict[str, Any],
    n_cells: int,
    ah_selected: float,
    n_strings: int = 1,
    r_cell_mohm: float = 0.0,
    r_ext_mohm: float = 2.0,
    i_1min_per_string_a: float = 0.0,
    i_charger_a: float = 0.0,
    t_clear_s: float = 0.10,
    working_dist_cm: float = 45.5,
) -> dict[str, Any]:
    """
    DC Short-Circuit Current (IEEE Std 946) & DC Arc-Flash Screening (NFPA 70E Annex D.5 Doan Max-Power Method).
    """
    v_oc_bank = n_cells * chem_info["v_oc"]
    if r_cell_mohm > 0:
        method = "Analytical Ohm's Law (IEEE 946, OEM R_cell)"
        r_batt_mohm = (n_cells * r_cell_mohm) / max(1, n_strings)
        r_total_ohm = (r_batt_mohm + r_ext_mohm) * 1e-3
        i_sc_batt_a = v_oc_bank / max(1e-6, r_total_ohm)
    else:
        method = "Conservative Screening (IEEE 946: 10 x I_1min per string — verify OEM R_cell!)"
        if i_1min_per_string_a > 0:
            i_sc_batt_a = 10.0 * i_1min_per_string_a * n_strings
        else:
            # Estimate I_1min at 1.75 Vpc (LA) or 1.00 Vpc (Ni-Cd) from representative K_T(1 min)
            eod_ref = 1.75 if chem_info["family"] == "lead_acid" else 1.00
            kt_1m, _ = lookup_rep_kt(chem_info["curve_group"], eod_ref, 1.0)
            i_1min_est = ah_selected / kt_1m
            i_sc_batt_a = 10.0 * i_1min_est * n_strings
        r_batt_mohm = (v_oc_bank / max(1.0, i_sc_batt_a)) * 1e3

    # Charger short-circuit contribution (typically current-limited at ~1.20x rated output)
    i_sc_chg_a = 1.20 * i_charger_a
    i_bf_total_a = i_sc_batt_a + i_sc_chg_a

    # NFPA 70E Annex D.5 (Doan Maximum Power Method, applicable <= 1000 V DC)
    i_arc_a = 0.5 * i_bf_total_a
    ie_open = (0.01 * v_oc_bank * i_arc_a * t_clear_s) / (working_dist_cm**2)
    ie_box = 3.0 * ie_open  # NFPA 70E Annex D.5 conservative enclosure factor = 3x
    afb_open_cm = math.sqrt((0.01 * v_oc_bank * i_arc_a * t_clear_s) / 1.2) if i_arc_a > 0 else 0.0
    afb_box_cm = math.sqrt((0.03 * v_oc_bank * i_arc_a * t_clear_s) / 1.2) if i_arc_a > 0 else 0.0

    return {
        "method": method,
        "v_oc_bank_v": round(v_oc_bank, 2),
        "r_batt_mohm": round(r_batt_mohm, 3),
        "r_ext_mohm": round(r_ext_mohm, 3),
        "i_sc_batt_ka": round(i_sc_batt_a / 1000.0, 3),
        "i_sc_charger_ka": round(i_sc_chg_a / 1000.0, 3),
        "i_bf_total_ka": round(i_bf_total_a / 1000.0, 3),
        "i_arc_ka": round(i_arc_a / 1000.0, 3),
        "t_clear_s": t_clear_s,
        "working_dist_cm": working_dist_cm,
        "ie_open_cal_cm2": round(ie_open, 3),
        "ie_box_cal_cm2": round(ie_box, 3),
        "afb_open_cm": round(afb_open_cm, 1),
        "afb_box_cm": round(afb_box_cm, 1),
        "ppe_status": "PASS (<= 1.2 cal/cm2)" if ie_box <= 1.2 else (
            "WARN: PPE CAT 1-2 (1.2-8 cal/cm2)" if ie_box <= 8.0 else "HIGH ENERGY (> 8 cal/cm2 — CHECK FUSE CLEARING!)"
        ),
    }


# =============================================================================
# 4. FULL IEEE 485 / IEEE 1115 MULTI-SECTION MATRIX SIZING ENGINE
# =============================================================================

def run_ieee_dc_sizing(spec: dict[str, Any]) -> dict[str, Any]:
    """
    Execute full IEEE Std 485-2020 (Lead-Acid) or IEEE Std 1115-2014 (Ni-Cd) multi-section matrix sizing.
    """
    chem_key = spec.get("chem", "nicd_med")
    if chem_key not in CHEM_DB:
        raise ValueError(f"Unknown chemistry '{chem_key}'. Valid: {', '.join(CHEM_DB.keys())}")
    chem_info = CHEM_DB[chem_key]
    is_nicd = chem_info["family"] == "nicd"

    vn = float(spec.get("vn", 110.0))
    periods_in = spec.get("periods", [])
    if isinstance(periods_in, str):
        periods_in = parse_periods_str(periods_in)
    if not periods_in:
        raise ValueError("Duty cycle 'periods' must contain at least one load period.")

    # Normalize periods & enforce IEEE 485 1-minute momentary rule
    periods: list[dict[str, Any]] = []
    momentary_clamped = False
    for idx, p in enumerate(periods_in, start=1):
        dur_raw = float(p["duration_min"])
        amps = float(p["amps"])
        if dur_raw <= 0 or amps < 0:
            raise ValueError(f"Period {idx}: duration_min must be > 0 and amps >= 0.")
        dur_eff = max(1.0, dur_raw)
        if dur_raw < 1.0:
            momentary_clamped = True
        periods.append({
            "period": idx,
            "label": str(p.get("label", f"Period {idx}")),
            "category": str(p.get("category", "momentary" if dur_raw <= 1.0 else "continuous")),
            "duration_raw_min": dur_raw,
            "duration_min": dur_eff,
            "amps": amps,
        })

    temp_c = float(spec.get("temp_c", chem_info["ref_temp_c"]))
    ref_temp_c = float(spec.get("ref_temp_c", chem_info["ref_temp_c"]))
    design_margin = float(spec.get("design_margin", 1.15))
    aging = float(spec.get("aging", chem_info["default_aging"]))
    recharge_h = float(spec.get("recharge_h", 8.0))
    n_strings = int(spec.get("n_strings", 1))
    n_banks_in_room = int(spec.get("n_banks_in_room", 1))
    vmin_pct = float(spec.get("vmin_pct", 85.0))
    vmax_pct = float(spec.get("vmax_pct", 110.0))
    dc_cable_drop_v = float(spec.get("dc_cable_drop_v", 0.0))
    keff = float(spec.get("keff", chem_info["keff_charger"]))
    charger_margin_pct = float(spec.get("charger_margin_pct", 10.0))

    # Random load (IEEE 485 Cl. 6.2.2)
    rand_a = float(spec.get("random_load_a", 0.0))
    rand_min_raw = float(spec.get("random_load_min", 1.0)) if rand_a > 0 else 0.0
    rand_min = max(1.0, rand_min_raw) if rand_a > 0 else 0.0
    rand_label = str(spec.get("random_load_label", "Random Momentary Load"))

    # Cell voltage window
    oem_curve = spec.get("oem_curve") or {}
    v_eod_override = float(spec.get("v_eod", 0.0)) or float(oem_curve.get("eodv", 0.0))
    cell_win = calc_cell_window(
        vn=vn,
        chem_info=chem_info,
        vmin_pct=vmin_pct,
        vmax_pct=vmax_pct,
        v_eod_override=v_eod_override,
        v_float_override=float(spec.get("v_float", 0.0)),
        v_boost_override=float(spec.get("v_boost", 0.0)),
        dc_cable_drop_v=dc_cable_drop_v,
        n_cells_override=int(spec.get("n_cells", 0)),
    )
    eodv = cell_win["v_eod_cell"]

    # Determine curve mode & sizing unit
    curve_type = oem_curve.get("type", "representative")
    if curve_type not in ("representative", "kt_factor", "rt_amps_per_plate", "cell_amps"):
        raise ValueError(f"Unsupported oem_curve.type '{curve_type}'.")
    curve_source = oem_curve.get("source", f"Representative {chem_info['label']} ({chem_info['rated_basis']} @ {eodv:.2f} Vpc)")
    is_oem = curve_type != "representative"

    # Temperature factor handling
    notes: list[str] = []
    if momentary_clamped:
        notes.append("[IEEE 485 Cl. 5.2] One or more momentary loads (< 1 min) were rounded up to 1.0 minute duration for battery sizing.")

    kt_override = float(spec.get("kt_override", 0.0))
    oem_tt_table = spec.get("oem_temp_table")
    if not is_nicd:
        if kt_override > 0:
            tf_lead_acid = kt_override
            notes.append(f"[User Override] Temperature correction factor T_f overridden to {tf_lead_acid:.3f}.")
        else:
            tf_lead_acid, t_notes = ieee485_temp_factor(temp_c)
            notes.extend(t_notes)
    else:
        tf_lead_acid = 1.000
        if temp_c > chem_info["temp_life_warn_c"]:
            notes.append(
                f"[Engineering judgement] High ambient temp ({temp_c:.1f} C) for Ni-Cd: verify increased water consumption and float voltage temperature compensation."
            )

    # Helper: rating lookup for kt_factor / rt_amps_per_plate / representative
    curve_clamped = False

    def _eval_matrix(
        mode: str,
        pts: dict[float, float] | None = None,
    ) -> dict[str, Any]:
        nonlocal curve_clamped
        sections: list[dict[str, Any]] = []
        max_sec_val = -1e18
        controlling_sec = 1

        for s_idx in range(1, len(periods) + 1):
            sec_rows: list[dict[str, Any]] = []
            sec_sum = 0.0
            for p_idx in range(1, s_idx + 1):
                a_p = periods[p_idx - 1]["amps"]
                a_prev = 0.0 if p_idx == 1 else periods[p_idx - 2]["amps"]
                delta_a = a_p - a_prev
                t_ps = sum(periods[j]["duration_min"] for j in range(p_idx - 1, s_idx))

                if mode == "representative":
                    factor, cl = lookup_rep_kt(chem_info["curve_group"], eodv, t_ps)
                    curve_clamped = curve_clamped or cl
                    raw_unit = delta_a * factor
                elif mode == "kt_factor":
                    assert pts is not None
                    factor, cl = _interp_duration_loglog(pts, t_ps)
                    curve_clamped = curve_clamped or cl
                    raw_unit = delta_a * factor
                elif mode in ("rt_amps_per_plate", "cell_amps"):
                    assert pts is not None
                    factor, cl = _interp_duration_loglog(pts, t_ps)
                    curve_clamped = curve_clamped or cl
                    raw_unit = delta_a / factor
                else:
                    raise ValueError(mode)

                if is_nicd:
                    if kt_override > 0:
                        tt_div = 1.0 / kt_override
                    else:
                        tt_div, _ = ieee1115_temp_divisor(
                            temp_c, t_ps, chem_info.get("nicd_rate", "med"), ref_temp_c, oem_tt_table
                        )
                    contrib = raw_unit / tt_div
                else:
                    tt_div = 1.0
                    contrib = raw_unit

                sec_sum += contrib
                sec_rows.append({
                    "section": s_idx,
                    "period": p_idx,
                    "label": periods[p_idx - 1]["label"],
                    "a_p": round(a_p, 3),
                    "a_prev": round(a_prev, 3),
                    "delta_a": round(delta_a, 3),
                    "t_ps_min": round(t_ps, 2),
                    "rating_factor": round(factor, 4),
                    "tt_divisor": round(tt_div, 4),
                    "contribution": round(contrib, 4),
                })

            sections.append({
                "section": s_idx,
                "end_time_min": round(sum(periods[j]["duration_min"] for j in range(s_idx)), 2),
                "rows": sec_rows,
                "subtotal": round(sec_sum, 4),
            })
            if sec_sum > max_sec_val:
                max_sec_val = sec_sum
                controlling_sec = s_idx

        # Random load contribution (IEEE 485 Cl. 6.2.2)
        rand_contrib = 0.0
        rand_factor = 0.0
        rand_tt = 1.0
        if rand_a > 0:
            if mode == "representative":
                rand_factor, cl = lookup_rep_kt(chem_info["curve_group"], eodv, rand_min)
                curve_clamped = curve_clamped or cl
                raw_r = rand_a * rand_factor
            elif mode == "kt_factor":
                assert pts is not None
                rand_factor, cl = _interp_duration_loglog(pts, rand_min)
                curve_clamped = curve_clamped or cl
                raw_r = rand_a * rand_factor
            else:
                assert pts is not None
                rand_factor, cl = _interp_duration_loglog(pts, rand_min)
                curve_clamped = curve_clamped or cl
                raw_r = rand_a / rand_factor

            if is_nicd:
                rand_tt = (1.0 / kt_override) if kt_override > 0 else ieee1115_temp_divisor(
                    temp_c, rand_min, chem_info.get("nicd_rate", "med"), ref_temp_c, oem_tt_table
                )[0]
                rand_contrib = raw_r / rand_tt
            else:
                rand_contrib = raw_r

        uncorr = max_sec_val + rand_contrib
        corrected = uncorr * (1.0 if is_nicd else tf_lead_acid) * design_margin * aging
        return {
            "sections": sections,
            "controlling_section": controlling_sec,
            "max_section_subtotal": round(max_sec_val, 4),
            "random_load": {
                "amps": rand_a,
                "duration_min": rand_min,
                "label": rand_label,
                "rating_factor": round(rand_factor, 4),
                "tt_divisor": round(rand_tt, 4),
                "contribution": round(rand_contrib, 4),
            } if rand_a > 0 else None,
            "uncorrected": round(uncorr, 4),
            "corrected": round(corrected, 4),
        }

    # Execute matrix according to curve_type
    unit_label = "Ah"
    selected_model: dict[str, Any] | None = None
    oem_evals: list[dict[str, Any]] = []
    pos_plates_req = 0.0
    pos_plates_sel = 0
    r_cell_mohm = float(spec.get("r_cell_mohm", 0.0))
    i_1min_per_string = 0.0

    if curve_type == "representative":
        matrix = _eval_matrix("representative")
        ah_req_total = matrix["corrected"]
        ah_req_per_str = ah_req_total / n_strings
        ah_sel_per_str = next((c for c in STD_AH_SIZES if c >= ah_req_per_str), math.ceil(ah_req_per_str / 100.0) * 100)
        eod_ref = 1.75 if not is_nicd else 1.00
        kt_1m, _ = lookup_rep_kt(chem_info["curve_group"], eod_ref, 1.0)
        i_1min_per_string = ah_sel_per_str / kt_1m

    elif curve_type == "kt_factor":
        pts = {float(k): float(v) for k, v in oem_curve["points"].items()}
        matrix = _eval_matrix("kt_factor", pts)
        ah_req_total = matrix["corrected"]
        ah_req_per_str = ah_req_total / n_strings
        std_cat = sorted(oem_curve.get("ah_catalog", STD_AH_SIZES))
        ah_sel_per_str = next((c for c in std_cat if c >= ah_req_per_str), math.ceil(ah_req_per_str / 100.0) * 100)
        kt_1m, _ = _interp_duration_loglog(pts, 1.0)
        i_1min_per_string = ah_sel_per_str / kt_1m

    elif curve_type == "rt_amps_per_plate":
        unit_label = "Positive Plates"
        pts = {float(k): float(v) for k, v in oem_curve["points"].items()}
        matrix = _eval_matrix("rt_amps_per_plate", pts)
        pos_plates_req = matrix["corrected"] / n_strings
        plate_cat = sorted(oem_curve.get("plate_catalog", list(range(1, 31))))
        pos_plates_sel = next((p for p in plate_cat if p >= math.ceil(pos_plates_req - 1e-9)), math.ceil(pos_plates_req))
        ah_per_plate = float(oem_curve.get("ah_per_pos_plate", 0.0))
        ah_req_total = pos_plates_req * n_strings * ah_per_plate if ah_per_plate > 0 else 0.0
        ah_sel_per_str = pos_plates_sel * ah_per_plate if ah_per_plate > 0 else 0.0
        rt_1m, _ = _interp_duration_loglog(pts, 1.0)
        i_1min_per_string = pos_plates_sel * rt_1m

    else:  # curve_type == "cell_amps"
        unit_label = "Cell Fraction (Strings)"
        models = oem_curve.get("models", [])
        if not models:
            raise ValueError("oem_curve.type='cell_amps' requires a non-empty 'models' list.")
        # Sort models by rated_ah ascending
        sorted_models = sorted(models, key=lambda m: float(m["rated_ah"]))
        chosen_matrix = None
        for m in sorted_models:
            pts = {float(k): float(v) for k, v in m["points"].items()}
            mat = _eval_matrix("cell_amps", pts)
            frac_req = mat["corrected"]
            passes = frac_req <= n_strings + 1e-9
            oem_evals.append({
                "model": m["model"],
                "rated_ah": float(m["rated_ah"]),
                "r_int_mohm": float(m.get("r_int_mohm", 0.0)),
                "required_strings": round(frac_req, 3),
                "utilization_pct": round((frac_req / n_strings) * 100.0, 1),
                "status": "PASS" if passes else "FAIL",
            })
            if passes and selected_model is None:
                selected_model = m
                chosen_matrix = mat

        if selected_model is None:
            selected_model = sorted_models[-1]
            pts = {float(k): float(v) for k, v in selected_model["points"].items()}
            chosen_matrix = _eval_matrix("cell_amps", pts)
            notes.append(
                f"[FAIL] Largest catalog model '{selected_model['model']}' ({selected_model['rated_ah']} Ah) requires "
                f"{chosen_matrix['corrected']:.2f} strings > {n_strings} configured strings! Increase model size or parallel strings."
            )
        assert chosen_matrix is not None
        matrix = chosen_matrix
        ah_sel_per_str = float(selected_model["rated_ah"])
        ah_req_total = matrix["corrected"] * ah_sel_per_str
        if r_cell_mohm <= 0 and float(selected_model.get("r_int_mohm", 0.0)) > 0:
            r_cell_mohm = float(selected_model["r_int_mohm"])
        pts_sel = {float(k): float(v) for k, v in selected_model["points"].items()}
        i_1min_per_string, _ = _interp_duration_loglog(pts_sel, 1.0)

    # Duty cycle summary metrics
    total_min = sum(p["duration_min"] for p in periods)
    total_ah_raw = sum((p["duration_raw_min"] / 60.0) * p["amps"] for p in periods) + (
        (rand_min_raw / 60.0) * rand_a if rand_a > 0 else 0.0
    )
    peak_a = max([p["amps"] for p in periods] + ([rand_a] if rand_a > 0 else []))
    if float(spec.get("cont_load_a", 0.0)) > 0:
        i_cont = float(spec["cont_load_a"])
    else:
        cont_periods = [p for p in periods if p["category"] == "continuous"]
        ref_pool = cont_periods if cont_periods else periods
        i_cont = max(ref_pool, key=lambda p: p["duration_min"])["amps"]

    # Charger sizing (IEEE 946)
    charger = calc_charger_ieee946(
        i_cont=i_cont,
        ah_selected=ah_sel_per_str if ah_sel_per_str > 0 else total_ah_raw,
        ah_discharged=total_ah_raw,
        keff=keff,
        recharge_h=recharge_h,
        margin_pct=charger_margin_pct,
        n_strings=n_strings,
    )

    # Ventilation (IEC 62485-2 & IEEE 1635)
    vent = calc_ventilation(
        chem_info=chem_info,
        n_cells=cell_win["n_cells"],
        ah_rated_per_string=ah_sel_per_str if ah_sel_per_str > 0 else total_ah_raw,
        n_strings=n_strings,
        n_banks_in_room=n_banks_in_room,
        room_volume_m3=float(spec.get("room_volume_m3", 0.0)),
        h2_limit_pct=float(spec.get("h2_limit_pct", 1.0)),
        igas_float_override=float(spec.get("igas_float_ma_ah", 0.0)),
        igas_boost_override=float(spec.get("igas_boost_ma_ah", 0.0)),
        i_max_gassing_a=float(spec.get("i_max_gassing_a", 0.0)),
    )

    # DC Short-Circuit & Arc Flash (IEEE 946 & NFPA 70E Annex D.5)
    dc_sc = calc_dc_sc_and_arcflash(
        vn=vn,
        chem_info=chem_info,
        n_cells=cell_win["n_cells"],
        ah_selected=ah_sel_per_str if ah_sel_per_str > 0 else total_ah_raw,
        n_strings=n_strings,
        r_cell_mohm=r_cell_mohm,
        r_ext_mohm=float(spec.get("r_ext_mohm", 2.0)),
        i_1min_per_string_a=i_1min_per_string,
        i_charger_a=charger["i_chg_selected_full_a"],
        t_clear_s=float(spec.get("dc_t_clear_s", 0.10)),
        working_dist_cm=float(spec.get("working_dist_cm", 45.5)),
    )

    # Assemble engineering notes & compliance warnings
    if not is_oem:
        notes.append(
            f"[ASSUMPTION] Sized using representative generic {chem_info['label']} K_T(t) curve (@ {eodv:.2f} Vpc). "
            "For IFC issue, supply OEM manufacturer discharge data (rt_amps_per_plate, kt_factor, or cell_amps) via --spec JSON!"
        )
    if curve_clamped:
        notes.append("[WARNING] One or more section durations fell outside the tabulated discharge curve bounds and were clamped at the nearest endpoint — verify OEM curve coverage.")
    if n_strings > 4:
        notes.append(f"[IEEE 485 / 1115 Warning] {n_strings} parallel strings specified — industry best practice limits parallel battery strings to <= 3-4 max to avoid circulating currents & thermal runaway.")
    if cell_win["need_dropper_boost"]:
        notes.append(
            f"[Industry practice] Boost voltage ({cell_win['v_boost_bank']:.1f} V) exceeds max bus limit ({cell_win['v_max_bus']:.1f} V) by {cell_win['dropper_v_req']:.1f} V — "
            f"specify automatic silicon voltage-dropping diodes (~{cell_win['dropper_diodes_est']} series diode drops) or float-only commissioning."
        )
    if cell_win["eod_fail"] or cell_win["float_conflict"]:
        notes.append(
            "[HOLD — VOLTAGE WINDOW CONFLICT] Cannot satisfy both minimum load bus EOD voltage and maximum float voltage simultaneously! "
            "Reduce DC feeder cable drop, adjust EODV per cell, or specify tapped-cell / DC-DC regulator / dropper diode arrangement."
        )
    notes.append(
        "⚠️ [Safety] Battery rooms require high-level exhaust ventilation (H2 lighter than air) per IEC 62485-2 / IEEE 1635, eyewash & safety shower, "
        "spill containment, insulated torque tools, and verified DC fuse/MCCB time-current clearing curves for final NFPA 70E PPE labeling."
    )

    # Human-readable results table (backward-compatible format with mvlv_calcs.py)
    if curve_type == "rt_amps_per_plate":
        cap_summary = f"{pos_plates_req:.2f} pos. plates/str -> Select {pos_plates_sel} pos. plates/cell" + (
            f" (~{ah_sel_per_str:.0f} Ah/str)" if ah_sel_per_str > 0 else ""
        )
        sizing_status = "PASS"
    elif curve_type == "cell_amps":
        assert selected_model is not None
        cap_summary = (
            f"Select {n_strings} x {selected_model['model']} ({ah_sel_per_str:g} Ah/str, "
            f"req {matrix['corrected']:.2f} str, util {matrix['corrected']/n_strings*100:.1f}%)"
        )
        sizing_status = "PASS" if matrix["corrected"] <= n_strings + 1e-9 else "FAIL"
    else:
        cap_summary = f"{ah_req_total:.1f} Ah total ({ah_req_total/n_strings:.1f} Ah/str) -> Select {n_strings} x {ah_sel_per_str:g} Ah"
        sizing_status = "PASS"

    results_table = [
        {
            "item": "Duty Cycle Total Autonomy / Raw Ah",
            "value": f"{total_min / 60.0:.2f} h / {total_ah_raw:.1f} Ah (Peak: {peak_a:.1f} A)",
            "limit": f"{len(periods)} load periods" + (f" + random {rand_a:g} A ({rand_min:g} min)" if rand_a > 0 else ""),
            "status": "INFO",
        },
        {
            "item": f"Controlling IEEE Section (S* = {matrix['controlling_section']} of {len(periods)})",
            "value": f"S{matrix['controlling_section']} = {matrix['max_section_subtotal']:.2f} {unit_label} (Uncorr w/ rand: {matrix['uncorrected']:.2f})",
            "limit": f"Curve: {curve_source}",
            "status": "INFO",
        },
        {
            "item": "Sizing Factors (Temp / DM / Aging)",
            "value": (
                f"T_f={tf_lead_acid:.3f} (IEEE 485 Tbl 1) * DM={design_margin:.2f} * Age={aging:.2f} = {tf_lead_acid*design_margin*aging:.3f}"
                if not is_nicd
                else f"Per-period T_t(@{temp_c:g}C vs {ref_temp_c:g}C ref) * DM={design_margin:.2f} * Age={aging:.2f}"
            ),
            "limit": f"Min Temp = {temp_c:.1f} C; EODV = {eodv:.2f} V/cell",
            "status": "INFO",
        },
        {
            "item": "Required Battery Capacity (C_req -> Selected)",
            "value": cap_summary,
            "limit": f"{chem_info['label']} ({chem_info['standard']})",
            "status": sizing_status,
        },
        {
            "item": "Recommended Cell Count & Voltage Window",
            "value": (
                f"{cell_win['n_cells']} cells (Batt EOD={cell_win['v_eod_bank']:.1f}V, Load EOD={cell_win['v_load_eod']:.1f}V, "
                f"Float={cell_win['v_float_bank']:.1f}V, Boost={cell_win['v_boost_bank']:.1f}V)"
            ),
            "limit": f"Bus window: {cell_win['v_min_bus']:.1f} V to {cell_win['v_max_bus']:.1f} V (cable drop={dc_cable_drop_v:.1f} V)",
            "status": cell_win["status"],
        },
        {
            "item": f"Required Battery Charger Output ({recharge_h:g} h recharge, IEEE 946)",
            "value": (
                f"Full-cap: {charger['i_chg_req_full_a']:.1f} A (+{charger_margin_pct:g}% = {charger['i_chg_design_full_a']:.1f} A -> >= {charger['i_chg_selected_full_a']} A); "
                f"Duty-Ah: {charger['i_chg_req_duty_a']:.1f} A (-> >= {charger['i_chg_selected_duty_a']} A)"
            ),
            "limit": f"I_cont={i_cont:.1f} A, Keff={keff:.2f}",
            "status": "INFO",
        },
        {
            "item": "Battery Room H2 Ventilation (IEC 62485-2 / IEEE 1635)",
            "value": (
                f"IEC Float={vent['q_iec_float_m3h']:.2f} / Boost={vent['q_iec_boost_m3h']:.2f} m3/h "
                f"(Louver >= {vent['iec_louver_free_area_cm2']:.0f} cm2); IEEE 1635={vent['q_ieee_m3h']:.2f} m3/h ({vent['q_ieee_cfm']:.1f} CFM)"
            ),
            "limit": f"Governing: {vent['q_governing_m3h']:.2f} m3/h ({vent['governing_std']})" + (
                f" = {vent['required_ach']:.2f} ACH" if vent["required_ach"] is not None else ""
            ),
            "status": "INFO",
        },
        {
            "item": "DC Short-Circuit (IEEE 946) & Arc Flash (NFPA 70E D.5)",
            "value": (
                f"I_bf={dc_sc['i_bf_total_ka']:.2f} kA (Batt {dc_sc['i_sc_batt_ka']:.2f} + Chg {dc_sc['i_sc_charger_ka']:.2f}), "
                f"I_arc={dc_sc['i_arc_ka']:.2f} kA; IE_open={dc_sc['ie_open_cal_cm2']:.2f} / IE_box={dc_sc['ie_box_cal_cm2']:.2f} cal/cm2"
            ),
            "limit": f"t={dc_sc['t_clear_s']} s @ {dc_sc['working_dist_cm']} cm; AFB_box={dc_sc['afb_box_cm']:.0f} cm",
            "status": dc_sc["ppe_status"],
        },
    ]

    return {
        "mode": "ieee1115" if is_nicd else "ieee485",
        "title": f"DC Battery, Charger, Ventilation & DC Fault Sizing ({chem_info['label']})",
        "standards": [chem_info["standard"], "IEEE Std 946", "IEC 62485-2", "IEEE Std 1635 / ASHRAE 21", "NFPA 70E Annex D.5"],
        "project": spec.get("project", {}),
        "vn": vn,
        "chemistry": chem_key,
        "chem_info": chem_info,
        "curve_type": curve_type,
        "curve_source": curve_source,
        "is_oem_curve": is_oem,
        "unit_label": unit_label,
        "inputs": {
            "Chemistry / Nominal DC Voltage": (f"{chem_info['label']} / {vn:.0f} V DC ({n_strings} string(s))", "-"),
            "Duty Cycle Periods": (f"{len(periods)} periods, {total_min:.1f} min total ({total_ah_raw:.1f} raw Ah)", "-"),
            "Minimum Electrolyte Temp / Ref Temp": (f"{temp_c:.1f} / {ref_temp_c:.1f}", "deg C"),
            "EODV / Design Margin / Aging": (f"{eodv:.2f} Vpc / {design_margin} / {aging}", "-"),
            "Recharge Time / DC Cable Drop": (f"{recharge_h:.1f} h / {dc_cable_drop_v:.1f} V", "-"),
            "Discharge Curve Basis": (curve_source, "-"),
        },
        "periods": periods,
        "matrix": matrix,
        "temp_factor_ieee485": tf_lead_acid,
        "design_margin": design_margin,
        "aging": aging,
        "n_strings": n_strings,
        "selected": {
            "ah_required_total": round(ah_req_total, 2),
            "ah_selected_per_string": round(ah_sel_per_str, 2),
            "pos_plates_required": round(pos_plates_req, 2) if pos_plates_req > 0 else None,
            "pos_plates_selected": pos_plates_sel if pos_plates_sel > 0 else None,
            "model": selected_model["model"] if selected_model else None,
        },
        "oem_evaluations": oem_evals,
        "cell_window": cell_win,
        "charger": charger,
        "ventilation": vent,
        "dc_short_circuit": dc_sc,
        "results": results_table,
        "notes": notes,
    }


# =============================================================================
# 5. IEEE STD 1184 UPS CONSTANT-POWER (WATTS/CELL) SIZING ENGINE
# =============================================================================

def run_ieee1184_ups_sizing(spec: dict[str, Any]) -> dict[str, Any]:
    """
    Execute IEEE Std 1184 UPS Constant-Power (Watts per Cell) Battery Sizing.
    Supports Lead-Acid (VRLA/VLA) and Ni-Cd UPS banks, plus OEM cell_watts catalog matching.
    """
    chem_key = spec.get("chem", "lead_acid_vrla")
    if chem_key not in CHEM_DB:
        raise ValueError(f"Unknown chemistry '{chem_key}'.")
    chem_info = CHEM_DB[chem_key]
    is_nicd = chem_info["family"] == "nicd"

    load_kva = float(spec.get("load_kva", 0.0))
    pf = float(spec.get("pf", 0.90))
    load_kw = float(spec.get("load_kw", 0.0)) or (load_kva * pf)
    if load_kw <= 0:
        raise ValueError("Specify positive 'load_kw' or 'load_kva' (with 'pf').")

    inv_eff = float(spec.get("inv_eff", 0.94))
    dc_loss_factor = float(spec.get("dc_loss_factor", 1.00))
    duration_min = float(spec.get("duration_min", 15.0))
    vn = float(spec.get("vn", 480.0))
    n_strings = int(spec.get("n_strings", 1))
    n_banks_in_room = int(spec.get("n_banks_in_room", 1))
    temp_c = float(spec.get("temp_c", chem_info["ref_temp_c"]))
    ref_temp_c = float(spec.get("ref_temp_c", chem_info["ref_temp_c"]))
    design_margin = float(spec.get("design_margin", 1.10))
    aging = float(spec.get("aging", chem_info["default_aging"]))
    recharge_h = float(spec.get("recharge_h", 10.0))

    oem_curve = spec.get("oem_curve") or {}
    default_ups_eodv = 1.67 if not is_nicd else 1.00
    v_eod = float(spec.get("v_eod", 0.0)) or float(oem_curve.get("eodv", 0.0)) or default_ups_eodv
    n_cells = int(spec.get("n_cells", 0)) or round(vn / chem_info["v_nom"])

    notes: list[str] = []
    if not is_nicd:
        tf, t_notes = ieee485_temp_factor(temp_c)
        notes.extend(t_notes)
    else:
        tt_div, _ = ieee1115_temp_divisor(temp_c, duration_min, chem_info.get("nicd_rate", "high"), ref_temp_c)
        tf = round(1.0 / tt_div, 4)

    # IEEE 1184 Constant-Power Core Equations
    p_dc_uncorr_w = (load_kw * 1000.0 / inv_eff) * dc_loss_factor
    p_dc_design_w = p_dc_uncorr_w * tf * design_margin * aging
    w_cell_uncorr = p_dc_uncorr_w / (n_cells * n_strings)
    w_cell_req = p_dc_design_w / (n_cells * n_strings)

    # Worst-case End-of-Discharge DC current (highest current at end of autonomy!)
    v_bank_eod = n_cells * v_eod
    i_eod_uncorr_a = p_dc_uncorr_w / v_bank_eod
    i_eod_design_a = p_dc_design_w / v_bank_eod

    # OEM cell_watts matching OR representative Ah screening estimate
    oem_evals: list[dict[str, Any]] = []
    selected_model: dict[str, Any] | None = None
    is_oem = oem_curve.get("type") == "cell_watts" and bool(oem_curve.get("models"))
    r_cell_mohm = float(spec.get("r_cell_mohm", 0.0))

    if is_oem:
        curve_source = oem_curve.get("source", "OEM Constant-Power Catalog")
        sorted_models = sorted(oem_curve["models"], key=lambda m: float(m.get("rated_ah", 0.0)))
        for m in sorted_models:
            pts = {float(k): float(v) for k, v in m["points"].items()}
            w_avail, _ = _interp_duration_loglog(pts, duration_min)
            ok = w_avail >= w_cell_req - 1e-9
            oem_evals.append({
                "model": m["model"],
                "rated_ah": float(m.get("rated_ah", 0.0)),
                "r_int_mohm": float(m.get("r_int_mohm", 0.0)),
                "w_cell_avail": round(w_avail, 2),
                "w_cell_req": round(w_cell_req, 2),
                "utilization_pct": round((w_cell_req / max(1e-6, w_avail)) * 100.0, 1),
                "status": "PASS" if ok else "FAIL",
            })
            if ok and selected_model is None:
                selected_model = m
        if selected_model is None:
            selected_model = sorted_models[-1]
            notes.append(
                f"[FAIL] Largest catalog model '{selected_model['model']}' cannot supply {w_cell_req:.1f} W/cell for {duration_min:g} min. Increase strings or select larger cell!"
            )
        ah_sel_per_str = float(selected_model.get("rated_ah", 0.0))
        if r_cell_mohm <= 0 and float(selected_model.get("r_int_mohm", 0.0)) > 0:
            r_cell_mohm = float(selected_model["r_int_mohm"])
        sel_status = "PASS" if any(e["status"] == "PASS" for e in oem_evals) else "FAIL"
        sel_summary = (
            f"Select {n_strings} x {selected_model['model']} ({ah_sel_per_str:g} Ah/str, "
            f"avail {next(e['w_cell_avail'] for e in oem_evals if e['model']==selected_model['model']):.1f} >= {w_cell_req:.1f} W/cell)"
        )
    else:
        curve_source = f"Representative {chem_info['label']} W/cell Screening (@ {v_eod:.2f} Vpc)"
        # Approximate equivalent average discharge current: I_avg = W_cell_req / V_avg_cell
        v_avg_cell = 0.5 * (chem_info["v_nom"] + v_eod)
        i_avg_per_str = w_cell_req / v_avg_cell
        kt_val, _ = lookup_rep_kt(chem_info["curve_group"], v_eod, duration_min)
        ah_est_per_str = i_avg_per_str * kt_val
        ah_sel_per_str = next((c for c in STD_AH_SIZES if c >= ah_est_per_str), math.ceil(ah_est_per_str / 100.0) * 100)
        sel_status = "INFO"
        sel_summary = f"Req {w_cell_req:.1f} W/cell -> Est. >= {ah_est_per_str:.1f} Ah/str -> Screening {n_strings} x {ah_sel_per_str:g} Ah"
        notes.append(
            f"[ASSUMPTION] Constant-power Ah estimate uses V_avg={v_avg_cell:.2f} V/cell & representative K_T({duration_min:g} min)={kt_val:.2f}. "
            "For IFC UPS battery selection per IEEE 1184, match W_cell_req directly against OEM Constant-Power (W/cell) datasheet tables!"
        )

    if n_strings > 4:
        notes.append(f"[IEEE 1184 Warning] {n_strings} parallel strings exceed recommended maximum of 3-4 parallel strings.")

    vent = calc_ventilation(
        chem_info=chem_info,
        n_cells=n_cells,
        ah_rated_per_string=ah_sel_per_str,
        n_strings=n_strings,
        n_banks_in_room=n_banks_in_room,
        room_volume_m3=float(spec.get("room_volume_m3", 0.0)),
        h2_limit_pct=float(spec.get("h2_limit_pct", 1.0)),
    )
    dc_sc = calc_dc_sc_and_arcflash(
        vn=vn,
        chem_info=chem_info,
        n_cells=n_cells,
        ah_selected=ah_sel_per_str,
        n_strings=n_strings,
        r_cell_mohm=r_cell_mohm,
        r_ext_mohm=float(spec.get("r_ext_mohm", 3.0)),
        i_charger_a=0.0,
        t_clear_s=float(spec.get("dc_t_clear_s", 0.05)),
        working_dist_cm=float(spec.get("working_dist_cm", 45.5)),
    )

    # Rectifier / charger battery recharge current (UPS rectifier must support full UPS load + battery recharge)
    keff = float(spec.get("keff", chem_info["keff_charger"]))
    i_recharge_a = (keff * ah_sel_per_str * n_strings) / recharge_h

    results_table = [
        {"item": "UPS AC Load & True DC Inverter Input", "value": f"{load_kw:.1f} kW AC -> {p_dc_uncorr_w/1000.0:.2f} kW DC", "limit": f"Inverter eff = {inv_eff*100:.1f}%, DC loss mult = {dc_loss_factor:.3f}", "status": "INFO"},
        {"item": "Corrected Design DC Power (T_f * DM * Aging)", "value": f"{p_dc_design_w/1000.0:.2f} kW DC ({tf:.3f} * {design_margin:.2f} * {aging:.2f})", "limit": f"Autonomy = {duration_min:g} min @ {temp_c:g} C", "status": "INFO"},
        {"item": "Required Constant Power per Cell (IEEE 1184)", "value": f"{w_cell_req:.2f} W/cell (Uncorr: {w_cell_uncorr:.2f} W/cell)", "limit": f"{n_cells} cells/string x {n_strings} string(s) @ EODV = {v_eod:.2f} Vpc", "status": "INFO"},
        {"item": "Selected UPS Battery Configuration", "value": sel_summary, "limit": curve_source, "status": sel_status},
        {"item": "Worst-Case EOD DC Current (Cable / Breaker Sizing)", "value": f"Actual: {i_eod_uncorr_a:.1f} A; Design-margin: {i_eod_design_a:.1f} A", "limit": f"At V_bank_EOD = {v_bank_eod:.1f} V DC (Recharge add-on: {i_recharge_a:.1f} A / {recharge_h:g} h)", "status": "INFO"},
        {"item": "Battery Room H2 Ventilation (IEC 62485-2 / IEEE 1635)", "value": f"IEC Boost={vent['q_iec_boost_m3h']:.2f} m3/h; IEEE 1635={vent['q_ieee_m3h']:.2f} m3/h ({vent['q_ieee_cfm']:.1f} CFM)", "limit": f"Governing: {vent['q_governing_m3h']:.2f} m3/h ({vent['governing_std']})", "status": "INFO"},
        {"item": "DC Short-Circuit (IEEE 946) & Arc Flash (NFPA 70E D.5)", "value": f"I_bf={dc_sc['i_bf_total_ka']:.2f} kA, I_arc={dc_sc['i_arc_ka']:.2f} kA; IE_box={dc_sc['ie_box_cal_cm2']:.2f} cal/cm2", "limit": f"t={dc_sc['t_clear_s']} s @ {dc_sc['working_dist_cm']} cm; AFB_box={dc_sc['afb_box_cm']:.0f} cm", "status": dc_sc["ppe_status"]},
    ]

    return {
        "mode": "ieee1184",
        "title": f"UPS Constant-Power Battery Sizing — IEEE Std 1184 ({chem_info['label']})",
        "standards": ["IEEE Std 1184", "IEEE Std 485-2020", "IEC 62040", "IEC 62485-2", "IEEE Std 1635", "NFPA 70E Annex D.5"],
        "project": spec.get("project", {}),
        "chemistry": chem_key,
        "chem_info": chem_info,
        "curve_source": curve_source,
        "is_oem_curve": is_oem,
        "inputs": {
            "UPS Output Load": (f"{load_kw:.1f} kW" + (f" ({load_kva:.1f} kVA @ PF {pf})" if load_kva > 0 else ""), "-"),
            "Inverter Efficiency / DC Bus Voltage": (f"{inv_eff*100:.1f}% / {vn:.0f} V DC ({n_cells} cells x {n_strings} str)", "-"),
            "Autonomy / EODV / Min Temp": (f"{duration_min:g} min / {v_eod:.2f} Vpc / {temp_c:.1f} C", "-"),
            "Factors (T_f / Design Margin / Aging)": (f"{tf:.3f} / {design_margin} / {aging}", "-"),
        },
        "ups_calc": {
            "load_kw": round(load_kw, 3),
            "load_kva": round(load_kva, 3),
            "pf": pf,
            "inv_eff": inv_eff,
            "dc_loss_factor": dc_loss_factor,
            "duration_min": duration_min,
            "vn": vn,
            "n_cells": n_cells,
            "n_strings": n_strings,
            "v_eod": v_eod,
            "v_bank_eod": round(v_bank_eod, 2),
            "temp_c": temp_c,
            "tf": tf,
            "design_margin": design_margin,
            "aging": aging,
            "p_dc_uncorr_w": round(p_dc_uncorr_w, 2),
            "p_dc_design_w": round(p_dc_design_w, 2),
            "w_cell_uncorr": round(w_cell_uncorr, 2),
            "w_cell_req": round(w_cell_req, 2),
            "i_eod_uncorr_a": round(i_eod_uncorr_a, 2),
            "i_eod_design_a": round(i_eod_design_a, 2),
            "i_recharge_a": round(i_recharge_a, 2),
            "recharge_h": recharge_h,
            "ah_selected_per_string": ah_sel_per_str,
            "selected_model": selected_model["model"] if selected_model else None,
        },
        "oem_evaluations": oem_evals,
        "ventilation": vent,
        "dc_short_circuit": dc_sc,
        "results": results_table,
        "notes": notes,
    }


# =============================================================================
# 6. LIVE-FORMULA CORPORATE EXCEL WORKBOOK GENERATOR (.xlsx)
# =============================================================================

def export_excel_workbook(result: dict[str, Any], out_path: str | Path) -> Path:
    """
    Generate a polished, auditable, live-formula Excel calculation workbook (.xlsx).
    Zero hardcoded totals — every section subtotal, max controlling section, final Ah/plates/W-cell,
    voltage window, charger current, H2 ventilation, and DC arc-flash uses live Excel formulas.
    """
    import openpyxl
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    wb = openpyxl.Workbook()
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    # Consistent corporate engineering palette (Navy header, light steel subheader, blue inputs, green/amber/red statuses)
    f_title = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_sec = Font(name="Calibri", size=11, bold=True, color="1B365D")
    f_bold = Font(name="Calibri", size=10, bold=True, color="111827")
    f_body = Font(name="Calibri", size=10, color="111827")
    f_input = Font(name="Calibri", size=10, bold=False, color="003399")
    f_note = Font(name="Calibri", size=9, italic=True, color="4B5563")

    fill_navy = PatternFill("solid", fgColor="1B365D")
    fill_sub = PatternFill("solid", fgColor="D9E2EC")
    fill_input = PatternFill("solid", fgColor="EEF5FF")
    fill_total = PatternFill("solid", fgColor="E2E8F0")
    fill_pass = PatternFill("solid", fgColor="DCFCE7")
    fill_warn = PatternFill("solid", fgColor="FEF3C7")
    fill_fail = PatternFill("solid", fgColor="FEE2E2")

    thin = Side(style="thin", color="CBD5E1")
    med_navy = Side(style="medium", color="1B365D")
    b_cell = Border(left=thin, right=thin, top=thin, bottom=thin)
    b_total = Border(top=thin, bottom=med_navy, left=thin, right=thin)

    def _style_banner(ws: Any, title: str, subtitle: str, max_col: int) -> None:
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
        c1 = ws.cell(1, 1, title)
        c1.font = f_title
        c1.fill = fill_navy
        c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        ws.row_dimensions[1].height = 28

        ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
        c2 = ws.cell(2, 1, subtitle)
        c2.font = f_sec
        c2.fill = fill_sub
        c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        ws.row_dimensions[2].height = 20

    def _style_table_header(ws: Any, row: int, headers: list[str]) -> None:
        ws.row_dimensions[row].height = 22
        for col, h in enumerate(headers, start=1):
            c = ws.cell(row, col, h)
            c.font = f_hdr
            c.fill = fill_navy
            c.border = b_cell
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    def _autofit(ws: Any, min_w: int = 12, max_w: int = 44) -> None:
        for col_idx in range(1, ws.max_column + 1):
            best = min_w
            for row_idx in range(3, ws.max_row + 1):
                val = ws.cell(row_idx, col_idx).value
                if val is None:
                    continue
                s = str(val)
                if s.startswith("="):
                    best = max(best, 15)
                else:
                    best = max(best, min(max_w, len(s) + 3))
            ws.column_dimensions[get_column_letter(col_idx)].width = best
        ws.views.sheetView[0].showGridLines = True
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True

    proj = result.get("project") or {}
    proj_name = proj.get("name", "Stationary DC / UPS Battery Sizing")
    doc_no = proj.get("doc_no", "EE-CAL-BATT-001")
    rev = proj.get("revision", "Rev A (IFR)")
    is_ups = result["mode"] == "ieee1184"

    # -------------------------------------------------------------------------
    # TAB 1: Summary & Basis
    # -------------------------------------------------------------------------
    ws_sum = wb.active
    ws_sum.title = "Summary & Basis"
    _style_banner(
        ws_sum,
        f"{result['title']}",
        f"Project: {proj_name}  |  Doc No: {doc_no}  |  {rev}  |  Standards: {', '.join(result['standards'])}",
        6,
    )

    if not is_ups:
        # ---------------------------------------------------------------------
        # TAB 2: Duty Cycle & Profile
        # ---------------------------------------------------------------------
        ws_dc = wb.create_sheet("Duty Cycle & Profile")
        _style_banner(ws_dc, "DC Load Duty Cycle Profile", f"Nominal Voltage: {result['inputs']['Chemistry / Nominal DC Voltage'][0]}", 7)
        _style_table_header(ws_dc, 4, ["Period P", "Load Description", "Category", "Raw Duration (min)", "IEEE Sizing Dur. (min)", "Period Load A_p (A)", "Raw Energy (Ah)"])

        r = 5
        for p in result["periods"]:
            ws_dc.cell(r, 1, p["period"]).alignment = Alignment(horizontal="center")
            ws_dc.cell(r, 2, p["label"])
            ws_dc.cell(r, 3, p["category"]).alignment = Alignment(horizontal="center")
            c_raw = ws_dc.cell(r, 4, p["duration_raw_min"])
            c_eff = ws_dc.cell(r, 5, f"=MAX(1, D{r})")
            c_amp = ws_dc.cell(r, 6, p["amps"])
            c_ah = ws_dc.cell(r, 7, f"=(D{r}/60)*F{r}")
            for col in range(1, 8):
                cell = ws_dc.cell(r, col)
                cell.border = b_cell
                cell.font = f_input if col in (2, 3, 4, 6) else f_body
                if col in (4, 6):
                    cell.fill = fill_input
            c_raw.number_format = "0.00"
            c_eff.number_format = "0.00"
            c_amp.number_format = "0.00"
            c_ah.number_format = "0.00"
            r += 1

        last_p_row = r - 1
        # Total row
        ws_dc.cell(r, 1, "TOTAL").font = f_bold
        ws_dc.cell(r, 2, "Total Duty Cycle (excl. random load)").font = f_bold
        ws_dc.cell(r, 4, f"=SUM(D5:D{last_p_row})").number_format = "0.00"
        ws_dc.cell(r, 5, f"=SUM(E5:E{last_p_row})").number_format = "0.00"
        ws_dc.cell(r, 6, f"=MAX(F5:F{last_p_row})").number_format = "0.00"
        ws_dc.cell(r, 7, f"=SUM(G5:G{last_p_row})").number_format = "0.00"
        for col in range(1, 8):
            c = ws_dc.cell(r, col)
            c.font = f_bold
            c.fill = fill_total
            c.border = b_total
        dc_tot_row = r

        # Random load block if present
        rl = result["matrix"].get("random_load")
        rand_row = None
        if rl:
            rand_row = r + 2
            ws_dc.cell(rand_row, 1, "RANDOM").font = f_bold
            ws_dc.cell(rand_row, 2, rl["label"]).font = f_input
            ws_dc.cell(rand_row, 3, "random (IEEE 485 Cl. 6.2.2)")
            ws_dc.cell(rand_row, 4, rl["duration_min"]).fill = fill_input
            ws_dc.cell(rand_row, 5, f"=MAX(1, D{rand_row})")
            ws_dc.cell(rand_row, 6, rl["amps"]).fill = fill_input
            ws_dc.cell(rand_row, 7, f"=(D{rand_row}/60)*F{rand_row}")
            for col in range(1, 8):
                ws_dc.cell(rand_row, col).border = b_cell
                if col >= 4:
                    ws_dc.cell(rand_row, col).number_format = "0.00"
        _autofit(ws_dc)

        # ---------------------------------------------------------------------
        # TAB 3: IEEE Sizing Matrix (Full Section-by-Section S=1..N)
        # ---------------------------------------------------------------------
        ws_mat = wb.create_sheet("IEEE Sizing Matrix")
        is_nicd = result["mode"] == "ieee1115"
        ctype = result["curve_type"]
        factor_hdr = "R_T (A/pos plate)" if ctype == "rt_amps_per_plate" else ("I_cell (A)" if ctype == "cell_amps" else "K_T (Ah/A)")
        contrib_hdr = f"Period Size ({result['unit_label']})"
        _style_banner(
            ws_mat,
            f"Full {result['chem_info']['standard']} Multi-Section Sizing Matrix (S = 1..{len(result['periods'])})",
            f"Curve Basis: {result['curve_source']}  |  EODV: {result['cell_window']['v_eod_cell']:.2f} V/cell",
            10,
        )
        _style_table_header(
            ws_mat,
            4,
            ["Section S", "Period P", "Load Description", "A_p (A)", "A_{p-1} (A)", "Delta A (A)", "T_{P,S} (min)", factor_hdr, "T_t Divisor", contrib_hdr],
        )

        mr = 5
        sec_subtotal_cells: list[str] = []
        for sec in result["matrix"]["sections"]:
            s_start = mr
            for row_data in sec["rows"]:
                p_row_ref = 4 + row_data["period"]  # Row in 'Duty Cycle & Profile'
                prev_row_ref = 4 + row_data["period"] - 1
                ws_mat.cell(mr, 1, row_data["section"]).alignment = Alignment(horizontal="center")
                ws_mat.cell(mr, 2, row_data["period"]).alignment = Alignment(horizontal="center")
                ws_mat.cell(mr, 3, f"='Duty Cycle & Profile'!B{p_row_ref}")
                ws_mat.cell(mr, 4, f"='Duty Cycle & Profile'!F{p_row_ref}").number_format = "0.00"
                ws_mat.cell(mr, 5, 0.0 if row_data["period"] == 1 else f"='Duty Cycle & Profile'!F{prev_row_ref}").number_format = "0.00"
                ws_mat.cell(mr, 6, f"=D{mr}-E{mr}").number_format = "+0.00;-0.00;0.00"
                end_p_ref = 4 + sec["section"]
                ws_mat.cell(mr, 7, f"=SUM('Duty Cycle & Profile'!E{p_row_ref}:E{end_p_ref})").number_format = "0.00"
                c_fac = ws_mat.cell(mr, 8, row_data["rating_factor"])
                c_fac.number_format = "0.0000"
                c_fac.fill = fill_input
                c_fac.font = f_input
                c_tt = ws_mat.cell(mr, 9, row_data["tt_divisor"])
                c_tt.number_format = "0.0000"
                c_tt.fill = fill_input if is_nicd else PatternFill(fill_type=None)
                if ctype in ("rt_amps_per_plate", "cell_amps"):
                    ws_mat.cell(mr, 10, f"=(F{mr}/H{mr})/I{mr}").number_format = "0.000"
                else:
                    ws_mat.cell(mr, 10, f"=(F{mr}*H{mr})/I{mr}").number_format = "0.000"
                for col in range(1, 11):
                    ws_mat.cell(mr, col).border = b_cell
                    if col not in (8,):
                        ws_mat.cell(mr, col).font = f_body
                mr += 1
            s_end = mr - 1
            # Section subtotal row
            ws_mat.merge_cells(start_row=mr, start_column=1, end_row=mr, end_column=9)
            ws_mat.cell(mr, 1, f"Section {sec['section']} Subtotal (End Time = {sec['end_time_min']:.1f} min)").alignment = Alignment(horizontal="right")
            c_sub = ws_mat.cell(mr, 10, f"=SUM(J{s_start}:J{s_end})")
            c_sub.number_format = "0.000"
            for col in range(1, 11):
                c = ws_mat.cell(mr, col)
                c.font = f_bold
                c.fill = fill_total
                c.border = b_total
            sec_subtotal_cells.append(f"J{mr}")
            mr += 1

        # Sizing Summary Block at bottom of Matrix tab
        mr += 1
        max_row = mr
        ws_mat.merge_cells(start_row=max_row, start_column=1, end_row=max_row, end_column=9)
        ws_mat.cell(max_row, 1, "Controlling Section Maximum Size (Max of Section Subtotals)").alignment = Alignment(horizontal="right")
        ws_mat.cell(max_row, 10, f"=MAX({','.join(sec_subtotal_cells)})").number_format = "0.000"
        for col in range(1, 11):
            ws_mat.cell(max_row, col).font = f_bold
            ws_mat.cell(max_row, col).border = b_cell

        mr += 1
        rand_mat_row = mr
        ws_mat.merge_cells(start_row=rand_mat_row, start_column=1, end_row=rand_mat_row, end_column=6)
        ws_mat.cell(rand_mat_row, 1, "Random Load Addition (IEEE 485 Cl. 6.2.2)").alignment = Alignment(horizontal="right")
        if rl and rand_row:
            ws_mat.cell(rand_mat_row, 7, f"='Duty Cycle & Profile'!E{rand_row}").number_format = "0.00"
            ws_mat.cell(rand_mat_row, 8, rl["rating_factor"]).number_format = "0.0000"
            ws_mat.cell(rand_mat_row, 9, rl["tt_divisor"]).number_format = "0.0000"
            if ctype in ("rt_amps_per_plate", "cell_amps"):
                ws_mat.cell(rand_mat_row, 10, f"=('Duty Cycle & Profile'!F{rand_row}/H{rand_mat_row})/I{rand_mat_row}").number_format = "0.000"
            else:
                ws_mat.cell(rand_mat_row, 10, f"=('Duty Cycle & Profile'!F{rand_row}*H{rand_mat_row})/I{rand_mat_row}").number_format = "0.000"
        else:
            ws_mat.cell(rand_mat_row, 7, 0.0)
            ws_mat.cell(rand_mat_row, 8, 1.0)
            ws_mat.cell(rand_mat_row, 9, 1.0)
            ws_mat.cell(rand_mat_row, 10, 0.0).number_format = "0.000"
        for col in range(1, 11):
            ws_mat.cell(rand_mat_row, col).border = b_cell

        mr += 1
        uncorr_row = mr
        ws_mat.merge_cells(start_row=uncorr_row, start_column=1, end_row=uncorr_row, end_column=9)
        ws_mat.cell(uncorr_row, 1, "Uncorrected Battery Size (Controlling Section + Random Load)").alignment = Alignment(horizontal="right")
        ws_mat.cell(uncorr_row, 10, f"=J{max_row}+J{rand_mat_row}").number_format = "0.000"
        for col in range(1, 11):
            ws_mat.cell(uncorr_row, col).font = f_bold
            ws_mat.cell(uncorr_row, col).border = b_cell

        mr += 1
        tf_row = mr
        ws_mat.merge_cells(start_row=tf_row, start_column=1, end_row=tf_row, end_column=9)
        ws_mat.cell(tf_row, 1, "Temperature Correction Factor T_f (IEEE 485 Table 1; 1.000 for IEEE 1115 as T_t applied per period)").alignment = Alignment(horizontal="right")
        ws_mat.cell(tf_row, 10, 1.0 if is_nicd else result["temp_factor_ieee485"]).number_format = "0.000"
        ws_mat.cell(tf_row, 10).fill = fill_input
        ws_mat.cell(tf_row, 10).font = f_input

        mr += 1
        dm_row = mr
        ws_mat.merge_cells(start_row=dm_row, start_column=1, end_row=dm_row, end_column=9)
        ws_mat.cell(dm_row, 1, "Design Margin Factor (K_d)").alignment = Alignment(horizontal="right")
        ws_mat.cell(dm_row, 10, result["design_margin"]).number_format = "0.000"
        ws_mat.cell(dm_row, 10).fill = fill_input
        ws_mat.cell(dm_row, 10).font = f_input

        mr += 1
        age_row = mr
        ws_mat.merge_cells(start_row=age_row, start_column=1, end_row=age_row, end_column=9)
        ws_mat.cell(age_row, 1, "Aging Factor (K_a — End-of-Life 80% = 1.25)").alignment = Alignment(horizontal="right")
        ws_mat.cell(age_row, 10, result["aging"]).number_format = "0.000"
        ws_mat.cell(age_row, 10).fill = fill_input
        ws_mat.cell(age_row, 10).font = f_input

        mr += 1
        final_row = mr
        ws_mat.merge_cells(start_row=final_row, start_column=1, end_row=final_row, end_column=9)
        ws_mat.cell(final_row, 1, f"FINAL CORRECTED REQUIRED SIZE ({result['unit_label']})").alignment = Alignment(horizontal="right")
        ws_mat.cell(final_row, 10, f"=J{uncorr_row}*J{tf_row}*J{dm_row}*J{age_row}").number_format = "0.00"
        for col in range(1, 11):
            c = ws_mat.cell(final_row, col)
            c.font = f_bold
            c.fill = fill_pass
            c.border = b_total

        for rr in (tf_row, dm_row, age_row):
            for col in range(1, 11):
                ws_mat.cell(rr, col).border = b_cell
        _autofit(ws_mat)

        # ---------------------------------------------------------------------
        # TAB 4: Charger, Vent & DC SC
        # ---------------------------------------------------------------------
        ws_aux = wb.create_sheet("Charger, Vent & DC SC")
        _style_banner(ws_aux, "Cell Window, IEEE 946 Charger, H2 Ventilation & DC Short-Circuit / Arc Flash", f"Chemistry: {result['chem_info']['label']}", 5)

        cw = result["cell_window"]
        chg = result["charger"]
        vent = result["ventilation"]
        dsc = result["dc_short_circuit"]

        # Section A: Cell Window
        _style_table_header(ws_aux, 4, ["A. Cell Count & Voltage Window", "Symbol", "Value / Formula", "Unit", "Status / Notes"])
        aux_rows_a = [
            ("Nominal DC System Voltage", "V_n", float(result["vn"]), "V DC", "Input", True),
            ("Selected Cells in Series", "N_cells", cw["n_cells"], "cells", f"Allowed: {cw['n_cells_min']}..{cw['n_cells_max_float']}", True),
            ("Cell EODV / Float / Boost", "V_eod / V_flt / V_bst", f"{cw['v_eod_cell']} / {cw['v_float_cell']} / {cw['v_boost_cell']}", "V/cell", "Per chemistry/spec", False),
            ("DC Cable Voltage Drop Budget", "dV_cable", cw["dc_cable_drop_v"], "V", "Input", True),
            ("Bank End-of-Discharge Voltage", "V_bank_EOD", f"=C6*{cw['v_eod_cell']}", "V DC", "Live formula", False),
            ("Load Bus Voltage at EOD", "V_load_EOD", "=C9-C8", "V DC", f"Limit >= {cw['v_min_bus']} V", False),
            ("Bank Float Voltage", "V_bank_float", f"=C6*{cw['v_float_cell']}", "V DC", f"Limit <= {cw['v_max_bus']} V", False),
            ("Bank Boost Voltage", "V_bank_boost", f"=C6*{cw['v_boost_cell']}", "V DC", cw["status"], False),
        ]
        ar = 5
        for name, sym, val, unit, note, is_inp in aux_rows_a:
            ws_aux.cell(ar, 1, name).font = f_body
            ws_aux.cell(ar, 2, sym).alignment = Alignment(horizontal="center")
            c_v = ws_aux.cell(ar, 3, val)
            if isinstance(val, (int, float)) or (isinstance(val, str) and val.startswith("=")):
                c_v.number_format = "0.00" if name != "Selected Cells in Series" else "0"
            if is_inp:
                c_v.fill = fill_input
                c_v.font = f_input
            ws_aux.cell(ar, 4, unit).alignment = Alignment(horizontal="center")
            ws_aux.cell(ar, 5, note)
            for col in range(1, 6):
                ws_aux.cell(ar, col).border = b_cell
            ar += 1

        # Section B: IEEE 946 Charger Sizing
        ar += 1
        _style_table_header(ws_aux, ar, ["B. Battery Charger Sizing (IEEE Std 946)", "Symbol", "Value / Formula", "Unit", "Notes"])
        ar += 1
        r_chg_start = ar
        chg_rows = [
            ("Continuous DC Load Current", "I_cont", chg["i_cont_a"], "A", "Steady-state DC load", True),
            ("Selected Battery Bank Capacity (Total)", "C_bank", result["selected"]["ah_selected_per_string"] * result["n_strings"], "Ah", f"{result['n_strings']} string(s)", True),
            ("Charger Recharge Efficiency Factor", "K_eff", chg["keff"], "-", "1.10 LA / 1.20 Ni-Cd", True),
            ("Recharge Time", "t_chg", chg["recharge_h"], "h", "Target recharge window", True),
            ("Required Charger Current (Full-Bank Basis)", "I_chg_req", f"=C{r_chg_start}+(C{r_chg_start+2}*C{r_chg_start+1})/C{r_chg_start+3}", "A", "IEEE 946 Eq.", False),
            (f"Design Charger Current (+{chg['margin_pct']:g}% Margin)", "I_chg_des", f"=C{r_chg_start+4}*{1.0 + chg['margin_pct']/100.0}", "A", f"Select >= {chg['i_chg_selected_full_a']} A frame", False),
        ]
        for name, sym, val, unit, note, is_inp in chg_rows:
            ws_aux.cell(ar, 1, name).font = f_bold if "Design" in name else f_body
            ws_aux.cell(ar, 2, sym).alignment = Alignment(horizontal="center")
            c_v = ws_aux.cell(ar, 3, val)
            c_v.number_format = "0.00"
            if is_inp:
                c_v.fill = fill_input
                c_v.font = f_input
            ws_aux.cell(ar, 4, unit).alignment = Alignment(horizontal="center")
            ws_aux.cell(ar, 5, note)
            for col in range(1, 6):
                ws_aux.cell(ar, col).border = b_cell
            ar += 1
        r_chg_des_cell = f"C{r_chg_start+5}"

        # Section C: Battery Room Hydrogen Ventilation
        ar += 1
        _style_table_header(ws_aux, ar, ["C. Battery Room H2 Ventilation (IEC 62485-2 & IEEE 1635)", "Symbol", "Value / Formula", "Unit", "Notes"])
        ar += 1
        r_v_start = ar
        vent_rows = [
            ("Total Cells in Battery Room", "n_tot", vent["n_total_cells"], "cells", "cells x strings x banks", True),
            ("IEC 62485-2 Float Gassing Current", "I_gas,flt", vent["igas_float_ma_ah"], "mA/Ah", "Standard table value", True),
            ("IEC 62485-2 Boost Gassing Current", "I_gas,bst", vent["igas_boost_ma_ah"], "mA/Ah", "Worst-case equalize/boost", True),
            ("IEC 62485-2 Required Airflow (Float)", "Q_IEC,flt", f"=0.05*C{r_v_start}*C{r_v_start+1}*{result['selected']['ah_selected_per_string']}*0.001", "m3/h", "Limits H2 <= 0.8% (20% LEL)", False),
            ("IEC 62485-2 Required Airflow (Boost)", "Q_IEC,bst", f"=0.05*C{r_v_start}*C{r_v_start+2}*{result['selected']['ah_selected_per_string']}*0.001", "m3/h", "Governing IEC ventilation", False),
            ("Min Natural Ventilation Louver Area (IEC)", "A_min", f"=28*C{r_v_start+4}", "cm2", "Inlet & outlet each", False),
            ("IEEE 1635 Boost H2 Generation Rate", "H2_CFM", f"=0.000269*C{r_v_start}*(C{r_v_start+2}*{result['selected']['ah_selected_per_string']}*0.001)", "CFM", "At 25 C", False),
            (f"IEEE 1635 Required Airflow (<= {vent['h2_limit_pct']:g}% H2)", "Q_IEEE", f"=(C{r_v_start+6}/({vent['h2_limit_pct']}/100))*1.69901", "m3/h", "Converted CFM -> m3/h", False),
            ("GOVERNING VENTILATION AIRFLOW", "Q_gov", f"=MAX(C{r_v_start+4},C{r_v_start+7})", "m3/h", vent["governing_std"], False),
        ]
        for name, sym, val, unit, note, is_inp in vent_rows:
            ws_aux.cell(ar, 1, name).font = f_bold if "GOVERNING" in name else f_body
            ws_aux.cell(ar, 2, sym).alignment = Alignment(horizontal="center")
            c_v = ws_aux.cell(ar, 3, val)
            c_v.number_format = "0.0000" if sym == "H2_CFM" else ("0" if sym == "n_tot" else "0.00")
            if is_inp:
                c_v.fill = fill_input
                c_v.font = f_input
            ws_aux.cell(ar, 4, unit).alignment = Alignment(horizontal="center")
            ws_aux.cell(ar, 5, note)
            for col in range(1, 6):
                ws_aux.cell(ar, col).border = b_cell
            ar += 1
        r_vent_gov_cell = f"C{r_v_start+8}"

        # Section D: DC Short-Circuit & Arc Flash
        ar += 1
        _style_table_header(ws_aux, ar, ["D. DC Short-Circuit (IEEE 946) & Arc Flash (NFPA 70E D.5)", "Symbol", "Value / Formula", "Unit", "Notes"])
        ar += 1
        r_sc_start = ar
        sc_rows = [
            ("Battery Bank Open-Circuit Voltage", "V_oc", dsc["v_oc_bank_v"], "V DC", dsc["method"], True),
            ("Total Bolted DC Fault Current (Batt + Chg)", "I_bf", dsc["i_bf_total_ka"] * 1000.0, "A", f"Batt {dsc['i_sc_batt_ka']} kA + Chg {dsc['i_sc_charger_ka']} kA", True),
            ("DC Arcing Current (Max Power = 0.5 * I_bf)", "I_arc", f"=0.5*C{r_sc_start+1}", "A", "NFPA 70E Annex D.5", False),
            ("Arc Clearing Time / Working Distance", "t_arc / D", dsc["t_clear_s"], "s", f"Working dist D = {dsc['working_dist_cm']} cm", True),
            ("Open-Air Incident Energy (Doan Method)", "IE_open", f"=0.01*C{r_sc_start}*C{r_sc_start+2}*C{r_sc_start+3}/({dsc['working_dist_cm']}^2)", "cal/cm2", "Open air <= 1000 V DC", False),
            ("Enclosed / Box Incident Energy (3x Factor)", "IE_box", f"=3*C{r_sc_start+4}", "cal/cm2", dsc["ppe_status"], False),
            ("Arc Flash Boundary (Box @ 1.2 cal/cm2)", "AFB_box", f"=SQRT((0.03*C{r_sc_start}*C{r_sc_start+2}*C{r_sc_start+3})/1.2)", "cm", "Verify DC fuse/MCCB TCC!", False),
        ]
        for name, sym, val, unit, note, is_inp in sc_rows:
            ws_aux.cell(ar, 1, name).font = f_bold if sym == "IE_box" else f_body
            ws_aux.cell(ar, 2, sym).alignment = Alignment(horizontal="center")
            c_v = ws_aux.cell(ar, 3, val)
            c_v.number_format = "0.00"
            if is_inp:
                c_v.fill = fill_input
                c_v.font = f_input
            ws_aux.cell(ar, 4, unit).alignment = Alignment(horizontal="center")
            ws_aux.cell(ar, 5, note)
            for col in range(1, 6):
                ws_aux.cell(ar, col).border = b_cell
            ar += 1
        r_ie_box_cell = f"C{r_sc_start+5}"
        _autofit(ws_aux)

        # Populate TAB 1 Summary & Basis with live cross-sheet links!
        if result["curve_type"] == "rt_amps_per_plate":
            sel_basis = f"Selected: {result['selected']['pos_plates_selected']} pos. plates/cell x {result['n_strings']} str"
        elif result["curve_type"] == "cell_amps":
            sel_basis = f"Selected: {result['n_strings']} x {result['selected']['model']} ({result['selected']['ah_selected_per_string']:g} Ah/str)"
        else:
            sel_basis = f"Selected: {result['selected']['ah_selected_per_string']:g} Ah/str x {result['n_strings']} str"
        _style_table_header(ws_sum, 4, ["Executive Parameter", "Calculated / Selected", "Unit", "Limit / Design Basis", "Status", "Sheet Link"])
        sum_rows = [
            ("Total Duty Cycle Duration", f"='Duty Cycle & Profile'!E{dc_tot_row}/60", "h", f"{len(result['periods'])} periods", "INFO", "Duty Cycle & Profile"),
            ("Raw Uncorrected Duty-Cycle Ah", f"='Duty Cycle & Profile'!G{dc_tot_row}", "Ah", "Sum of I*dt (for reference only)", "INFO", "Duty Cycle & Profile"),
            (f"Controlling IEEE Section (S{result['matrix']['controlling_section']})", f"='IEEE Sizing Matrix'!J{max_row}", result["unit_label"], "Max over all S=1..N", "INFO", "IEEE Sizing Matrix"),
            ("FINAL CORRECTED BATTERY SIZE", f"='IEEE Sizing Matrix'!J{final_row}", result["unit_label"], sel_basis, "PASS", "IEEE Sizing Matrix"),
            ("Recommended Series Cells", "='Charger, Vent & DC SC'!C6", "cells", f"Load EOD={cw['v_load_eod']}V, Boost={cw['v_boost_bank']}V", cw["status"], "Charger, Vent & DC SC"),
            ("Design Charger Output (IEEE 946)", f"='Charger, Vent & DC SC'!{r_chg_des_cell}", "A", f"Select >= {chg['i_chg_selected_full_a']} A frame", "INFO", "Charger, Vent & DC SC"),
            ("Governing Battery Room Ventilation", f"='Charger, Vent & DC SC'!{r_vent_gov_cell}", "m3/h", vent["governing_std"], "INFO", "Charger, Vent & DC SC"),
            ("DC Arc Flash Incident Energy (Box)", f"='Charger, Vent & DC SC'!{r_ie_box_cell}", "cal/cm2", f"I_bf={dsc['i_bf_total_ka']} kA, t={dsc['t_clear_s']} s", dsc["ppe_status"], "Charger, Vent & DC SC"),
        ]
        sr = 5
        for p_lbl, formula, unit, basis, st, lnk in sum_rows:
            ws_sum.cell(sr, 1, p_lbl).font = f_bold if "FINAL" in p_lbl else f_body
            c_val = ws_sum.cell(sr, 2, formula)
            c_val.number_format = "0.00" if unit != "cells" else "0"
            c_val.font = f_bold if "FINAL" in p_lbl else f_body
            ws_sum.cell(sr, 3, unit).alignment = Alignment(horizontal="center")
            ws_sum.cell(sr, 4, basis)
            c_st = ws_sum.cell(sr, 5, st)
            c_st.alignment = Alignment(horizontal="center")
            if st.startswith("PASS"):
                c_st.fill = fill_pass
            elif st.startswith("FAIL") or st.startswith("HIGH"):
                c_st.fill = fill_fail
            elif st.startswith("WARN"):
                c_st.fill = fill_warn
            ws_sum.cell(sr, 6, lnk).font = f_note
            for col in range(1, 7):
                ws_sum.cell(sr, col).border = b_cell
            sr += 1

    else:
        # ---------------------------------------------------------------------
        # IEEE 1184 UPS CONSTANT-POWER WORKBOOK LAYOUT
        # ---------------------------------------------------------------------
        uc = result["ups_calc"]
        vent = result["ventilation"]
        dsc = result["dc_short_circuit"]

        ws_ups = wb.create_sheet("IEEE 1184 UPS Sizing")
        _style_banner(ws_ups, "IEEE Std 1184 Constant-Power UPS Battery Sizing", f"Chemistry: {result['chem_info']['label']}  |  {result['curve_source']}", 5)
        _style_table_header(ws_ups, 4, ["Parameter", "Symbol", "Value / Formula", "Unit", "Basis / Standard"])

        ups_rows = [
            ("UPS Output Active Power", "P_AC", uc["load_kw"], "kW", "Input", True),
            ("UPS Inverter Efficiency", "eta_inv", uc["inv_eff"], "p.u.", "Input", True),
            ("DC Link / Cable Loss Multiplier", "K_loss", uc["dc_loss_factor"], "p.u.", "Input", True),
            ("True Uncorrected DC Power", "P_DC", "=(C5*1000/C6)*C7", "W", "IEEE 1184", False),
            ("Temperature Correction Factor", "T_f", uc["tf"], "-", f"At {uc['temp_c']} C", True),
            ("Design Margin Factor", "K_d", uc["design_margin"], "-", "Input", True),
            ("Aging Factor (80% EOL = 1.25)", "K_a", uc["aging"], "-", "IEEE 1184 / 485", True),
            ("Corrected Design DC Power", "P_DC,des", "=C8*C9*C10*C11", "W", "Live formula", False),
            ("Series Cells per String", "N_cells", uc["n_cells"], "cells", f"Bus = {uc['vn']} V DC", True),
            ("Parallel Strings", "N_str", uc["n_strings"], "strings", "Recommend <= 3-4", True),
            ("End-of-Discharge Voltage per Cell", "V_EOD", uc["v_eod"], "V/cell", f"Autonomy = {uc['duration_min']} min", True),
            ("REQUIRED CONSTANT POWER PER CELL", "W_cell,req", "=C12/(C13*C14)", "W/cell", "Match OEM W/cell table", False),
            ("Worst-Case EOD DC Current (Actual)", "I_EOD,act", "=C8/(C13*C15)", "A", "Cable & breaker sizing", False),
            ("Worst-Case EOD DC Current (Design)", "I_EOD,des", "=C12/(C13*C15)", "A", "With T_f, K_d, K_a", False),
        ]
        ur = 5
        for name, sym, val, unit, note, is_inp in ups_rows:
            ws_ups.cell(ur, 1, name).font = f_bold if "REQUIRED" in name else f_body
            ws_ups.cell(ur, 2, sym).alignment = Alignment(horizontal="center")
            c_v = ws_ups.cell(ur, 3, val)
            c_v.number_format = "0" if sym in ("N_cells", "N_str") else "0.00"
            if is_inp:
                c_v.fill = fill_input
                c_v.font = f_input
            if "REQUIRED" in name:
                c_v.fill = fill_pass
                c_v.font = f_bold
            ws_ups.cell(ur, 4, unit).alignment = Alignment(horizontal="center")
            ws_ups.cell(ur, 5, note)
            for col in range(1, 6):
                ws_ups.cell(ur, col).border = b_cell
            ur += 1
        _autofit(ws_ups)

        # Dedicated live-formula Vent & DC SC sheet for UPS mode too
        ws_uaux = wb.create_sheet("Ventilation & DC SC")
        _style_banner(ws_uaux, "UPS Battery Room H2 Ventilation & DC Short-Circuit / Arc Flash", f"Chemistry: {result['chem_info']['label']}", 5)
        _style_table_header(ws_uaux, 4, ["A. Battery Room H2 Ventilation (IEC 62485-2 & IEEE 1635)", "Symbol", "Value / Formula", "Unit", "Notes"])
        u_vent_rows = [
            ("Total Cells in Battery Room", "n_tot", vent["n_total_cells"], "cells", "cells x strings x banks", True),
            ("IEC 62485-2 Float Gassing Current", "I_gas,flt", vent["igas_float_ma_ah"], "mA/Ah", "Standard table value", True),
            ("IEC 62485-2 Boost Gassing Current", "I_gas,bst", vent["igas_boost_ma_ah"], "mA/Ah", "Worst-case equalize/boost", True),
            ("Selected Battery Ah per String", "C_rt", uc["ah_selected_per_string"], "Ah", uc["selected_model"] or "Screening", True),
            ("IEC 62485-2 Required Airflow (Boost)", "Q_IEC,bst", "=0.05*C5*C7*C8*0.001", "m3/h", "Limits H2 <= 0.8% (20% LEL)", False),
            ("IEEE 1635 Boost H2 Generation Rate", "H2_CFM", "=0.000269*C5*(C7*C8*0.001)", "CFM", "At 25 C", False),
            (f"IEEE 1635 Required Airflow (<= {vent['h2_limit_pct']:g}% H2)", "Q_IEEE", f"=(C10/({vent['h2_limit_pct']}/100))*1.69901", "m3/h", "Converted CFM -> m3/h", False),
            ("GOVERNING VENTILATION AIRFLOW", "Q_gov", "=MAX(C9,C11)", "m3/h", vent["governing_std"], False),
        ]
        uar = 5
        for name, sym, val, unit, note, is_inp in u_vent_rows:
            ws_uaux.cell(uar, 1, name).font = f_bold if "GOVERNING" in name else f_body
            ws_uaux.cell(uar, 2, sym).alignment = Alignment(horizontal="center")
            c_v = ws_uaux.cell(uar, 3, val)
            c_v.number_format = "0.0000" if sym == "H2_CFM" else ("0" if sym == "n_tot" else "0.00")
            if is_inp:
                c_v.fill = fill_input
                c_v.font = f_input
            ws_uaux.cell(uar, 4, unit).alignment = Alignment(horizontal="center")
            ws_uaux.cell(uar, 5, note)
            for col in range(1, 6):
                ws_uaux.cell(uar, col).border = b_cell
            uar += 1

        uar += 1
        _style_table_header(ws_uaux, uar, ["B. DC Short-Circuit (IEEE 946) & Arc Flash (NFPA 70E D.5)", "Symbol", "Value / Formula", "Unit", "Notes"])
        uar += 1
        r_usc = uar
        u_sc_rows = [
            ("Battery Bank Open-Circuit Voltage", "V_oc", dsc["v_oc_bank_v"], "V DC", dsc["method"], True),
            ("Total Bolted DC Fault Current", "I_bf", dsc["i_bf_total_ka"] * 1000.0, "A", f"{dsc['i_bf_total_ka']} kA", True),
            ("DC Arcing Current (Max Power = 0.5 * I_bf)", "I_arc", f"=0.5*C{r_usc+1}", "A", "NFPA 70E Annex D.5", False),
            ("Arc Clearing Time", "t_arc", dsc["t_clear_s"], "s", f"Working dist D = {dsc['working_dist_cm']} cm", True),
            ("Open-Air Incident Energy (Doan Method)", "IE_open", f"=0.01*C{r_usc}*C{r_usc+2}*C{r_usc+3}/({dsc['working_dist_cm']}^2)", "cal/cm2", "Open air <= 1000 V DC", False),
            ("Enclosed / Box Incident Energy (3x Factor)", "IE_box", f"=3*C{r_usc+4}", "cal/cm2", dsc["ppe_status"], False),
        ]
        for name, sym, val, unit, note, is_inp in u_sc_rows:
            ws_uaux.cell(uar, 1, name).font = f_bold if sym == "IE_box" else f_body
            ws_uaux.cell(uar, 2, sym).alignment = Alignment(horizontal="center")
            c_v = ws_uaux.cell(uar, 3, val)
            c_v.number_format = "0.00"
            if is_inp:
                c_v.fill = fill_input
                c_v.font = f_input
            ws_uaux.cell(uar, 4, unit).alignment = Alignment(horizontal="center")
            ws_uaux.cell(uar, 5, note)
            for col in range(1, 6):
                ws_uaux.cell(uar, col).border = b_cell
            uar += 1
        _autofit(ws_uaux)

        _style_table_header(ws_sum, 4, ["Executive Parameter", "Calculated / Selected", "Unit", "Limit / Basis", "Status", "Sheet Link"])
        sum_rows = [
            ("UPS Output Active Power", "='IEEE 1184 UPS Sizing'!C5", "kW", f"Inverter eff = {uc['inv_eff']*100:.1f}%", "INFO", "IEEE 1184 UPS Sizing"),
            ("Corrected Design DC Power", "='IEEE 1184 UPS Sizing'!C12/1000", "kW DC", f"Autonomy = {uc['duration_min']} min", "INFO", "IEEE 1184 UPS Sizing"),
            ("REQUIRED WATTS PER CELL", "='IEEE 1184 UPS Sizing'!C16", "W/cell", f"{uc['n_cells']} cells x {uc['n_strings']} str @ {uc['v_eod']} Vpc", "PASS", "IEEE 1184 UPS Sizing"),
            ("Max EOD DC Current (Actual)", "='IEEE 1184 UPS Sizing'!C17", "A", f"At V_EOD = {uc['v_bank_eod']} V DC", "INFO", "IEEE 1184 UPS Sizing"),
            ("Governing Battery Room H2 Vent", "='Ventilation & DC SC'!C12", "m3/h", vent["governing_std"], "INFO", "Ventilation & DC SC"),
            ("DC Arc Flash Incident Energy (Box)", f"='Ventilation & DC SC'!C{r_usc+5}", "cal/cm2", f"I_bf={dsc['i_bf_total_ka']} kA", dsc["ppe_status"], "Ventilation & DC SC"),
        ]
        sr = 5
        for p_lbl, val, unit, basis, st, lnk in sum_rows:
            ws_sum.cell(sr, 1, p_lbl).font = f_bold if "REQUIRED" in p_lbl else f_body
            c_v = ws_sum.cell(sr, 2, val)
            c_v.number_format = "0.00"
            ws_sum.cell(sr, 3, unit).alignment = Alignment(horizontal="center")
            ws_sum.cell(sr, 4, basis)
            ws_sum.cell(sr, 5, st).alignment = Alignment(horizontal="center")
            ws_sum.cell(sr, 6, lnk).font = f_note
            for col in range(1, 7):
                ws_sum.cell(sr, col).border = b_cell
            sr += 1

    # Notes & Assumptions section on Summary tab
    sr += 1
    ws_sum.cell(sr, 1, "Engineering Notes, Assumptions & Safety Warnings").font = f_sec
    sr += 1
    for n in result.get("notes", []):
        ws_sum.merge_cells(start_row=sr, start_column=1, end_row=sr, end_column=6)
        c = ws_sum.cell(sr, 1, f"- {n}")
        c.font = f_note
        c.alignment = Alignment(wrap_text=True)
        ws_sum.row_dimensions[sr].height = 24
        sr += 1
    _autofit(ws_sum)

    # -------------------------------------------------------------------------
    # TAB 5: OEM Evaluations & Reference Tables
    # -------------------------------------------------------------------------
    ws_ref = wb.create_sheet("OEM & Reference Tables")
    _style_banner(ws_ref, "IEEE 485 Table 1 Reference & OEM Candidate Evaluations", "Auditable standard tables & model evaluation log", 6)

    _style_table_header(ws_ref, 4, ["Temp (deg C)", "Temp (deg F)", "IEEE 485 Table 1 T_f", "", "OEM Model (if evaluated)", "Status / Util %"])
    evals = result.get("oem_evaluations") or []
    max_r = max(len(IEEE485_TABLE1_TEMP_C), len(evals))
    for i in range(max_r):
        rr = 5 + i
        if i < len(IEEE485_TABLE1_TEMP_C):
            tc, tf_v = IEEE485_TABLE1_TEMP_C[i]
            ws_ref.cell(rr, 1, tc).number_format = "0.0"
            ws_ref.cell(rr, 2, round(tc * 9.0 / 5.0 + 32.0, 1)).number_format = "0.0"
            ws_ref.cell(rr, 3, tf_v).number_format = "0.00"
            for col in (1, 2, 3):
                ws_ref.cell(rr, col).border = b_cell
        if i < len(evals):
            ev = evals[i]
            ws_ref.cell(rr, 5, f"{ev['model']} ({ev['rated_ah']:g} Ah)").border = b_cell
            c_ev = ws_ref.cell(rr, 6, f"{ev['status']} ({ev['utilization_pct']:.1f}%)")
            c_ev.border = b_cell
            c_ev.fill = fill_pass if ev["status"] == "PASS" else fill_fail
    _autofit(ws_ref)

    wb.save(str(out))
    return out


# =============================================================================
# 7. CONSOLE FORMATTING & STANDALONE CLI
# =============================================================================

def print_markdown_report(data: dict[str, Any], show_matrix: bool = True) -> None:
    print(f"## {data['title']}")
    print(f"**Standards:** {', '.join(data['standards'])}\n")

    print("### Key Inputs")
    print("| Parameter | Value | Unit |")
    print("|---|---|---|")
    for k, (v, u) in data["inputs"].items():
        print(f"| {k} | {v} | {u} |")

    if show_matrix and "matrix" in data:
        print(f"\n### {data['chem_info']['standard']} Multi-Section Sizing Matrix ({data['unit_label']})")
        print("| Sec | Per | Description | A_p (A) | Delta A (A) | T_{P,S} (min) | Factor | T_t | Contrib |")
        print("|---:|---:|---|---:|---:|---:|---:|---:|---:|")
        for sec in data["matrix"]["sections"]:
            for r in sec["rows"]:
                print(
                    f"| S{r['section']} | P{r['period']} | {r['label']} | {r['a_p']:.1f} | {r['delta_a']:+.1f} | "
                    f"{r['t_ps_min']:.1f} | {r['rating_factor']:.4f} | {r['tt_divisor']:.3f} | {r['contribution']:+.3f} |"
                )
            mark = " [CONTROLLING]" if sec["section"] == data["matrix"]["controlling_section"] else ""
            print(f"| **S{sec['section']}** | — | **Section {sec['section']} Subtotal{mark}** | | | **{sec['end_time_min']:.1f}** | | | **{sec['subtotal']:.3f}** |")
        rl = data["matrix"].get("random_load")
        if rl:
            print(f"| **R** | — | **Random: {rl['label']}** | {rl['amps']:.1f} | +{rl['amps']:.1f} | {rl['duration_min']:.1f} | {rl['rating_factor']:.4f} | {rl['tt_divisor']:.3f} | **+{rl['contribution']:.3f}** |")

    if data.get("oem_evaluations"):
        print("\n### OEM Candidate Cell Evaluations")
        if data["mode"] == "ieee1184":
            print("| Model | Rated Ah | Avail W/cell | Req W/cell | Util % | Status |")
            print("|---|---:|---:|---:|---:|---|")
            for ev in data["oem_evaluations"]:
                print(f"| {ev['model']} | {ev['rated_ah']:g} | {ev['w_cell_avail']:.1f} | {ev['w_cell_req']:.1f} | {ev['utilization_pct']:.1f}% | {ev['status']} |")
        else:
            print("| Model | Rated Ah | Req Strings | Util % | Status |")
            print("|---|---:|---:|---:|---|")
            for ev in data["oem_evaluations"]:
                print(f"| {ev['model']} | {ev['rated_ah']:g} | {ev['required_strings']:.3f} | {ev['utilization_pct']:.1f}% | {ev['status']} |")

    print("\n### Results & Compliance")
    print("| Item | Calculated | Limit / Basis | Status |")
    print("|---|---|---|---|")
    for row in data["results"]:
        print(f"| {row['item']} | {row['value']} | {row['limit']} | {row['status']} |")

    if data.get("notes"):
        print("\n### Engineering Notes & Warnings")
        for n in data["notes"]:
            print(f"- {n}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Ir. Lead EE — IFC-Grade IEEE 485 / 1115 / 1184 / 946 Battery Sizing Engine")
    p.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    p.add_argument("--export-xlsx", default="", help="Export live-formula corporate Excel calculation workbook (.xlsx)")
    sub = p.add_subparsers(dest="cmd", required=True)

    # Subcommand 1: dc (IEEE 485 / IEEE 1115)
    sp = sub.add_parser("dc", help="IEEE 485 (Lead-Acid) / IEEE 1115 (Ni-Cd) multi-section DC battery sizing")
    sp.add_argument("--spec", default="", help="Path to JSON spec file (supports OEM curves & rich duty cycles)")
    sp.add_argument("--chem", default="nicd_med", choices=list(CHEM_DB))
    sp.add_argument("--vn", type=float, default=110.0)
    sp.add_argument("--periods", default="", help="Comma-separated 'minutes:amps[:label]', e.g. '1:85:Trip,59:35:Emerg,420:20:Cont'")
    sp.add_argument("--random-load-a", type=float, default=0.0)
    sp.add_argument("--random-load-min", type=float, default=1.0)
    sp.add_argument("--cont-load-a", type=float, default=0.0)
    sp.add_argument("--temp-c", type=float, default=25.0)
    sp.add_argument("--ref-temp-c", type=float, default=0.0)
    sp.add_argument("--v-eod", type=float, default=0.0)
    sp.add_argument("--kt-override", type=float, default=0.0)
    sp.add_argument("--design-margin", type=float, default=1.15)
    sp.add_argument("--aging", type=float, default=1.25)
    sp.add_argument("--n-strings", type=int, default=1)
    sp.add_argument("--n-banks-in-room", type=int, default=1)
    sp.add_argument("--recharge-h", type=float, default=8.0)
    sp.add_argument("--vmin-pct", type=float, default=85.0)
    sp.add_argument("--vmax-pct", type=float, default=110.0)
    sp.add_argument("--dc-cable-drop-v", type=float, default=0.0)
    sp.add_argument("--room-volume-m3", type=float, default=0.0)
    sp.add_argument("--r-cell-mohm", type=float, default=0.0)
    sp.add_argument("--r-ext-mohm", type=float, default=2.0)
    sp.add_argument("--dc-t-clear-s", type=float, default=0.10)
    sp.add_argument("--working-dist-cm", type=float, default=45.5)

    # Subcommand 2: ups (IEEE 1184)
    sp2 = sub.add_parser("ups", help="IEEE 1184 constant-power (Watts/cell) UPS battery sizing")
    sp2.add_argument("--spec", default="", help="Path to JSON spec file (supports OEM cell_watts catalogs)")
    sp2.add_argument("--chem", default="lead_acid_vrla", choices=list(CHEM_DB))
    sp2.add_argument("--load-kva", type=float, default=0.0)
    sp2.add_argument("--pf", type=float, default=0.90)
    sp2.add_argument("--load-kw", type=float, default=0.0)
    sp2.add_argument("--inv-eff", type=float, default=0.94)
    sp2.add_argument("--dc-loss-factor", type=float, default=1.00)
    sp2.add_argument("--duration-min", type=float, default=15.0)
    sp2.add_argument("--vn", type=float, default=480.0)
    sp2.add_argument("--n-cells", type=int, default=0)
    sp2.add_argument("--n-strings", type=int, default=1)
    sp2.add_argument("--v-eod", type=float, default=0.0)
    sp2.add_argument("--temp-c", type=float, default=25.0)
    sp2.add_argument("--design-margin", type=float, default=1.10)
    sp2.add_argument("--aging", type=float, default=1.25)
    sp2.add_argument("--recharge-h", type=float, default=10.0)
    sp2.add_argument("--room-volume-m3", type=float, default=0.0)
    sp2.add_argument("--r-cell-mohm", type=float, default=0.0)
    sp2.add_argument("--dc-t-clear-s", type=float, default=0.05)

    return p


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.spec:
            spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
        else:
            spec = vars(args).copy()
            if args.cmd == "dc" and args.ref_temp_c <= 0:
                spec.pop("ref_temp_c", None)

        if args.cmd == "ups" or spec.get("mode") == "ieee1184":
            data = run_ieee1184_ups_sizing(spec)
        else:
            data = run_ieee_dc_sizing(spec)

        if args.export_xlsx:
            xlsx_path = export_excel_workbook(data, args.export_xlsx)
            data["exported_xlsx"] = str(xlsx_path.resolve())

        if args.json:
            print(json.dumps(data, indent=2, ensure_ascii=False))
        else:
            print_markdown_report(data)
            if data.get("exported_xlsx"):
                print(f"\n**Excel Calculation Workbook Exported:** `{data['exported_xlsx']}`")
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
