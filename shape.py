# shape.py - step 0.14.0: is the half-to-half zigzag in soybeans' heat slope a change of
# SHAPE (a response that flattens in the most extreme years) or a change of SENSITIVITY?
# (MV2, Munim, Inc.)
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
#
# Pre-registered in PREREG-SHAPE.md (marker corn-heat-tolerance-0.14.0-shape-prereg),
# written on 2026-12-11 before any value of this step was computed.
#
# Step 0.13.0 (placebo.py) split 1960-2019 into four 15-year halves (H1 1960-74, H2 1975-89,
# H3 1990-2004, H4 2005-19), each partialled on its own (county-by-half effects, state-by-half
# quadratic trends), and found that soybeans' mean own county KDD slope alternates:
# 0.86, 0.63, 0.87, 0.57 % of yield per degree day above 30 C. The two lower halves hold the
# big Corn Belt droughts (1980, 1983, 1988; 2012). It also found that the well-identified
# counties' loss nearly doubled from H2 to H3 (the "spike", ratio 1.89).
#
# This step asks whether the zigzag is a change of shape: if log yield falls less than
# linearly in the hottest years, halves that contain extreme years show a flatter LINEAR
# slope even when the response itself never changed. Two arms, each on the same counties:
#   drop: each county loses its own N_TOP hottest years (raw KDD) in every half; the
#         half's own slopes are re-estimated on the remaining years. Selection on the
#         regressor leaves a linear slope unbiased, so a linear response gives the same
#         zigzag; a flattening response gives a smaller one.
#   quad: KDD^2 / 100 is added as a fifth weather column (partialled like the others) and
#         each county-half's response is evaluated at a COMMON point, the county's mean
#         raw KDD over 1960-2019: m = b_KDD + 2 * b_KDD2 * kref / 100. A stable curve
#         whose halves only saw different heat gives the same m in every half.
# The zigzag is Z = ((a1 + a3) - (a2 + a4)) / (a1 + a2 + a3 + a4), a_h = minus the mean
# own slope in half h (positive = loss). Gates, predictions SP1-SP5 and the reading rule
# are in PREREG-SHAPE.md and applied mechanically by grade().
#
# placebo.py (pinned at the v0.21.0 commit), idsplit.py (v0.19.0), wdecomp.py (v0.17.0)
# and estdep.py with its modules (v0.16.0) are fetched by fetch_deps_sh.py.

import argparse
import csv
import json
import math
import os
import random
import sys

import numpy as np

import estdep as ED
import idsplit as ID
import placebo as PL
import wdecomp as WD

VERSION = "0.14.0"
PREREG_MARKER = "corn-heat-tolerance-0.14.0-shape-prereg"
BOOT_B = 200
BOOT_SEED = 20261211
N_TOP = 2              # hottest years dropped per county and half (drop arm)
QSCALE = 100.0         # KDD^2 column = KDD * KDD / QSCALE (quad arm)
K_BASE = 4             # GDD(10..b), KDD(>b), P, P^2
Q_COL = 4              # position of the KDD^2 column in the quad arm
ID_TOL = 1e-9          # G1: base arm slopes = placebo.py's half slopes (scaled max gap)
PUB_TOL = 1e-6         # G1: base group means = published 0.13.0 values (relative)
MIN_GROUP = 100        # G2: counties per group and window on the common set
ARMS = ("base", "drop", "quad")
WINDOWS = ("E", "L")
HALF_OF = {"E": ("H1", "H2"), "L": ("H3", "H4")}
HALVES = ("H1", "H2", "H3", "H4")
GROUPS = ("all", "ident", "nonident")
# Published 0.13.0 half means (docs/results/placebo_results.json, v0.22.0): for each placebo
# window, counties with own slopes in both halves (n_ok) and the mean own slope of all of them
# and of the 0.12.0 two-window groups (both_windows_classification), first half, second half.
PUBLISHED_0130 = {
    "soy": {"E": {"n_ok": 788,
                  "all": (-0.008638554496717141, -0.006285314865118954),
                  "ident": (-0.005356576227454028, -0.005588602426481195),
                  "nonident": (-0.011514192599309584, -0.0068957676684968)},
            "L": {"n_ok": 786,
                  "all": (-0.008722354745428002, -0.00571688632203963),
                  "ident": (-0.010571346174322906, -0.004247854226662098),
                  "nonident": (-0.007102832419880438, -0.007003604171690118)}},
    "corn": {"E": {"n_ok": 867,
                   "all": (-0.009150244652925528, -0.00908567508590087),
                   "ident": (-0.007329994735401965, -0.00753014841194682),
                   "nonident": (-0.010753328094388795, -0.010455618317192284)},
             "L": {"n_ok": 863,
                   "all": (-0.009034122105303232, -0.008360311581554918),
                   "ident": (-0.008794866753706908, -0.008462102082299056),
                   "nonident": (-0.00924373059811479, -0.008271134251555163)}}}
