# idsplit.py - step 0.12.0: is the light-weight counties' fall in soybeans' heat
# sensitivity adaptation, or does it track a fall in the heat variation that
# identifies their slopes? (MV2, Munim, Inc.)
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
#
# Pre-registered in PREREG-IDSPLIT.md (marker corn-heat-tolerance-0.12.0-idsplit-prereg),
# written on 2026-12-08 before any value of this step was computed.
#
# Step 0.11.0 (wdecomp.py) found that soybeans' county-mean ratio R_M = 0.900 (a fall in
# loss per hot degree day from 1960-1989 to 1990-2019) appears only when each county gets
# its own nuisance coefficients AND an equal vote; the quarter of counties with the most
# pooled weight rose (R 1.574) and the rest fell (R 0.771). This step asks whether the
# fall in the light counties is tied to the heat variation that identifies each county's
# own slope. For every county and window it computes the county's own residual KDD
# variation (KDD residualised on the county's other weather columns after county
# demeaning), its change between windows rho_i = log(sd_L^2 / sd_E^2), and the precision
# of its own slope. Under classical measurement error in KDD, or a convex response, a
# county whose heat variation fell shows a smaller slope for that reason alone; grouping
# by a function of the regressors does not bias a group's mean OLS slope otherwise.
# Gates, predictions IP1-IP5 and the reading rule are in PREREG-IDSPLIT.md and applied
# mechanically by grade().
#
# wdecomp.py (pinned at the v0.17.0 commit) and estdep.py (pinned at v0.16.0) are fetched
# by fetch_deps_id.py and supply the data pipeline, sample and the 0.11.0 decomposition.

import argparse
import csv
import json
import math
import os
import random
import sys

import numpy as np

import estdep as ED
import wdecomp as WD

VERSION = "0.12.0"
PREREG_MARKER = "corn-heat-tolerance-0.12.0-idsplit-prereg"
BOOT_B = 200
BOOT_SEED = 20261208
ID_TOL = 1e-9          # gate G1: own slopes identical to wdecomp's; equal-weight R equal to cell 7
FWL_TOL = 1e-6         # gate G1: Frisch-Waugh-Lovell slope equal to the multiple-regression slope
# Published 0.11.0 values (docs/results/wdecomp_results.json, v0.18.0), reported only.
PUBLISHED_0110 = {"soy": {"R_P": 1.3728011650170797, "R_M": 0.900053291411811},
                  "corn": {"R_P": 1.0554184262592246, "R_M": 0.9593572013599662}}
PRED_KEYS = ("IP1_holds_heat_variation_tertiles_soy", "IP2_holds_ident_above_nonident_soy",
             "IP3_holds_ident_rise_soy", "IP4_holds_precision_rise_soy",
             "IP5_holds_heat_variation_tertiles_corn")
STAT_KEYS = ("n", "b", "b_fwl", "S", "s2")


def log(*a):
    import time
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ------------------------------------------------------------------ per-county terms
def unit_stats(W, y, units, kdd=ED.KDD):
    """Per unit in one window (positions follow np.unique(units)): rows n, own KDD slope b
    (unit-demeaned multiple regression, exactly as wdecomp.own_slopes), the same slope by
    Frisch-Waugh-Lovell b_fwl, the own residual KDD sum of squares S (KDD residualised on the
    unit's other weather columns after unit demeaning) and the residual variance s2 of the
    unit's own regression (n - k - 1 degrees of freedom). NaN where wdecomp skips a unit."""
    g, ng = ED.codes(units)
    k = W.shape[1]
    order = np.argsort(g, kind="stable")
    gs = g[order]
    starts = np.flatnonzero(np.r_[True, gs[1:] != gs[:-1]])
    ends = np.r_[starts[1:], len(gs)]
    out = {key: np.full(ng, np.nan) for key in STAT_KEYS}
    for a, z in zip(starts, ends):
        rr = order[a:z]
        u = gs[a]
        out["n"][u] = len(rr)
        if len(rr) < k + 2:
            continue
        Xg = W[rr] - W[rr].mean(axis=0)
        yg = y[rr] - y[rr].mean()
        beta, _r, rank, _sv = np.linalg.lstsq(Xg, yg, rcond=None)
        if rank < k:
            continue
        res = yg - Xg @ beta
        x = Xg[:, kdd]
        Z = np.delete(Xg, kdd, axis=1)
        if Z.shape[1] > 0:
            xt = x - Z @ np.linalg.lstsq(Z, x, rcond=None)[0]
        else:
            xt = x
        S = float(xt @ xt)
        out["b"][u] = float(beta[kdd])
        out["S"][u] = S
        out["b_fwl"][u] = (float(xt @ yg) / S) if S > 0 else float("nan")
        out["s2"][u] = float(res @ res) / (len(rr) - k - 1)
    out["units"] = np.unique(units)
    return out


