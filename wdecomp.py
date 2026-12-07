# wdecomp.py - step 0.11.0: is the pooled-versus-averaged reversal of soybeans' heat
# trend a weighting (Simpson-type) effect? (MV2, Munim, Inc.)
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
#
# Pre-registered in PREREG-WDECOMP.md (marker corn-heat-tolerance-0.11.0-wdecomp-prereg),
# written on 2026-12-07 before any value of this step was computed.
#
# Step 0.10.0 (estdep.py) found that one choice, pooling counties into one regression
# versus averaging per-county slopes, carries the largest part of the gap between
# soybeans' R_A = 1.397 (a rise in loss per hot degree day) and R_B = 0.739 (a fall),
# and sets the sign in 61 of 64 cells. This step asks why. By Frisch-Waugh-Lovell a
# pooled KDD coefficient is an exact weighted mean of county slopes,
#     b_pool = sum_i w_i * bt_i,   w_i = S_i / sum_j S_j,
# where S_i is county i's sum of squares of KDD residualised (over the whole pooled
# window) on the other weather columns, and bt_i is the slope of yield on that
# residualised KDD within county i. The mean estimator is (1/n) sum_i b_i with b_i the
# county's OWN multiple-regression slope. From the pooled cell (estdep mask 32: corner
# A's choices on the balanced county set) to the mean cell (mask 36) three things
# change:
#   nuis   pooled-residualised county slopes bt_i -> own slopes b_i
#   shift  the late window's weights w_iL -> the early window's weights w_iE
#   eq     variance weights -> equal weights in both windows
# All 2^3 = 8 cells are evaluated; the gap R_M - R_P is split by Shapley values and
# along the fixed-order path P -> nuis -> shift -> eq. County groups by weight and a
# county bootstrap are reported. Gates, predictions WP1-WP5 and the reading rule are in
# PREREG-WDECOMP.md and applied mechanically by grade().
#
# estdep.py (pinned at the v0.16.0 commit by fetch_deps_wd.py) supplies the data
# pipeline, county blocks, sample rules, detrending and the two anchor estimators.

import argparse
import csv
import json
import math
import os
import random
import sys

import numpy as np

import estdep as ED

VERSION = "0.11.0"
PREREG_MARKER = "corn-heat-tolerance-0.11.0-wdecomp-prereg"
SWITCHES = ("nuis", "shift", "eq")   # bit 0, bit 1, bit 2
K = len(SWITCHES)
FULL = (1 << K) - 1
MASK_P = 32                          # estdep cell: corner A choices, balanced sample, pooled
MASK_M = 36                          # the same with agg = mean
SPEC = {"sample": "bal", "season": "MarAug", "weather": "project", "detrend": "sq", "std": "no"}
RECON_TOL = 1e-6                     # gate G1: cells 0 and 7 vs estdep.estimate, same rows, same run
ANCHOR_TOL = 1e-6                    # vs the published v0.16.0 cells (reported, not gated)
BOOT_B = 200
BOOT_SEED = 20261207
TOP_Q = 0.75                         # top quartile of mean weight
MIN_STATE_N = 10                     # states ranked only with >= this many counties in the sample
# Published R of estdep cells 32 and 36 (docs/results/estdep_results.json, v0.16.0, NASS
# file qs.crops_20261205).
PUBLISHED = {"soy": {32: 1.3728011650170797, 36: 0.900053291411811},
             "corn": {32: 1.0554184262592246, 36: 0.9593572013599662}}
STATE_ABBR = {"17": "IL", "18": "IN", "19": "IA", "20": "KS", "26": "MI", "27": "MN",
              "29": "MO", "31": "NE", "38": "ND", "39": "OH", "46": "SD", "55": "WI"}
WP4_STATES = ("KS", "NE", "MO")
PRED_KEYS = ("WP1_holds_weighting_soy", "WP2_holds_sign_survives_own_slopes_soy",
             "WP3_holds_top_rise_rest_fall_soy", "WP4_holds_heavy_states_soy",
             "WP5_holds_weighting_corn")


def log(*a):
    import time
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ------------------------------------------------------------------ algebra
def residualise_kdd(W, kdd=ED.KDD):
    """KDD column residualised on the other weather columns over all rows given."""
    x = W[:, kdd]
    Z = np.delete(W, kdd, axis=1)
    if Z.shape[1] == 0:
        return np.array(x, dtype=float)
    g = np.linalg.lstsq(Z, x, rcond=None)[0]
    return x - Z @ g


