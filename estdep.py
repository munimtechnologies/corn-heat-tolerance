# estdep.py - step 0.10.0: which modelling choice turns soybeans' rise in heat
# sensitivity into a fall? (MV2, Munim, Inc.)
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
#
# Pre-registered in PREREG-ESTDEP.md (marker corn-heat-tolerance-0.10.0-estdep-prereg),
# written on 2026-12-05 before any value of this step was computed.
#
# On the same NASS county yields and nClimGrid weather (12 Census Midwest states,
# log yield, windows 1960-1989 and 1990-2019), two of this project's estimators
# disagree in sign for soybeans:
#   A  step 0.6.0 (rcheck.py): one pooled panel per window with county-by-window
#      fixed effects, state-by-window quadratic trends, GDD(10..b), KDD(>b), P, P^2,
#      March-August, counties with >= 20 of 30 years in a window.
#      Soybeans' KDD coefficient ROSE 40% (R = 1.397); corn's rose 6% (R = 1.059).
#   B  step 0.8.0 (rcx.py, log form): one OLS per county per window on yields and
#      weather linearly detrended once over 1960-2019, yield divided by its county
#      SD, GDD(9..b) and KDD only, April-September, counties with >= 20 years in
#      every 30-year window; KDD coefficients averaged over counties.
#      Soybeans FELL 26% (R = 0.739); corn fell 20% (R = 0.795).
# A and B differ in six choices. This module estimates all 2^6 = 64 combinations,
# checks that the two corners reproduce the published modules on the same rows,
# and splits R_B - R_A into the six choices with Shapley values (the average
# effect of switching one choice over every order of switching), with a county
# bootstrap. Predictions EP1-EP5 and the reading rule are in PREREG-ESTDEP.md.
#
# The published modules (cornheat_model, run_cornheat, soyheat, rcx) are imported
# only inside main(); the estimator itself needs numpy and the standard library.

import argparse
import json
import math
import os
import random
import sys
from math import factorial

import numpy as np

VERSION = "0.10.0"
PREREG_MARKER = "corn-heat-tolerance-0.10.0-estdep-prereg"
MW12 = ("17", "18", "19", "20", "26", "27", "29", "31", "38", "39", "46", "55")
E = ("E", 1960, 1989)
L = ("L", 1990, 2019)
PAIR = (E, L)
Y0, Y1 = 1960, 2019
B_CROP = {"corn": 29, "soy": 30}
# Level 0 = corner A (step 0.6.0), level 1 = corner B (step 0.8.0). Bit j of a cell's
# mask is 1 when switch j is at its B level: mask 0 is A, mask 63 is B.
SWITCHES = ("detrend", "std", "agg", "weather", "season", "sample")
LEVELS = {
    "detrend": ("sq", "lin"),        # FE + state quadratic trends per window | per-county linear, whole series
    "std": ("no", "yes"),            # divide detrended yield by its county SD
    "agg": ("pooled", "mean"),       # one pooled OLS per window | mean of county OLS slopes
    "weather": ("project", "paper"),  # GDD(10..b), KDD, P, P^2 | GDD(9..b), KDD
    "season": ("MarAug", "AprSep"),
    "sample": ("unbal", "bal"),      # >= 20 of 30 years per window | rcx's balanced common counties
}
K = len(SWITCHES)
FULL = (1 << K) - 1
KDD = 1                              # column of KDD in both weather sets
MIN_SHARE = 2.0 / 3.0                # run_cornheat.era_filter rule
BOOT_B = 200
BOOT_SEED = 20261205
RUN_TOL = 1e-6                       # corner vs published module, same rows, same run
PUB_TOL = 0.01                       # corner vs the published results files (reported only)
# Published coefficients (docs/results/rcheck_results.json rc2_joint_mw12 and
# docs/results/rcx_results.json primary.log / robustness.soy_mw12.log): (E, L).
PUBLISHED = {
    "corn": {"A": (-0.007327688447387626, -0.007757725693258373),
             "B": (-0.04804662689608951, -0.038218879929903055)},
    "soy": {"A": (-0.005607488641553582, -0.007835340897663919),
            "B": (-0.050149782058018275, -0.03703738902199059)},
}
PRED_KEYS = ("EP1_holds_agg_largest_soy", "EP2_holds_agg_negative_soy",
             "EP3_holds_season_small_both", "EP4_holds_agg_decides_soy_sign",
             "EP5_holds_same_top_switch")


