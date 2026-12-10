# placebo.py - step 0.13.0: is the convergence between well- and poorly identified
# counties a change between the 1960s and the 2000s, or does it appear inside any
# 30-year window? (MV2, Munim, Inc.)
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
#
# Pre-registered in PREREG-PLACEBO.md (marker corn-heat-tolerance-0.13.0-placebo-prereg),
# written on 2026-12-09 before any value of this step was computed.
#
# Step 0.12.0 (idsplit.py) found that soybean counties whose own heat (KDD) slope is well
# identified in both windows (residual KDD sd above the median in 1960-1989 AND 1990-2019)
# show a RISE in loss per hot degree day (R_ident = 1.401) while the rest show a FALL
# (R_nonident = 0.660): the two groups converged (0.54% -> 0.75% and 0.98% -> 0.65% per
# degree day). It also found, against its prediction, that counties whose identifying heat
# variation fell most show the highest R (tertiles 1.070 / 0.854 / 0.748).
#
# This step asks whether those two patterns are a change between the two 30-year windows,
# or something that any comparison of two sub-periods produces. Each window is split into
# two 15-year halves (1960-1974 vs 1975-1989; 1990-2004 vs 2005-2019), each half gets the
# same specification (county-by-half effects and state-by-half quadratic trends partialled
# out, then each county's own multiple-regression KDD slope), and the group ratios of
# step 0.12.0 are recomputed between the halves. Group membership for a placebo comes from
# the OTHER window's 30-year heat variation, so it is built from years disjoint from the
# slopes it sorts. Gates, predictions PP1-PP5 and the reading rule are in PREREG-PLACEBO.md
# and applied mechanically by grade().
#
# idsplit.py (pinned at the v0.19.0 commit), wdecomp.py (v0.17.0) and estdep.py with its
# modules (v0.16.0) are fetched by fetch_deps_pl.py and supply the data pipeline, the
# sample, the 30-year terms and the 0.12.0 statistics.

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
import wdecomp as WD

VERSION = "0.13.0"
PREREG_MARKER = "corn-heat-tolerance-0.13.0-placebo-prereg"
BOOT_B = 200
BOOT_SEED = 20261209
ID_TOL = 1e-9          # G1: own slopes identical to wdecomp's; full-span rebuild identical to prep_sample
PUB_TOL = 1e-6         # G1: 30-year group ratios equal the published 0.12.0 values (relative)
MIN_GROUP = 100        # G2: counties with slopes in both halves, per placebo group
MIN_ROWS = 6           # k + 2 rows per half (k = 4 weather columns), estdep's own-slope rule
SPANS = {"E": (1960, 1974, 1989), "L": (1990, 2004, 2019),
         "bridge": (1975, 1989, 2004), "full": (1960, 1989, 2019)}
# Published 0.12.0 values (docs/results/idsplit_results.json, v0.20.0): gate G1.
PUBLISHED_0120 = {
    "soy": {"all": 0.900053291411811, "ident": 1.4013319405758025, "nonident": 0.6595193435857171,
            "T1": 1.070121865649088, "T3": 0.7484146614383297},
    "corn": {"all": 0.9593572013599662, "ident": 1.1149802533713917, "nonident": 0.8584368456070821,
             "T1": 1.1099404702964648, "T3": 0.8426354395355199}}
PRED_KEYS = ("PP1_holds_placebo_contrasts_smaller_soy", "PP2_holds_pattern_at_most_one_window_soy",
             "PP3_holds_tertile_reversal_within_windows_soy",
             "PP4_holds_single_window_classification_soy",
             "PP5_holds_pattern_at_most_one_window_corn")
NUM_KEYS = ("C30", "C30_E_only", "C30_L_only", "C_E", "C_L", "C_bridge", "D30", "D_E", "D_L",
            "R_all_E", "R_all_L", "R_ident_E", "R_nonident_E", "R_ident_L", "R_nonident_L",
            "R_ident_bridge", "R_nonident_bridge")


