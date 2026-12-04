#!/usr/bin/env python3
# Copyright 2026 MV2, Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
# Made with AI agents working in MV2's name.
"""Post hoc check of gate RG1 in step 0.8.1 (dated 2026-12-04; NOT a re-grade).

Step 0.8.1 (rcz_scale.py) graded gate RG1 "failed": of the 31 rows in the authors' saved
national_window_sensitivity_df_45km.rds, only 2 lined up with our window end years and 29
were counted as missing, and the 2 that lined up differed by up to 14.4%. Our reading
(docs/result-0.8.1.md) is that the saved table labels each window by its FIRST year
(1960..1990) while rcz_scale.py labels it by its LAST year (1989..2019), so the comparator
paired different windows. This script tests that reading directly: it dumps the saved table
again, writes it out as natwin.csv, and compares it with the published unchanged-pipeline
series (docs/results/rcz_scale_results.json, theirs_unchanged.windows) at every year offset
from -40 to +40. The reading holds if offset +29 pairs all 31 rows within 1% and offset 0
pairs only 2. Nothing in 0.8.1 is re-graded; the result is reported as a post hoc note.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

RESULTS_URL = ("https://raw.githubusercontent.com/munimtechnologies/corn-heat-tolerance/"
               "main/docs/results/rcz_scale_results.json")


def ours_by_end_year(results):
    return {int(w["end_year"]): w["sen"] for w in results["theirs_unchanged"]["windows"]
            if w.get("sen") is not None}


def compare(saved_rows, ours, offset):
    """Pair saved row (year y) with our window whose end year is y + offset."""
    diffs, pairs, missing = [], [], 0
    for row in saved_rows:
        their_year, theirs = row["year"], row["kdd_sen"]
        end = their_year + offset
        mine = ours.get(end)
        if theirs is None or mine is None:
            missing += 1
            continue
        d = abs(mine - theirs) / abs(theirs) if theirs != 0 else None
        if d is not None:
            diffs.append(d)
        pairs.append([their_year, end, theirs, mine, d])
    return {"offset_years": offset, "n_compared": len(diffs), "missing": missing,
            "max_rel_diff": max(diffs) if diffs else None, "pairs": pairs}


def scan(saved_rows, ours, lo=-40, hi=40):
    out = [compare(saved_rows, ours, k) for k in range(lo, hi + 1)]
    best = max(out, key=lambda r: (r["n_compared"],
                                   -(r["max_rel_diff"] if r["max_rel_diff"] is not None else 9e9)))
    return out, best


def verdict(at0, at29, n_rows):
    ok29 = (at29["n_compared"] == n_rows and at29["max_rel_diff"] is not None
            and at29["max_rel_diff"] <= 0.01)
    if ok29 and at0["n_compared"] <= 2:
        return "label offset: the saved table labels windows by first year; values match within 1%"
    if ok29:
        return "values match at +29 years, but offset 0 also pairs more than 2 rows"
    return "not explained by a 29-year label offset"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--work-dir", default="/tmp/rcz-rg1")
    ap.add_argument("--results", default=None,
                    help="local rcz_scale_results.json (default: download the published one)")
    a = ap.parse_args(argv)
    import rcz_scale as rz
    os.makedirs(a.out_dir, exist_ok=True)
    outp = os.path.join(a.out_dir, "rcz_rg1_check.json")
    arc = rz.fetch_archive(a.data_dir)
    got = rz.md5(arc)
    if got != rz.ZENODO_MD5:
        rz.log("ABORT: md5 mismatch", got)
        return 2
    import py7zr
    ext = os.path.join(a.work_dir, "x")
    dump = os.path.join(a.work_dir, "dump")
    shutil.rmtree(a.work_dir, ignore_errors=True)
    os.makedirs(ext)
    with py7zr.SevenZipFile(arc, "r") as z:
        z.extractall(ext)
    src = rz.find_src(ext)
    if src is None:
        rz.log("ABORT: archive layout not recognised")
        return 4
    rc = subprocess.run(["Rscript", os.path.join(HERE, "dump_rcz.R"), src, dump]).returncode
    man = rz.load_manifest(dump) if os.path.exists(os.path.join(dump, "manifest.tsv")) else {}
    nat = man.get("natwin", {})
    if nat.get("status") != "ok" or not nat.get("file"):
        with open(outp, "w") as fh:
            json.dump({"aborted": "natwin not dumped", "r_exit": rc,
                       "manifest": {k: {kk: vv for kk, vv in v.items() if kk != "file"}
                                    for k, v in man.items()}}, fh, indent=1)
        return 5
    shutil.copy(nat["file"], os.path.join(a.out_dir, "natwin.csv"))
    with open(nat["file"], encoding="utf-8") as fh:
        header = fh.readline().strip()
    saved = rz.load_saved(nat["file"])
    if a.results:
        with open(a.results, encoding="utf-8") as fh:
            res = json.load(fh)
    else:
        res = json.loads(rz.http_get(RESULTS_URL).decode("utf-8"))
    ours = ours_by_end_year(res)
    allk, best = scan(saved, ours)
    at0 = next(r for r in allk if r["offset_years"] == 0)
    at29 = next(r for r in allk if r["offset_years"] == 29)
    out = {"note": "post hoc check of RG1 in step 0.8.1 (2026-12-04); not a re-grade",
           "saved_header": header, "saved_rows": len(saved),
           "saved_years": [min(r["year"] for r in saved), max(r["year"] for r in saved)] if saved else None,
           "offset_0": at0, "offset_29": at29,
           "best_offset": {k: best[k] for k in ("offset_years", "n_compared", "missing", "max_rel_diff")},
           "scan": [{k: r[k] for k in ("offset_years", "n_compared", "max_rel_diff")}
                    for r in allk if r["n_compared"] > 0],
           "verdict": verdict(at0, at29, len(saved)), "zenodo_md5": got}
    with open(outp, "w") as fh:
        json.dump(rz.clean(out), fh, indent=1)
    rz.log("RG1 check:", out["verdict"], "| best offset", out["best_offset"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