PRED_KEYS = ("SP1_holds_drop_shrinks_zigzag_soy", "SP2_holds_common_point_shrinks_zigzag_soy",
             "SP3_holds_ident_spike_survives_soy", "SP4_holds_curvature_positive_soy",
             "SP5_holds_curvature_positive_corn")
BOOT_KEYS = ("Z_base", "Z_drop", "Z_quad", "dZ_drop", "dZ_quad", "S_base", "S_drop", "S_quad",
             "curv_mean")


def log(*a):
    import time
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def _lt(a, b):
    return bool(a is not None and b is not None and a < b)


def _diff(a, b):
    return (a - b) if (a is not None and b is not None) else None


# ------------------------------------------------------------------ sample changes
def drop_top(d, span, n_top=N_TOP, kdd=ED.KDD):
    """Remove, inside each half of span, each county's n_top rows with the highest raw KDD
    (ties: the earlier year goes first). Rows outside the span are kept. Returns the reduced
    sample (keys unit, state, year, y, W) and the years of the removed rows."""
    y0, split, y1 = span
    idx = np.flatnonzero((d["year"] >= y0) & (d["year"] <= y1))
    if len(idx) == 0:
        raise ValueError("no rows in span %s" % (span,))
    half = (d["year"][idx] > split).astype(np.int64)
    key = np.asarray(d["unit"][idx], dtype=np.int64) * 2 + half
    order = np.lexsort((d["year"][idx], -d["W"][idx, kdd], key))
    ks = key[order]
    first = np.r_[True, ks[1:] != ks[:-1]]
    pos = np.arange(len(ks))
    start = np.maximum.accumulate(np.where(first, pos, 0))
    rank = pos - start
    drop = idx[order[rank < n_top]]
    keep = np.ones(len(d["y"]), dtype=bool)
    keep[drop] = False
    out = {c: d[c][keep] for c in ("unit", "state", "year", "y", "W")}
    return out, np.sort(d["year"][drop])


def add_square(d, kdd=ED.KDD, scale=QSCALE):
    """The sample with KDD^2 / scale appended as the last weather column."""
    out = {c: d[c] for c in ("unit", "state", "year", "y")}
    k = d["W"][:, kdd]
    out["W"] = np.column_stack([d["W"], k * k / scale])
    return out


def county_mean_kdd(d, uref, kdd=ED.KDD):
    """Mean raw KDD of each unit over all its rows (the common evaluation point)."""
    uref = np.asarray(uref, dtype=np.int64)
    unit = np.asarray(d["unit"], dtype=np.int64)
    n = int(max(unit.max(), uref.max())) + 1
    cnt = np.bincount(unit, minlength=n).astype(float)
    s = np.bincount(unit, weights=d["W"][:, kdd], minlength=n)
    with np.errstate(invalid="ignore", divide="ignore"):
        m = s / cnt
    return m[uref]