def own_slopes(W, y, units):
    """Own OLS KDD slope per unit (unit-demeaned multiple regression), exactly as
    estdep.estimate(agg='mean') computes them; NaN where that estimator skips a unit."""
    g, ng = ED.codes(units)
    k = W.shape[1]
    order = np.argsort(g, kind="stable")
    gs = g[order]
    starts = np.flatnonzero(np.r_[True, gs[1:] != gs[:-1]])
    ends = np.r_[starts[1:], len(gs)]
    b = np.full(ng, np.nan)
    skipped = 0
    for a, z in zip(starts, ends):
        rr = order[a:z]
        if len(rr) < k + 2:
            skipped += 1
            continue
        Xg = W[rr] - W[rr].mean(axis=0)
        yg = y[rr] - y[rr].mean()
        beta, _r, rank, _sv = np.linalg.lstsq(Xg, yg, rcond=None)
        if rank < k:
            skipped += 1
            continue
        b[gs[a]] = float(beta[ED.KDD])
    return b, skipped


def window_terms(p, e):
    """Per-unit weights and slopes in window e (0 = E, 1 = L) of an estdep.prep output
    with std = 'no'. units are the sorted unit ids present in the window."""
    idx = np.flatnonzero(p["era"] == e)
    W, y, units = p["W"][idx], p["y"][idx], p["unit"][idx]
    if len(idx) <= W.shape[1]:
        raise ValueError("too few rows in window %d" % e)
    g, ng = ED.codes(units)
    b_pool = float(np.linalg.lstsq(W, y, rcond=None)[0][ED.KDD])
    xt = residualise_kdd(W)
    S = np.bincount(g, weights=xt * xt, minlength=ng)
    Sxy = np.bincount(g, weights=xt * y, minlength=ng)
    if np.any(S <= 0):
        raise ValueError("a unit has no residual KDD variation in window %d" % e)
    b, skipped = own_slopes(W, y, units)
    return {"units": np.unique(units), "S": S, "w": S / S.sum(), "bt": Sxy / S, "b": b,
            "b_pool": b_pool, "recon": float((S * (Sxy / S)).sum() / S.sum()),
            "skipped": skipped, "rows": int(len(idx))}


def terms(p):
    """Both windows restricted to the units present in both with an own slope in both.
    Returns the restricted terms and a census of what was dropped."""
    TE, TL = window_terms(p, 0), window_terms(p, 1)
    common = np.intersect1d(TE["units"], TL["units"])
    ok = []
    for u in common:
        iE = int(np.searchsorted(TE["units"], u))
        iL = int(np.searchsorted(TL["units"], u))
        if math.isfinite(TE["b"][iE]) and math.isfinite(TL["b"][iL]):
            ok.append((u, iE, iL))
    if not ok:
        raise ValueError("no unit has slopes in both windows")
    sel = {"E": np.array([i for _u, i, _j in ok]), "L": np.array([j for _u, _i, j in ok])}
    out = {"units": np.array([u for u, _i, _j in ok])}
    for lab, T in (("E", TE), ("L", TL)):
        S = T["S"][sel[lab]]
        out[lab] = {"S": S, "w": S / S.sum(), "bt": T["bt"][sel[lab]], "b": T["b"][sel[lab]],
                    "b_pool": T["b_pool"], "recon_all": T["recon"],
                    "recon_sel": float((S * T["bt"][sel[lab]]).sum() / S.sum()),
                    "rows": T["rows"], "skipped": T["skipped"], "n_window": int(len(T["units"]))}
    out["n"] = len(ok)
    out["dropped"] = int(len(TE["units"]) + len(TL["units"]) - 2 * len(ok))
    return out


def spec_of(mask):
    return {s: int((mask >> j) & 1) for j, s in enumerate(SWITCHES)}