def log(*a):
    import time
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def _diff(a, b):
    return (a - b) if (a is not None and b is not None) else None


def _lt(a, b):
    return bool(a is not None and b is not None and a < b)


# ------------------------------------------------------------------ half windows
def pair_window(d, span, units_ref, min_rows=MIN_ROWS):
    """Rows of an assembled sample (estdep.assemble output) inside years y0..y1, with era 0
    for years <= split and 1 after, restricted to counties with at least min_rows rows in
    each half, detrended exactly as the 30-year windows (county-by-era effects and
    state-by-era quadratic trends partialled out: estdep.prep 'sq'). Returns the prepared
    sample and the per-county half statistics aligned to units_ref."""
    y0, split, y1 = span
    m = (d["year"] >= y0) & (d["year"] <= y1)
    if not m.any():
        raise ValueError("no rows in span %s" % (span,))
    unit, year = d["unit"][m], d["year"][m]
    g, ng = ED.codes(unit)
    first = (year <= split).astype(float)
    n1 = np.bincount(g, weights=first, minlength=ng)
    n2 = np.bincount(g, weights=1.0 - first, minlength=ng)
    keep_unit = (n1 >= min_rows) & (n2 >= min_rows)
    keep = keep_unit[g]
    if not keep.any():
        raise ValueError("no county has %d rows in both halves of %s" % (min_rows, span))
    sub = {key: d[key][m][keep] for key in ("unit", "state", "year", "y", "W")}
    sub["era"] = (sub["year"] > split).astype(np.int64)
    p = ED.prep(sub, "sq")
    hs = half_stats(p, units_ref)
    hs["span"] = [int(y0), int(split), int(y1)]
    hs["rows"] = int(keep.sum())
    hs["units_in_span"] = int(ng)
    hs["units_kept"] = int(keep_unit.sum())
    return p, hs


def half_stats(p, units_ref):
    """Per county (aligned to units_ref, NaN where absent or skipped) in each half: own KDD
    slope b, FWL slope, own residual KDD sum of squares S, residual variance s2, rows n and
    sd = sqrt(S / n), exactly as idsplit.unit_stats computes them for a 30-year window."""
    out = {}
    units_ref = np.asarray(units_ref)
    for e, lab in ((0, "1"), (1, "2")):
        idx = np.flatnonzero(p["era"] == e)
        st = ID.unit_stats(p["W"][idx], p["y"][idx], p["unit"][idx])
        pos = np.searchsorted(st["units"], units_ref)
        pos_c = np.minimum(pos, len(st["units"]) - 1)
        present = (pos < len(st["units"])) & (st["units"][pos_c] == units_ref)
        half = {}
        for key in ID.STAT_KEYS:
            v = np.full(len(units_ref), np.nan)
            v[present] = st[key][pos_c[present]]
            half[key] = v
        with np.errstate(invalid="ignore", divide="ignore"):
            half["sd"] = np.sqrt(half["S"] / half["n"])
        out[lab] = half
    out["ok"] = np.isfinite(out["1"]["b"]) & np.isfinite(out["2"]["b"])
    with np.errstate(invalid="ignore", divide="ignore"):
        out["rho"] = np.log(out["2"]["sd"] ** 2 / out["1"]["sd"] ** 2)
    return out


# ------------------------------------------------------------------ group ratios
def group_pair(b1, b2, m_id, m_non):
    """Ratios of mean own slopes (second over first) for two groups, their contrast and
    whether the 0.12.0 pattern (identifiable rises, the rest falls) holds."""
    ri, rn = ID.ratio(b1, b2, m_id), ID.ratio(b1, b2, m_non)
    return {"ident": ri, "nonident": rn, "contrast": _diff(ri["R"], rn["R"]),
            "pattern": bool(ri["R"] is not None and rn["R"] is not None and ri["R"] > 1 > rn["R"])}