# ------------------------------------------------------------------ per-county regressions
def unit_betas(W, y, units):
    """Full own OLS coefficient vector per unit (unit-demeaned multiple regression, the
    same operations as idsplit.unit_stats); NaN rows where a unit has < k + 2 rows or a
    rank-deficient design. Positions follow np.unique(units)."""
    g, ng = ED.codes(units)
    k = W.shape[1]
    order = np.argsort(g, kind="stable")
    gs = g[order]
    starts = np.flatnonzero(np.r_[True, gs[1:] != gs[:-1]])
    ends = np.r_[starts[1:], len(gs)]
    beta = np.full((ng, k), np.nan)
    n = np.zeros(ng)
    for a, z in zip(starts, ends):
        rr = order[a:z]
        u = gs[a]
        n[u] = len(rr)
        if len(rr) < k + 2:
            continue
        Xg = W[rr] - W[rr].mean(axis=0)
        yg = y[rr] - y[rr].mean()
        b, _r, rank, _sv = np.linalg.lstsq(Xg, yg, rcond=None)
        if rank < k:
            continue
        beta[u] = b
    return {"units": np.unique(units), "beta": beta, "n": n}


def half_betas(p, uref):
    """Own coefficient vectors in each half of a prepared span, aligned to uref."""
    uref = np.asarray(uref)
    out = {}
    k = p["W"].shape[1]
    for e, lab in ((0, "1"), (1, "2")):
        idx = np.flatnonzero(p["era"] == e)
        B = np.full((len(uref), k), np.nan)
        if len(idx) > 0:
            st = unit_betas(p["W"][idx], p["y"][idx], p["unit"][idx])
            pos = np.searchsorted(st["units"], uref)
            pos_c = np.minimum(pos, len(st["units"]) - 1)
            present = (pos < len(st["units"])) & (st["units"][pos_c] == uref)
            B[present] = st["beta"][pos_c[present]]
        out[lab] = B
    return out


def arm_span(d, span, uref, arm, kref):
    """One arm in one placebo window: own slopes of every county in each half (for quad, the
    response evaluated at kref), the curvature (quad only) and the counties with both."""
    dropped = None
    if arm == "base":
        dd, mr = d, PL.MIN_ROWS
    elif arm == "drop":
        dd, dropped = drop_top(d, span)
        mr = PL.MIN_ROWS
    elif arm == "quad":
        dd, mr = add_square(d), K_BASE + 3
    else:
        raise ValueError("unknown arm %r" % arm)
    p, info = PL.pair_window(dd, span, uref, min_rows=mr)
    hb = half_betas(p, uref)
    b1, b2 = hb["1"][:, ED.KDD], hb["2"][:, ED.KDD]
    out = {"rows": int(info["rows"]), "units_kept": int(info["units_kept"])}
    if arm == "quad":
        c1, c2 = hb["1"][:, Q_COL], hb["2"][:, Q_COL]
        out["curv"] = (c1, c2)
        b1 = b1 + 2.0 * c1 * kref / QSCALE
        b2 = b2 + 2.0 * c2 * kref / QSCALE
    out["b"] = (b1, b2)
    out["ok"] = np.isfinite(b1) & np.isfinite(b2)
    if dropped is not None:
        out["dropped_years"] = dropped
    return out


# ------------------------------------------------------------------ whole analysis
def analyse_shape(units, bal):
    """0.12.0 sample and groups (same code), then the three arms in both placebo windows.
    common[w] = counties with own values in both halves of w in ALL three arms."""
    p, d = WD.prep_sample(units, bal)
    T = WD.terms(p)
    tab = ID.county_table(p, T)
    _a, _ter, ident = ID.analyse(tab)
    uref = T["units"]
    kref = county_mean_kdd(d, uref)
    arms = {w: {a: arm_span(d, PL.SPANS[w], uref, a, kref) for a in ARMS} for w in WINDOWS}
    common = {w: arms[w]["base"]["ok"] & arms[w]["drop"]["ok"] & arms[w]["quad"]["ok"] for w in WINDOWS}
    return {"d": d, "uref": uref, "ident": ident, "kref": kref, "arms": arms, "common": common}


def gmean(x, m):
    return float(x[m].mean()) if np.any(m) else None