def log(*a):
    import time
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ------------------------------------------------------------------ specs
def spec_of(mask):
    return {s: LEVELS[s][(mask >> j) & 1] for j, s in enumerate(SWITCHES)}


def wvec(r, b, weather, season):
    """Weather regressors of one row; KDD is always column 1."""
    dd = r["dd"][season]
    kdd = float(dd[b])
    if weather == "paper":
        return [float(dd[9]) - kdd, kdd]
    p = float(r["P"][season]) / 100.0          # decimetres, as cornheat_model
    return [float(dd[10]) - kdd, kdd, p, p * p]


# ------------------------------------------------------------------ data
def county_blocks(rows, b, states=MW12, y0=Y0, y1=Y1):
    """fips -> block of that county's rows in y0..y1 (years sorted), with the
    weather matrix of every (season, weather) level precomputed."""
    by = {}
    for r in rows:
        if r["state"] in states and y0 <= int(r["year"]) <= y1:
            by.setdefault(r["fips"], []).append(r)
    out = {}
    for f in sorted(by):
        rs = sorted(by[f], key=lambda r: int(r["year"]))
        blk = {"fips": f, "state": rs[0]["state"],
               "year": np.array([int(r["year"]) for r in rs], dtype=float),
               "y": np.array([float(r["logy"]) for r in rs], dtype=float), "W": {}}
        for season in LEVELS["season"]:
            for weather in LEVELS["weather"]:
                blk["W"][(season, weather)] = np.array([wvec(r, b, weather, season) for r in rs],
                                                       dtype=float)
        out[f] = blk
    return out


def era_need(era, min_share=MIN_SHARE):
    return math.ceil(min_share * (era[2] - era[1] + 1) - 1e-9)


def keep_mask(blk, sample, bal):
    """Rows of one county block that enter a sample."""
    yr = blk["year"]
    if sample == "bal":
        if blk["fips"] not in bal:
            return np.zeros(len(yr), dtype=bool)
        return (yr >= PAIR[0][1]) & (yr <= PAIR[-1][2])
    keep = np.zeros(len(yr), dtype=bool)
    for era in PAIR:
        m = (yr >= era[1]) & (yr <= era[2])
        if int(m.sum()) >= era_need(era):
            keep |= m
    return keep


def assemble(units, sample, season, weather, bal):
    """Stack county blocks (repeats allowed; each list entry is its own unit)."""
    U, S, T, Y, Ws = [], [], [], [], []
    for u, blk in enumerate(units):
        m = keep_mask(blk, sample, bal)
        n = int(m.sum())
        if n == 0:
            continue
        U.append(np.full(n, u, dtype=np.int64))
        S += [blk["state"]] * n
        T.append(blk["year"][m])
        Y.append(blk["y"][m])
        Ws.append(blk["W"][(season, weather)][m])
    if not U:
        raise ValueError("empty sample")
    year = np.concatenate(T)
    return {"unit": np.concatenate(U), "state": np.array(S), "year": year,
            "era": (year > PAIR[0][2]).astype(np.int64),
            "y": np.concatenate(Y), "W": np.vstack(Ws)}


# ------------------------------------------------------------------ algebra
def codes(v):
    u, inv = np.unique(np.asarray(v), return_inverse=True)
    return np.asarray(inv).reshape(-1), len(u)


def demean(M, g, ng):
    """Group demeaning of a vector or of each column of a matrix (new array)."""
    A = np.array(M, dtype=float)
    one = A.ndim == 1
    A = A.reshape(len(A), -1)
    cnt = np.bincount(g, minlength=ng).astype(float)
    for j in range(A.shape[1]):
        s = np.bincount(g, weights=A[:, j], minlength=ng)
        A[:, j] -= (s / cnt)[g]
    return A[:, 0] if one else A


def unit_scale(unit, v):
    """Sample SD (n - 1) of v within each unit, aligned with the rows."""
    g, ng = codes(unit)
    cnt = np.bincount(g, minlength=ng).astype(float)
    m = np.bincount(g, weights=v, minlength=ng) / cnt
    ss = np.bincount(g, weights=(v - m[g]) ** 2, minlength=ng)
    sd = np.sqrt(ss / np.maximum(cnt - 1.0, 1.0))
    if np.any(sd <= 0):
        raise ValueError("a unit has no yield variation")
    return sd[g]