def span_analysis(hs, ident_other, ident_both):
    """Placebo statistics of one span: keys bE/bL of each ratio are the FIRST and SECOND
    half. ident_other sorts counties by the other window's heat variation (the graded
    grouping); ident_both is 0.12.0's two-window grouping (reported)."""
    ok = hs["ok"]
    b1, b2, rho = hs["1"]["b"], hs["2"]["b"], hs["rho"]
    ter = np.full(len(ok), -1, dtype=int)
    io = np.flatnonzero(ok)
    if len(io) >= 3:
        ter[io] = ID.tertiles(rho[io])
    out = {"span": hs["span"], "rows": hs["rows"], "units_in_span": hs["units_in_span"],
           "units_kept": hs["units_kept"], "n_ref": int(len(ok)), "n_ok": int(ok.sum()),
           "all": ID.ratio(b1, b2, ok)}
    out.update(group_pair(b1, b2, ok & ident_other, ok & ~ident_other))
    out["both_windows_classification"] = group_pair(b1, b2, ok & ident_both, ok & ~ident_both)
    terts = []
    for t in range(3):
        m = ter == t
        r = ID.ratio(b1, b2, m)
        r["rho_min"] = float(rho[m].min()) if m.any() else None
        r["rho_max"] = float(rho[m].max()) if m.any() else None
        terts.append(r)
    out["tertiles"] = terts
    out["tertile_contrast"] = _diff(terts[2]["R"], terts[0]["R"])
    out["rho"] = {"median": float(np.median(rho[ok])) if ok.any() else None,
                  "share_negative": float(np.mean(rho[ok] < 0)) if ok.any() else None}
    dens = [out["all"]["bE"], out["ident"]["bE"], out["nonident"]["bE"], terts[0]["bE"], terts[2]["bE"]]
    out["denominators_negative"] = all(x is not None and x < 0 for x in dens)
    out["min_group_n"] = int(min(out["ident"]["n"], out["nonident"]["n"], terts[0]["n"], terts[2]["n"]))
    out["finite"] = bool(all(np.all(np.isfinite(hs[lab][key][ok]) & (hs[lab][key][ok] > 0))
                             for lab in ("1", "2") for key in ("S", "s2")))
    return out


# ------------------------------------------------------------------ whole analysis
def analyse_units(units, bal, check_full=True):
    """The 30-year analysis of 0.12.0 (same code), the single-window classifications, the
    two placebo windows, the bridge (1975-1989 vs 1990-2004, reported) and, if asked, the
    identity check that pair_window on the full span rebuilds prep_sample's sample."""
    p, d = WD.prep_sample(units, bal)
    T = WD.terms(p)
    dec, _wbar, top = WD.decompose(T)
    tab = ID.county_table(p, T)
    a30, _ter30, ident30 = ID.analyse(tab, top)
    uref = T["units"]
    bE, bL = tab["E"]["b"], tab["L"]["b"]
    identE = tab["E"]["sd"] > a30["median_sd"]["E"]
    identL = tab["L"]["sd"] > a30["median_sd"]["L"]
    cross = {"both": group_pair(bE, bL, ident30, ~ident30),
             "E_only": group_pair(bE, bL, identE, ~identE),
             "L_only": group_pair(bE, bL, identL, ~identL)}
    spans, hs = {}, {}
    for w, other in (("E", identL), ("L", identE)):
        _pw, hs[w] = pair_window(d, SPANS[w], uref)
        spans[w] = span_analysis(hs[w], other, ident30)
    _pb, hs["bridge"] = pair_window(d, SPANS["bridge"], uref)
    spans["bridge"] = span_analysis(hs["bridge"], ident30, ident30)
    full_gap = None
    if check_full:
        pf, _hf = pair_window(d, SPANS["full"], uref)
        if (pf["y"].shape == p["y"].shape and pf["W"].shape == p["W"].shape
                and np.array_equal(pf["unit"], p["unit"]) and np.array_equal(pf["era"], p["era"])):
            full_gap = float(max(np.max(np.abs(pf["y"] - p["y"])), np.max(np.abs(pf["W"] - p["W"]))))
        else:
            full_gap = float("inf")
    return {"p": p, "d": d, "T": T, "tab": tab, "dec": dec, "a30": a30, "ident30": ident30,
            "identE": identE, "identL": identL, "cross": cross, "spans": spans, "hs": hs,
            "full_gap": full_gap, "ck0": ID.checks(T, tab, dec, a30), "top": top}