def county_table(p, T):
    """Per-county terms in both windows, aligned with wdecomp.terms' county order."""
    tab = {"units": T["units"]}
    for e, lab in ((0, "E"), (1, "L")):
        idx = np.flatnonzero(p["era"] == e)
        st = unit_stats(p["W"][idx], p["y"][idx], p["unit"][idx])
        pos = np.searchsorted(st["units"], T["units"])
        if np.any(pos >= len(st["units"])) or np.any(st["units"][np.minimum(pos, len(st["units"]) - 1)] != T["units"]):
            raise ValueError("a county of terms() is missing in window %s" % lab)
        tab[lab] = {key: st[key][pos] for key in STAT_KEYS}
        tab[lab]["sd"] = np.sqrt(tab[lab]["S"] / tab[lab]["n"])
        tab[lab]["prec"] = tab[lab]["S"] / tab[lab]["s2"]
    tab["rho"] = np.log(tab["L"]["sd"] ** 2 / tab["E"]["sd"] ** 2)
    return tab


# ------------------------------------------------------------------ group ratios
def ratio(bE, bL, m):
    """Ratio of a group's mean own slopes, late over early."""
    n = int(np.sum(m))
    if n == 0:
        return {"n": 0, "bE": None, "bL": None, "R": None}
    e, l = float(bE[m].mean()), float(bL[m].mean())
    return {"n": n, "bE": e, "bL": l, "R": (l / e) if e != 0 else None}


