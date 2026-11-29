"""Independent audit of keel/final_report/models/sensitivity_2026-11-29 (Sun 29 Nov 2026, Sydney). MODEL.
Reuses the register engine (keel/final_report/numbers/) and the audited scripts' world builders, unchanged; adds only
tests of what their results mean. Run from the repo root:
    python3 -I keel/final_report/models/sensitivity_audit_2026-11-29/audit_checks.py   (writes results_audit.json)
"""
import ast, json, math, sys
from datetime import date
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
NUM = HERE.parents[1] / "numbers"
sys.path.insert(0, str(NUM))
import engine as E, plan as P, completion as C   # noqa: E402

out = {}
# ---------------------------------------------------------------- Q1/Q2: is "100% inside the range" built in?
src = (NUM / "range_margin.py").read_text()
keep = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name in ("world_house", "world_history")]
ns = {"__file__": str(NUM / "range_margin.py"), "np": np, "E": E, "P": P, "C": C, "HERE": NUM,
      "MARGIN": C.design()["margin"], "MF": C.margin_fn(), "c": C.c}
exec(compile(ast.Module(body=keep, type_ignores=[]), "rm", "exec"), ns)
H = ns["world_house"](); HS = ns["world_history"]()
q = lambda a, ps=(0, 1, 5, 50, 95): [float(np.percentile(a, p)) for p in ps]
for name, w in (("house", H), ("history", HS)):
    B, T, pay = (np.asarray(w[k], float) for k in ("B", "T", "pay"))
    Z = np.asarray(w["Fz"], float) + np.asarray(w["Mz"], float)
    Fz = np.asarray(w["Fz"], float)
    o = {"n": int(B.size),
         "distinct_bottoms": int(np.unique(B).size), "distinct_tops": int(np.unique(T).size),
         # construction: pay >= Z (interest cannot be negative) and T <= Z*(1-0.5%) (the rule), so pay >= T always
         "min_pay_over_Z": float((pay / Z).min()), "share_pay_below_Z": float(np.mean(pay < Z)),
         "share_T_above_Z_less_haircut": float(np.mean(T > Z * (1 - C.HAIRCUT) + 1e-6)),
         # rounding slack: how far the stated top sits below the zero-interest value after the haircut, as % of Z
         "rounding_slack_pct_of_Z_p0_p1_p5_p50_p95": [x * 100 for x in q((Z * (1 - C.HAIRCUT) - T) / Z)],
         "rounding_slack_dollars_p5_p50_p95": q(Z * (1 - C.HAIRCUT) - T, (5, 50, 95)),
         # cost beyond the fee the stated top survives: at zero interest, and at the path's own rates
         "cost_tolerance_zero_interest_pct_p0_p1_p5_p50": [x * 100 for x in q(1 - T / Z, (0, 1, 5, 50))],
         "cost_tolerance_own_rates_pct_p0_p1_p5_p50": [x * 100 for x in q(1 - T / pay, (0, 1, 5, 50))],
         "cost_tolerance_bottom_zero_interest_pct_p0_p1_p5_p50": [x * 100 for x in q(1 - B / Z, (0, 1, 5, 50))],
         }
    # 0.75% at zero interest: under the top exactly when the rounding slack is under 0.25% of Z
    under = Z * (1 - 0.0075) < T - 0.5
    slack_rule = (Z * (1 - C.HAIRCUT) - T) < 0.0025 * Z - 0.5
    o["share_under_top_075"] = float(under.mean()); o["share_slack_below_025pct"] = float(slack_rule.mean())
    o["agreement_of_the_two"] = float(np.mean(under == slack_rule))
    o["rounding_lottery_estimate"] = float(np.mean(np.minimum(0.0025 * Z / C.STEP, 1)))
    below_b = Z * (1 - 0.0075) < B - 0.5
    o["share_under_bottom_075"] = float(below_b.mean())
    # either end short (the draft's "one case in ten"): floor alone below the bottom OR floor+moved below the top
    either = (Fz * (1 - 0.0075) < B - 0.5) | under
    o["share_either_end_short_075"] = float(either.mean()); o["share_floor_alone_below_bottom_075"] = float(np.mean(Fz * (1 - 0.0075) < B - 0.5))
    o["largest_under_top_075"] = float((T - Z * (1 - 0.0075))[under].max()) if under.any() else 0.0
    out["range_" + name] = o