def reading(spans, cross):
    """Pre-registered reading rule (PREREG-PLACEBO.md), applied mechanically."""
    c30, cE, cL = cross["both"]["contrast"], spans["E"]["contrast"], spans["L"]["contrast"]
    pE, pL = bool(spans["E"]["pattern"]), bool(spans["L"]["pattern"])
    if None in (c30, cE, cL):
        return "undefined"
    if not pE and not pL:
        return "period change"
    if pE and pL:
        return "continuing" if (cE < c30 and cL < c30) else "mechanical"
    return "mixed"


def summary(A):
    s, x, a30 = A["spans"], A["cross"], A["a30"]
    return {"C30": x["both"]["contrast"], "C30_E_only": x["E_only"]["contrast"],
            "C30_L_only": x["L_only"]["contrast"],
            "C_E": s["E"]["contrast"], "C_L": s["L"]["contrast"], "C_bridge": s["bridge"]["contrast"],
            "pattern_E": bool(s["E"]["pattern"]), "pattern_L": bool(s["L"]["pattern"]),
            "pattern_bridge": bool(s["bridge"]["pattern"]),
            "D30": _diff(a30["tertiles"][2]["R"], a30["tertiles"][0]["R"]),
            "D_E": s["E"]["tertile_contrast"], "D_L": s["L"]["tertile_contrast"],
            "R_all_E": s["E"]["all"]["R"], "R_all_L": s["L"]["all"]["R"],
            "R_ident_E": s["E"]["ident"]["R"], "R_nonident_E": s["E"]["nonident"]["R"],
            "R_ident_L": s["L"]["ident"]["R"], "R_nonident_L": s["L"]["nonident"]["R"],
            "R_ident_bridge": s["bridge"]["ident"]["R"], "R_nonident_bridge": s["bridge"]["nonident"]["R"],
            "reading": reading(s, x)}


def holds(sm):
    return {"PP1": _lt(sm["C_E"], sm["C30"]) and _lt(sm["C_L"], sm["C30"]),
            "PP2": not (sm["pattern_E"] and sm["pattern_L"]),
            "PP3": _lt(sm["D_E"], 0.0) and _lt(sm["D_L"], 0.0),
            "PP4": _lt(0.0, sm["C30_E_only"]) and _lt(0.0, sm["C30_L_only"])}


# ------------------------------------------------------------------ checks and bootstrap
def checks(A, crop):
    pub = PUBLISHED_0120[crop]
    a30, sp = A["a30"], A["spans"]
    got = {"all": a30["all"]["R"], "ident": a30["ident"]["R"], "nonident": a30["nonident"]["R"],
           "T1": a30["tertiles"][0]["R"], "T3": a30["tertiles"][2]["R"]}
    rel = {k: (ED.rel(got[k], pub[k]) if got[k] is not None else float("inf")) for k in pub}
    cross_neg = all(A["cross"][c][g]["bE"] is not None and A["cross"][c][g]["bE"] < 0
                    for c in ("E_only", "L_only") for g in ("ident", "nonident"))
    return {"own_vs_wdecomp_max": A["ck0"]["own_vs_wdecomp_max"], "fwl_max": A["ck0"]["fwl_max"],
            "full_span_gap": A["full_gap"], "vs_published_0120_rel": rel,
            "vs_published_max_rel": max(rel.values()),
            "dropped": A["ck0"]["dropped"], "skipped": A["ck0"]["skipped"],
            "min_group_n": int(min(sp["E"]["min_group_n"], sp["L"]["min_group_n"])),
            "finite": bool(sp["E"]["finite"] and sp["L"]["finite"]),
            "denominators_negative": bool(a30["denominators_negative"] and sp["E"]["denominators_negative"]
                                          and sp["L"]["denominators_negative"] and cross_neg),
            "R_P": A["dec"]["R_P"], "R_M": A["dec"]["R_M"], "pattern30": bool(A["cross"]["both"]["pattern"])}


