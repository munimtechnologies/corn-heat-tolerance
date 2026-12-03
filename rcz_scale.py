# rcz_scale.py - step 0.8.1: the yield-scale test on Raghuram & Coffel's own data.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name (MV2, Munim, Inc.).
#
# Pre-registered in PREREG-0.8.1.md (marker corn-heat-tolerance-0.8.1-rcz-scale-prereg),
# written on 2026-12-03 before any value in the authors' archive was read.
#
# Data: Raghuram & Coffel, "Rising corn yield sensitivity to heat in the US Midwest",
# Environ. Res. Lett. 21, 124041 (2026); code and intermediate data
# doi:10.5281/zenodo.20185245 (CC BY 4.0).
#
# 1) Runs their rolling-window step unchanged (pooled OLS of their standardized detrended
#    yield on detrended KDD and GDD over the masked Midwest cells, 31 thirty-year windows,
#    KDD coefficient kept only if p < 0.05) and checks it against their saved output.
# 2) Rebuilds the standardized yield from their raw kg/ha stack on three scales (level,
#    relative to trend, log), on one common set of cells, and re-runs the same step.
# 3) Grades gates RG0-RG2 and predictions X1-X5 exactly as PREREG-0.8.1.md states.

import argparse
import csv
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time
import urllib.request

import numpy as np

PREREG_MARKER = "corn-heat-tolerance-0.8.1-rcz-scale-prereg"
PREREG_URL = ("https://raw.githubusercontent.com/munimtechnologies/corn-heat-tolerance/"
              "main/PREREG-0.8.1.md")
ZENODO_URL = "https://zenodo.org/records/20185245/files/rep.7z?download=1"
ZENODO_MD5 = "3d845e0d3f2f947051b86ec8f2b4e646"
Y0, Y1 = 1960, 2019
YEARS = np.arange(Y0, Y1 + 1, dtype=float)
WIN = 30
P_CUT = 0.05
MIN_YEARS = 10
FORMS = ("level", "relative", "log")
PRED_KEYS = ("X1_holds_level_rise", "X2_holds_scale_shrinks_rise", "X3_holds_relative_no_rise",
             "X4_holds_log_no_rise", "X5_holds_relative_trend_slope_negative")
RC_PRINTED_FIT = {"intercept": -9.316e-02, "slope_per_year": 5.139e-05, "r2": 0.6642}


def log(*a):
    print(*a, flush=True)


# ------------------------------------------------------------------ statistics
def _betacf(a, b, x):
    maxit, eps, fpmin = 20000, 3e-14, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, maxit + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < eps:
            break
    return h


def betai(a, b, x):
    """Regularized incomplete beta function I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbt = (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
           + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return math.exp(lbt) * _betacf(a, b, x) / a
    return 1.0 - math.exp(lbt) * _betacf(b, a, 1.0 - x) / b


def t_pvalue(t, df):
    """Two-sided p-value of a t statistic, as R's summary.lm reports it."""
    if t is None or math.isnan(t):
        return None
    if math.isinf(t):
        return 0.0
    if df > 30000:                               # normal limit; the t correction is < 1e-4
        return math.erfc(abs(t) / math.sqrt(2.0))
    return betai(df / 2.0, 0.5, df / (df + t * t))


def ols(X, y):
    """OLS with classical standard errors: (beta, se, p, df)."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    n, k = X.shape
    xtx = X.T @ X
    beta = np.linalg.solve(xtx, X.T @ y)
    resid = y - X @ beta
    df = n - k
    s2 = float(resid @ resid) / df if df > 0 else float("nan")
    cov = s2 * np.linalg.inv(xtx)
    se = np.sqrt(np.maximum(np.diag(cov), 0.0))
    p = []
    for b, s in zip(beta, se):
        if s > 0:
            p.append(t_pvalue(abs(float(b) / float(s)), df))
        else:
            p.append(0.0 if b != 0 else None)
    return beta, se, p, df


# ------------------------------------------------------------------ yield scales
def linear_trend(v, years, min_years=MIN_YEARS):
    """Fitted linear trend over the finite years of v, evaluated at every year (or None)."""
    ok = np.isfinite(v)
    if int(ok.sum()) < min_years:
        return None
    x, y = years[ok], v[ok]
    xm, ym = float(x.mean()), float(y.mean())
    sxx = float(((x - xm) ** 2).sum())
    if sxx <= 0:
        return None
    slope = float(((x - xm) * (y - ym)).sum()) / sxx
    return ym + slope * (years - xm)


def standardize(r, min_years=MIN_YEARS):
    ok = np.isfinite(r)
    if int(ok.sum()) < min_years:
        return None
    s = float(np.std(r[ok], ddof=1))
    if not s > 0:
        return None
    return r / s


def cell_forms(y, years, min_years=MIN_YEARS):
    """The three yield scales of one cell's kg/ha series; a form is None if undefined."""
    out = {"level": None, "relative": None, "log": None, "trend": None}
    tr = linear_trend(y, years, min_years)
    if tr is None:
        return out
    out["trend"] = tr
    ok = np.isfinite(y)
    out["level"] = standardize(y - tr, min_years)
    if np.all(tr[ok] > 0):
        out["relative"] = standardize((y - tr) / tr, min_years)
    if np.all(y[ok] > 0):
        ly = np.where(ok, np.log(np.where(ok, y, 1.0)), np.nan)
        tl = linear_trend(ly, years, min_years)
        if tl is not None:
            out["log"] = standardize(ly - tl, min_years)
    return out