def detrend_lin(d):
    """Per-unit linear detrending of y and every weather column over all of the
    unit's rows (both windows at once), as rcx.anomalies."""
    g, ng = codes(d["unit"])
    t = d["year"]
    cnt = np.bincount(g, minlength=ng).astype(float)
    tc = t - (np.bincount(g, weights=t, minlength=ng) / cnt)[g]
    stt = np.bincount(g, weights=tc * tc, minlength=ng)
    if np.any(stt <= 0):
        raise ValueError("a unit has no spread in years")

    def res(v):
        vc = v - (np.bincount(g, weights=v, minlength=ng) / cnt)[g]
        slope = np.bincount(g, weights=tc * vc, minlength=ng) / stt
        return vc - slope[g] * tc

    y = res(d["y"])
    W = np.column_stack([res(d["W"][:, j]) for j in range(d["W"].shape[1])])
    return y, W


def detrend_sq(d):
    """Unit-by-window fixed effects and state-by-window quadratic trends partialled
    out of y and every weather column (Frisch-Waugh-Lovell), window by window, as
    cornheat_model.build_design (t = (year - window midpoint) / 10)."""
    y = np.zeros(len(d["y"]))
    W = np.zeros(d["W"].shape)
    for e, era in enumerate(PAIR):
        idx = np.flatnonzero(d["era"] == e)
        if len(idx) == 0:
            continue
        t = (d["year"][idx] - (era[1] + era[2]) / 2.0) / 10.0
        st = d["state"][idx]
        states = sorted(set(st.tolist()))
        T = np.zeros((len(idx), 2 * len(states)))
        for j, s in enumerate(states):
            m = st == s
            T[m, j] = t[m]
            T[m, len(states) + j] = t[m] ** 2
        g, ng = codes(d["unit"][idx])
        Tt = demean(T, g, ng)
        yy = demean(d["y"][idx], g, ng)
        WW = demean(d["W"][idx], g, ng)
        yy = yy - Tt @ np.linalg.lstsq(Tt, yy, rcond=None)[0]
        WW = WW - Tt @ np.linalg.lstsq(Tt, WW, rcond=None)[0]
        y[idx] = yy
        W[idx] = WW
    return y, W


def prep(d, detrend):
    """Detrended, window-centred y and W, plus each unit's yield SD (the SD is taken
    of the detrended yield before window centring, as rcx.anomalies)."""
    if detrend == "lin":
        y, W = detrend_lin(d)
        scale = unit_scale(d["unit"], y)
        g, ng = codes(d["unit"] * 2 + d["era"])
        y, W = demean(y, g, ng), demean(W, g, ng)
    elif detrend == "sq":
        y, W = detrend_sq(d)
        scale = unit_scale(d["unit"], y)
    else:
        raise ValueError("unknown detrend %r" % detrend)
    return {"unit": d["unit"], "era": d["era"], "y": y, "W": W, "scale": scale}


def estimate(p, std, agg):
    """KDD coefficient per window: pooled OLS, or the unweighted mean of per-unit OLS
    slopes (units with < k + 2 rows or a rank-deficient design are skipped)."""
    y = p["y"] / p["scale"] if std == "yes" else p["y"]
    W = p["W"]
    k = W.shape[1]
    out = {}
    for e, era in enumerate(PAIR):
        idx = np.flatnonzero(p["era"] == e)
        if len(idx) <= k:
            raise ValueError("too few rows in window %s" % era[0])
        units = p["unit"][idx]
        if agg == "pooled":
            beta = np.linalg.lstsq(W[idx], y[idx], rcond=None)[0]
            out[era[0]] = {"b": float(beta[KDD]), "rows": int(len(idx)),
                           "units": int(len(np.unique(units)))}
        elif agg == "mean":
            order = np.argsort(units, kind="stable")
            us = units[order]
            starts = np.flatnonzero(np.r_[True, us[1:] != us[:-1]])
            ends = np.r_[starts[1:], len(us)]
            slopes, skipped = [], 0
            for a, z in zip(starts, ends):
                rr = idx[order[a:z]]
                if len(rr) < k + 2:
                    skipped += 1
                    continue
                Xg = W[rr] - W[rr].mean(axis=0)
                yg = y[rr] - y[rr].mean()
                beta, _r, rank, _sv = np.linalg.lstsq(Xg, yg, rcond=None)
                if rank < k:
                    skipped += 1
                    continue
                slopes.append(float(beta[KDD]))
            if not slopes:
                raise ValueError("no unit slopes in window %s" % era[0])
            out[era[0]] = {"b": sum(slopes) / len(slopes), "rows": int(len(idx)),
                           "units": len(slopes), "skipped": skipped}
        else:
            raise ValueError("unknown agg %r" % agg)
    return out