def bootstrap(blocks, bal, B=BOOT_B, seed=BOOT_SEED):
    """County (cluster) bootstrap of the whole analysis; the balanced set stays fixed."""
    keys = sorted(blocks)
    rng = random.Random(seed)
    draws, failed = [], 0
    for _ in range(B):
        units = [blocks[keys[rng.randrange(len(keys))]] for _k in keys]
        try:
            draws.append(summary(analyse_units(units, bal, check_full=False)))
        except (ValueError, ZeroDivisionError, FloatingPointError, np.linalg.LinAlgError):
            failed += 1
    out = {"B": B, "seed": seed, "draws_ok": len(draws), "failed": failed, "p05_p95": {},
           "reading_counts": {}, "share_holds": {}}
    for key in NUM_KEYS:
        xs = [d[key] for d in draws if d[key] is not None and math.isfinite(d[key])]
        out["p05_p95"][key] = [ED.pct(xs, 0.05), ED.pct(xs, 0.95)]
    for d in draws:
        out["reading_counts"][d["reading"]] = out["reading_counts"].get(d["reading"], 0) + 1
    if draws:
        hs = [holds(d) for d in draws]
        out["share_holds"] = {k: sum(1 for h in hs if h[k]) / len(hs) for k in ("PP1", "PP2", "PP3", "PP4")}
        out["share_pattern"] = {w: sum(1 for d in draws if d["pattern_" + w]) / len(draws)
                                for w in ("E", "L", "bridge")}
    return out


# ------------------------------------------------------------------ grading
def grade(res):
    g = {}
    gates = True
    for crop in ("soy", "corn"):
        ck = res[crop]["checks"]
        g["G1_reproduces_0120_" + crop] = bool(
            ck["own_vs_wdecomp_max"] <= ID_TOL and ck["full_span_gap"] is not None
            and ck["full_span_gap"] <= ID_TOL and ck["vs_published_max_rel"] <= PUB_TOL
            and ck["dropped"] == 0 and ck["skipped"] == 0)
        g["G2_group_sizes_" + crop] = bool(ck["min_group_n"] >= MIN_GROUP and ck["finite"])
        g["G4_loss_denominators_" + crop] = bool(ck["denominators_negative"])
        gates = gates and g["G1_reproduces_0120_" + crop] and g["G2_group_sizes_" + crop] \
            and g["G4_loss_denominators_" + crop]
    ck = res["soy"]["checks"]
    g["G3_soy_pattern_present"] = bool(ck["R_P"] > 1 and ck["R_M"] < 1 and ck["pattern30"])
    g["gates_passed"] = bool(gates and g["G3_soy_pattern_present"])
    s, c = res["soy"]["summary"], res["corn"]["summary"]
    hs, hc = holds(s), holds(c)
    g["PP1_soy_C30_C_E_C_L"] = [s["C30"], s["C_E"], s["C_L"]]
    g["PP1_holds_placebo_contrasts_smaller_soy"] = hs["PP1"]
    g["PP2_soy_pattern_E_L"] = [s["pattern_E"], s["pattern_L"]]
    g["PP2_holds_pattern_at_most_one_window_soy"] = hs["PP2"]
    g["PP3_soy_D_E_D_L"] = [s["D_E"], s["D_L"]]
    g["PP3_holds_tertile_reversal_within_windows_soy"] = hs["PP3"]
    g["PP4_soy_C30_E_only_L_only"] = [s["C30_E_only"], s["C30_L_only"]]
    g["PP4_holds_single_window_classification_soy"] = hs["PP4"]
    g["PP5_corn_pattern_E_L"] = [c["pattern_E"], c["pattern_L"]]
    g["PP5_holds_pattern_at_most_one_window_corn"] = hc["PP2"]
    g["predictions_held"] = sum(1 for k in PRED_KEYS if g[k])
    g["reading"] = s["reading"] if g["gates_passed"] else "gates failed: no reading"
    g["corn_reading_reported"] = c["reading"]
    return g


