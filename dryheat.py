# dryheat.py - step 0.9.0: is the dry-county result of 0.3.0 about corn or about
# soybeans? (MV2, Munim, Inc.)
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
#
# Pre-registered in PREREG-DRY.md (marker corn-heat-tolerance-0.9.0-dry-prereg).
# Step 0.3.0 (graded 2026-12-02) found T2 = +0.00408 (two-way p = 0.0003) for the
# driest versus the wettest third of eastern US counties: the corn-minus-soybean
# change in extreme-heat loss from 1981-2010 to 2011-2025 was larger in dry
# counties. Its published coefficients already show that corn's own change was
# almost the same in both thirds (+0.00235 dry, +0.00229 wet), while soybeans
# worsened in dry counties (-0.00132) and improved in wet ones (+0.00270). This
# step asks, with the same data, model and terciles, whether that soybean-driven
# pattern survives (a) without 2012, (b) on a balanced panel of counties that grew
# both crops in all three eras (so it is not land entering or leaving the crops),
# (c) the same contrast one era earlier (a placebo), and how it runs across
# precipitation quintiles (reported, not graded).
#
# Reuses the published modules unchanged: cornheat_data, cornheat_model,
# run_cornheat and dtstate from commit 6771a70f; soyheat from commit c609cb8a
# (only adds a restart of the NASS download). Builds missing inputs itself.
#
# 2026-12-04 fix (before any data were read; see docs/note-0.9.0-fix.md): in
# grade_dry, g["gates_passed"] was used before it was assigned, so the function
# raised KeyError and the job stopped at its own unit test (test_grade) on
# 2026-12-04 07:2xZ. The assignment now comes first. No gate, threshold,
# prediction or reading rule changed.

import argparse
import json
import os
import sys

import dtstate as DT
import run_cornheat as R
import soyheat as S

ERAS = R.ERAS                                   # A 1951-1980, B 1981-2010, C 2011-2025
PLACEBO = [("B", 1951, 1980), ("C", 1981, 2010)]  # labels reused: "C - B" = 1981-2010 minus 1951-1980
B_CROP = S.B_CROP
SEASON = "MarAug"
BLOCKS = ("cornD", "soyD", "cornW", "soyW")
GATE_BALANCED_MIN = 200
log = R.log


# ------------------------------------------------------------------ contrasts
def change_w(block, sign=1.0):
    """(C - B) of one block."""
    return {block + ":EDD_C": sign, block + ":EDD_B": -sign}


def add_w(*ws):
    out = {}
    for w in ws:
        for k, v in w.items():
            out[k] = out.get(k, 0.0) + v
    return out


def neg_w(w):
    return {k: -v for k, v in w.items()}


CONTRASTS = {
    "T2": add_w(change_w("cornD"), neg_w(change_w("soyD")), neg_w(change_w("cornW")), change_w("soyW")),
    "corn_dry_minus_wet": add_w(change_w("cornD"), neg_w(change_w("cornW"))),
    "soy_dry_minus_wet": add_w(change_w("soyD"), neg_w(change_w("soyW"))),
    "did_dry": add_w(change_w("cornD"), neg_w(change_w("soyD"))),
    "did_wet": add_w(change_w("cornW"), neg_w(change_w("soyW"))),
    "corn_dry": change_w("cornD"), "corn_wet": change_w("cornW"),
    "soy_dry": change_w("soyD"), "soy_wet": change_w("soyW"),
}


def sig_class(t, pos, neg):
    if t["p"] == t["p"] and t["p"] < 0.05:
        return pos if t["diff"] > 0 else neg
    return "no detectable difference"


# ------------------------------------------------------------------ groups
def county_eras(rows, eras):
    """{era label: set of counties kept by run_cornheat.era_filter}."""
    out = {}
    for e in eras:
        out[e[0]] = {r["fips"] for r in R.era_filter(rows, [e])}
    return out


def balanced_counties(corn, soy, eras=ERAS):
    """Counties kept (>= 2/3 of years) in every era for BOTH crops."""
    sets = list(county_eras(corn, eras).values()) + list(county_eras(soy, eras).values())
    out = set(sets[0])
    for s in sets[1:]:
        out &= s
    return out


