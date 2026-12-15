#!/usr/bin/env python3
"""
Multi-Bus Technical Power System Analysis & Study Report Engine (Ir. Lead EE).

Powered by NumPy + Python standard library (zero extra dependencies).
Capabilities:
1. load-flow       : Full AC Newton-Raphson Power Flow (polar coords, tap/shift, Q-limits)
                     + Automated N-1 Contingency Analysis (with islanding detection)
2. short-circuit   : Full Multi-Bus IEC 60909-0 Short-Circuit Solver (Z1 & Z0 matrices,
                     3-ph Ik'', 1-ph Ik1'', peak ip, DC tau, thermal Ith, switchgear duty audit,
                     transformer KT factor, vector groups YNyn/YNd/Dyn/Dd, NER 3*Zn)
3. harmonics       : IEEE 519-2022 & IEC 61000-3-6 Harmonic Distortion (THDv, TDD) &
                     Shunt Capacitor Parallel Resonance Screening
4. arc-flash       : IEEE 1584-2018 Annex D Lee Method Arc Flash Incident Energy &
                     Arc Flash Boundary Screening + NFPA 70E PPE Category Mapping
5. grid-code       : SMIB Transient Stability Critical Clearing Time (Equal Area + RK4),
                     Reactive Power Capability (w/ GSU losses), & Primary Droop / RoCoF
6. generate-report : Runs full suite on a network JSON and generates a complete,
                     client/utility-ready Electrical Power System Study Report (.md)
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import math
import re
import sys
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np

SQRT2 = math.sqrt(2.0)
SQRT3 = math.sqrt(3.0)


def _configure_stdio() -> None:
    for s in (sys.stdin, sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass


def _load_network(path: str) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


# ==============================================================================
# 1. MULTI-BUS AC NEWTON-RAPHSON LOAD FLOW & N-1 CONTINGENCY
# ==============================================================================


def _build_ybus(net: dict[str, Any], out_branch_ids: set[str] | None = None) -> tuple[np.ndarray, list[dict], dict[str, int]]:
    out_ids = out_branch_ids or set()
    buses = net["buses"]
    idx = {b["id"]: i for i, b in enumerate(buses)}
    n = len(buses)
    s_base = float(net.get("base_mva", 100.0))
    ybus = np.zeros((n, n), dtype=complex)

    # Shunt elements at buses (positive q_mvar = capacitor injecting Q -> +j*B)
    for sh in net.get("shunts", []):
        if not sh.get("in_service", True):
            continue
        i = idx[sh["bus"]]
        p_mw = float(sh.get("p_mw", 0.0))
        q_mvar = float(sh.get("q_mvar", 0.0))
        # Y_shunt in pu: S = V^2 * Y* => Y = (P - jQ)/Sbase; wait for capacitor generating +Q_gen, Q_load = -Q_gen => Y = +j*(Q_mvar/Sbase)
        ybus[i, i] += complex(p_mw / s_base, q_mvar / s_base)

    active_branches = []
    for br in net.get("branches", []):
        if not br.get("in_service", True) or br["id"] in out_ids:
            continue
        active_branches.append(br)
        i = idx[br["from_bus"]]
        j = idx[br["to_bus"]]
        r = float(br.get("r_pu", 0.0))
        x = float(br.get("x_pu", 0.0))
        b_tot = float(br.get("b_pu", 0.0))
        tap = float(br.get("tap_pu", 1.0))
        shift_deg = float(br.get("shift_deg", 0.0))
        if abs(r) < 1e-12 and abs(x) < 1e-12:
            x = 1e-5
        y_ser = 1.0 / complex(r, x)
        y_ch = complex(0.0, b_tot / 2.0)
        a = tap * np.exp(1j * math.radians(shift_deg))

        ybus[i, i] += (y_ser + y_ch) / (abs(a) ** 2)
        ybus[j, j] += y_ser + y_ch
        ybus[i, j] -= y_ser / np.conj(a)
        ybus[j, i] -= y_ser / a

    return ybus, active_branches, idx


def _check_connected_to_slack(net: dict[str, Any], active_branches: list[dict]) -> list[str]:
    buses = net["buses"]
    slack_ids = [b["id"] for b in buses if b.get("type", "pq").lower() == "slack"]
    if not slack_ids:
        return [b["id"] for b in buses]
    adj: dict[str, list[str]] = {b["id"]: [] for b in buses}
    for br in active_branches:
        adj[br["from_bus"]].append(br["to_bus"])
        adj[br["to_bus"]].append(br["from_bus"])
    visited = set(slack_ids)
    q = deque(slack_ids)
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in visited:
                visited.add(v)
                q.append(v)
    return [b["id"] for b in buses if b["id"] not in visited]


def solve_load_flow(
    net: dict[str, Any],
    out_branch_ids: set[str] | None = None,
    v_min_pu: float = 0.95,
    v_max_pu: float = 1.05,
    max_iter: int = 40,
    tol: float = 1e-8,
) -> dict[str, Any]:
    buses = net["buses"]
    n = len(buses)
    s_base = float(net.get("base_mva", 100.0))
    ybus, active_branches, idx = _build_ybus(net, out_branch_ids)

    islanded = _check_connected_to_slack(net, active_branches)
    if islanded:
        return {
            "converged": False,
            "islanded_buses": islanded,
            "error": f"Islanded bus(es) disconnected from slack: {', '.join(islanded)}",
        }

    # Aggregate scheduled P and Q per bus (in pu, net injection = Gen - Load)
    p_gen = np.zeros(n)
    q_gen = np.zeros(n)
    q_min = np.full(n, -1e9)
    q_max = np.full(n, 1e9)
    has_q_lim = np.zeros(n, dtype=bool)
    p_load = np.zeros(n)
    q_load = np.zeros(n)

    bus_type = [b.get("type", "pq").lower() for b in buses]
    v_mag = np.array([float(b.get("v_set_pu", 1.0)) for b in buses], dtype=float)
    v_ang = np.zeros(n, dtype=float)

    for g in net.get("generators", []):
        if not g.get("in_service", True):
            continue
        i = idx[g["bus"]]
        p_gen[i] += float(g.get("p_mw", 0.0)) / s_base
        q_gen[i] += float(g.get("q_mvar", 0.0)) / s_base
        if "v_set_pu" in g and bus_type[i] in ("slack", "pv"):
            v_mag[i] = float(g["v_set_pu"])
        if "q_min_mvar" in g and "q_max_mvar" in g:
            if not has_q_lim[i]:
                q_min[i] = 0.0
                q_max[i] = 0.0
                has_q_lim[i] = True
            q_min[i] += float(g["q_min_mvar"]) / s_base
            q_max[i] += float(g["q_max_mvar"]) / s_base

    for ld in net.get("loads", []):
        if not ld.get("in_service", True):
            continue
        i = idx[ld["bus"]]
        p_load[i] += float(ld.get("p_mw", 0.0)) / s_base
        q_load[i] += float(ld.get("q_mvar", 0.0)) / s_base

    p_spec = p_gen - p_load
    q_spec = q_gen - q_load

    G = ybus.real
    B = ybus.imag

    slack_idx = [i for i, t in enumerate(bus_type) if t == "slack"]
    if len(slack_idx) != 1:
        raise ValueError(f"Network must have exactly 1 slack bus; found {len(slack_idx)}.")

    cur_types = list(bus_type)
    converged = False
    iters = 0
    max_mismatch = 0.0
    q_clamped_notes: list[str] = []

    for outer in range(5):  # Allow PV -> PQ Q-limit switching
        non_slack = [i for i in range(n) if cur_types[i] != "slack"]
        pq_buses = [i for i in range(n) if cur_types[i] == "pq"]
        n_ns = len(non_slack)
        n_pq = len(pq_buses)

        converged = False
        for it in range(1, max_iter + 1):
            iters = it
            v_cplx = v_mag * np.exp(1j * v_ang)
            i_inj = ybus @ v_cplx
            s_calc = v_cplx * np.conj(i_inj)
            p_calc = s_calc.real
            q_calc = s_calc.imag

            dp = p_spec[non_slack] - p_calc[non_slack]
            dq = q_spec[pq_buses] - q_calc[pq_buses]
            mismatch = np.concatenate([dp, dq])
            max_mismatch = float(np.max(np.abs(mismatch))) if mismatch.size else 0.0
            if max_mismatch < tol:
                converged = True
                break

            # Build exact polar Jacobian
            J1 = np.zeros((n_ns, n_ns))
            J2 = np.zeros((n_ns, n_pq))
            J3 = np.zeros((n_pq, n_ns))
            J4 = np.zeros((n_pq, n_pq))

            for a_i, i in enumerate(non_slack):
                for a_k, k in enumerate(non_slack):
                    if i == k:
                        J1[a_i, a_k] = -q_calc[i] - B[i, i] * (v_mag[i] ** 2)
                    else:
                        th = v_ang[i] - v_ang[k]
                        J1[a_i, a_k] = v_mag[i] * v_mag[k] * (G[i, k] * math.sin(th) - B[i, k] * math.cos(th))

                for b_k, k in enumerate(pq_buses):
                    if i == k:
                        J2[a_i, b_k] = p_calc[i] / v_mag[i] + G[i, i] * v_mag[i]
                    else:
                        th = v_ang[i] - v_ang[k]
                        J2[a_i, b_k] = v_mag[i] * (G[i, k] * math.cos(th) + B[i, k] * math.sin(th))

            for b_i, i in enumerate(pq_buses):
                for a_k, k in enumerate(non_slack):
                    if i == k:
                        J3[b_i, a_k] = p_calc[i] - G[i, i] * (v_mag[i] ** 2)
                    else:
                        th = v_ang[i] - v_ang[k]
                        J3[b_i, a_k] = -v_mag[i] * v_mag[k] * (G[i, k] * math.cos(th) + B[i, k] * math.sin(th))

                for b_k, k in enumerate(pq_buses):
                    if i == k:
                        J4[b_i, b_k] = q_calc[i] / v_mag[i] - B[i, i] * v_mag[i]
                    else:
                        th = v_ang[i] - v_ang[k]
                        J4[b_i, b_k] = v_mag[i] * (G[i, k] * math.sin(th) - B[i, k] * math.cos(th))

            J = np.block([[J1, J2], [J3, J4]])
            dx = np.linalg.solve(J, mismatch)
            v_ang[non_slack] += dx[:n_ns]
            v_mag[pq_buses] += dx[n_ns:]

        if not converged:
            break

        # Check PV generator Q limits
        switched = False
        v_cplx = v_mag * np.exp(1j * v_ang)
        s_calc = v_cplx * np.conj(ybus @ v_cplx)
        for i in range(n):
            if cur_types[i] == "pv" and has_q_lim[i]:
                q_g_calc = s_calc[i].imag + q_load[i]
                if q_g_calc > q_max[i] + 1e-6:
                    cur_types[i] = "pq"
                    q_spec[i] = q_max[i] - q_load[i]
                    q_clamped_notes.append(f"Bus {buses[i]['id']} hit Qmax ({q_max[i]*s_base:.2f} MVAR) -> converted PV to PQ")
                    switched = True
                elif q_g_calc < q_min[i] - 1e-6:
                    cur_types[i] = "pq"
                    q_spec[i] = q_min[i] - q_load[i]
                    q_clamped_notes.append(f"Bus {buses[i]['id']} hit Qmin ({q_min[i]*s_base:.2f} MVAR) -> converted PV to PQ")
                    switched = True
        if not switched:
            break

    if not converged:
        return {"converged": False, "iterations": iters, "max_mismatch": max_mismatch, "error": "Newton-Raphson did not converge."}

    v_cplx = v_mag * np.exp(1j * v_ang)
    s_inj = v_cplx * np.conj(ybus @ v_cplx) * s_base  # MVA

    bus_results = []
    v_violations = 0
    for i, b in enumerate(buses):
        vn = float(b["vn_kv"])
        vp = float(v_mag[i])
        ok_v = (v_min_pu <= vp <= v_max_pu)
        if not ok_v:
            v_violations += 1
        p_g_mw = float(s_inj[i].real + p_load[i] * s_base) if bus_type[i] in ("slack", "pv") else float(p_gen[i] * s_base)
        q_g_mvar = float(s_inj[i].imag + q_load[i] * s_base) if bus_type[i] in ("slack", "pv") else float(q_gen[i] * s_base)
        bus_results.append(
            {
                "bus_id": b["id"],
                "name": b.get("name", b["id"]),
                "vn_kv": vn,
                "v_pu": round(vp, 5),
                "v_kv": round(vp * vn, 3),
                "angle_deg": round(math.degrees(float(v_ang[i])), 3),
                "p_gen_mw": round(p_g_mw, 3),
                "q_gen_mvar": round(q_g_mvar, 3),
                "p_load_mw": round(float(p_load[i] * s_base), 3),
                "q_load_mvar": round(float(q_load[i] * s_base), 3),
                "status": "PASS" if ok_v else "FAIL",
            }
        )

    # Branch flows and losses
    branch_results = []
    tot_p_loss = 0.0
    tot_q_loss = 0.0
    overload_count = 0
    for br in active_branches:
        i = idx[br["from_bus"]]
        j = idx[br["to_bus"]]
        r = float(br.get("r_pu", 0.0))
        x = float(br.get("x_pu", 0.0))
        b_tot = float(br.get("b_pu", 0.0))
        tap = float(br.get("tap_pu", 1.0))
        shift_deg = float(br.get("shift_deg", 0.0))
        y_ser = 1.0 / complex(r, x if abs(x) > 1e-12 else 1e-5)
        y_ch = complex(0.0, b_tot / 2.0)
        a = tap * np.exp(1j * math.radians(shift_deg))

        vi = v_cplx[i]
        vj = v_cplx[j]
        i_ij = ((y_ser + y_ch) / (abs(a) ** 2)) * vi - (y_ser / np.conj(a)) * vj
        i_ji = -(y_ser / a) * vi + (y_ser + y_ch) * vj
        s_ij = vi * np.conj(i_ij) * s_base
        s_ji = vj * np.conj(i_ji) * s_base
        s_loss = s_ij + s_ji
        tot_p_loss += float(s_loss.real)
        tot_q_loss += float(s_loss.imag)

        s_max_mva = max(abs(s_ij), abs(s_ji))
        rate_mva = float(br.get("rate_mva", 0.0))
        loading_pct = (s_max_mva / rate_mva * 100.0) if rate_mva > 0 else 0.0
        vn_from = float(buses[i]["vn_kv"])
        i_from_a = (abs(s_ij) * 1000.0) / (SQRT3 * float(v_mag[i]) * vn_from) if v_mag[i] > 0 else 0.0

        if rate_mva > 0:
            if loading_pct > 100.0:
                st = "FAIL (OVERLOAD)"
                overload_count += 1
            elif loading_pct > 85.0:
                st = "WARN (>85%)"
            else:
                st = "PASS"
        else:
            st = "INFO"

        branch_results.append(
            {
                "branch_id": br["id"],
                "name": br.get("name", br["id"]),
                "type": br.get("type", "line"),
                "from_bus": br["from_bus"],
                "to_bus": br["to_bus"],
                "p_from_mw": round(float(s_ij.real), 3),
                "q_from_mvar": round(float(s_ij.imag), 3),
                "s_max_mva": round(float(s_max_mva), 3),
                "i_from_a": round(float(i_from_a), 1),
                "rate_mva": rate_mva,
                "loading_pct": round(float(loading_pct), 2),
                "p_loss_mw": round(float(s_loss.real), 4),
                "q_loss_mvar": round(float(s_loss.imag), 4),
                "status": st,
            }
        )

    tot_p_load = float(np.sum(p_load) * s_base)
    tot_q_load = float(np.sum(q_load) * s_base)
    tot_p_gen = sum(b["p_gen_mw"] for b in bus_results)
    tot_q_gen = sum(b["q_gen_mvar"] for b in bus_results)

    return {
        "converged": True,
        "iterations": iters,
        "max_mismatch_pu": max_mismatch,
        "v_limits_pu": [v_min_pu, v_max_pu],
        "summary": {
            "total_p_gen_mw": round(tot_p_gen, 3),
            "total_q_gen_mvar": round(tot_q_gen, 3),
            "total_p_load_mw": round(tot_p_load, 3),
            "total_q_load_mvar": round(tot_q_load, 3),
            "total_p_loss_mw": round(tot_p_loss, 4),
            "total_q_loss_mvar": round(tot_q_loss, 4),
            "loss_pct": round((tot_p_loss / tot_p_gen * 100.0) if tot_p_gen > 0 else 0.0, 3),
            "min_v_pu": round(min(b["v_pu"] for b in bus_results), 4),
            "max_v_pu": round(max(b["v_pu"] for b in bus_results), 4),
            "max_loading_pct": round(max((b["loading_pct"] for b in branch_results), default=0.0), 2),
            "voltage_violations": v_violations,
            "branch_overloads": overload_count,
            "overall_status": "PASS" if (v_violations == 0 and overload_count == 0) else "FAIL",
        },
        "buses": bus_results,
        "branches": branch_results,
        "notes": q_clamped_notes,
    }


def run_n_minus_1(net: dict[str, Any], v_min_n1: float = 0.90, v_max_n1: float = 1.10) -> list[dict[str, Any]]:
    rows = []
    for br in net.get("branches", []):
        if not br.get("in_service", True):
            continue
        res = solve_load_flow(net, out_branch_ids={br["id"]}, v_min_pu=v_min_n1, v_max_pu=v_max_n1)
        if not res["converged"]:
            rows.append(
                {
                    "outage": f"{br['id']} ({br.get('name', '')})",
                    "converged": False,
                    "min_v": "ISLANDED" if res.get("islanded_buses") else "DIVERGED",
                    "max_loading_pct": "-",
                    "status": "FAIL (NO N-1 REDUNDANCY)" if res.get("islanded_buses") else "FAIL (DIVERGED)",
                    "detail": res.get("error", ""),
                }
            )
        else:
            sm = res["summary"]
            worst_bus = min(res["buses"], key=lambda x: x["v_pu"])
            worst_br = max(res["branches"], key=lambda x: x["loading_pct"]) if res["branches"] else None
            rows.append(
                {
                    "outage": f"{br['id']} ({br.get('name', '')})",
                    "converged": True,
                    "min_v": f"{worst_bus['v_pu']:.4f} pu @ {worst_bus['bus_id']}",
                    "max_loading_pct": f"{worst_br['loading_pct']:.1f}% ({worst_br['branch_id']})" if worst_br else "0%",
                    "status": sm["overall_status"],
                    "detail": f"V_viol={sm['voltage_violations']}, Overloads={sm['branch_overloads']}",
                }
            )
    return rows


# ==============================================================================
# 2. MULTI-BUS IEC 60909-0 SHORT-CIRCUIT SOLVER (Z1 & Z0)
# ==============================================================================


def solve_short_circuit_iec60909(net: dict[str, Any], case: str = "max", tk_s: float = 1.0) -> dict[str, Any]:
    buses = net["buses"]
    n = len(buses)
    idx = {b["id"]: i for i, b in enumerate(buses)}
    s_base = float(net.get("base_mva", 100.0))
    freq = float(net.get("freq_hz", 50.0))

    y1 = np.zeros((n, n), dtype=complex)
    y0 = np.zeros((n, n), dtype=complex)

    # 1. External grids (utility infeeds)
    for ext in net.get("external_grids", []):
        if not ext.get("in_service", True):
            continue
        i = idx[ext["bus"]]
        vn = float(buses[i]["vn_kv"])
        c_grid = 1.10 if case == "max" else 1.00
        sk_mva = float(ext["sk_max_mva"] if case == "max" else ext.get("sk_min_mva", ext["sk_max_mva"]))
        xr = float(ext.get("xr", 10.0))
        z1_pu = (c_grid * s_base) / sk_mva
        r1_pu = z1_pu / math.sqrt(1.0 + xr**2)
        x1_pu = xr * r1_pu
        y1[i, i] += 1.0 / complex(r1_pu, x1_pu)

        z0_z1 = float(ext.get("z0_z1_ratio", 1.0))
        xr0 = float(ext.get("xr0", xr))
        z0_pu = z1_pu * z0_z1
        r0_pu = z0_pu / math.sqrt(1.0 + xr0**2)
        x0_pu = xr0 * r0_pu
        y0[i, i] += 1.0 / complex(r0_pu, x0_pu)

    # 2. Synchronous generators (with IEC 60909-0 KG factor)
    for g in net.get("generators", []):
        if not g.get("in_service", True) or not g.get("sc_in_service", True):
            continue
        i = idx[g["bus"]]
        if g.get("xdpp_pu", 0.0) <= 0:
            continue
        sn_g = float(g.get("sn_mva", s_base))
        xdpp = float(g["xdpp_pu"]) * (s_base / sn_g)
        xr_g = float(g.get("xr", 20.0))
        c_max = 1.10 if float(buses[i]["vn_kv"]) > 1.0 else 1.05
        # IEC 60909-0 Eq. (18) KG approximation (assuming UrG = Un, sin(phi_rG) ~ 0.527 at PF=0.85)
        sin_phi_g = math.sqrt(max(0.0, 1.0 - float(g.get("pf_rated", 0.85)) ** 2))
        kg = (1.0 / (1.0 + float(g["xdpp_pu"]) * sin_phi_g)) if case == "max" else 1.0
        x1_g = kg * xdpp
        r1_g = x1_g / xr_g
        y1[i, i] += 1.0 / complex(r1_g, x1_g)

        if g.get("neutral_earthed", True):
            x0_g = float(g.get("x0_pu", 0.5 * float(g["xdpp_pu"]))) * (s_base / sn_g)
            r0_g = x0_g / xr_g
            vn = float(buses[i]["vn_kv"])
            z_base = (vn**2) / s_base
            rn_pu = float(g.get("rn_ohm", 0.0)) / z_base
            xn_pu = float(g.get("xn_ohm", 0.0)) / z_base
            y0[i, i] += 1.0 / complex(r0_g + 3.0 * rn_pu, x0_g + 3.0 * xn_pu)

    # 3. Branches (Lines, Cables, Two-Winding Transformers with IEC 60909 KT & Vector Groups)
    for br in net.get("branches", []):
        if not br.get("in_service", True):
            continue
        i = idx[br["from_bus"]]
        j = idx[br["to_bus"]]
        r1 = float(br.get("r_pu", 0.0))
        x1 = float(br.get("x_pu", 1e-5))
        btype = br.get("type", "line").lower()

        if btype == "transformer":
            sn_tx = float(br.get("rate_mva", s_base))
            x_on_tx_base = x1 * (sn_tx / s_base)
            c_max_lv = 1.10 if float(buses[j]["vn_kv"]) > 1.0 else 1.05
            kt = (0.95 * c_max_lv / (1.0 + 0.6 * x_on_tx_base)) if case == "max" else 1.0
            z1_br = complex(kt * r1, kt * x1)
            y1_br = 1.0 / z1_br
            y1[i, i] += y1_br
            y1[j, j] += y1_br
            y1[i, j] -= y1_br
            y1[j, i] -= y1_br

            # Zero-sequence transformer network per IEC 60076 vector group (e.g. YNyn0, YNd11, Dyn11, Dd0)
            vg = br.get("vector_group", "Dyn11").strip()
            m_vg = re.match(r"^([A-Z]+)([a-z]+)", vg)
            hv_part = m_vg.group(1) if m_vg else ""
            lv_part = m_vg.group(2) if m_vg else ""
            z0_factor = float(br.get("z0_z1_ratio", 0.9))
            z0_tx = z1_br * z0_factor
            vn_hv = float(buses[i]["vn_kv"])
            vn_lv = float(buses[j]["vn_kv"])
            zn_hv_pu = complex(float(br.get("rn_hv_ohm", 0.0)), float(br.get("xn_hv_ohm", 0.0))) / ((vn_hv**2) / s_base)
            zn_lv_pu = complex(float(br.get("rn_lv_ohm", 0.0)), float(br.get("xn_lv_ohm", 0.0))) / ((vn_lv**2) / s_base)

            hv_yn = ("N" in hv_part) and (("Y" in hv_part) or ("Z" in hv_part))
            lv_yn = ("n" in lv_part) and (("y" in lv_part) or ("z" in lv_part))
            hv_d = "D" in hv_part
            lv_d = "d" in lv_part

            if hv_yn and lv_yn:
                y0_br = 1.0 / (z0_tx + 3.0 * zn_hv_pu + 3.0 * zn_lv_pu)
                y0[i, i] += y0_br
                y0[j, j] += y0_br
                y0[i, j] -= y0_br
                y0[j, i] -= y0_br
            elif hv_yn and lv_d:
                y0[i, i] += 1.0 / (z0_tx + 3.0 * zn_hv_pu)
            elif hv_d and lv_yn:
                y0[j, j] += 1.0 / (z0_tx + 3.0 * zn_lv_pu)
            # Else ungrounded (Yy/Dd): open in zero sequence
        else:
            z1_br = complex(r1, x1)
            y1_br = 1.0 / z1_br
            y1[i, i] += y1_br
            y1[j, j] += y1_br
            y1[i, j] -= y1_br
            y1[j, i] -= y1_br

            z0_ratio = float(br.get("z0_z1_ratio", 3.0))
            r0 = float(br.get("r0_pu", r1 * z0_ratio))
            x0 = float(br.get("x0_pu", x1 * z0_ratio))
            y0_br = 1.0 / complex(r0, x0)
            y0[i, i] += y0_br
            y0[j, j] += y0_br
            y0[i, j] -= y0_br
            y0[j, i] -= y0_br

    # Tiny shunt conductance on isolated zero-sequence nodes to ensure nonsingularity
    y0_reg = y0 + np.eye(n, dtype=complex) * 1e-9
    z1_bus = np.linalg.inv(y1)
    z0_bus = np.linalg.inv(y0_reg)

    rows = []
    fail_count = 0
    warn_dc = 0
    for i, b in enumerate(buses):
        vn = float(b["vn_kv"])
        c_val = (1.10 if vn > 1.0 else 1.05) if case == "max" else (1.00 if vn > 1.0 else 0.95)
        i_base_ka = s_base / (SQRT3 * vn)

        z1 = z1_bus[i, i]
        z0 = z0_bus[i, i]
        ik3_ka = (c_val / abs(z1)) * i_base_ka
        xr = (z1.imag / z1.real) if z1.real > 1e-9 else 100.0
        kappa = 1.02 + 0.98 * math.exp(-3.0 / max(xr, 0.01))
        ip_ka = kappa * SQRT2 * ik3_ka
        tau_ms = (xr / (2.0 * math.pi * freq)) * 1000.0

        if kappa > 1.021:
            ln_k = math.log(kappa - 1.0)
            m_fac = (math.exp(max(-700.0, 4.0 * freq * tk_s * ln_k)) - 1.0) / (2.0 * freq * tk_s * ln_k)
        else:
            m_fac = 0.0
        ith_ka = ik3_ka * math.sqrt(m_fac + 1.0)

        if abs(z0) > 1e5:
            ik1_ka = 0.0
            earthing_note = "Isolated"
        else:
            ik1_ka = (3.0 * c_val / abs(2.0 * z1 + z0)) * i_base_ka
            earthing_note = "Earthed"

        rated_ik = float(b.get("rated_ik_ka", 0.0))
        rated_ip = float(b.get("rated_ip_ka", 0.0))
        gov_ik = max(ik3_ka, ik1_ka)
        if rated_ik > 0:
            ok_ik = gov_ik <= rated_ik
            ok_ip = (ip_ka <= rated_ip) if rated_ip > 0 else True
            if not (ok_ik and ok_ip):
                status = "FAIL (UNDERRATED)"
                fail_count += 1
            elif tau_ms > 45.0:
                status = "PASS (WARN: tau > 45ms)"
                warn_dc += 1
            elif gov_ik / rated_ik > 0.85:
                status = "PASS (>85% DUTY)"
            else:
                status = "PASS"
        else:
            status = "WARN: tau > 45ms" if tau_ms > 45.0 else "INFO"

        rows.append(
            {
                "bus_id": b["id"],
                "name": b.get("name", b["id"]),
                "vn_kv": vn,
                "ik3_ka": round(ik3_ka, 3),
                "ik1_ka": round(ik1_ka, 3),
                "xr": round(xr, 2),
                "kappa": round(kappa, 3),
                "ip_ka": round(ip_ka, 3),
                "tau_ms": round(tau_ms, 1),
                "ith_ka": round(ith_ka, 3),
                "rated_ik_ka": rated_ik,
                "duty_pct": round((gov_ik / rated_ik * 100.0) if rated_ik > 0 else 0.0, 1),
                "earthing": earthing_note,
                "status": status,
            }
        )

    return {
        "case": case.upper(),
        "tk_s": tk_s,
        "freq_hz": freq,
        "overall_status": "PASS" if fail_count == 0 else "FAIL",
        "underrated_buses": fail_count,
        "high_dc_tau_buses": warn_dc,
        "buses": rows,
    }


# ==============================================================================
# 3. HARMONIC DISTORTION & RESONANCE SCREENING (IEEE 519-2022 / IEC 61000-3-6)
# ==============================================================================


def _ieee519_v_limits(v_kv: float) -> tuple[float, float, str]:
    """IEEE 519-2022 Table 1 Voltage Distortion Limits: (indiv_pct, thd_pct, class_label)."""
    if v_kv <= 1.0:
        return (5.0, 8.0, "V <= 1.0 kV")
    if v_kv <= 69.0:
        return (3.0, 5.0, "1 kV < V <= 69 kV")
    if v_kv <= 161.0:
        return (1.5, 2.5, "69 kV < V <= 161 kV")
    return (1.0, 1.5, "V > 161 kV")


def _ieee519_i_limits(v_kv: float, isc_il: float) -> tuple[dict[str, float], str]:
    """IEEE 519-2022 Tables 2/3/4 Current Distortion Limits (% of IL, odd harmonics)."""
    if v_kv <= 69.0:
        tbl = "Table 2 (120 V - 69 kV)"
        if isc_il < 20:
            return ({"lt11": 4.0, "11_17": 2.0, "17_23": 1.5, "23_35": 0.6, "ge35": 0.3, "tdd": 5.0}, tbl)
        if isc_il < 50:
            return ({"lt11": 7.0, "11_17": 3.5, "17_23": 2.5, "23_35": 1.0, "ge35": 0.5, "tdd": 8.0}, tbl)
        if isc_il < 100:
            return ({"lt11": 10.0, "11_17": 4.5, "17_23": 4.0, "23_35": 1.5, "ge35": 0.7, "tdd": 12.0}, tbl)
        if isc_il < 1000:
            return ({"lt11": 12.0, "11_17": 5.5, "17_23": 5.0, "23_35": 2.0, "ge35": 1.0, "tdd": 15.0}, tbl)
        return ({"lt11": 15.0, "11_17": 7.0, "17_23": 6.0, "23_35": 2.5, "ge35": 1.4, "tdd": 20.0}, tbl)
    elif v_kv <= 161.0:
        tbl = "Table 3 (69 kV < V <= 161 kV)"
        if isc_il < 20:
            return ({"lt11": 2.0, "11_17": 1.0, "17_23": 0.75, "23_35": 0.3, "ge35": 0.15, "tdd": 2.5}, tbl)
        if isc_il < 50:
            return ({"lt11": 3.5, "11_17": 1.75, "17_23": 1.25, "23_35": 0.5, "ge35": 0.25, "tdd": 4.0}, tbl)
        if isc_il < 100:
            return ({"lt11": 5.0, "11_17": 2.25, "17_23": 2.0, "23_35": 0.75, "ge35": 0.35, "tdd": 6.0}, tbl)
        if isc_il < 1000:
            return ({"lt11": 6.0, "11_17": 2.75, "17_23": 2.5, "23_35": 1.0, "ge35": 0.5, "tdd": 7.5}, tbl)
        return ({"lt11": 7.5, "11_17": 3.5, "17_23": 3.0, "23_35": 1.25, "ge35": 0.7, "tdd": 10.0}, tbl)
    else:
        tbl = "Table 4 (V > 161 kV)"
        if isc_il < 25:
            return ({"lt11": 1.0, "11_17": 0.5, "17_23": 0.38, "23_35": 0.15, "ge35": 0.1, "tdd": 1.5}, tbl)
        if isc_il < 50:
            return ({"lt11": 2.0, "11_17": 1.0, "17_23": 0.75, "23_35": 0.3, "ge35": 0.15, "tdd": 2.5}, tbl)
        return ({"lt11": 3.0, "11_17": 1.5, "17_23": 1.15, "23_35": 0.45, "ge35": 0.22, "tdd": 3.75}, tbl)


def _ih_band_limit(h: int, lims: dict[str, float]) -> float:
    base = (
        lims["lt11"] if h < 11 else
        lims["11_17"] if h < 17 else
        lims["17_23"] if h < 23 else
        lims["23_35"] if h < 35 else
        lims["ge35"]
    )
    # IEEE 519-2022: even harmonics limited to 25% of odd harmonic limit (for h <= 6: 50%, > 6: 25%; use conservative 25%)
    return base * 0.25 if (h % 2 == 0) else base


def solve_harmonics(
    v_kv: float,
    sk_mva: float,
    il_a: float,
    spectrum: dict[int, float],
    qcap_mvar: float = 0.0,
    xr: float = 10.0,
    damp_mw: float = 0.0,
    freq_hz: float = 50.0,
) -> dict[str, Any]:
    v_ph = (v_kv * 1000.0) / SQRT3
    isc_a = (sk_mva * 1000.0) / (SQRT3 * v_kv)
    isc_il = isc_a / il_a

    v_ind_lim, v_thd_lim, v_cls = _ieee519_v_limits(v_kv)
    i_lims, i_tbl = _ieee519_i_limits(v_kv, isc_il)

    # Fundamental system impedance at PCC
    z_sys_1 = (v_kv**2) / sk_mva  # ohm
    r_sys_1 = z_sys_1 / math.sqrt(1.0 + xr**2)
    x_sys_1 = xr * r_sys_1

    # Shunt capacitor reactance & resistive load damping
    xc_1 = ((v_kv**2) / qcap_mvar) if qcap_mvar > 0 else float("inf")
    r_damp = ((v_kv**2) / damp_mw) if damp_mw > 0 else float("inf")
    hr = math.sqrt(sk_mva / qcap_mvar) if qcap_mvar > 0 else 0.0

    harm_rows = []
    sum_ih_sq = 0.0
    sum_vh_sq = 0.0
    i_fails = 0
    v_fails = 0

    for h in sorted(spectrum.keys()):
        ih_a = float(spectrum[h])
        ih_pct = (ih_a / il_a) * 100.0
        sum_ih_sq += ih_a**2

        # Harmonic impedance Z(h) = Z_sys(h) || Z_cap(h) || R_damp
        # Skin effect resistance factor ~ sqrt(h)
        y_tot = 1.0 / complex(r_sys_1 * math.sqrt(h), h * x_sys_1)
        if math.isfinite(xc_1):
            y_tot += 1.0 / complex(0.0, -xc_1 / h)
        if math.isfinite(r_damp):
            y_tot += 1.0 / complex(r_damp, 0.0)
        zh = 1.0 / y_tot
        vh_v = ih_a * abs(zh)
        vh_pct = (vh_v / v_ph) * 100.0
        sum_vh_sq += vh_pct**2

        ih_lim = _ih_band_limit(h, i_lims)
        ok_i = ih_pct <= ih_lim
        ok_v = vh_pct <= v_ind_lim
        if not ok_i:
            i_fails += 1
        if not ok_v:
            v_fails += 1
        harm_rows.append(
            {
                "order_h": h,
                "freq_hz": h * freq_hz,
                "ih_a": round(ih_a, 2),
                "ih_pct_il": round(ih_pct, 2),
                "ih_limit_pct": round(ih_lim, 2),
                "zh_ohm": round(abs(zh), 3),
                "vh_pct": round(vh_pct, 2),
                "vh_limit_pct": v_ind_lim,
                "status": "PASS" if (ok_i and ok_v) else "FAIL",
            }
        )

    tdd_pct = (math.sqrt(sum_ih_sq) / il_a) * 100.0
    thdv_pct = math.sqrt(sum_vh_sq)
    ok_tdd = tdd_pct <= i_lims["tdd"]
    ok_thdv = thdv_pct <= v_thd_lim
    res_warn = False
    if hr > 0:
        for h_char in (5, 7, 11, 13):
            if abs(hr - h_char) <= 0.8:
                res_warn = True

    return {
        "v_kv": v_kv,
        "sk_mva": sk_mva,
        "isc_a": round(isc_a, 1),
        "il_a": round(il_a, 1),
        "isc_il_ratio": round(isc_il, 1),
        "v_class": v_cls,
        "i_table": i_tbl,
        "resonance_order_hr": round(hr, 2) if hr > 0 else None,
        "resonance_freq_hz": round(hr * freq_hz, 1) if hr > 0 else None,
        "resonance_warning": res_warn,
        "tdd_pct": round(tdd_pct, 2),
        "tdd_limit_pct": i_lims["tdd"],
        "thdv_pct": round(thdv_pct, 2),
        "thdv_limit_pct": v_thd_lim,
        "overall_status": "PASS" if (ok_tdd and ok_thdv and i_fails == 0 and v_fails == 0) else "FAIL",
        "harmonics": harm_rows,
    }


# ==============================================================================
# 4. ARC FLASH SCREENING (IEEE 1584-2018 ANNEX D LEE METHOD / NFPA 70E)
# ==============================================================================


def solve_arc_flash(v_kv: float, ibf_ka: float, t_clear_s: float, working_dist_mm: float = 0.0) -> dict[str, Any]:
    if working_dist_mm <= 0:
        working_dist_mm = 455.0 if v_kv <= 1.0 else (910.0 if v_kv <= 15.0 else 1500.0)
    # IEEE 1584-2018 Annex D / Ralph Lee equation (cal/cm^2)
    ie_cal = 2.142e6 * v_kv * ibf_ka * (t_clear_s / (working_dist_mm**2))
    afb_mm = math.sqrt(2.142e6 * v_kv * ibf_ka * (t_clear_s / 1.2))

    if ie_cal <= 1.2:
        ppe = "Category 0 (<= 1.2 cal/cm2)"
        status = "PASS (LOW HAZARD)"
    elif ie_cal <= 4.0:
        ppe = "PPE Cat 1 (>= 4 cal/cm2)"
        status = "PASS (CAT 1)"
    elif ie_cal <= 8.0:
        ppe = "PPE Cat 2 (>= 8 cal/cm2)"
        status = "PASS (CAT 2)"
    elif ie_cal <= 25.0:
        ppe = "PPE Cat 3 (>= 25 cal/cm2)"
        status = "WARN (HIGH: CAT 3)"
    elif ie_cal <= 40.0:
        ppe = "PPE Cat 4 (>= 40 cal/cm2)"
        status = "WARN (SEVERE: CAT 4)"
    else:
        ppe = "DANGEROUS (> 40 cal/cm2 — NO LIVE WORK PERMITTED!)"
        status = "FAIL (>40 cal/cm2 — MITIGATION MANDATORY)"

    return {
        "method": "IEEE 1584-2018 Annex D / Lee Theoretical Screening",
        "v_kv": v_kv,
        "ibf_ka": round(ibf_ka, 3),
        "t_clear_s": t_clear_s,
        "working_dist_mm": working_dist_mm,
        "incident_energy_cal_cm2": round(ie_cal, 2),
        "arc_flash_boundary_mm": round(afb_mm, 0),
        "arc_flash_boundary_m": round(afb_mm / 1000.0, 2),
        "ppe_category": ppe,
        "status": status,
    }


# ==============================================================================
# 5. STABILITY (SMIB EQUAL-AREA + RK4 CCT) & GRID CODE SCREENING
# ==============================================================================


def solve_grid_code(
    p_mw: float,
    s_mva: float,
    h_s: float,
    xdp_pu: float,
    xt_pu: float,
    xline_pu: float,
    freq_hz: float = 50.0,
    t_clear_ms: float = 100.0,
    pf_lag: float = 0.85,
    pf_lead: float = 0.95,
    droop_pct: float = 4.0,
    df_hz: float = -0.5,
    e_pu: float = 1.05,
    v_inf_pu: float = 1.0,
) -> dict[str, Any]:
    # Per-unit on generator S_mva base
    pm = p_mw / s_mva
    x_pre = xdp_pu + xt_pu + xline_pu
    pmax_pre = (e_pu * v_inf_pu) / x_pre
    if pm >= pmax_pre:
        raise ValueError(f"Mechanical power Pm={pm:.3f} pu >= Pmax={pmax_pre:.3f} pu (steadily unstable!).")

    delta0 = math.asin(pm / pmax_pre)
    delta_max = math.pi - delta0

    # Equal-area critical clearing angle for bolted 3-ph fault at HV terminal (Pe_fault = 0, post-fault = pre-fault):
    # A1 = Pm*(d_cr - d0) = A2 = Pmax*(cos(d_cr) - cos(d_max)) - Pm*(d_max - d_cr)
    # => cos(d_cr) = (Pm*(d_max - d0) / Pmax) + cos(d_max)
    cos_dcr = (pm * (delta_max - delta0)) / pmax_pre + math.cos(delta_max)
    if abs(cos_dcr) <= 1.0:
        delta_cr = math.acos(cos_dcr)
        # During bolted 3-ph fault (Pe = 0): d^2(delta)/dt^2 = (w0 / 2H) * Pm = const
        # => delta(t) = delta0 + 0.5 * a * t^2 => t_cr = sqrt(2*(delta_cr - delta0)/a)
        w0 = 2.0 * math.pi * freq_hz
        accel = (w0 / (2.0 * h_s)) * pm
        cct_eq_area_s = math.sqrt(max(0.0, 2.0 * (delta_cr - delta0) / accel))
    else:
        delta_cr = delta0
        cct_eq_area_s = 0.0

    # Cross-check by RK4 integration of swing equation with fault cleared at t_clear_s
    t_cl = t_clear_ms / 1000.0
    dt_step = 0.001
    d = delta0
    w = 0.0  # rad/s deviation
    w0 = 2.0 * math.pi * freq_hz
    peak_delta_deg = math.degrees(delta0)
    stable_rk4 = True
    for step in range(2000):  # simulate 2.0 s
        t_cur = step * dt_step
        pe_mult = 0.0 if t_cur < t_cl else pmax_pre

        def deriv(ang: float, spd: float) -> tuple[float, float]:
            return (spd, (w0 / (2.0 * h_s)) * (pm - pe_mult * math.sin(ang)))

        k1_d, k1_w = deriv(d, w)
        k2_d, k2_w = deriv(d + 0.5 * dt_step * k1_d, w + 0.5 * dt_step * k1_w)
        k3_d, k3_w = deriv(d + 0.5 * dt_step * k2_d, w + 0.5 * dt_step * k2_w)
        k4_d, k4_w = deriv(d + dt_step * k3_d, w + dt_step * k3_w)
        d += (dt_step / 6.0) * (k1_d + 2 * k2_d + 2 * k3_d + k4_d)
        w += (dt_step / 6.0) * (k1_w + 2 * k2_w + 2 * k3_w + k4_w)
        deg = math.degrees(d)
        if deg > peak_delta_deg:
            peak_delta_deg = deg
        if d > delta_max:
            stable_rk4 = False
            break

    # Grid Code Reactive Power Capability at PCC vs Generator capability + GSU I^2*X loss
    q_req_lag = p_mw * math.tan(math.acos(pf_lag))
    q_req_lead = -p_mw * math.tan(math.acos(pf_lead))
    q_gen_max = math.sqrt(max(0.0, s_mva**2 - p_mw**2))
    q_gsu_loss_lag = ((p_mw**2 + q_req_lag**2) / s_mva) * xt_pu  # approx I^2 * Xt in MVAR
    q_pcc_avail_lag = q_gen_max - q_gsu_loss_lag
    ok_q_lag = q_pcc_avail_lag >= q_req_lag

    # Primary Frequency Droop Response
    droop_pu = droop_pct / 100.0
    dp_droop_mw = -(1.0 / droop_pu) * (df_hz / freq_hz) * p_mw
    rocof_10pct = (0.10 * freq_hz) / (2.0 * h_s)  # Hz/s for 10% load step

    return {
        "pm_pu": round(pm, 4),
        "pmax_pu": round(pmax_pre, 4),
        "delta0_deg": round(math.degrees(delta0), 2),
        "delta_cr_deg": round(math.degrees(delta_cr), 2),
        "cct_ms": round(cct_eq_area_s * 1000.0, 1),
        "t_clear_ms": t_clear_ms,
        "cct_margin_ms": round(cct_eq_area_s * 1000.0 - t_clear_ms, 1),
        "rk4_stable": stable_rk4,
        "rk4_peak_angle_deg": round(peak_delta_deg, 2),
        "stability_status": "PASS" if (stable_rk4 and cct_eq_area_s * 1000.0 > t_clear_ms) else "FAIL",
        "q_req_lag_mvar": round(q_req_lag, 2),
        "q_req_lead_mvar": round(q_req_lead, 2),
        "q_gsu_loss_mvar": round(q_gsu_loss_lag, 2),
        "q_pcc_avail_lag_mvar": round(q_pcc_avail_lag, 2),
        "reactive_lag_status": "PASS" if ok_q_lag else "FAIL (GSU LOSS EXCEEDS MARGIN — CHECK TAP/CAP)",
        "droop_response_mw": round(dp_droop_mw, 2),
        "rocof_10pct_step_hz_s": round(rocof_10pct, 3),
    }


# ==============================================================================
# 6. FULL ELECTRICAL POWER SYSTEM STUDY REPORT GENERATOR
# ==============================================================================


def generate_study_report(
    net: dict[str, Any],
    doc_no: str,
    project_name: str,
    client: str,
    rev: str,
    v_min_n0: float = 0.95,
    v_max_n0: float = 1.05,
    v_min_n1: float = 0.90,
    v_max_n1: float = 1.10,
    tk_s: float = 1.0,
) -> str:
    today = dt.date.today().isoformat()
    lf_n0 = solve_load_flow(net, v_min_pu=v_min_n0, v_max_pu=v_max_n0)
    n1_rows = run_n_minus_1(net, v_min_n1=v_min_n1, v_max_n1=v_max_n1)
    sc_max = solve_short_circuit_iec60909(net, case="max", tk_s=tk_s)
    sc_min = solve_short_circuit_iec60909(net, case="min", tk_s=tk_s)

    # Optional Harmonics & Arc Flash & Grid Code from network JSON
    harm_cfg = net.get("harmonics_study")
    harm_res = None
    if harm_cfg:
        spec = {int(k): float(v) for k, v in harm_cfg["spectrum"].items()}
        harm_res = solve_harmonics(
            v_kv=float(harm_cfg["v_kv"]),
            sk_mva=float(harm_cfg["sk_mva"]),
            il_a=float(harm_cfg["il_a"]),
            spectrum=spec,
            qcap_mvar=float(harm_cfg.get("qcap_mvar", 0.0)),
            xr=float(harm_cfg.get("xr", 10.0)),
            damp_mw=float(harm_cfg.get("damp_mw", 0.0)),
            freq_hz=float(net.get("freq_hz", 50.0)),
        )

    af_rows = []
    for sb in sc_max["buses"]:
        t_af = float(next((b.get("arc_clear_s", 0.25) for b in net["buses"] if b["id"] == sb["bus_id"]), 0.25))
        af = solve_arc_flash(sb["vn_kv"], sb["ik3_ka"], t_af)
        af["bus_id"] = sb["bus_id"]
        af["name"] = sb["name"]
        af_rows.append(af)

    gc_cfg = net.get("grid_code_study")
    gc_res = None
    if gc_cfg:
        gc_res = solve_grid_code(**gc_cfg)

    # Overall compliance summary
    n1_fails = sum(1 for r in n1_rows if r["status"].startswith("FAIL"))
    af_high = sum(1 for r in af_rows if r["incident_energy_cal_cm2"] > 40.0)

    lines = [
        f"# ELECTRICAL POWER SYSTEM STUDY REPORT",
        "",
        "| Field | Value |",
        "|---|---|",
        f"| **Document No.** | `{doc_no}` |",
        f"| **Project Name** | {project_name or net.get('name', 'Power System Study')} |",
        f"| **Client / Utility** | {client or net.get('client', 'TBC')} |",
        f"| **System Frequency / Base MVA** | {net.get('freq_hz', 50)} Hz / {net.get('base_mva', 100)} MVA |",
        f"| **Revision / Date** | Rev `{rev}` ({today}) — Issued for Review (IFR) |",
        "| **Prepared By** | Ir. Lead EE (AI Engineering Draft — Requires Licensed PE & Commercial Software Sign-Off) |",
        "",
        "---",
        "",
        "## 1. Executive Summary & Overall Compliance Dashboard",
        "",
        "| Study Module | Key Metric | Acceptance Limit | Status |",
        "|---|---|---|---|",
        f"| **Load Flow (N-0 Base Case)** | V = `{lf_n0['summary']['min_v_pu']:.4f}` to `{lf_n0['summary']['max_v_pu']:.4f}` pu; Max Load = `{lf_n0['summary']['max_loading_pct']:.1f}%`; Losses = `{lf_n0['summary']['total_p_loss_mw']:.3f} MW ({lf_n0['summary']['loss_pct']:.2f}%)` | `{v_min_n0}`–`{v_max_n0}` pu; `<= 100%` | **{lf_n0['summary']['overall_status']}** |",
        f"| **N-1 Contingency Analysis** | `{len(n1_rows) - n1_fails}/{len(n1_rows)}` branch outages compliant | `{v_min_n1}`–`{v_max_n1}` pu; `<= 100%`; no loss of supply | **{'PASS' if n1_fails == 0 else f'CHECK ({n1_fails} FAIL/RADIAL)'}** |",
        f"| **Short-Circuit Study (IEC 60909 Max)** | `{sc_max['underrated_buses']}` underrated bus(es); `{sc_max['high_dc_tau_buses']}` bus(es) with `tau > 45 ms` | `Ik'' <= Rated Ik`, `ip <= Rated ip`, `tau <= 45 ms` | **{sc_max['overall_status']}** |",
    ]
    if harm_res:
        lines.append(
            f"| **Harmonics (IEEE 519-2022)** | `THDv = {harm_res['thdv_pct']}%` (lim `{harm_res['thdv_limit_pct']}%`), `TDD = {harm_res['tdd_pct']}%` (lim `{harm_res['tdd_limit_pct']}%`) | IEEE 519-2022 Tables 1–4 | **{harm_res['overall_status']}** |"
        )
    lines.append(
        f"| **Arc Flash Screening (Lee / IEEE 1584)** | `{af_high}` bus(es) `> 40 cal/cm²` (screening basis) | `<= 40 cal/cm²` (verify in ETAP/SKM) | **{'PASS (SCREENING)' if af_high == 0 else f'WARN ({af_high} > 40 cal/cm2)'}** |"
    )
    if gc_res:
        lines.append(
            f"| **Stability & Grid Code Screening** | `CCT = {gc_res['cct_ms']} ms` vs `t_clear = {gc_res['t_clear_ms']} ms`; `Q_avail = {gc_res['q_pcc_avail_lag_mvar']} MVAR` | `CCT > t_clear`; `Q_avail >= {gc_res['q_req_lag_mvar']} MVAR` | **{gc_res['stability_status']} / {gc_res['reactive_lag_status']}** |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 2. Study Basis, Reference Standards & Acceptance Criteria",
            "- **Load Flow & N-1 Contingency**: IEC 60038 / Utility Grid Code (`±5%` normal N-0, `±10%` N-1 contingency; thermal loading `<= 100%` continuous rating, warning `> 85%`). `[Standard requirement / Industry practice]`",
            f"- **Short-Circuit**: IEC 60909-0 (`c_max = 1.10` HV/MV, `1.05` LV; `c_min = 1.00` HV/MV, `0.95` LV; fault duration `Tk = {tk_s} s`; standard CB DC time constant `<= 45 ms` per IEC 62271-100). `[Standard requirement]`",
            "- **Harmonics**: IEEE Std 519-2022 Tables 1–4 & IEC 61000-3-6 planning levels. `[Standard requirement]`",
            "- **Arc Flash**: IEEE Std 1584-2018 Annex D (Lee screening) & NFPA 70E PPE categories — full electrode-configuration study in ETAP/SKM mandatory before issuing equipment labels. `[Standard requirement]`",
            "",
            "---",
            "",
            "## 3. Load Flow Study — Normal Operation (N-0 Base Case)",
            f"_Newton-Raphson converged in `{lf_n0['iterations']}` iterations (max mismatch `{lf_n0['max_mismatch_pu']:.2e} pu`). Total Gen: `{lf_n0['summary']['total_p_gen_mw']:.3f} MW / {lf_n0['summary']['total_q_gen_mvar']:.3f} MVAR` | Total Load: `{lf_n0['summary']['total_p_load_mw']:.3f} MW / {lf_n0['summary']['total_q_load_mvar']:.3f} MVAR` | Losses: `{lf_n0['summary']['total_p_loss_mw']:.4f} MW ({lf_n0['summary']['loss_pct']:.2f}%)`._",
            "",
            "### 3.1 Bus Voltage Profile (N-0)",
            "| Bus ID | Name | Nominal (kV) | V (pu) | V (kV) | Angle (deg) | P_gen (MW) | Q_gen (MVAR) | P_load (MW) | Q_load (MVAR) | Status |",
            "|---|---|---|---|---|---|---|---|---|---|---|",
        ]
    )
    for b in lf_n0["buses"]:
        lines.append(
            f"| `{b['bus_id']}` | {b['name']} | {b['vn_kv']} | {b['v_pu']:.4f} | {b['v_kv']:.2f} | {b['angle_deg']:.2f} | "
            f"{b['p_gen_mw']:.2f} | {b['q_gen_mvar']:.2f} | {b['p_load_mw']:.2f} | {b['q_load_mvar']:.2f} | **{b['status']}** |"
        )

    lines.extend(
        [
            "",
            "### 3.2 Branch Loading & Losses (N-0)",
            "| Branch ID | Name | From → To | P_from (MW) | Q_from (MVAR) | S_max (MVA) | I_from (A) | Rating (MVA) | Loading (%) | P_loss (MW) | Status |",
            "|---|---|---|---|---|---|---|---|---|---|---|",
        ]
    )
    for br in lf_n0["branches"]:
        lines.append(
            f"| `{br['branch_id']}` | {br['name']} | `{br['from_bus']}` → `{br['to_bus']}` | {br['p_from_mw']:.2f} | {br['q_from_mvar']:.2f} | "
            f"{br['s_max_mva']:.2f} | {br['i_from_a']:.1f} | {br['rate_mva']:.1f} | {br['loading_pct']:.1f}% | {br['p_loss_mw']:.4f} | **{br['status']}** |"
        )

    lines.extend(
        [
            "",
            "### 3.3 Automated N-1 Contingency Summary",
            "| Outaged Element | Worst Bus Voltage | Max Branch Loading | Notes | Status |",
            "|---|---|---|---|---|",
        ]
    )
    for r in n1_rows:
        lines.append(f"| {r['outage']} | {r['min_v']} | {r['max_loading_pct']} | {r['detail']} | **{r['status']}** |")

    lines.extend(
        [
            "",
            "---",
            "",
            f"## 4. Short-Circuit Study (IEC 60909-0, Tk = {tk_s} s)",
            "",
            "### 4.1 Maximum Short-Circuit Currents & Switchgear Duty Audit",
            "| Bus ID | Vn (kV) | Ik3'' (kA) | Ik1'' (kA) | X/R | kappa | ip (kAp) | tau (ms) | Ith (kA) | Rated Ik (kA) | Duty (%) | Status |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|",
        ]
    )
    for sb in sc_max["buses"]:
        lines.append(
            f"| `{sb['bus_id']}` | {sb['vn_kv']} | {sb['ik3_ka']:.2f} | {sb['ik1_ka']:.2f} | {sb['xr']:.1f} | {sb['kappa']:.3f} | "
            f"{sb['ip_ka']:.2f} | {sb['tau_ms']:.1f} | {sb['ith_ka']:.2f} | {sb['rated_ik_ka'] or '-'} | {sb['duty_pct'] if sb['rated_ik_ka'] else '-'}% | **{sb['status']}** |"
        )

    lines.extend(
        [
            "",
            "### 4.2 Minimum Short-Circuit Currents (For Protection Sensitivity Check)",
            "| Bus ID | Vn (kV) | Min Ik3'' (kA) | Min Ik1'' (kA) | Neutral Earthing |",
            "|---|---|---|---|---|",
        ]
    )
    for sb in sc_min["buses"]:
        lines.append(f"| `{sb['bus_id']}` | {sb['vn_kv']} | {sb['ik3_ka']:.2f} | {sb['ik1_ka']:.2f} | {sb['earthing']} |")

    if harm_res:
        lines.extend(
            [
                "",
                "---",
                "",
                "## 5. Harmonic Distortion & Resonance Screening (IEEE 519-2022)",
                f"- **PCC Voltage**: `{harm_res['v_kv']} kV` ({harm_res['v_class']}) | **Isc/IL**: `{harm_res['isc_il_ratio']}` ({harm_res['i_table']})",
                f"- **Voltage THDv**: `{harm_res['thdv_pct']}%` (Limit `<= {harm_res['thdv_limit_pct']}%`) | **Current TDD**: `{harm_res['tdd_pct']}%` (Limit `<= {harm_res['tdd_limit_pct']}%`)",
                f"- **Capacitor Parallel Resonance**: `{harm_res['resonance_order_hr']}th ({harm_res['resonance_freq_hz']} Hz)` {'⚠️ NEAR CHARACTERISTIC HARMONIC — DETUNED REACTOR RECOMMENDED!' if harm_res['resonance_warning'] else '(No direct hit on 5/7/11/13th)'}" if harm_res["resonance_order_hr"] else "- **Capacitor Bank**: None modeled",
                "",
                "| Order h | Freq (Hz) | Ih (A) | Ih / IL (%) | Limit (%) | |Z(h)| (ohm) | Vh (%) | Vh Limit (%) | Status |",
                "|---|---|---|---|---|---|---|---|---|",
            ]
        )
        for hr_row in harm_res["harmonics"]:
            lines.append(
                f"| {hr_row['order_h']} | {hr_row['freq_hz']:.0f} | {hr_row['ih_a']:.1f} | {hr_row['ih_pct_il']:.2f}% | "
                f"{hr_row['ih_limit_pct']:.2f}% | {hr_row['zh_ohm']:.3f} | {hr_row['vh_pct']:.2f}% | {hr_row['vh_limit_pct']:.2f}% | **{hr_row['status']}** |"
            )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 6. Arc Flash Hazard Screening (IEEE 1584-2018 Annex D Lee Method)",
            "> ⚠️ Screening values below use conservative Lee theoretical upper bound; full IEEE 1584-2018 electrode-configuration & 85% min arcing current study in ETAP / SKM / EasyPower is mandatory prior to printing panel arc-flash labels.",
            "",
            "| Bus ID | Vn (kV) | Bolted Ik3'' (kA) | Clearing Time (s) | Working Dist (mm) | Incident Energy (cal/cm²) | AFB (m) | PPE Category | Status |",
            "|---|---|---|---|---|---|---|---|---|",
        ]
    )
    for af in af_rows:
        lines.append(
            f"| `{af['bus_id']}` | {af['v_kv']} | {af['ibf_ka']:.2f} | {af['t_clear_s']:.2f} | {af['working_dist_mm']:.0f} | "
            f"{af['incident_energy_cal_cm2']:.2f} | {af['arc_flash_boundary_m']:.2f} | {af['ppe_category']} | **{af['status']}** |"
        )

    if gc_res:
        lines.extend(
            [
                "",
                "---",
                "",
                "## 7. Transient Stability & Grid Code Compliance Screening",
                "| Parameter | Calculated | Requirement / Basis | Status |",
                "|---|---|---|---|",
                f"| Critical Clearing Time (SMIB Equal Area + RK4) | `{gc_res['cct_ms']} ms` (Peak angle @ `{gc_res['t_clear_ms']} ms` = `{gc_res['rk4_peak_angle_deg']}°`) | `> t_clear ({gc_res['t_clear_ms']} ms)`, margin `+{gc_res['cct_margin_ms']} ms` | **{gc_res['stability_status']}** |",
                f"| PCC Lagging Reactive Capability | `{gc_res['q_pcc_avail_lag_mvar']} MVAR` (after `{gc_res['q_gsu_loss_mvar']} MVAR` GSU loss) | `>= {gc_res['q_req_lag_mvar']} MVAR` | **{gc_res['reactive_lag_status']}** |",
                f"| Primary Frequency Droop Response | `{gc_res['droop_response_mw']:+.2f} MW` (RoCoF @ 10% step = `{gc_res['rocof_10pct_step_hz_s']} Hz/s`) | Per Grid Code droop & inertia spec | **INFO** |",
            ]
        )

    # Actionable recommendations
    recs = []
    if lf_n0["summary"]["voltage_violations"] > 0:
        recs.append("Adjust OLTC tap setpoints or add switched shunt reactive compensation to resolve N-0 steady-state voltage violations.")
    if lf_n0["summary"]["branch_overloads"] > 0:
        recs.append("Upgrade overloaded transformers/cables or rebalance feeders to eliminate N-0 thermal violations.")
    if n1_fails > 0:
        recs.append(f"Review the {n1_fails} N-1 outage case(s) showing radial loss-of-supply or overload; confirm whether N-1 redundancy is required for radial downstream feeders.")
    if sc_max["underrated_buses"] > 0:
        recs.append("🔴 CRITICAL: One or more switchboards exceed rated short-circuit duty! Evaluate split-bus operation, higher-uk transformers, current-limiting reactors, or higher-rated switchgear.")
    if sc_max["high_dc_tau_buses"] > 0:
        recs.append("⚠️ Specify circuit breakers with special DC time constant rating (> 45 ms per IEC 62271-100) and verify CT transient saturation on high X/R buses.")
    if harm_res and (harm_res["overall_status"] == "FAIL" or harm_res["resonance_warning"]):
        recs.append("Install detuned harmonic filter banks (e.g., 7% / 189 Hz reactor @ 50 Hz) or active harmonic filters to eliminate capacitor resonance and achieve IEEE 519-2022 compliance.")
    if af_high > 0:
        recs.append("⚠️ Incident energy exceeds 40 cal/cm² at one or more buses on screening basis — implement arc-flash optical relays, maintenance-mode switches, faster protection clearing, or remote racking, and verify in ETAP/SKM.")
    if not recs:
        recs.append("System passes all steady-state load flow, N-1 contingency, and short-circuit screening checks. Proceed to final commercial software verification.")

    lines.extend(
        [
            "",
            "---",
            "",
            "## 8. Engineering Conclusions, Recommendations & Limitations",
            "### 8.1 Prioritized Recommendations",
        ]
    )
    for idx_r, rec in enumerate(recs, 1):
        lines.append(f"{idx_r}. {rec}")

    lines.extend(
        [
            "",
            "### 8.2 Assumptions, Limitations & Software Sign-Off Notice",
            "- All network impedances, fault levels, and load profiles are sourced from the input model JSON (`TBC` against final OEM datasheets and Utility Fault Level Letters).",
            "- This machine-verified engineering study report does **not** replace formal licensed Professional Engineer (PE) sign-off or utility-mandated dynamic/EMT certification studies in **DIgSILENT PowerFactory, ETAP, PSCAD, PSS®E, SKM, or EasyPower**.",
            "",
            "---",
            "",
            "## 9. Document Revision Block",
            "| Rev | Date | Description | Prepared By | Checked By | Approved By |",
            "|---|---|---|---|---|---|",
            f"| `{rev}` | `{today}` | Issued for Review (IFR) | Ir. Lead EE (AI Draft) | `TBC (Licensed Eng.)` | `TBC` |",
        ]
    )
    return "\n".join(lines) + "\n"


# ==============================================================================
# CLI HANDLERS
# ==============================================================================


def _parse_spectrum(raw: str) -> dict[int, float]:
    out: dict[int, float] = {}
    for item in raw.split(","):
        item = item.strip()
        if not item:
            continue
        h_s, i_s = item.split(":")
        out[int(h_s)] = float(i_s)
    if not out:
        raise ValueError("Provide harmonic spectrum as 'order:amps', e.g. '5:18,7:12,11:7'.")
    return out


def cmd_load_flow(args: argparse.Namespace) -> None:
    net = _load_network(args.network)
    res = solve_load_flow(net, v_min_pu=args.v_min, v_max_pu=args.v_max)
    n1 = run_n_minus_1(net, v_min_n1=args.v_min_n1, v_max_n1=args.v_max_n1) if args.n_minus_1 else None
    out = {"base_case": res, "n_minus_1": n1}
    if args.json:
        print(json.dumps(out, indent=2))
        return
    if not res["converged"]:
        print(f"ERROR: Load flow failed: {res.get('error')}")
        return
    sm = res["summary"]
    print(f"## AC Newton-Raphson Load Flow — {net.get('name', 'Network')}")
    print(f"Converged in {res['iterations']} iterations | Overall: **{sm['overall_status']}** | Losses: {sm['total_p_loss_mw']:.4f} MW ({sm['loss_pct']:.2f}%)\n")
    print("| Bus | Vn (kV) | V (pu) | V (kV) | Angle | P_gen | Q_gen | P_load | Q_load | Status |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for b in res["buses"]:
        print(f"| `{b['bus_id']}` | {b['vn_kv']} | {b['v_pu']:.4f} | {b['v_kv']:.2f} | {b['angle_deg']:.2f} | {b['p_gen_mw']:.2f} | {b['q_gen_mvar']:.2f} | {b['p_load_mw']:.2f} | {b['q_load_mvar']:.2f} | **{b['status']}** |")
    print("\n| Branch | From->To | S_max (MVA) | I_from (A) | Loading (%) | P_loss (MW) | Status |")
    print("|---|---|---|---|---|---|---|")
    for br in res["branches"]:
        print(f"| `{br['branch_id']}` | `{br['from_bus']}`->`{br['to_bus']}` | {br['s_max_mva']:.2f} | {br['i_from_a']:.1f} | {br['loading_pct']:.1f}% | {br['p_loss_mw']:.4f} | **{br['status']}** |")
    if n1:
        print("\n### N-1 Contingencies")
        print("| Outage | Worst V | Max Loading | Status |")
        print("|---|---|---|---|")
        for r in n1:
            print(f"| {r['outage']} | {r['min_v']} | {r['max_loading_pct']} | **{r['status']}** |")


def cmd_short_circuit(args: argparse.Namespace) -> None:
    net = _load_network(args.network)
    res = solve_short_circuit_iec60909(net, case=args.case, tk_s=args.tk_s)
    if args.json:
        print(json.dumps(res, indent=2))
        return
    print(f"## IEC 60909-0 Short-Circuit Study ({res['case']} Case, Tk={res['tk_s']} s) — Overall: **{res['overall_status']}**\n")
    print("| Bus | Vn (kV) | Ik3'' (kA) | Ik1'' (kA) | X/R | ip (kAp) | tau (ms) | Ith (kA) | Rated (kA) | Duty (%) | Status |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for sb in res["buses"]:
        print(f"| `{sb['bus_id']}` | {sb['vn_kv']} | {sb['ik3_ka']:.2f} | {sb['ik1_ka']:.2f} | {sb['xr']:.1f} | {sb['ip_ka']:.2f} | {sb['tau_ms']:.1f} | {sb['ith_ka']:.2f} | {sb['rated_ik_ka'] or '-'} | {sb['duty_pct'] if sb['rated_ik_ka'] else '-'}% | **{sb['status']}** |")


def cmd_harmonics(args: argparse.Namespace) -> None:
    spec = _parse_spectrum(args.spectrum)
    res = solve_harmonics(args.v_kv, args.sk_mva, args.il_a, spec, args.qcap_mvar, args.xr, args.damp_mw, args.freq)
    if args.json:
        print(json.dumps(res, indent=2))
        return
    print(f"## IEEE 519-2022 Harmonic Screening — Overall: **{res['overall_status']}**")
    print(f"Isc/IL = {res['isc_il_ratio']} ({res['i_table']}) | THDv = {res['thdv_pct']}% (lim {res['thdv_limit_pct']}%) | TDD = {res['tdd_pct']}% (lim {res['tdd_limit_pct']}%)")
    if res["resonance_order_hr"]:
        print(f"Parallel Resonance Order: h_r = {res['resonance_order_hr']} ({res['resonance_freq_hz']} Hz) {'⚠️ RESONANCE WARNING!' if res['resonance_warning'] else ''}")
    print("\n| h | Ih (A) | Ih/IL (%) | Limit (%) | |Z(h)| (ohm) | Vh (%) | Vh Lim (%) | Status |")
    print("|---|---|---|---|---|---|---|---|")
    for r in res["harmonics"]:
        print(f"| {r['order_h']} | {r['ih_a']} | {r['ih_pct_il']}% | {r['ih_limit_pct']}% | {r['zh_ohm']} | {r['vh_pct']}% | {r['vh_limit_pct']}% | **{r['status']}** |")


def cmd_arc_flash(args: argparse.Namespace) -> None:
    res = solve_arc_flash(args.v_kv, args.ibf_ka, args.t_clear_s, args.working_dist_mm)
    if args.json:
        print(json.dumps(res, indent=2))
        return
    print(f"## Arc Flash Screening ({res['method']}) — **{res['status']}**")
    print(f"- Incident Energy @ {res['working_dist_mm']:.0f} mm: **{res['incident_energy_cal_cm2']} cal/cm²**")
    print(f"- Arc Flash Boundary (1.2 cal/cm²): **{res['arc_flash_boundary_m']} m** ({res['arc_flash_boundary_mm']:.0f} mm)")
    print(f"- PPE Category: **{res['ppe_category']}**")


def cmd_grid_code(args: argparse.Namespace) -> None:
    res = solve_grid_code(
        args.p_mw, args.s_mva, args.h_s, args.xdp_pu, args.xt_pu, args.xline_pu,
        args.freq, args.t_clear_ms, args.pf_lag, args.pf_lead, args.droop_pct, args.df_hz,
    )
    if args.json:
        print(json.dumps(res, indent=2))
        return
    print(f"## Transient Stability & Grid Code Compliance Screening")
    print(f"- SMIB Equal Area CCT: **{res['cct_ms']} ms** vs t_clear = {res['t_clear_ms']} ms (Margin: {res['cct_margin_ms']:+.1f} ms) | RK4 Stable: **{res['rk4_stable']}** (Peak angle: {res['rk4_peak_angle_deg']} deg) -> **{res['stability_status']}**")
    print(f"- PCC Lagging Reactive Power: Available **{res['q_pcc_avail_lag_mvar']} MVAR** (GSU loss {res['q_gsu_loss_mvar']} MVAR) vs Required {res['q_req_lag_mvar']} MVAR -> **{res['reactive_lag_status']}**")
    print(f"- Primary Droop Response (df={args.df_hz} Hz, R={args.droop_pct}%): **{res['droop_response_mw']:+.2f} MW** | RoCoF (10% step): {res['rocof_10pct_step_hz_s']} Hz/s")


def cmd_generate_report(args: argparse.Namespace) -> None:
    net = _load_network(args.network)
    md = generate_study_report(
        net,
        doc_no=args.doc_no,
        project_name=args.project_name,
        client=args.client,
        rev=args.rev,
        v_min_n0=args.v_min,
        v_max_n0=args.v_max,
        v_min_n1=args.v_min_n1,
        v_max_n1=args.v_max_n1,
        tk_s=args.tk_s,
    )
    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(md, encoding="utf-8")
        print(f"Generated Power System Study Report: {out_path} ({len(md):,} chars)")
    else:
        print(md)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Ir. Lead EE — Multi-Bus Power System Analysis & Report Engine")
    p.add_argument("--json", action="store_true")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("load-flow")
    sp.add_argument("--network", required=True)
    sp.add_argument("--n-minus-1", action="store_true")
    sp.add_argument("--v-min", type=float, default=0.95)
    sp.add_argument("--v-max", type=float, default=1.05)
    sp.add_argument("--v-min-n1", type=float, default=0.90)
    sp.add_argument("--v-max-n1", type=float, default=1.10)
    sp.set_defaults(func=cmd_load_flow)

    sp = sub.add_parser("short-circuit")
    sp.add_argument("--network", required=True)
    sp.add_argument("--case", default="max", choices=["max", "min"])
    sp.add_argument("--tk-s", type=float, default=1.0)
    sp.set_defaults(func=cmd_short_circuit)

    sp = sub.add_parser("harmonics")
    sp.add_argument("--v-kv", type=float, required=True)
    sp.add_argument("--sk-mva", type=float, required=True)
    sp.add_argument("--il-a", type=float, required=True)
    sp.add_argument("--spectrum", required=True, help="e.g. '5:18,7:12,11:7,13:5'")
    sp.add_argument("--qcap-mvar", type=float, default=0.0)
    sp.add_argument("--xr", type=float, default=10.0)
    sp.add_argument("--damp-mw", type=float, default=0.0)
    sp.add_argument("--freq", type=float, default=50.0)
    sp.set_defaults(func=cmd_harmonics)

    sp = sub.add_parser("arc-flash")
    sp.add_argument("--v-kv", type=float, required=True)
    sp.add_argument("--ibf-ka", type=float, required=True)
    sp.add_argument("--t-clear-s", type=float, required=True)
    sp.add_argument("--working-dist-mm", type=float, default=0.0)
    sp.set_defaults(func=cmd_arc_flash)

    sp = sub.add_parser("grid-code")
    sp.add_argument("--p-mw", type=float, required=True)
    sp.add_argument("--s-mva", type=float, required=True)
    sp.add_argument("--h-s", type=float, required=True)
    sp.add_argument("--xdp-pu", type=float, required=True)
    sp.add_argument("--xt-pu", type=float, required=True)
    sp.add_argument("--xline-pu", type=float, required=True)
    sp.add_argument("--freq", type=float, default=50.0)
    sp.add_argument("--t-clear-ms", type=float, default=100.0)
    sp.add_argument("--pf-lag", type=float, default=0.85)
    sp.add_argument("--pf-lead", type=float, default=0.95)
    sp.add_argument("--droop-pct", type=float, default=4.0)
    sp.add_argument("--df-hz", type=float, default=-0.5)
    sp.set_defaults(func=cmd_grid_code)

    sp = sub.add_parser("generate-report")
    sp.add_argument("--network", required=True)
    sp.add_argument("--output", default="", help="Output .md report path (stdout if omitted)")
    sp.add_argument("--doc-no", default="PRJ-E-STU-0001")
    sp.add_argument("--project-name", default="")
    sp.add_argument("--client", default="")
    sp.add_argument("--rev", default="A")
    sp.add_argument("--v-min", type=float, default=0.95)
    sp.add_argument("--v-max", type=float, default=1.05)
    sp.add_argument("--v-min-n1", type=float, default=0.90)
    sp.add_argument("--v-max-n1", type=float, default=1.10)
    sp.add_argument("--tk-s", type=float, default=1.0)
    sp.set_defaults(func=cmd_generate_report)

    return p


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.func(args)
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