def build_forms(yraw, cellmask, years, min_years=MIN_YEARS):
    """Arrays of the three forms on the common cells, the trend array, and the common mask."""
    R, C, T = yraw.shape
    Z = {f: np.full((R, C, T), np.nan) for f in FORMS}
    TR = np.full((R, C, T), np.nan)
    common = np.zeros((R, C), dtype=bool)
    for r, c in zip(*np.nonzero(cellmask)):
        cf = cell_forms(yraw[r, c, :], years, min_years)
        if any(cf[f] is None for f in FORMS):
            continue
        common[r, c] = True
        for f in FORMS:
            Z[f][r, c, :] = cf[f]
        TR[r, c, :] = cf["trend"]
    return Z, TR, common


def relative_from_theirs(ystd, TR, common, min_years=MIN_YEARS):
    """Their standardized series divided by our trend, re-standardized per cell."""
    out = np.full(ystd.shape, np.nan)
    for r, c in zip(*np.nonzero(common)):
        tr = TR[r, c, :]
        if not np.all(tr[np.isfinite(tr)] > 0):
            continue
        z = standardize(ystd[r, c, :] / tr, min_years)
        if z is not None:
            out[r, c, :] = z
    return out


# ------------------------------------------------------------------ the rolling-window step
def window_series(Z, K, G, cellmask, years, win=WIN, drop_years=()):
    """Their step 2: pooled lm(yld ~ kdd + gdd) per window; sen kept only if p < 0.05."""
    rr, cc = np.nonzero(cellmask)
    drop = set(int(d) for d in drop_years)
    keep_year = np.array([int(y) not in drop for y in years])
    out = []
    for w in range(len(years) - win + 1):
        sl = slice(w, w + win)
        z, k, g = Z[rr, cc, sl], K[rr, cc, sl], G[rr, cc, sl]
        ky = np.broadcast_to(keep_year[sl], z.shape)
        ok = np.isfinite(z) & np.isfinite(k) & np.isfinite(g) & ky
        n = int(ok.sum())
        rec = {"window": [int(years[w]), int(years[w + win - 1])],
               "end_year": int(years[w + win - 1]), "n": n,
               "beta": None, "se": None, "p": None, "sen": None}
        if n >= 10:
            X = np.column_stack([np.ones(n), k[ok], g[ok]])
            beta, se, p, _df = ols(X, z[ok])
            b, s, pv = float(beta[1]), float(se[1]), p[1]
            rec.update(beta=b, se=s, p=pv, sen=(b if (pv is not None and pv < P_CUT) else None))
        out.append(rec)
    return out


def summarise(series):
    """Ratio last/first window, and their trend fit of -(sen) on window end year."""
    first, last = series[0]["sen"], series[-1]["sen"]
    pts = [(s["end_year"], -s["sen"]) for s in series if s["sen"] is not None]
    out = {"first": first, "last": last, "n_windows": len(series), "n_windows_defined": len(pts),
           "ratio_last_first": (last / first) if (first is not None and last is not None
                                                  and first != 0) else None,
           "series": [[s["end_year"], s["sen"]] for s in series],
           "trend_slope": None, "trend_intercept": None, "trend_slope_p": None,
           "trend_fitted_first": None, "trend_fitted_last": None, "trend_ratio": None}
    if len(pts) >= 3:
        xs = np.array([p[0] for p in pts], dtype=float)
        ys = np.array([p[1] for p in pts], dtype=float)
        xm = float(xs.mean())                    # centred for accuracy; same fit as lm()
        beta, _se, p, _df = ols(np.column_stack([np.ones(len(pts)), xs - xm]), ys)
        b = float(beta[1])
        a = float(beta[0]) - b * xm
        f0 = a + b * series[0]["end_year"]
        f1 = a + b * series[-1]["end_year"]
        out.update(trend_slope=b, trend_intercept=a, trend_slope_p=p[1],
                   trend_fitted_first=f0, trend_fitted_last=f1,
                   trend_ratio=(f1 / f0) if f0 != 0 else None)
    return out