def gmedian(x, m):
    return float(np.median(x[m])) if np.any(m) else None


def zig(path):
    """Zigzag of four half means (negative = loss): ((a1 + a3) - (a2 + a4)) / sum, a = -b."""
    if path is None or len(path) != 4 or any(v is None for v in path):
        return None
    a = [-float(v) for v in path]
    tot = sum(a)
    return ((a[0] + a[2]) - (a[1] + a[3])) / tot if tot != 0 else None


def _ratio(num, den):
    return (num / den) if (num is not None and den is not None and den != 0) else None


def masks_of(S):
    return {w: {"all": S["common"][w], "ident": S["common"][w] & S["ident"],
                "nonident": S["common"][w] & ~S["ident"]} for w in WINDOWS}


def summarise(S):
    """Four-half paths per arm and group on the common counties, the zigzags, the spike and
    the curvature. Returns (summary, paths)."""
    mk = masks_of(S)
    paths, med = {}, {}
    for arm in ARMS:
        paths[arm] = {}
        for gname in GROUPS:
            vals = []
            for w in WINDOWS:
                b1, b2 = S["arms"][w][arm]["b"]
                vals += [gmean(b1, mk[w][gname]), gmean(b2, mk[w][gname])]
            paths[arm][gname] = vals
        mv = []
        for w in WINDOWS:
            b1, b2 = S["arms"][w][arm]["b"]
            mv += [gmedian(b1, mk[w]["all"]), gmedian(b2, mk[w]["all"])]
        med[arm] = mv
    curv = []
    for w in WINDOWS:
        c1, c2 = S["arms"][w]["quad"]["curv"]
        curv += [gmean(c1, mk[w]["all"]), gmean(c2, mk[w]["all"])]
    sm = {}
    for arm in ARMS:
        sm["Z_" + arm] = zig(paths[arm]["all"])
        sm["Z_" + arm + "_median"] = zig(med[arm])
        sm["S_" + arm] = _ratio(paths[arm]["ident"][2], paths[arm]["ident"][1])
        for gname in ("ident", "nonident"):
            sm["Z_%s_%s" % (arm, gname)] = zig(paths[arm][gname])
    sm["dZ_drop"] = _diff(sm["Z_drop"], sm["Z_base"])
    sm["dZ_quad"] = _diff(sm["Z_quad"], sm["Z_base"])
    sm["curv_halves"] = curv
    sm["curv_mean"] = (sum(curv) / 4.0) if all(v is not None for v in curv) else None
    sm["group_n"] = {w: {g: int(np.sum(mk[w][g])) for g in GROUPS} for w in WINDOWS}
    sm["n_lost_from_base"] = {w: int(np.sum(S["arms"][w]["base"]["ok"] & ~S["common"][w])) for w in WINDOWS}
    return sm, {"mean": paths, "median_all": med}


def holds(sm):
    return {"SP1": _lt(sm["Z_drop"], sm["Z_base"]),
            "SP2": _lt(sm["Z_quad"], sm["Z_base"]),
            "SP3": _lt(1.0, sm["S_drop"]) and _lt(1.0, sm["S_quad"]),
            "SP4": _lt(0.0, sm["curv_mean"])}


def reading(bt):
    """Pre-registered reading rule (PREREG-SHAPE.md), applied mechanically to the paired
    bootstrap intervals of dZ_drop = Z_drop - Z_base and dZ_quad = Z_quad - Z_base."""
    if not bt or bt["draws_ok"] < 0.8 * bt["B"]:
        return "unresolved: bootstrap incomplete"
    hi_d = bt["p05_p95"]["dZ_drop"][1]
    hi_q = bt["p05_p95"]["dZ_quad"][1]
    s_d = hi_d is not None and hi_d < 0
    s_q = hi_q is not None and hi_q < 0
    if s_d and s_q:
        return "shape"
    if not s_d and not s_q:
        return "sensitivity"
    return "mixed"