# ------------------------------------------------------------------ cells
def all_cells(units, bal):
    """All 64 combinations on one list of county blocks."""
    preps, cells = {}, {}
    for mask in range(1 << K):
        sp = spec_of(mask)
        key = (sp["sample"], sp["season"], sp["weather"], sp["detrend"])
        if key not in preps:
            d = assemble(units, sp["sample"], sp["season"], sp["weather"], bal)
            preps[key] = prep(d, sp["detrend"])
        est = estimate(preps[key], sp["std"], sp["agg"])
        bE, bL = est["E"]["b"], est["L"]["b"]
        cells[mask] = {"mask": mask, "spec": sp, "E": est["E"], "L": est["L"],
                       "R": (bL / bE) if bE != 0 else None}
    return cells


def shapley(vals, k=K):
    """Shapley value of each of k switches for a set function vals[mask]."""
    out = []
    for j in range(k):
        s = 0.0
        for m in range(1 << k):
            if (m >> j) & 1:
                continue
            size = bin(m).count("1")
            w = factorial(size) * factorial(k - size - 1) / factorial(k)
            s += w * (vals[m | (1 << j)] - vals[m])
        out.append(s)
    return out


def sign_split(vals, j, k=K):
    """Share of cells with switch j at A that show a rise (R > 1), and share of cells
    with switch j at B that show a fall (R < 1)."""
    a = [vals[m] for m in range(1 << k) if not (m >> j) & 1]
    b = [vals[m] for m in range(1 << k) if (m >> j) & 1]
    return {"A_side_rise": sum(1 for v in a if v > 1) / len(a),
            "B_side_fall": sum(1 for v in b if v < 1) / len(b)}


def decompose(cells, k=K, names=SWITCHES):
    full = (1 << k) - 1
    vals = {m: c["R"] for m, c in cells.items()}
    if any(v is None or not math.isfinite(v) for v in vals.values()):
        raise ValueError("undefined ratio in a cell")
    phi = shapley(vals, k)
    tot_abs = sum(abs(x) for x in phi)
    top = max(range(k), key=lambda j: abs(phi[j]))
    return {"R_A": vals[0], "R_B": vals[full], "total": vals[full] - vals[0],
            "shapley": {names[j]: phi[j] for j in range(k)},
            "share_abs": {names[j]: (abs(phi[j]) / tot_abs) if tot_abs > 0 else None for j in range(k)},
            "from_A": {names[j]: vals[1 << j] - vals[0] for j in range(k)},
            "to_B": {names[j]: vals[full] - vals[full ^ (1 << j)] for j in range(k)},
            "sign_split": {names[j]: sign_split(vals, j, k) for j in range(k)},
            "cells_rise": sum(1 for v in vals.values() if v > 1),
            "top": names[top]}


def pct(xs, q):
    xs = sorted(xs)
    if not xs:
        return None
    pos = q * (len(xs) - 1)
    i = int(math.floor(pos))
    fr = pos - i
    return xs[i] + fr * (xs[i + 1] - xs[i]) if i + 1 < len(xs) else xs[i]


