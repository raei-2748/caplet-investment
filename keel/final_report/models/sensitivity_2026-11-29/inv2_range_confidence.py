"""Investigation 2 (Sun 29 Nov 2026): how likely is Laura's actual 2033 facility contribution to fall inside the range
she announces under the existing 2031 rule? And how does what she contributes differ from what she has? MODEL.

Run from the repo root:  python3 -I keel/final_report/models/sensitivity_2026-11-29/inv2_range_confidence.py
Writes results_inv2.json beside this file.

The rule is the register's and the IPS's, unchanged (completion.rule; NUMBERS 0 and 4): nothing is stated before the
January 2031 move; the bottom is what the floor bought in January 2028 pays if no more interest is earned, after fees,
less 0.5%, rounded down to $5,000; the top adds the half of VT moved into the late-2032 fund. The 2033 contribution is
the lower of what the two fund purchases pay and the stated top (NUMBERS 4, "One definition"); anything above the top,
and the half of VT promised to no one, stay Laura's.

So the contribution can never exceed the top. It falls inside the range exactly when what the funds pay is at least
the stated bottom, and it equals the top when they pay at least the top. The question is therefore what the funds pay,
in worlds the rule does not assume:
  forwards       each path's own rates after its purchases (the register's payout);
  zero           cash waiting earns nothing from each purchase on (the 0.15% ETF fee charged; the rule's own basis,
                 before its 0.5% cut);
  zero + cost x  the same, with fund costs beyond the 0.07% fee of x = 0.5%, 0.75%, 1% or 2% of value;
  forwards + x   each path's own rates, with the same extra costs.
Three sets of futures, all built by the register's own functions, as range_margin.py builds them (its world_* code is
reused from its source, nothing it writes is touched): the house model (200,000 paths, seed 2033), US stock history
(1,770 five-year windows since 1871, rates at today's forwards) and the joint replay of rates and stocks (585 windows).
"""
import ast
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import E, P, C, HERE, NUM, fmt   # noqa: E402

# ---- reuse range_margin.py's world builders from its source (functions only; its top-level run is skipped)
src = (NUM / "range_margin.py").read_text()
tree = ast.parse(src)
keep = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in
        ("joint_setup", "world_house", "world_history", "world_joint")]
ns = {"__file__": str(NUM / "range_margin.py"), "ast": ast, "np": np, "E": E, "P": P, "C": C, "HERE": NUM,
      "MARGIN": C.design()["margin"], "MF": C.margin_fn(), "c": C.c}
exec(compile(ast.Module(body=keep, type_ignores=[]), "range_margin_worlds", "exec"), ns)

worlds = {"house": ns["world_house"](), "history": ns["world_history"]()}
worlds["joint"] = ns["world_joint"](ns["joint_setup"]())

# the house model's half kept (for wealth against contribution): plan.run on the same draws
_d = P.draws()
_H = P.run(C.c, C.design()["margin"], None, 150_000.0, *_d, C.margin_fn())
worlds["house"]["kept"] = np.asarray(_H["kept33"], float)
_HS = P.history(C.c, margin=C.design()["margin"], margin_fn=C.margin_fn())
worlds["history"]["kept"] = np.asarray(_HS["kept33"], float)

COSTS = (0.005, 0.0075, 0.01, 0.02)


def share(m):
    return float(np.mean(m))


def q(a, ps=(5, 50, 95)):
    return [float(np.percentile(a, p)) for p in ps]


out = {"stamp": {"run": "Sun 29 Nov 2026 (Sydney)", "rule": C.RULE_VERSION, "engine": "keel/final_report/numbers"}}
for name, w in worlds.items():
    B, T = np.asarray(w["B"], float), np.asarray(w["T"], float)
    pay = np.asarray(w["pay"], float)
    Z = np.asarray(w["Fz"], float) + np.asarray(w["Mz"], float)      # zero-interest payout before the 0.5% cut
    n = B.size
    o = {"futures": n, "label": w["label"]}
    # what will be announced, seen from today
    o["announced"] = {
        "P_exactly_95k_to_115k": share((B == 95_000) & (T == 115_000)),
        "P_top_at_least_115k": share(T >= 115_000), "P_top_below_95k": share(T < 95_000),
        "P_bottom_at_least_95k": share(B >= 95_000), "P_one_figure_range": share(T == B),
        "bottom_p5_p50_p95": [float(np.percentile(B, p, method="lower")) for p in (5, 50, 95)],
        "top_p5_p50_p95": [float(np.percentile(T, p, method="lower")) for p in (5, 50, 95)],
        "width_p5_p50_p95": [float(np.percentile(T - B, p, method="lower")) for p in (5, 50, 95)],
    }
    # the contribution against the range it was announced with
    tests = {"forwards": pay, "zero": Z}
    for x in COSTS:
        tests[f"zero_less_{x:.4f}"] = Z * (1 - x)
        tests[f"forwards_less_{x:.4f}"] = pay * (1 - x)
    conf = {}
    for k, p in tests.items():
        gift = np.minimum(p, T)
        below = p < B - 0.5
        under_top = p < T - 0.5
        conf[k] = {"P_contribution_inside_range": 1 - share(below), "P_contribution_equals_top": 1 - share(under_top),
                   "P_below_bottom": share(below), "largest_gap_below_bottom": float((B - p)[below].max()) if below.any() else 0.0,
                   "P_below_top_but_inside": share(under_top & ~below),
                   "largest_gap_below_top": float((T - p)[under_top].max()) if under_top.any() else 0.0,
                   "contribution_p5_p50_p95": q(gift)}
    o["confidence"] = conf
    # the contribution is the stated top (forwards); probability the 2033 figure itself is at least $95k / $115k
    gift = np.minimum(pay, T)
    o["contribution_today"] = {"P_at_least_95k": share(gift >= 95_000 - 0.5), "P_at_least_115k": share(gift >= 115_000 - 0.5),
                               "P_payout_below_95k": share(pay < 95_000), "p5_p50_p95": q(gift)}
    # wealth against contribution
    if "kept" in w:
        kept = w["kept"]
        wealth = pay + kept
        flex = kept + pay - gift
        o["wealth_vs_contribution"] = {
            "facility_wealth_p5_p50_p95": q(wealth), "contribution_p5_p50_p95": q(gift),
            "laura_keeps_p5_p50_p95": q(flex), "share_contributed_p5_p50_p95": q(gift / wealth),
            "funds_pay_p5_p50_p95": q(pay), "above_top_joins_flexibility_p5_p50_p95": q(pay - gift)}
    out[name] = o

(HERE / "results_inv2.json").write_text(json.dumps(out, indent=1))

for name in worlds:
    o = out[name]
    print(f"\n== {name} ({o['futures']:,} futures)")
    print(" announced:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in o["announced"].items()})
    for k, v in o["confidence"].items():
        print(f"  {k:22s} inside {v['P_contribution_inside_range']:.5f}  = top {v['P_contribution_equals_top']:.4f}  "
              f"below bottom {v['P_below_bottom']:.5f} (max {fmt(v['largest_gap_below_bottom'])})  "
              f"under top max {fmt(v['largest_gap_below_top'])}")
    print(" contribution today:", o["contribution_today"])
    if "wealth_vs_contribution" in o:
        print(" wealth vs contribution:", {k: [round(x, 3) if x < 2 else round(x) for x in v] for k, v in o["wealth_vs_contribution"].items()})