def compare_saved(series, saved_rows):
    """Largest relative difference between our window coefficients and their saved ones."""
    if not saved_rows:
        return {"available": False, "max_rel_diff": None, "n_compared": 0, "na_mismatch": 0}
    ours = {s["end_year"]: s["sen"] for s in series}
    diffs, na_mis = [], 0
    for row in saved_rows:
        yr, theirs = row["year"], row["kdd_sen"]
        mine = ours.get(yr)
        if theirs is None and mine is None:
            continue
        if theirs is None or mine is None:
            na_mis += 1
            continue
        if theirs != 0:
            diffs.append(abs(mine - theirs) / abs(theirs))
    return {"available": True, "max_rel_diff": max(diffs) if diffs else None,
            "n_compared": len(diffs), "na_mismatch": na_mis}


def reconstruction_check(ystd, zlevel, common, min_years=MIN_YEARS):
    cors, diffs = [], []
    for r, c in zip(*np.nonzero(common)):
        a, b = ystd[r, c, :], zlevel[r, c, :]
        ok = np.isfinite(a) & np.isfinite(b)
        if int(ok.sum()) < min_years or np.std(a[ok]) == 0 or np.std(b[ok]) == 0:
            continue
        cors.append(float(np.corrcoef(a[ok], b[ok])[0, 1]))
        diffs.append(float(np.median(np.abs(a[ok] - b[ok]))))
    if not cors:
        return {"cells": 0, "median_corr": None, "min_corr": None, "share_corr_ge_0_99": None,
                "median_abs_diff_sd": None}
    cors_a = np.array(cors)
    return {"cells": len(cors), "median_corr": float(np.median(cors_a)),
            "min_corr": float(cors_a.min()),
            "share_corr_ge_0_99": float((cors_a >= 0.99).mean()),
            "median_abs_diff_sd": float(np.median(diffs))}


def trend_yield_ratio(TR, common, win=WIN):
    t = TR[common]                               # (cells, years)
    if t.size == 0:
        return None
    first, last = float(np.nanmean(t[:, :win])), float(np.nanmean(t[:, -win:]))
    return last / first if first > 0 else None


def align_mask(pm, pm_ext, ref_shape, ref_ext):
    """Embed the mask raster (their pi_mask) in the full grid by its extent."""
    R, C = ref_shape
    pr, pc = pm.shape[0], pm.shape[1]
    if pm_ext is None or ref_ext is None:
        if (pr, pc) != (R, C):
            raise ValueError("mask has no extent and a different shape")
        return np.isfinite(pm[:, :, 0]), 0, 0
    resx = (ref_ext[1] - ref_ext[0]) / C
    resy = (ref_ext[3] - ref_ext[2]) / R
    c0 = int(round((pm_ext[0] - ref_ext[0]) / resx))
    r0 = int(round((ref_ext[3] - pm_ext[3]) / resy))
    if r0 < 0 or c0 < 0 or r0 + pr > R or c0 + pc > C:
        raise ValueError("mask extent outside the grid: r0=%d c0=%d" % (r0, c0))
    M = np.zeros((R, C), dtype=bool)
    M[r0:r0 + pr, c0:c0 + pc] = np.isfinite(pm[:, :, 0])
    return M, r0, c0


# ------------------------------------------------------------------ grading
def verdict(g):
    if not g["X1_holds_level_rise"]:
        v = "no-level-rise: the rise does not appear even in the paper's level form"
    elif g["X3_holds_relative_no_rise"]:
        v = "scale: the rise appears in yield levels only; per unit of yield, sensitivity did not rise"
    else:
        v = "proportional-rise: the rise survives when yields are put on a proportional scale"
    failed = [k for k in ("RG0_their_pipeline_rise_10_to_30pct",
                          "RG2_level_reconstruction_corr_0_999") if g.get(k) is False]
    if g.get("RG1_matches_their_saved_windows_1pct") is False:
        failed.append("RG1_matches_their_saved_windows_1pct")
    if failed:
        v = "GATE FAILED (%s); " % ", ".join(failed) + v
    return v