def cell_value(T, mask):
    """R of one of the 8 cells: numerator sum_i wL_i * betaL_i, denominator the same in E."""
    sp = spec_of(mask)
    bE = T["E"]["b"] if sp["nuis"] else T["E"]["bt"]
    bL = T["L"]["b"] if sp["nuis"] else T["L"]["bt"]
    n = len(bE)
    if sp["eq"]:
        wE = wL = np.full(n, 1.0 / n)
    else:
        wE = T["E"]["w"]
        wL = T["E"]["w"] if sp["shift"] else T["L"]["w"]
    den, num = float(wE @ bE), float(wL @ bL)
    return {"mask": mask, "spec": sp, "bE": den, "bL": num, "R": (num / den) if den != 0 else None}


def all_cells(T):
    return {m: cell_value(T, m) for m in range(1 << K)}


def groups(T, q=TOP_Q):
    """Counties split at the q-quantile of their mean weight (E and L averaged); group R
    is the ratio of the group's mean OWN slopes."""
    wbar = 0.5 * (T["E"]["w"] + T["L"]["w"])
    cut = ED.pct(list(wbar), q)
    top = wbar >= cut
    out = {"cut": float(cut), "q": q}
    for name, m in (("top", top), ("rest", ~top)):
        bE, bL = float(T["E"]["b"][m].mean()), float(T["L"]["b"][m].mean())
        out[name] = {"n": int(m.sum()), "bE": bE, "bL": bL, "R": (bL / bE) if bE != 0 else None,
                     "weight_share_E": float(T["E"]["w"][m].sum()),
                     "weight_share_L": float(T["L"]["w"][m].sum())}
    return out, wbar, top


def state_ranking(wbar, states, min_n=MIN_STATE_N):
    """Mean county weight by state (states with >= min_n counties), largest first."""
    by = {}
    for w, s in zip(wbar, states):
        by.setdefault(s, []).append(float(w))
    rows = [{"state": STATE_ABBR.get(s, s), "fips": s, "n": len(v), "mean_w": sum(v) / len(v),
             "weight_share": sum(v) / sum(wbar)}
            for s, v in by.items() if len(v) >= min_n]
    rows.sort(key=lambda r: -r["mean_w"])
    return rows


def decompose(T):
    cells = all_cells(T)
    vals = {m: c["R"] for m, c in cells.items()}
    if any(v is None or not math.isfinite(v) for v in vals.values()):
        raise ValueError("undefined ratio in a cell")
    phi = ED.shapley(vals, K)
    path = {"nuis": vals[1] - vals[0], "shift": vals[3] - vals[1], "eq": vals[7] - vals[3]}
    grp, wbar, top = groups(T)
    return {"R_P": vals[0], "R_M": vals[FULL], "total": vals[FULL] - vals[0],
            "shapley": {SWITCHES[j]: phi[j] for j in range(K)},
            "weighting_abs": abs(phi[1]) + abs(phi[2]), "nuis_abs": abs(phi[0]),
            "path": path, "R_own_variance_weighted": vals[1], "R_own_E_weights": vals[3],
            "groups": grp, "cells": [cells[m] for m in range(1 << K)]}, wbar, top


def reading(dec):
    """Pre-registered reading rule (PREREG-WDECOMP.md), applied mechanically."""
    if dec["weighting_abs"] > dec["nuis_abs"]:
        led = "shift-led" if abs(dec["path"]["shift"]) > abs(dec["path"]["eq"]) else "level-led"
        return "weighting (%s)" % led
    return "nuisance"


# ------------------------------------------------------------------ sample and bootstrap
def prep_sample(units, bal):
    d = ED.assemble(units, SPEC["sample"], SPEC["season"], SPEC["weather"], bal)
    return ED.prep(d, SPEC["detrend"]), d