def precip_groups(corn_main, k, season=SEASON, y0=1981, y1=2010):
    """Counties of the corn era-B sample in k groups by mean 1981-2010 season
    precipitation, driest first (ties by FIPS); sizes differ by at most one."""
    acc = {}
    for r in corn_main:
        if y0 <= r["year"] <= y1:
            a = acc.setdefault(r["fips"], [0.0, 0])
            a[0] += r["P"][season]
            a[1] += 1
    means = sorted((a[0] / a[1], f) for f, a in acc.items())
    n = len(means)
    groups = []
    for i in range(k):
        part = means[i * n // k:(i + 1) * n // k]
        groups.append({"fips": {f for _, f in part},
                       "mm_min": part[0][0] if part else None, "mm_max": part[-1][0] if part else None})
    return groups


# ------------------------------------------------------------------ fits
def quad_fit(corn, soy, dry, wet, eras=ERAS, season=SEASON):
    """Four stacked blocks (corn/soy x dry/wet), each with its own county-by-era
    fixed effects, state-by-era trends and weather terms; shared (state, year)
    clusters. Returns every contrast in CONTRASTS, two-way and year-clustered."""
    sel = {"cornD": (corn, dry, B_CROP["corn"]), "soyD": (soy, dry, B_CROP["soy"]),
           "cornW": (corn, wet, B_CROP["corn"]), "soyW": (soy, wet, B_CROP["soy"])}
    parts = []
    for name in BLOCKS:
        rows, fs, b = sel[name]
        er = R.era_filter([r for r in rows if r["fips"] in fs], eras)
        if not er:
            raise ValueError("empty block %s" % name)
        parts.append((name, er, eras, b, season))
    jf = S.joint_fit(parts)
    out = {"n": jf["n"], "fallback": jf["fallback"],
           "rows": {p[0]: len(p[1]) for p in parts},
           "counties": {p[0]: {e[0]: len({r["fips"] for r in p[1] if e[1] <= r["year"] <= e[2]})
                               for e in eras} for p in parts},
           "coef": {}}
    for k, w in CONTRASTS.items():
        t = S.contrast(jf, w)
        t["year"] = DT.contrast_v(jf, w, "V2")
        out[k] = t
    for p in parts:
        for e in eras:
            nm = "%s:EDD_%s" % (p[0], e[0])
            if nm in jf["names"]:
                out["coef"][nm] = float(jf["beta"][jf["names"].index(nm)])
    out["T2_class"] = sig_class(out["T2"], "dry-county corn gained", "dry-county corn lost")
    out["corn_class"] = sig_class(out["corn_dry_minus_wet"], "dry corn gained more", "dry corn gained less")
    out["soy_class"] = sig_class(out["soy_dry_minus_wet"], "dry soybeans gained more", "dry soybeans gained less")
    return out


def pair_fit(corn, soy, fs, eras=ERAS, season=SEASON):
    """Corn and soybeans in one group of counties: each crop's C - B and the DiD."""
    parts = []
    for name, rows, b in (("corn", corn, B_CROP["corn"]), ("soy", soy, B_CROP["soy"])):
        er = R.era_filter([r for r in rows if r["fips"] in fs], eras)
        if not er:
            raise ValueError("empty block %s" % name)
        parts.append((name, er, eras, b, season))
    jf = S.joint_fit(parts)
    out = {"n": jf["n"]}
    for k, w in (("corn_change", change_w("corn")), ("soy_change", change_w("soy")),
                 ("did", add_w(change_w("corn"), neg_w(change_w("soy"))))):
        t = S.contrast(jf, w)
        t["year"] = DT.contrast_v(jf, w, "V2")
        out[k] = t
    return out


# ------------------------------------------------------------------ grading
PRED_KEYS = ("DY1_holds_T2_no2012_positive", "DY2_holds_balanced_T2_gained",
             "DY3_holds_balanced_soy_dry_minus_wet_negative",
             "DY4_holds_balanced_corn_no_detectable_difference",
             "DY5_holds_placebo_dry_county_lost")


def grade_dry(res):
    """Pre-registered gates and predictions (PREREG-DRY.md)."""
    bal = res["balanced"]
    g = {
        "GD1_balanced_dry_ge_200": res["balanced_info"]["dry"] >= GATE_BALANCED_MIN,
        "GD2_balanced_wet_ge_200": res["balanced_info"]["wet"] >= GATE_BALANCED_MIN,
        "DY1_T2_no2012": res["no2012"]["T2"]["diff"],
        "DY1_holds_T2_no2012_positive": res["no2012"]["T2"]["diff"] > 0,
        "DY2_class": bal["T2_class"],
        "DY2_holds_balanced_T2_gained": bal["T2_class"] == "dry-county corn gained",
        "DY3_soy_dry_minus_wet": bal["soy_dry_minus_wet"]["diff"],
        "DY3_holds_balanced_soy_dry_minus_wet_negative": bal["soy_dry_minus_wet"]["diff"] < 0,
        "DY4_class": bal["corn_class"],
        "DY4_holds_balanced_corn_no_detectable_difference": bal["corn_class"] == "no detectable difference",
        "DY5_class": res["placebo"]["T2_class"],
        "DY5_holds_placebo_dry_county_lost": res["placebo"]["T2_class"] == "dry-county corn lost",
    }
    # Gates first (2026-12-04 fix: this line used to come after the reading).
    g["gates_passed"] = g["GD1_balanced_dry_ge_200"] and g["GD2_balanced_wet_ge_200"]
    # Pre-registered reading (PREREG-DRY.md), applied mechanically:
    soy_story = (g["DY3_holds_balanced_soy_dry_minus_wet_negative"]
                 and g["DY4_holds_balanced_corn_no_detectable_difference"])
    if not g["gates_passed"]:
        g["reading"] = "gates failed: no reading"
    elif soy_story and g["DY5_holds_placebo_dry_county_lost"]:
        g["reading"] = "soybean see-saw: the dry-wet gap is a soybean pattern that also moved, reversed, before 2011"
    elif soy_story:
        g["reading"] = "soybean story: corn changed alike in dry and wet counties; the gap is soybeans"
    elif g["DY2_holds_balanced_T2_gained"] and not g["DY4_holds_balanced_corn_no_detectable_difference"]:
        g["reading"] = "corn story: dry-county corn itself gained more than wet-county corn"
    else:
        g["reading"] = "unresolved"
    g["predictions_held"] = sum(1 for k in PRED_KEYS if g[k])
    return g


# ------------------------------------------------------------------ pipeline
def stage_model_dry(rows, census, out):
    main = {c: R.era_filter(rows[c], ERAS) for c in ("corn", "soy")}
    dry, wet, tinfo = DT.precip_terciles(main["corn"])
    res = {"census": census, "eras": ERAS, "placebo_eras": PLACEBO, "thresholds": B_CROP,
           "season": SEASON, "terciles": tinfo}

    res["full"] = quad_fit(main["corn"], main["soy"], dry, wet)
    log("full T2:", res["full"]["T2"]["diff"], res["full"]["T2"]["p"])
    res["no2012"] = quad_fit([r for r in main["corn"] if r["year"] != 2012],
                             [r for r in main["soy"] if r["year"] != 2012], dry, wet)
    log("no2012 T2:", res["no2012"]["T2"]["diff"], res["no2012"]["T2"]["p"])

    bal = balanced_counties(main["corn"], main["soy"])
    res["balanced_info"] = {"counties": len(bal), "dry": len(bal & dry), "wet": len(bal & wet)}
    res["balanced"] = quad_fit(main["corn"], main["soy"], dry & bal, wet & bal)
    log("balanced:", json.dumps(res["balanced_info"]), res["balanced"]["T2_class"],
        res["balanced"]["corn_class"], res["balanced"]["soy_class"])

    pl = {c: R.era_filter(rows[c], PLACEBO) for c in ("corn", "soy")}
    res["placebo"] = quad_fit(pl["corn"], pl["soy"], dry, wet, eras=PLACEBO)
    log("placebo T2:", res["placebo"]["T2"]["diff"], res["placebo"]["T2"]["p"])

    rob = {}
    rob["balanced_no2012"] = quad_fit([r for r in main["corn"] if r["year"] != 2012],
                                      [r for r in main["soy"] if r["year"] != 2012], dry & bal, wet & bal)
    rob["AprSep"] = quad_fit(main["corn"], main["soy"], dry, wet, season="AprSep")
    q = []
    for i, grp in enumerate(precip_groups(main["corn"], 5)):
        try:
            pf = pair_fit(main["corn"], main["soy"], grp["fips"])
        except (ValueError, ZeroDivisionError) as e:
            pf = {"error": str(e)}
        pf.update({"quintile": i + 1, "counties": len(grp["fips"]),
                   "mm_min": grp["mm_min"], "mm_max": grp["mm_max"]})
        q.append(pf)
    rob["quintiles"] = q
    res["robustness"] = rob

    res["grades"] = grade_dry(res)
    with open(os.path.join(out, "dryheat_results.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    log("grades:", json.dumps(res["grades"], indent=1, default=float))
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--y0", type=int, default=1951)
    ap.add_argument("--y1", type=int, default=2025)
    a = ap.parse_args(argv)
    ddir = os.path.join(a.data_dir, "cornheat")
    sdir = os.path.join(ddir, "soy")
    os.makedirs(sdir, exist_ok=True)
    os.makedirs(a.out_dir, exist_ok=True)
    keep = R.east_sample(R.load_geo(R.stage_geo(ddir)))
    log("east sample counties:", len(keep))
    if not os.path.exists(os.path.join(sdir, "nass_cornsoy_county.tsv")):
        S.stage_nass_two(sdir, a.out_dir)
    S.ensure_weather(ddir, a.y0, a.y1, keep)
    rows, census = S.load_panels(ddir, sdir, keep, a.y0, a.y1)
    log("panels:", census)
    stage_model_dry(rows, census, a.out_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