# ------------------------------------------------------------------ checks
def scaled_gap(x, ref):
    x, ref = np.asarray(x, dtype=float), np.asarray(ref, dtype=float)
    if x.shape != ref.shape or not np.array_equal(np.isnan(x), np.isnan(ref)):
        return float("inf")
    f = np.isfinite(ref)
    if not f.any():
        return 0.0
    den = float(np.max(np.abs(ref[f])))
    return float(np.max(np.abs(x[f] - ref[f]))) / max(den, 1e-300)


def identity_vs_placebo(S, A):
    """Base-arm half slopes against placebo.analyse_units on the same sample: scaled max gap
    and whether the 0.12.0 groups are the same."""
    if not np.array_equal(np.asarray(A["T"]["units"]), np.asarray(S["uref"])):
        return float("inf"), False
    gap = 0.0
    for w in WINDOWS:
        for lab, i in (("1", 0), ("2", 1)):
            gap = max(gap, scaled_gap(S["arms"][w]["base"]["b"][i], A["hs"][w][lab]["b"]))
    return gap, bool(np.array_equal(np.asarray(A["ident30"]), np.asarray(S["ident"])))


def base_groups(S):
    """Base-arm group means on each window's own base set (as placebo.py reports them)."""
    out = {}
    for w in WINDOWS:
        b1, b2 = S["arms"][w]["base"]["b"]
        ok = S["arms"][w]["base"]["ok"]
        out[w] = {"n_ok": int(ok.sum())}
        for gname, m in (("all", ok), ("ident", ok & S["ident"]), ("nonident", ok & ~S["ident"])):
            out[w][gname] = (gmean(b1, m), gmean(b2, m))
    return out


def vs_published(bg, pub):
    rel, n_match = {}, True
    for w in WINDOWS:
        n_match = n_match and bg[w]["n_ok"] == pub[w]["n_ok"]
        for gname in GROUPS:
            for i, h in enumerate(HALF_OF[w]):
                got = bg[w][gname][i]
                rel["%s_%s" % (h, gname)] = ED.rel(got, pub[w][gname][i]) if got is not None else float("inf")
    return rel, bool(n_match)


def checks(S, A, pub, sm, paths):
    gap, same = identity_vs_placebo(S, A)
    rel, n_match = vs_published(base_groups(S), pub)
    mp = paths["mean"]
    vals = [v for arm in ARMS for g in GROUPS for v in mp[arm][g]] + list(sm["curv_halves"])
    finite = all(v is not None and math.isfinite(v) for v in vals)
    dneg = bool(finite and all(v < 0 for arm in ARMS for v in mp[arm]["all"])
                and all(mp[arm]["ident"][h] < 0 for arm in ARMS for h in (1, 2)))
    return {"base_vs_placebo_max": gap, "ident_same": same, "vs_published_0130_rel": rel,
            "vs_published_max_rel": max(rel.values()), "n_ok_match": n_match,
            "min_group_n": int(min(sm["group_n"][w][g] for w in WINDOWS for g in GROUPS)),
            "finite": bool(finite), "denominators_negative": dneg}


# ------------------------------------------------------------------ bootstrap
def bootstrap(blocks, bal, B=BOOT_B, seed=BOOT_SEED):
    """County (cluster) bootstrap of the whole analysis; the balanced set stays fixed and
    every arm is re-run on each draw (paired differences)."""
    keys = sorted(blocks)
    rng = random.Random(seed)
    draws, failed = [], 0
    for _ in range(B):
        units = [blocks[keys[rng.randrange(len(keys))]] for _k in keys]
        try:
            sm, _paths = summarise(analyse_shape(units, bal))
        except (ValueError, ZeroDivisionError, FloatingPointError, np.linalg.LinAlgError):
            failed += 1
            continue
        draws.append(sm)
    out = {"B": B, "seed": seed, "draws_ok": len(draws), "failed": failed, "p05_p95": {},
           "share_holds": {}}
    for key in BOOT_KEYS:
        xs = [d[key] for d in draws if d[key] is not None and math.isfinite(d[key])]
        out["p05_p95"][key] = [ED.pct(xs, 0.05), ED.pct(xs, 0.95)]
    if draws:
        hs = [holds(d) for d in draws]
        out["share_holds"] = {k: sum(1 for h in hs if h[k]) / len(hs) for k in ("SP1", "SP2", "SP3", "SP4")}
    return out