def bootstrap(blocks, bal, B=BOOT_B, seed=BOOT_SEED):
    """County (cluster) bootstrap of the whole 64-cell decomposition; `bal` stays the
    full-sample balanced county set (a drawn county is in it if its FIPS is)."""
    keys = sorted(blocks)
    rng = random.Random(seed)
    draws, failed = [], 0
    for _ in range(B):
        units = [blocks[keys[rng.randrange(len(keys))]] for _k in keys]
        try:
            dec = decompose(all_cells(units, bal))
        except (ValueError, ZeroDivisionError, np.linalg.LinAlgError):
            failed += 1
            continue
        draws.append({"R_A": dec["R_A"], "R_B": dec["R_B"], "total": dec["total"],
                      "shapley": dec["shapley"], "top": dec["top"]})
    out = {"B": B, "seed": seed, "draws_ok": len(draws), "failed": failed,
           "p05_p95": {}, "top_counts": {}}
    for key in ("R_A", "R_B", "total"):
        xs = [d[key] for d in draws]
        out["p05_p95"][key] = [pct(xs, 0.05), pct(xs, 0.95)]
    for s in SWITCHES:
        xs = [d["shapley"][s] for d in draws]
        out["p05_p95"]["shapley_" + s] = [pct(xs, 0.05), pct(xs, 0.95)]
        out["top_counts"][s] = sum(1 for d in draws if d["top"] == s)
    out["draws"] = [[d["shapley"][s] for s in SWITCHES] for d in draws]
    return out


# ------------------------------------------------------------------ grading
def rel(a, b):
    return abs(a - b) / max(abs(b), 1e-300)


def excludes_zero(iv):
    return iv is not None and iv[0] is not None and (iv[0] > 0 or iv[1] < 0)


def reading(res):
    """Pre-registered reading rule (PREREG-ESTDEP.md), applied mechanically."""
    s = res["soy"]
    dec, bt = s["decomposition"], s.get("bootstrap")
    if not bt or bt["draws_ok"] < 0.8 * bt["B"]:
        return "unresolved: bootstrap incomplete", []
    excl = [w for w in SWITCHES if excludes_zero(bt["p05_p95"]["shapley_" + w])]
    decisive = [w for w in excl
                if dec["share_abs"][w] is not None and dec["share_abs"][w] >= 0.5
                and dec["sign_split"][w]["A_side_rise"] >= 0.75
                and dec["sign_split"][w]["B_side_fall"] >= 0.75]
    if len(decisive) == 1:
        return "decisive: %s" % decisive[0], excl
    if excl:
        return "shared: %s" % ", ".join(excl), excl
    return "unresolved: no switch's interval excludes zero", excl


def grade(res):
    g = {}
    gates = True
    for crop in ("soy", "corn"):
        a = res[crop]["anchors"]
        g["G1_A_matches_published_model_" + crop] = a["A_rel_gap"] <= RUN_TOL
        g["G2_B_matches_published_rolling_" + crop] = a["B_rel_gap"] <= RUN_TOL
        gates = gates and g["G1_A_matches_published_model_" + crop] \
            and g["G2_B_matches_published_rolling_" + crop]
    s = res["soy"]["decomposition"]
    c = res["corn"]["decomposition"]
    g["G3_soy_conflict_present"] = s["R_A"] > 1 and s["R_B"] < 1
    g["gates_passed"] = bool(gates and g["G3_soy_conflict_present"])
    g["EP1_soy_top"] = s["top"]
    g["EP1_holds_agg_largest_soy"] = s["top"] == "agg"
    g["EP2_soy_agg_shapley"] = s["shapley"]["agg"]
    g["EP2_holds_agg_negative_soy"] = s["shapley"]["agg"] < 0
    g["EP3_season_shapley"] = [s["shapley"]["season"], c["shapley"]["season"]]
    g["EP3_holds_season_small_both"] = abs(s["shapley"]["season"]) < 0.10 and abs(c["shapley"]["season"]) < 0.10
    g["EP4_soy_agg_split"] = s["sign_split"]["agg"]
    g["EP4_holds_agg_decides_soy_sign"] = (s["sign_split"]["agg"]["A_side_rise"] >= 0.75
                                           and s["sign_split"]["agg"]["B_side_fall"] >= 0.75)
    g["EP5_corn_top"] = c["top"]
    g["EP5_holds_same_top_switch"] = s["top"] == c["top"]
    g["predictions_held"] = sum(1 for k in PRED_KEYS if g[k])
    if g["gates_passed"]:
        g["reading"], g["switches_excluding_zero"] = reading(res)
    else:
        g["reading"], g["switches_excluding_zero"] = "gates failed: no reading", []
    return g


