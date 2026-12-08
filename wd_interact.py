# wd_interact.py - post hoc note to step 0.11.0 (wdecomp) of corn-heat-tolerance.
# By MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name.
# Licence: Apache-2.0.
#
# NOT a pre-registered test and NOT a re-grade of 0.11.0. Written 2026-12-08 after 0.11.0 was
# graded. The graded cells show that soybeans' county-mean fall appears only when BOTH own
# county slopes (switch nuis) AND equal weights (switch eq) are on; either alone leaves R
# near the pooled value. This script measures that interaction,
#
#     I = R(nuis, eq) - R(nuis) - R(eq) + R(pooled)        (shift off; shift is nested in eq)
#
# at the point estimate (from the 8 published cells) and in each of the 200 published
# bootstrap draws. The draws store only the three Shapley values and the three steps of the
# fixed path P -> nuis -> shift -> eq; with shift nested in eq (cells 6 = 4, 7 = 5) those six
# numbers determine every cell difference, so the cells are rebuilt exactly (see solve()).
#
# Standard library only. Usage:
#   python wd_interact.py --results docs/results/wdecomp_results.json --out out/wd_interact.json
#   python wd_interact.py --url <raw GitHub URL> --wait-min 180 --out out/wd_interact.json

import argparse
import json
import math
import sys
import time
import urllib.request

VERSION = "0.11.0-interaction-note-1"
URL = ("https://raw.githubusercontent.com/munimtechnologies/corn-heat-tolerance/main/"
       "docs/results/wdecomp_results.json")


def solve(phi_n, phi_s, phi_e, p_n, p_s, p_e):
    """Cell differences d_m = R(mask m) - R(mask 0) from the 3 Shapley values and 3 path steps.

    Masks: bit0 nuis, bit1 shift, bit2 eq; shift is nested in eq, so R6 = R4 and R7 = R5.
    path: p_n = d1, p_s = d3 - d1, p_e = d7 - d3 = d5 - d3.
    phi_s = d2/3 + (d3 - d1)/6                                   (terms with eq on vanish)
    phi_e = d4/3 + (d5 - d1)/6 + (d4 - d2)/6 + (d5 - d3)/3
    phi_n is not needed (efficiency: phi_n + phi_s + phi_e = d5); it is returned as a check.
    """
    d1 = p_n
    d3 = p_n + p_s
    d5 = d3 + p_e
    d2 = 3.0 * phi_s - (d3 - d1) / 2.0
    d4 = 2.0 * (phi_e - (d5 - d1) / 6.0 + d2 / 6.0 - (d5 - d3) / 3.0)
    eff_gap = (phi_n + phi_s + phi_e) - d5
    return {"d1": d1, "d2": d2, "d3": d3, "d4": d4, "d5": d5, "efficiency_gap": eff_gap}


def parts(d):
    """Main effects at the pooled corner and their interaction."""
    main_nuis, main_eq, total = d["d1"], d["d4"], d["d5"]
    inter = total - main_nuis - main_eq
    return {"main_nuis": main_nuis, "main_eq": main_eq, "interaction": inter, "total": total,
            "interaction_share": (inter / total) if total != 0 else None}


def pct(xs, q):
    """Linear-interpolation percentile (numpy's default); q in [0, 1]."""
    s = sorted(xs)
    if not s:
        return None
    pos = q * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def crop_note(c):
    dec = c["decomposition"]
    cells = {cell["mask"]: cell["R"] for cell in dec["cells"]}
    d_cells = {"d%d" % m: cells[m] - cells[0] for m in (1, 2, 3, 4, 5)}
    sh, pa = dec["shapley"], dec["path"]
    d_solved = solve(sh["nuis"], sh["shift"], sh["eq"], pa["nuis"], pa["shift"], pa["eq"])
    check = max(abs(d_solved[k] - d_cells[k]) for k in d_cells)
    point = parts(d_cells)
    point.update({"R_pooled": cells[0], "R_nuis_only": cells[1], "R_eq_only": cells[4],
                  "R_nuis_and_eq": cells[5]})
    boot = [parts(solve(*row)) for row in c["bootstrap"]["draws"]]
    eff = max(abs(solve(*row)["efficiency_gap"]) for row in c["bootstrap"]["draws"])
    keys = ("main_nuis", "main_eq", "interaction", "total", "interaction_share")
    out = {"point": point, "solve_vs_cells_max_abs_gap": check,
           "boot_efficiency_max_abs_gap": eff, "draws": len(boot),
           "p05_p95": {k: [pct([b[k] for b in boot if b[k] is not None], 0.05),
                           pct([b[k] for b in boot if b[k] is not None], 0.95)] for k in keys},
           "draws_interaction_negative": sum(1 for b in boot if b["interaction"] < 0),
           "draws_interaction_largest_part": sum(
               1 for b in boot if abs(b["interaction"]) > max(abs(b["main_nuis"]), abs(b["main_eq"])))}
    return out


def load(path=None, url=None, wait_min=0.0):
    if path:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    deadline = time.time() + 60.0 * wait_min
    while True:
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                data = json.loads(r.read().decode("utf-8"))
            if data.get("version") == "0.11.0" and "grades" in data:
                return data
        except Exception as e:  # noqa: BLE001 - network or not yet published
            print("wait: %s" % e, file=sys.stderr)
        if time.time() > deadline:
            raise SystemExit(2)
        time.sleep(300)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--results")
    ap.add_argument("--url", default=URL)
    ap.add_argument("--wait-min", type=float, default=0.0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    res = load(a.results, None if a.results else a.url, a.wait_min)
    note = {"version": VERSION, "post_hoc": True, "regrades_nothing": True,
            "source": a.results or a.url, "prereg_marker": res.get("prereg_marker"),
            "graded_reading": res["grades"]["reading"]}
    for crop in ("soy", "corn"):
        note[crop] = crop_note(res[crop])
    import os
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(note, f, indent=1)
    for crop in ("soy", "corn"):
        p = note[crop]["point"]
        print("%s main_nuis %.4f main_eq %.4f interaction %.4f total %.4f share %.3f | "
              "p05_p95 interaction %s | neg %d largest %d of %d | check %.1e" % (
                  crop, p["main_nuis"], p["main_eq"], p["interaction"], p["total"],
                  p["interaction_share"], note[crop]["p05_p95"]["interaction"],
                  note[crop]["draws_interaction_negative"],
                  note[crop]["draws_interaction_largest_part"], note[crop]["draws"],
                  note[crop]["solve_vs_cells_max_abs_gap"]))
    if any(note[c]["solve_vs_cells_max_abs_gap"] > 1e-9 for c in ("soy", "corn")):
        print("CHECK FAILED: rebuilt cells differ from the published cells", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