def grade(res):
    th = res["theirs_unchanged"]["summary"]
    f = {k: res["forms"][k]["summary"] for k in FORMS}
    lv, rl, lg = (f[k]["ratio_last_first"] for k in FORMS)
    rth = th["ratio_last_first"]
    sv, rec = res["saved_match"], res["reconstruction"]
    have = all(v is not None for v in (lv, rl, lg))
    slope_rel = f["relative"]["trend_slope"]
    g = {
        "RG0_their_pipeline_rise_10_to_30pct": rth is not None and 1.10 <= rth <= 1.30,
        "RG1_matches_their_saved_windows_1pct": (
            None if not sv["available"] else
            (sv["max_rel_diff"] is not None and sv["max_rel_diff"] <= 0.01 and sv["na_mismatch"] == 0)),
        "RG2_level_reconstruction_corr_0_999": (rec["median_corr"] is not None
                                                and rec["median_corr"] >= 0.999),
        "X1_holds_level_rise": lv is not None and lv > 1.0,
        "X2_holds_scale_shrinks_rise": have and rl < lv and lg < lv,
        "X3_holds_relative_no_rise": rl is not None and rl < 1.0,
        "X4_holds_log_no_rise": lg is not None and lg < 1.0,
        "X5_holds_relative_trend_slope_negative": slope_rel is not None and slope_rel < 0,
        "ratio_theirs_unchanged": rth, "ratio_level": lv, "ratio_relative": rl, "ratio_log": lg,
        "trend_ratio_theirs_unchanged": th["trend_ratio"],
        "trend_yield_ratio": res["trend_yield_ratio"],
    }
    g["predictions_held"] = sum(1 for k in PRED_KEYS if g[k])
    g["verdict"] = verdict(g)
    return g


def stage(ystd, K, G, yraw, M, saved_rows, years=YEARS, win=WIN, min_years=MIN_YEARS):
    res = {"prereg_marker": PREREG_MARKER, "window_years": win, "p_cut": P_CUT,
           "years": [int(years[0]), int(years[-1])], "forms": FORMS,
           "their_printed_trend_fit": RC_PRINTED_FIT,
           "units": "standardized yield anomaly (SD units) per KDD; ratios last/first window",
           "cells_mask": int(M.sum())}
    th = window_series(ystd, K, G, M, years, win)
    res["theirs_unchanged"] = {"summary": summarise(th), "windows": th}
    res["saved_match"] = compare_saved(th, saved_rows)
    Z, TR, common = build_forms(yraw, M, years, min_years)
    res["cells_common"] = int(common.sum())
    res["reconstruction"] = reconstruction_check(ystd, Z["level"], common, min_years)
    res["forms"] = {}
    for f in FORMS:
        s = window_series(Z[f], K, G, common, years, win)
        res["forms"][f] = {"summary": summarise(s), "windows": s}
    res["theirs_on_common_cells"] = summarise(window_series(ystd, K, G, common, years, win))
    res["trend_yield_ratio"] = trend_yield_ratio(TR, common, win)
    zr = relative_from_theirs(ystd, TR, common, min_years)
    res["relative_from_their_array"] = summarise(window_series(zr, K, G, common, years, win))
    rob = {"no2012_theirs": summarise(window_series(ystd, K, G, M, years, win, (2012,)))}
    for f in FORMS:
        rob["no2012_" + f] = summarise(window_series(Z[f], K, G, common, years, win, (2012,)))
    res["robustness"] = rob
    res["grades"] = grade(res)
    return res


def clean(o):
    """JSON-safe copy: non-finite floats become null."""
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        x = float(o)
        return x if math.isfinite(x) else None
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


# ------------------------------------------------------------------ input
def load_manifest(d):
    man = {}
    with open(os.path.join(d, "manifest.tsv"), encoding="utf-8") as fh:
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 6:
                continue
            nm, st, kind, dims, ext, fn = parts[:6]
            man[nm] = {"status": st, "kind": kind,
                       "dims": None if dims == "NA" else [int(x) for x in dims.split(",")],
                       "ext": None if ext == "NA" else [float(x) for x in ext.split(",")],
                       "file": None if fn == "NA" else os.path.join(d, fn)}
    return man


def load_array(entry):
    a = np.fromfile(entry["file"], dtype="<f8")
    return a.reshape(entry["dims"], order="F")


def load_saved(path):
    if not path or not os.path.exists(path):
        return []
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            def num(v):
                try:
                    x = float(v)
                    return x if math.isfinite(x) else None
                except (TypeError, ValueError):
                    return None
            yr, ks = num(r.get("year")), num(r.get("kdd_sen"))
            if yr is not None:
                rows.append({"year": int(yr), "kdd_sen": ks})
    return rows