def bootstrap(blocks, bal, B=BOOT_B, seed=BOOT_SEED):
    keys = sorted(blocks)
    rng = random.Random(seed)
    draws, failed = [], 0
    for _ in range(B):
        units = [blocks[keys[rng.randrange(len(keys))]] for _k in keys]
        try:
            p, _d = prep_sample(units, bal)
            dec, _w, _t = decompose(terms(p))
        except (ValueError, ZeroDivisionError, np.linalg.LinAlgError):
            failed += 1
            continue
        draws.append({"R_P": dec["R_P"], "R_M": dec["R_M"], "total": dec["total"],
                      "shapley": dec["shapley"], "path": dec["path"],
                      "R_top": dec["groups"]["top"]["R"], "R_rest": dec["groups"]["rest"]["R"],
                      "reading": reading(dec)})
    out = {"B": B, "seed": seed, "draws_ok": len(draws), "failed": failed, "p05_p95": {},
           "reading_counts": {}}
    for key in ("R_P", "R_M", "total", "R_top", "R_rest"):
        xs = [d[key] for d in draws if d[key] is not None]
        out["p05_p95"][key] = [ED.pct(xs, 0.05), ED.pct(xs, 0.95)]
    for s in SWITCHES:
        xs = [d["shapley"][s] for d in draws]
        out["p05_p95"]["shapley_" + s] = [ED.pct(xs, 0.05), ED.pct(xs, 0.95)]
        xs = [d["path"][s] for d in draws]
        out["p05_p95"]["path_" + s] = [ED.pct(xs, 0.05), ED.pct(xs, 0.95)]
    for d in draws:
        out["reading_counts"][d["reading"]] = out["reading_counts"].get(d["reading"], 0) + 1
    out["draws"] = [[d["shapley"][s] for s in SWITCHES] + [d["path"][s] for s in SWITCHES]
                    for d in draws]
    return out


# ------------------------------------------------------------------ grading
def grade(res):
    g = {}
    gates = True
    for crop in ("soy", "corn"):
        c = res[crop]
        g["G1_recon_" + crop] = c["recon"]["max_rel_gap"] <= RECON_TOL
        g["G2_same_units_" + crop] = (c["recon"]["dropped"] == 0
                                      and c["recon"]["skipped_E"] == 0 and c["recon"]["skipped_L"] == 0)
        gates = gates and g["G1_recon_" + crop] and g["G2_same_units_" + crop]
    s, c = res["soy"]["decomposition"], res["corn"]["decomposition"]
    g["G3_soy_conflict_present"] = s["R_P"] > 1 and s["R_M"] < 1
    g["gates_passed"] = bool(gates and g["G3_soy_conflict_present"])
    rs, rc = reading(s), reading(c)
    g["WP1_soy_reading"] = rs
    g["WP1_holds_weighting_soy"] = rs.startswith("weighting")
    g["WP2_soy_R_own_variance_weighted"] = s["R_own_variance_weighted"]
    g["WP2_holds_sign_survives_own_slopes_soy"] = s["R_own_variance_weighted"] > 1
    g["WP3_soy_R_top_rest"] = [s["groups"]["top"]["R"], s["groups"]["rest"]["R"]]
    g["WP3_holds_top_rise_rest_fall_soy"] = (s["groups"]["top"]["R"] is not None
                                            and s["groups"]["rest"]["R"] is not None
                                            and s["groups"]["top"]["R"] > 1 > s["groups"]["rest"]["R"])
    top4 = [r["state"] for r in res["soy"]["states"][:4]]
    g["WP4_soy_top4_states"] = top4
    g["WP4_holds_heavy_states_soy"] = all(st in top4 for st in WP4_STATES)
    g["WP5_corn_reading"] = rc
    g["WP5_holds_weighting_corn"] = rc.startswith("weighting")
    g["predictions_held"] = sum(1 for k in PRED_KEYS if g[k])
    g["reading"] = rs if g["gates_passed"] else "gates failed: no reading"
    return g