def tertiles(rho):
    """0 = the third with the most negative rho (heat variation fell most), 2 = the top third.
    Sizes n//3, 2n//3 - n//3, n - 2n//3; ties keep the input order."""
    n = len(rho)
    order = np.argsort(rho, kind="stable")
    lab = np.zeros(n, dtype=int)
    lab[order[n // 3: 2 * n // 3]] = 1
    lab[order[2 * n // 3:]] = 2
    return lab


def analyse(tab, top=None):
    bE, bL, rho = tab["E"]["b"], tab["L"]["b"], tab["rho"]
    n = len(bE)
    ter = tertiles(rho)
    medE, medL = float(np.median(tab["E"]["sd"])), float(np.median(tab["L"]["sd"]))
    ident = (tab["E"]["sd"] > medE) & (tab["L"]["sd"] > medL)
    pE = tab["E"]["prec"] / tab["E"]["prec"].sum()
    pL = tab["L"]["prec"] / tab["L"]["prec"].sum()
    v = 0.5 * (pE + pL)
    fE, fL = float(v @ bE), float(v @ bL)
    wE, wL = float(pE @ bE), float(pL @ bL)
    terts = []
    for t in range(3):
        m = ter == t
        r = ratio(bE, bL, m)
        r["rho_min"] = float(rho[m].min()) if m.any() else None
        r["rho_max"] = float(rho[m].max()) if m.any() else None
        terts.append(r)
    out = {"n": n, "all": ratio(bE, bL, np.ones(n, dtype=bool)), "tertiles": terts,
           "ident": ratio(bE, bL, ident), "nonident": ratio(bE, bL, ~ident),
           "median_sd": {"E": medE, "L": medL},
           "prec_fixed": {"bE": fE, "bL": fL, "R": (fL / fE) if fE != 0 else None},
           "prec_window": {"bE": wE, "bL": wL, "R": (wL / wE) if wE != 0 else None},
           "rho": {"median": float(np.median(rho)), "share_negative": float(np.mean(rho < 0)),
                   "p25_p75": [float(np.percentile(rho, 25)), float(np.percentile(rho, 75))]}}
    out["R_prec_fixed"] = out["prec_fixed"]["R"]
    dens = [g["bE"] for g in terts] + [out["ident"]["bE"], out["nonident"]["bE"], out["all"]["bE"], fE]
    out["denominators_negative"] = all(d is not None and d < 0 for d in dens)
    if top is not None:
        out["link_0110"] = {"top_n": int(top.sum()),
                            "top_share_ident": float(ident[top].mean()) if top.any() else None,
                            "rest_share_ident": float(ident[~top].mean()) if (~top).any() else None,
                            "top_median_rho": float(np.median(rho[top])) if top.any() else None,
                            "rest_median_rho": float(np.median(rho[~top])) if (~top).any() else None}
    return out, ter, ident


def reading(a):
    """Pre-registered reading rule (PREREG-IDSPLIT.md), applied mechanically."""
    t1, t3, ri = a["tertiles"][0]["R"], a["tertiles"][2]["R"], a["ident"]["R"]
    ip1 = t1 is not None and t3 is not None and t1 < t3
    ip3 = ri is not None and ri > 1
    if ip1 and ip3:
        return "variance-linked"
    if not ip1 and not ip3:
        return "adaptation-compatible"
    return "mixed"


# ------------------------------------------------------------------ checks and bootstrap
def checks(T, tab, dec, a):
    def scaled(x, ref):
        den = float(np.max(np.abs(ref)))
        return float(np.max(np.abs(x - ref))) / max(den, 1e-300)
    own = max(scaled(tab[lab]["b"], T[lab]["b"]) for lab in ("E", "L"))
    fwl = max(scaled(tab[lab]["b_fwl"], tab[lab]["b"]) for lab in ("E", "L"))
    finite = all(bool(np.all(np.isfinite(tab[lab][key])) and np.all(tab[lab][key] > 0))
                 for lab in ("E", "L") for key in ("S", "s2"))
    r_all = a["all"]["R"]
    return {"own_vs_wdecomp_max": own if math.isfinite(own) else float("inf"),
            "fwl_max": fwl if math.isfinite(fwl) else float("inf"),
            "R_all_vs_cell7_rel": ED.rel(r_all, dec["R_M"]) if r_all is not None else float("inf"),
            "dropped": int(T["dropped"]), "skipped": int(T["E"]["skipped"] + T["L"]["skipped"]),
            "finite": finite, "R_P": dec["R_P"], "R_M": dec["R_M"]}


def draw_summary(a):
    t = [g["R"] for g in a["tertiles"]]
    return {"R_T1": t[0], "R_T2": t[1], "R_T3": t[2],
            "T3_minus_T1": (t[2] - t[0]) if None not in (t[0], t[2]) else None,
            "R_ident": a["ident"]["R"], "R_nonident": a["nonident"]["R"],
            "ident_minus_nonident": (a["ident"]["R"] - a["nonident"]["R"])
            if None not in (a["ident"]["R"], a["nonident"]["R"]) else None,
            "R_prec_fixed": a["R_prec_fixed"], "R_all": a["all"]["R"], "reading": reading(a)}


def bootstrap(blocks, bal, B=BOOT_B, seed=BOOT_SEED):
    """County (cluster) bootstrap of the whole analysis; the balanced set stays fixed."""
    keys = sorted(blocks)
    rng = random.Random(seed)
    draws, failed = [], 0
    for _ in range(B):
        units = [blocks[keys[rng.randrange(len(keys))]] for _k in keys]
        try:
            p, _d = WD.prep_sample(units, bal)
            T = WD.terms(p)
            a, _t, _i = analyse(county_table(p, T))
        except (ValueError, ZeroDivisionError, FloatingPointError, np.linalg.LinAlgError):
            failed += 1
            continue
        draws.append(draw_summary(a))
    out = {"B": B, "seed": seed, "draws_ok": len(draws), "failed": failed, "p05_p95": {},
           "reading_counts": {}, "share_holds": {}}
    for key in ("R_T1", "R_T2", "R_T3", "T3_minus_T1", "R_ident", "R_nonident",
                "ident_minus_nonident", "R_prec_fixed", "R_all"):
        xs = [d[key] for d in draws if d[key] is not None and math.isfinite(d[key])]
        out["p05_p95"][key] = [ED.pct(xs, 0.05), ED.pct(xs, 0.95)]
    for d in draws:
        out["reading_counts"][d["reading"]] = out["reading_counts"].get(d["reading"], 0) + 1
    if draws:
        out["share_holds"] = {
            "T1_below_T3": sum(1 for d in draws if d["T3_minus_T1"] is not None and d["T3_minus_T1"] > 0) / len(draws),
            "ident_above_nonident": sum(1 for d in draws if d["ident_minus_nonident"] is not None
                                        and d["ident_minus_nonident"] > 0) / len(draws),
            "ident_rise": sum(1 for d in draws if d["R_ident"] is not None and d["R_ident"] > 1) / len(draws),
            "prec_rise": sum(1 for d in draws if d["R_prec_fixed"] is not None and d["R_prec_fixed"] > 1) / len(draws)}
    return out


# ------------------------------------------------------------------ grading
def _lt(a, b):
    return bool(a is not None and b is not None and a < b)


def grade(res):
    g = {}
    gates = True
    for crop in ("soy", "corn"):
        ck, a = res[crop]["checks"], res[crop]["analysis"]
        g["G1_identities_" + crop] = (ck["own_vs_wdecomp_max"] <= ID_TOL and ck["fwl_max"] <= FWL_TOL
                                      and ck["R_all_vs_cell7_rel"] <= ID_TOL)
        g["G2_same_counties_" + crop] = ck["dropped"] == 0 and ck["skipped"] == 0 and bool(ck["finite"])
        g["G4_loss_denominators_" + crop] = bool(a["denominators_negative"])
        gates = gates and g["G1_identities_" + crop] and g["G2_same_counties_" + crop] \
            and g["G4_loss_denominators_" + crop]
    ck = res["soy"]["checks"]
    g["G3_soy_conflict_present"] = ck["R_P"] > 1 and ck["R_M"] < 1
    g["gates_passed"] = bool(gates and g["G3_soy_conflict_present"])
    s, c = res["soy"]["analysis"], res["corn"]["analysis"]
    g["IP1_soy_R_T1_T3"] = [s["tertiles"][0]["R"], s["tertiles"][2]["R"]]
    g["IP1_holds_heat_variation_tertiles_soy"] = _lt(s["tertiles"][0]["R"], s["tertiles"][2]["R"])
    g["IP2_soy_R_ident_nonident"] = [s["ident"]["R"], s["nonident"]["R"]]
    g["IP2_holds_ident_above_nonident_soy"] = _lt(s["nonident"]["R"], s["ident"]["R"])
    g["IP3_holds_ident_rise_soy"] = _lt(1.0, s["ident"]["R"])
    g["IP4_soy_R_prec_fixed"] = s["R_prec_fixed"]
    g["IP4_holds_precision_rise_soy"] = _lt(1.0, s["R_prec_fixed"])
    g["IP5_corn_R_T1_T3"] = [c["tertiles"][0]["R"], c["tertiles"][2]["R"]]
    g["IP5_holds_heat_variation_tertiles_corn"] = _lt(c["tertiles"][0]["R"], c["tertiles"][2]["R"])
    g["predictions_held"] = sum(1 for k in PRED_KEYS if g[k])
    g["reading"] = reading(s) if g["gates_passed"] else "gates failed: no reading"
    g["corn_reading_reported"] = reading(c)
    return g


# ------------------------------------------------------------------ pipeline
def run_crop(rows, crop, M, R, X, boot=BOOT_B, out_dir=None):
    b = ED.B_CROP[crop]
    _ref_A, _ref_B, bal = ED.anchors(rows, b, M, R, X)
    blocks = ED.county_blocks(rows, b)
    units = [blocks[f] for f in sorted(blocks)]
    p, _d = WD.prep_sample(units, bal)
    T = WD.terms(p)
    dec, _wbar, top = WD.decompose(T)
    tab = county_table(p, T)
    a, ter, ident = analyse(tab, top)
    ck = checks(T, tab, dec, a)
    pub = PUBLISHED_0110[crop]
    out = {"threshold_C": b, "counties_in_blocks": len(blocks), "balanced_counties": len(bal),
           "checks": ck, "analysis": a,
           "vs_published_0110": {"R_P_rel": ED.rel(dec["R_P"], pub["R_P"]),
                                 "R_M_rel": ED.rel(dec["R_M"], pub["R_M"])}}
    log(crop, "R_P %.4f R_M %.4f" % (dec["R_P"], dec["R_M"]),
        "tertiles", [g["R"] for g in a["tertiles"]], "ident", a["ident"]["R"],
        "nonident", a["nonident"]["R"], "prec", a["R_prec_fixed"], "reading", reading(a))
    if out_dir:
        path = os.path.join(out_dir, "idsplit_counties_%s.csv" % crop)
        with open(path, "w", newline="") as fh:
            wr = csv.writer(fh)
            wr.writerow(["fips", "state", "n_E", "n_L", "b_own_E", "b_own_L", "sd_resid_kdd_E",
                         "sd_resid_kdd_L", "rho", "tertile", "ident", "prec_E", "prec_L", "top_0110"])
            for i, u in enumerate(T["units"]):
                blk = units[int(u)]
                wr.writerow([blk["fips"], WD.STATE_ABBR.get(blk["state"], blk["state"]),
                             int(tab["E"]["n"][i]), int(tab["L"]["n"][i]), tab["E"]["b"][i], tab["L"]["b"][i],
                             tab["E"]["sd"][i], tab["L"]["sd"][i], tab["rho"][i], int(ter[i]) + 1,
                             int(ident[i]), tab["E"]["prec"][i], tab["L"]["prec"][i], int(top[i])])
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
    res = {"version": VERSION, "prereg_marker": PREREG_MARKER, "wdecomp_version": WD.VERSION,
           "estdep_version": ED.VERSION, "census": census, "nass_source": nass_source,
           "windows": ED.PAIR, "thresholds": ED.B_CROP, "boot": a.boot}
    for crop in ("soy", "corn"):
        res[crop] = run_crop(rows[crop], crop, M, R, X, a.boot, a.out_dir)
    res["grades"] = grade(res)
    with open(os.path.join(a.out_dir, "idsplit_results.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    log("grades:", json.dumps(res["grades"], indent=1, default=float))
    return 0


if __name__ == "__main__":
    sys.exit(main())