# ------------------------------------------------------------------ grading
def grade(res):
    g = {}
    gates = True
    for crop in ("soy", "corn"):
        ck = res[crop]["checks"]
        g["G1_reproduces_0130_" + crop] = bool(
            ck["base_vs_placebo_max"] <= ID_TOL and ck["ident_same"]
            and ck["vs_published_max_rel"] <= PUB_TOL and ck["n_ok_match"])
        g["G2_group_sizes_" + crop] = bool(ck["min_group_n"] >= MIN_GROUP and ck["finite"])
        g["G4_loss_denominators_" + crop] = bool(ck["denominators_negative"])
        gates = gates and g["G1_reproduces_0130_" + crop] and g["G2_group_sizes_" + crop] \
            and g["G4_loss_denominators_" + crop]
    s, c = res["soy"]["summary"], res["corn"]["summary"]
    g["G3_soy_zigzag_present"] = _lt(0.0, s["Z_base"])
    g["gates_passed"] = bool(gates and g["G3_soy_zigzag_present"])
    hs = holds(s)
    g["SP1_soy_Z_base_Z_drop"] = [s["Z_base"], s["Z_drop"]]
    g["SP1_holds_drop_shrinks_zigzag_soy"] = hs["SP1"]
    g["SP2_soy_Z_base_Z_quad"] = [s["Z_base"], s["Z_quad"]]
    g["SP2_holds_common_point_shrinks_zigzag_soy"] = hs["SP2"]
    g["SP3_soy_S_drop_S_quad"] = [s["S_drop"], s["S_quad"]]
    g["SP3_holds_ident_spike_survives_soy"] = hs["SP3"]
    g["SP4_soy_curv_mean"] = s["curv_mean"]
    g["SP4_holds_curvature_positive_soy"] = hs["SP4"]
    g["SP5_corn_curv_mean"] = c["curv_mean"]
    g["SP5_holds_curvature_positive_corn"] = _lt(0.0, c["curv_mean"])
    g["predictions_held"] = sum(1 for k in PRED_KEYS if g[k])
    g["reading"] = reading(res["soy"].get("bootstrap")) if g["gates_passed"] else "gates failed: no reading"
    g["corn_reading_reported"] = reading(res["corn"].get("bootstrap"))
    return g


# ------------------------------------------------------------------ descriptives and output
def hottest_years(d, uref, n_top=N_TOP, kdd=ED.KDD):
    """The n_top years with the highest sample-mean raw KDD in each half (descriptive)."""
    m = np.isin(d["unit"], np.asarray(uref))
    yrs, k = d["year"][m], d["W"][m, kdd]
    out = {}
    for w in WINDOWS:
        y0, split, y1 = PL.SPANS[w]
        for (a, z), h in zip(((y0, split), (split + 1, y1)), HALF_OF[w]):
            means = []
            for yr in range(int(a), int(z) + 1):
                sel = yrs == yr
                if np.any(sel):
                    means.append((float(k[sel].mean()), yr))
            means.sort(key=lambda t: (-t[0], t[1]))
            out[h] = [{"year": yr, "mean_kdd": v} for v, yr in means[:n_top]]
    return out


def dropped_counts(years, span, top=6):
    y0, split, y1 = span
    out = []
    for a, z in ((y0, split), (split + 1, y1)):
        sel = years[(years >= a) & (years <= z)]
        u, c = np.unique(sel, return_counts=True)
        order = np.argsort(-c, kind="stable")
        out.append([[int(u[i]), int(c[i])] for i in order[:top]])
    return out