# ------------------------------------------------------------------ pipeline
def run_crop(rows, crop, M, R, X, boot=BOOT_B, out_dir=None):
    b = ED.B_CROP[crop]
    ref_A, ref_B, bal = ED.anchors(rows, b, M, R, X)
    blocks = ED.county_blocks(rows, b)
    units = [blocks[f] for f in sorted(blocks)]
    p, d = prep_sample(units, bal)
    est_pool = ED.estimate(p, "no", "pooled")
    est_mean = ED.estimate(p, "no", "mean")
    T = terms(p)
    dec, wbar, top = decompose(T)
    c0, c7 = dec["cells"][0], dec["cells"][FULL]
    gaps = [ED.rel(c0["bE"], est_pool["E"]["b"]), ED.rel(c0["bL"], est_pool["L"]["b"]),
            ED.rel(c7["bE"], est_mean["E"]["b"]), ED.rel(c7["bL"], est_mean["L"]["b"])]
    meta = [(units[int(u)]["fips"], units[int(u)]["state"]) for u in T["units"]]
    states = [s for _f, s in meta]
    out = {"threshold_C": b, "counties_in_blocks": len(blocks), "balanced_counties": len(bal),
           "spec": SPEC, "estdep_cells": {"pooled": MASK_P, "mean": MASK_M},
           "anchors": {"A_published_module": ref_A, "B_published_module": ref_B,
                       "pooled_cell_estdep": {k: est_pool[k]["b"] for k in ("E", "L")},
                       "mean_cell_estdep": {k: est_mean[k]["b"] for k in ("E", "L")},
                       "R_P_vs_published_v0_16_0": ED.rel(dec["R_P"], PUBLISHED[crop][MASK_P]),
                       "R_M_vs_published_v0_16_0": ED.rel(dec["R_M"], PUBLISHED[crop][MASK_M]),
                       "anchor_tol": ANCHOR_TOL},
           "recon": {"rel_gaps": gaps, "max_rel_gap": max(gaps), "n_units": T["n"],
                     "n_window_E": T["E"]["n_window"], "n_window_L": T["L"]["n_window"],
                     "dropped": T["dropped"], "skipped_E": T["E"]["skipped"], "skipped_L": T["L"]["skipped"],
                     "b_pool": {"E": T["E"]["b_pool"], "L": T["L"]["b_pool"]},
                     "recon_all_units": {"E": T["E"]["recon_all"], "L": T["L"]["recon_all"]}},
           "decomposition": dec, "states": state_ranking(wbar, states),
           "weights": {"top_share_of_units": float(top.mean()),
                       "max_w_E": float(T["E"]["w"].max()), "max_w_L": float(T["L"]["w"].max()),
                       "corr_wE_wL": float(np.corrcoef(T["E"]["w"], T["L"]["w"])[0, 1])}}
    log(crop, "R_P %.4f R_M %.4f" % (dec["R_P"], dec["R_M"]), "recon gap %.2e" % max(gaps),
        "shapley", {k: round(v, 4) for k, v in dec["shapley"].items()}, "reading", reading(dec))
    if out_dir:
        path = os.path.join(out_dir, "wdecomp_counties_%s.csv" % crop)
        with open(path, "w", newline="") as fh:
            wr = csv.writer(fh)
            wr.writerow(["fips", "state", "w_E", "w_L", "w_mean", "top", "b_own_E", "b_own_L",
                         "bt_pooled_resid_E", "bt_pooled_resid_L", "S_E", "S_L"])
            for i, (f, s) in enumerate(meta):
                wr.writerow([f, STATE_ABBR.get(s, s), T["E"]["w"][i], T["L"]["w"][i], wbar[i], int(top[i]),
                             T["E"]["b"][i], T["L"]["b"][i], T["E"]["bt"][i], T["L"]["bt"][i],
                             T["E"]["S"][i], T["L"]["S"][i]])
        out["county_file"] = os.path.basename(path)
    if boot > 0:
        out["bootstrap"] = bootstrap(blocks, bal, boot)
        log(crop, "bootstrap ok", out["bootstrap"]["draws_ok"], "of", boot,
            "readings", out["bootstrap"]["reading_counts"])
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
    S.ensure_weather(ddir, ED.Y0, ED.Y1, keep)
    rows, census = S.load_panels(ddir, sdir, keep, ED.Y0, ED.Y1)
    log("panels:", census)
    nass_meta = os.path.join(a.out_dir, "nass2_meta.json")
    nass_source = "cached (no nass2_meta.json written in this run)"
    if os.path.exists(nass_meta):
        with open(nass_meta) as fh:
            nass_source = json.load(fh).get("source_url", nass_source)
    res = {"version": VERSION, "prereg_marker": PREREG_MARKER, "estdep_version": ED.VERSION,
           "census": census, "nass_source": nass_source, "windows": ED.PAIR,
           "switches": SWITCHES, "thresholds": ED.B_CROP, "boot": a.boot}
    for crop in ("soy", "corn"):
        res[crop] = run_crop(rows[crop], crop, M, R, X, a.boot, a.out_dir)
    res["grades"] = grade(res)
    with open(os.path.join(a.out_dir, "wdecomp_results.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    log("grades:", json.dumps(res["grades"], indent=1, default=float))
    return 0


if __name__ == "__main__":
    sys.exit(main())