# ---------------------------------------------------------------- Q2: the ten payments at 0.75% / 1% fund costs
D = C.design(); OWN, POOL = D["own"], D["pool"]
pay10 = {}
for x in (0.005, 0.0075, 0.01):
    ins = C.cost_cut(C.I, x)
    for lab, w in (("zero_interest", C.ZERO), ("table2_standard", C.FEEW), ("forwards", C.BASE)):
        paid, _, _, left = C.ledger(w, OWN, POOL, ins)
        sh = {y: round(E.PAYMENT - v, 2) for y, v in paid.items() if E.PAYMENT - v > 0.5}
        pay10[f"cost_{x}_{lab}"] = {"short_total": round(sum(E.PAYMENT - v for v in paid.values()), 2),
                                    "short_by_year": sh, "left_after_2042": round(left, 2)}
out["ten_payments_fund_costs"] = pay10

# ---------------------------------------------------------------- Q4: the reserve's 1 Jan 2033 value is not locked
c, I = C.c, C.I
ON = E.J33
def reserve_value(world, s):
    """Money received by ON (at `world`'s waiting rate) + flows after ON discounted at forwards shifted by s."""
    tot = 0.0
    for units in (OWN, POOL):
        for y, u in units.items():
            if u <= 0.5: continue
            for d, a, k in E.rung_flows(I[y], world):
                if d <= ON:
                    if units is OWN:
                        tot += u * a * world.grow(d, ON)
                else:
                    tot += u * a * c.P(d) / c.P(ON) * math.exp(-s * E.yf(d, ON))
    tot += C.pool_buckets(POOL, world)[2033]
    return tot
res = {}
for s in (-0.02, -0.01, 0.0, 0.01, 0.02):
    res[f"{int(s*1e4)}bp"] = {"forwards_basis": reserve_value(C.BASE, s), "figure1_fee_basis": reserve_value(C.FEEW, s)}
liab = {s: sum(E.PAYMENT * c.P(date(y, 1, 1)) / c.P(ON) * math.exp(-s * E.yf(date(y, 1, 1), ON)) for y in E.YEARS)
        for s in (-0.02, -0.01, 0.0, 0.01, 0.02)}
for s, v in liab.items():
    res[f"{int(s*1e4)}bp"]["ten_payments_value"] = v
    res[f"{int(s*1e4)}bp"]["ratio_forwards_basis"] = res[f"{int(s*1e4)}bp"]["forwards_basis"] / v
out["reserve_2033_yield_shift"] = res

# ---------------------------------------------------------------- Q5: $28,682 vs $28,624
Hrun = P.run(C.c, C.design()["margin"], None, 150_000.0, *P.draws(), C.margin_fn())
r = C.rule(Hrun, *(lambda d: (d[0] + d[1], d[0] + d[1] + d[2]))(P.draws()))
flex = np.asarray(Hrun["kept33"]) + r["payout"] - r["gift"]
cen = P.run(C.c, C.design()["margin"], None, 150_000.0, margin_fn=C.margin_fn()); rc = C.rule(cen)
out["flexibility"] = {"central_path": float(cen["kept33"] + rc["payout"] - rc["gift"]),
                      "central_half_kept": float(cen["kept33"]), "central_excess": float(rc["payout"] - rc["gift"]),
                      "house_median": float(np.median(flex)),
                      "house_median_half_kept": float(np.median(Hrun["kept33"])),
                      "house_median_excess": float(np.median(r["payout"] - r["gift"])),
                      "house_share_below_central": float(np.mean(flex < float(cen["kept33"] + rc["payout"] - rc["gift"])))}

(HERE / "results_audit.json").write_text(json.dumps(out, indent=1, default=str))
print(json.dumps(out, indent=1, default=str))