# ------------------------------------------------------------------ pipeline
def anchors(rows, b, M, R, X):
    """Corner A with cornheat_model.fit on run_cornheat.era_filter rows, and corner B
    with rcx's own log-form pipeline (its balanced common counties)."""
    mw = [r for r in rows if r["state"] in MW12]
    eras = list(PAIR)
    fa = M.fit(R.era_filter(mw, eras), eras, b=b, season="MarAug")
    ref_A = (M.coef(fa, "EDD_E")[0], M.coef(fa, "EDD_L")[0])
    series = X.county_series(rows, Y0, Y1, b)
    starts = X.starts_for(Y0, Y1)
    betas = {}
    for form in X.FORMS:
        betas[form], _dropped = X.form_betas(series, form, starts)
    bal = set.intersection(*[set(v) for v in betas.values()])
    sm = X.summarise(betas["log"], sorted(bal), starts)
    ref_B = (sm["first"], sm["last"])
    return ref_A, ref_B, bal


def run_crop(rows, crop, M, R, X, boot=BOOT_B):
    b = B_CROP[crop]
    ref_A, ref_B, bal = anchors(rows, b, M, R, X)
    blocks = county_blocks(rows, b)
    cells = all_cells([blocks[f] for f in sorted(blocks)], bal)
    cA, cB = cells[0], cells[FULL]
    gapA = max(rel(cA["E"]["b"], ref_A[0]), rel(cA["L"]["b"], ref_A[1]))
    gapB = max(rel(cB["E"]["b"], ref_B[0]), rel(cB["L"]["b"], ref_B[1]))
    pub = PUBLISHED[crop]
    out = {"threshold_C": b, "counties_in_blocks": len(blocks), "balanced_counties": len(bal),
           "anchors": {"A_published_module": ref_A, "B_published_module": ref_B,
                       "A_rel_gap": gapA, "B_rel_gap": gapB,
                       "A_vs_published_file": max(rel(cA["E"]["b"], pub["A"][0]), rel(cA["L"]["b"], pub["A"][1])),
                       "B_vs_published_file": max(rel(cB["E"]["b"], pub["B"][0]), rel(cB["L"]["b"], pub["B"][1])),
                       "pub_tol": PUB_TOL},
           "cells": [{"mask": m, "spec": c["spec"], "bE": c["E"]["b"], "bL": c["L"]["b"], "R": c["R"],
                      "unitsE": c["E"]["units"], "unitsL": c["L"]["units"],
                      "skippedE": c["E"].get("skipped", 0), "skippedL": c["L"].get("skipped", 0)}
                     for m, c in sorted(cells.items())],
           "decomposition": decompose(cells)}
    log(crop, "R_A %.4f R_B %.4f" % (out["decomposition"]["R_A"], out["decomposition"]["R_B"]),
        "gaps A %.2e B %.2e" % (gapA, gapB), "top", out["decomposition"]["top"])
    if boot > 0:
        out["bootstrap"] = bootstrap(blocks, bal, boot)
        log(crop, "bootstrap ok", out["bootstrap"]["draws_ok"], "of", boot)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--boot", type=int, default=BOOT_B)
    a = ap.parse_args(argv)
    import cornheat_model as M
    import rcx as X
    import run_cornheat as R
    import soyheat as S
    ddir = os.path.join(a.data_dir, "cornheat")
    sdir = os.path.join(ddir, "soy")
    os.makedirs(sdir, exist_ok=True)
    os.makedirs(a.out_dir, exist_ok=True)
    keep = R.east_sample(R.load_geo(R.stage_geo(ddir)))
    log("east sample counties:", len(keep))
    if not os.path.exists(os.path.join(sdir, "nass_cornsoy_county.tsv")):
        S.stage_nass_two(sdir, a.out_dir)
    S.ensure_weather(ddir, Y0, Y1, keep)
    rows, census = S.load_panels(ddir, sdir, keep, Y0, Y1)
    log("panels:", census)
    res = {"version": VERSION, "prereg_marker": PREREG_MARKER, "census": census,
           "windows": PAIR, "switches": SWITCHES, "levels": LEVELS, "thresholds": B_CROP,
           "boot": a.boot}
    for crop in ("soy", "corn"):
        res[crop] = run_crop(rows[crop], crop, M, R, X, a.boot)
    res["grades"] = grade(res)
    with open(os.path.join(a.out_dir, "estdep_results.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    log("grades:", json.dumps(res["grades"], indent=1, default=float))
    return 0


if __name__ == "__main__":
    sys.exit(main())