def http_get(url, timeout=120):
    req = urllib.request.Request(url, headers={"User-Agent": "corn-heat-tolerance/0.8.1"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def wait_prereg(tries=18, pause_s=300):
    for k in range(tries):
        try:
            blob = http_get(PREREG_URL + "?nocache=%d" % int(time.time()), 60)
            if ("PREREG-MARKER: " + PREREG_MARKER).encode() in blob:
                log("PREREG-0.8.1.md public:", hashlib.sha256(blob).hexdigest(), len(blob))
                return True
            log("PREREG-0.8.1.md found without marker; waiting")
        except Exception as e:
            log("PREREG-0.8.1.md not public yet (%d/%d): %s" % (k + 1, tries, e))
        time.sleep(pause_s)
    return False


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def fetch_archive(data_dir):
    os.makedirs(data_dir, exist_ok=True)
    arc = os.path.join(data_dir, "rep.7z")
    if os.path.exists(arc) and md5(arc) == ZENODO_MD5:
        log("archive cached", arc)
        return arc
    req = urllib.request.Request(ZENODO_URL, headers={"User-Agent": "corn-heat-tolerance/0.8.1"})
    with urllib.request.urlopen(req, timeout=600) as r, open(arc + ".part", "wb") as fh:
        shutil.copyfileobj(r, fh)
    os.replace(arc + ".part", arc)
    return arc


def find_src(root):
    target = "standardized_detrended_yield_corn_45km_1960_2019_array.rds"
    for d, _dirs, files in os.walk(root):
        if target in files:
            return d
    return None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--work-dir", default="/tmp/rcz081")
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    outp = os.path.join(a.out_dir, "rcz_scale_results.json")
    if not wait_prereg():
        log("ABORT: pre-registration 0.8.1 is not public; no data read.")
        return 2
    arc = fetch_archive(a.data_dir)
    got = md5(arc)
    if got != ZENODO_MD5:
        log("ABORT: md5 mismatch", got)
        return 2
    import py7zr
    ext = os.path.join(a.work_dir, "x")
    dump = os.path.join(a.work_dir, "dump")
    shutil.rmtree(a.work_dir, ignore_errors=True)
    os.makedirs(ext)
    with py7zr.SevenZipFile(arc, "r") as z:
        z.extractall(ext)
    src = find_src(ext)
    if src is None:
        log("ABORT: standardized yield array not found in the archive")
        return 4
    rscript = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dump_rcz.R")
    rc = subprocess.run(["Rscript", rscript, src, dump]).returncode
    man = load_manifest(dump) if os.path.exists(os.path.join(dump, "manifest.tsv")) else {}
    need = ("ystd", "kdd", "gdd", "yraw", "pimask")
    bad = [n for n in need if man.get(n, {}).get("status") != "ok"]
    if rc != 0 or bad:
        log("ABORT: R dump failed (exit %s); missing: %s" % (rc, bad))
        with open(outp, "w") as fh:
            json.dump({"aborted": "r-dump", "exit": rc, "manifest": man}, fh, indent=1)
        return 5
    arr = {n: load_array(man[n]) for n in need}
    shp = arr["ystd"].shape
    log("shapes:", {n: list(v.shape) for n, v in arr.items()})
    for n in ("kdd", "gdd", "yraw"):
        if arr[n].shape != shp:
            log("ABORT: %s shape %s differs from ystd %s" % (n, arr[n].shape, shp))
            return 5
    if shp[2] != len(YEARS):
        log("ABORT: expected %d layers, found %d" % (len(YEARS), shp[2]))
        return 5
    ref_ext = man["yraw"]["ext"] or man["kdd"]["ext"]
    M, r0, c0 = align_mask(arr["pimask"], man["pimask"]["ext"], shp[:2], ref_ext)
    pm = arr["pimask"][:, :, 0]
    log("mask cells:", int(M.sum()), "offset", r0, c0,
        "mask values: zeros", int(np.sum(pm == 0)), "ones", int(np.sum(pm == 1)))
    saved = load_saved(man.get("natwin", {}).get("file") if man.get("natwin", {}).get("status") == "ok"
                       else None)
    res = stage(arr["ystd"], arr["kdd"], arr["gdd"], arr["yraw"], M, saved)
    res["inputs"] = {"manifest": {n: {k: v for k, v in e.items() if k != "file"} for n, e in man.items()},
                     "mask_offset_rows_cols": [r0, c0], "zenodo_md5": got,
                     "saved_windows_rows": len(saved)}
    with open(outp, "w") as fh:
        json.dump(clean(res), fh, indent=1)
    log("grades:", json.dumps(clean(res["grades"]), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