def write_counties(path, S, units):
    with open(path, "w", newline="") as fh:
        wr = csv.writer(fh)
        head = ["fips", "state", "ident_both", "kref_kdd"]
        for w in WINDOWS:
            h1, h2 = HALF_OF[w]
            for arm in ARMS:
                head += ["%s_%s" % (arm, h1), "%s_%s" % (arm, h2)]
            head += ["curv_%s" % h1, "curv_%s" % h2, "common_%s" % w]
        wr.writerow(head)
        for i, u in enumerate(S["uref"]):
            blk = units[int(u)]
            row = [blk["fips"], WD.STATE_ABBR.get(blk["state"], blk["state"]), int(S["ident"][i]),
                   float(S["kref"][i])]
            for w in WINDOWS:
                for arm in ARMS:
                    b1, b2 = S["arms"][w][arm]["b"]
                    row += [float(b1[i]), float(b2[i])]
                c1, c2 = S["arms"][w]["quad"]["curv"]
                row += [float(c1[i]), float(c2[i]), int(S["common"][w][i])]
            wr.writerow(row)


def run_crop(rows, crop, M, R, X, boot=BOOT_B, out_dir=None):
    b = ED.B_CROP[crop]
    _ref_A, _ref_B, bal = ED.anchors(rows, b, M, R, X)
    blocks = ED.county_blocks(rows, b)
    units = [blocks[f] for f in sorted(blocks)]
    S = analyse_shape(units, bal)
    sm, paths = summarise(S)
    A = PL.analyse_units(units, bal, check_full=False)
    ck = checks(S, A, PUBLISHED_0130[crop], sm, paths)
    out = {"threshold_C": b, "counties_in_blocks": len(blocks), "balanced_counties": len(bal),
           "checks": ck, "summary": sm, "paths": paths,
           "arms_info": {w: {a: {"rows": S["arms"][w][a]["rows"], "units_kept": S["arms"][w][a]["units_kept"]}
                             for a in ARMS} for w in WINDOWS},
           "dropped_year_counts": {w: dict(zip(HALF_OF[w], dropped_counts(S["arms"][w]["drop"]["dropped_years"],
                                                                         PL.SPANS[w]))) for w in WINDOWS},
           "hottest_years": hottest_years(S["d"], S["uref"]),
           "kref": {"median": float(np.median(S["kref"])), "min": float(np.min(S["kref"])),
                    "max": float(np.max(S["kref"]))}}
    log(crop, "Z base %s drop %s quad %s" % (sm["Z_base"], sm["Z_drop"], sm["Z_quad"]),
        "S", sm["S_base"], sm["S_drop"], sm["S_quad"], "curv", sm["curv_mean"],
        "gap", ck["base_vs_placebo_max"], "pub", ck["vs_published_max_rel"])
    if out_dir:
        path = os.path.join(out_dir, "shape_counties_%s.csv" % crop)
        write_counties(path, S, units)
        out["county_file"] = os.path.basename(path)
    if boot > 0:
        out["bootstrap"] = bootstrap(blocks, bal, boot)
        log(crop, "bootstrap ok", out["bootstrap"]["draws_ok"], "of", boot,
            "dZ_drop", out["bootstrap"]["p05_p95"]["dZ_drop"], "dZ_quad", out["bootstrap"]["p05_p95"]["dZ_quad"])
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
    res = {"version": VERSION, "prereg_marker": PREREG_MARKER, "placebo_version": PL.VERSION,
           "idsplit_version": ID.VERSION, "wdecomp_version": WD.VERSION, "estdep_version": ED.VERSION,
           "census": census, "nass_source": nass_source, "spans": PL.SPANS, "thresholds": ED.B_CROP,
           "n_top": N_TOP, "qscale": QSCALE, "boot": a.boot}
    for crop in ("soy", "corn"):
        res[crop] = run_crop(rows[crop], crop, M, R, X, a.boot, a.out_dir)
    res["grades"] = grade(res)
    with open(os.path.join(a.out_dir, "shape_results.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    log("grades:", json.dumps(res["grades"], indent=1, default=float))
    return 0


if __name__ == "__main__":
    sys.exit(main())