# ------------------------------------------------------------------ pipeline
def write_counties(path, A, units):
    T, tab, hs = A["T"], A["tab"], A["hs"]
    with open(path, "w", newline="") as fh:
        wr = csv.writer(fh)
        head = ["fips", "state", "ident_both", "ident_E", "ident_L", "top_0110", "b_own_E", "b_own_L",
                "sd_resid_kdd_E", "sd_resid_kdd_L"]
        for w in ("E", "L", "bridge"):
            head += ["ok_%s" % w, "b_%s_h1" % w, "b_%s_h2" % w, "sd_%s_h1" % w, "sd_%s_h2" % w, "rho_%s" % w]
        wr.writerow(head)
        for i, u in enumerate(T["units"]):
            blk = units[int(u)]
            row = [blk["fips"], WD.STATE_ABBR.get(blk["state"], blk["state"]), int(A["ident30"][i]),
                   int(A["identE"][i]), int(A["identL"][i]), int(A["top"][i]), tab["E"]["b"][i], tab["L"]["b"][i],
                   tab["E"]["sd"][i], tab["L"]["sd"][i]]
            for w in ("E", "L", "bridge"):
                h = hs[w]
                row += [int(h["ok"][i]), h["1"]["b"][i], h["2"]["b"][i], h["1"]["sd"][i], h["2"]["sd"][i], h["rho"][i]]
            wr.writerow(row)


def run_crop(rows, crop, M, R, X, boot=BOOT_B, out_dir=None):
    b = ED.B_CROP[crop]
    _ref_A, _ref_B, bal = ED.anchors(rows, b, M, R, X)
    blocks = ED.county_blocks(rows, b)
    units = [blocks[f] for f in sorted(blocks)]
    A = analyse_units(units, bal, check_full=True)
    sm = summary(A)
    a30 = A["a30"]
    out = {"threshold_C": b, "counties_in_blocks": len(blocks), "balanced_counties": len(bal),
           "checks": checks(A, crop),
           "thirty_year": {"all": a30["all"], "ident": a30["ident"], "nonident": a30["nonident"],
                           "tertiles": a30["tertiles"], "median_sd": a30["median_sd"],
                           "R_P": A["dec"]["R_P"], "R_M": A["dec"]["R_M"]},
           "cross": A["cross"], "spans": A["spans"], "summary": sm}
    log(crop, "C30 %s C_E %s C_L %s" % (sm["C30"], sm["C_E"], sm["C_L"]),
        "patterns", sm["pattern_E"], sm["pattern_L"], "D_E", sm["D_E"], "D_L", sm["D_L"],
        "reading", sm["reading"], "full_gap", A["full_gap"])
    if out_dir:
        path = os.path.join(out_dir, "placebo_counties_%s.csv" % crop)
        write_counties(path, A, units)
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
    res = {"version": VERSION, "prereg_marker": PREREG_MARKER, "idsplit_version": ID.VERSION,
           "wdecomp_version": WD.VERSION, "estdep_version": ED.VERSION, "census": census,
           "nass_source": nass_source, "windows": ED.PAIR, "spans": SPANS, "thresholds": ED.B_CROP,
           "boot": a.boot}
    for crop in ("soy", "corn"):
        res[crop] = run_crop(rows[crop], crop, M, R, X, a.boot, a.out_dir)
    res["grades"] = grade(res)
    with open(os.path.join(a.out_dir, "placebo_results.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    log("grades:", json.dumps(res["grades"], indent=1, default=float))
    return 0


if __name__ == "__main__":
    sys.exit(main())
