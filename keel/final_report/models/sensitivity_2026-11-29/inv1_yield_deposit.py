"""Investigation 1 (Sun 29 Nov 2026): Treasury yields 0, 50, 100 and 200 basis points lower before the purchases,
crossed with a 2028 deposit of $150,000, $112,500, $75,000 or $0. MODEL, central path (VT at 7.5% a year).

Run from the repo root:  python3 -I keel/final_report/models/sensitivity_2026-11-29/inv1_yield_deposit.py
Writes results_inv1.json beside this file.

Two timings of the fall, because "before the 2027 and 2028 purchases" can mean either:
  A  the fall happens before 1 Jan 2027 and lasts (the ten, the extra Treasuries and the floor are all bought on the
     lower curve; afterwards rates follow that curve's forwards). This is NUMBERS section 5's case, priced exactly
     (completion.shifted: every instrument re-sized on the shifted curve).
  B  the ten are bought on the 6 Nov 2026 curve and the fall happens during 2027, before the January 2028 purchases
     (afterwards rates follow today's forwards less the fall). This is NUMBERS section 5's "fall during 2027" case,
     priced as the register prices it (plan.run with completion.margin_fn: the unbought tail by its duration, the extra
     Treasuries repriced exactly).

The IPS's order of purchase is kept (FINAL_IPS l.13-15, Keel's readings in NUMBERS 4 and 5): the 2028 deposit first
completes the ten, then buys the extra Treasuries (the escrow standard), then "most" goes to the late-2032 fund (the
floor: the larger of 73.3% of what is left and just over half the deposit, or all of what is left if less), the rest to
VT. If the deposit cannot finish the ten, the unbought part is the earliest rungs (longest bought first, NUMBERS 1).
If it finishes the ten but not the extra Treasuries, it buys that share of each extra holding (run_numbers.py's
partial-deposit convention).

Operating adequacy is reported three ways:
  forwards      every waiting dollar earns the curve's forward rates (the ladder's own sizing standard);
  zero          waiting money earns nothing (no fee);
  standard      Table 2's standard: nothing earns interest, every waiting dollar pays 0.15% a year, every iBond fund
                flow 0.5% smaller (the escrow standard the extra Treasuries are sized to).
Facility capacity: what is left for the building, the floor money, VT, what the floor pays by Dec 2032, the 2031
range under the register's rule (completion.rule), the 2033 contribution (the lower of what the funds pay and the
stated top), and her flexibility (the half kept plus anything above the top) on 1 Jan 2033.
"""
import json
import math
from datetime import date

import numpy as np

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import E, P, C, HERE, fmt

c = C.c
FALLS = (0.0, 0.005, 0.01, 0.02)
DEPOSITS = (150_000.0, 112_500.0, 75_000.0, 0.0)
SHARE = E.ASSUMPTIONS["floor_share"]
FEE, VFEE = E.ASSUMPTIONS["fund_fee"], E.ASSUMPTIONS["vt_fee"]
END = date(2032, 12, 15)
TAU_F, TAU_M = E.yf(END, E.J28), E.yf(END, E.J31)
G3, G2 = 1.075 ** 3 * (1 - VFEE) ** 3, 1.075 ** 2 * (1 - VFEE) ** 2


def remove_earliest(units, insts, amount):
    """Take `amount` (1 Jan 2027 money) off the earliest rungs: the part of the ten the first deposit cannot buy."""
    u = dict(units)
    for y in E.YEARS:
        if amount <= 1e-9:
            break
        v = u[y] * insts[y].price
        cut = min(v, amount)
        u[y] -= cut / insts[y].price
        amount -= cut
    return u


def adequacy(own, pool, insts, world_fwd):
    std_insts = C.cost_cut(insts)
    out = {}
    for lab, w, ins in (("forwards", world_fwd, insts), ("zero", C.ZERO, insts), ("standard", C.FEEW, std_insts)):
        paid, _, _, left = C.ledger(w, own, pool, ins)
        sh = {y: E.PAYMENT - v for y, v in paid.items() if E.PAYMENT - v > 0.5}
        out[lab] = {"short_total": sum(E.PAYMENT - v for v in paid.values()), "short_by_year": sh,
                    "first_year_short": min(sh) if sh else None, "left_after_2042": left}
    return out


def facility(R, dep, zF, zM, yF, yM):
    if dep <= 0 or R <= 0:
        return {k: 0.0 for k in ("left_for_building", "floor_money", "vt_bought", "floor_pays", "moved_pays",
                                 "bottom_raw", "bottom", "top_raw", "top", "funds_pay", "contribution", "excess",
                                 "half_kept", "flexibility")} | {"most_binds": False}
    fm = max(SHARE * R, min(R, dep / 2 + 1.0))
    vt = R - fm
    floor = fm * math.exp(yF * TAU_F) * (1 - FEE) ** TAU_F
    mm = vt * G3 / 2
    moved = mm * math.exp(yM * TAU_M) * (1 - FEE) ** TAU_M
    kept = mm * G2
    b_raw = fm * zF * (1 - C.HAIRCUT)
    t_raw = (fm * zF + mm * zM) * (1 - C.HAIRCUT)
    bottom, top = float(C.down(b_raw)), float(C.down(t_raw))
    pay = floor + moved
    gift = min(pay, top)
    return {"left_for_building": R, "floor_money": fm, "most_binds": bool(fm > SHARE * R + 1e-6), "vt_bought": vt,
            "floor_pays": floor, "moved_pays": moved, "bottom_raw": b_raw, "bottom": bottom, "top_raw": t_raw,
            "top": top, "funds_pay": pay, "contribution": gift, "excess": pay - gift, "half_kept": kept,
            "flexibility": kept + pay - gift}


def case_A(s, dep):
    """Fall s before 1 Jan 2027, lasting; everything re-sized exactly on the shifted curve."""
    b = C.shifted(-s)
    cc = E.Curve(c.par, shift=-s) if s else c
    insts = b["insts"]
    carry = math.exp(cc.fwd(E.J27, E.J28) * E.T01)
    tail27 = max(b["plain_cost"] - 300_000.0, 0.0)          # 1 Jan 2027 money
    back27 = b["H_plain"]["margin"]
    need_ladder, need_std = tail27 * carry, (tail27 + back27) * carry
    dep27 = dep / carry
    unbought = max(tail27 - dep27, 0.0)
    own = remove_earliest(b["plain"], insts, unbought)
    frac = 0.0 if dep27 <= tail27 else min((dep27 - tail27) / back27, 1.0)
    pool = {y: u * frac for y, u in b["H_plain"]["backstop"].items()}
    R = dep - need_std if dep >= need_std else 0.0
    fac = facility(R, dep, float(C.zero_per_dollar(E.J28, -s)), float(C.zero_per_dollar(E.J31, -s)),
                   cc.fwd(E.J28, END), cc.fwd(E.J31, END))
    return {"ten_cost_jan2027": b["plain_cost"], "extra_treasuries_cost_jan2027": back27,
            "completion_ladder_jan2028": need_ladder, "completion_standard_jan2028": need_std,
            "ladder_unbought_jan2027": unbought, "extra_treasuries_share_bought": frac,
            "adequacy": adequacy(own, pool, insts, E.Reinvest(cc)), "facility": fac}


MF = C.margin_fn()
S0 = P.setup(c)


def case_B(s, dep):
    """Ten bought on 6 Nov 2026 forwards; a fall s during 2027, before the January 2028 purchases."""
    r = P.run(c, d1=-s, deposit=dep, margin_fn=MF)
    complete = float(r["complete"])
    tail27 = max(float(S0["c27"]) - 300_000.0, 0.0)
    r01 = max(S0["f01"], 0.001) * E.T01
    tail28 = tail27 * math.exp(-S0["tail_dur"] * (-s)) * math.exp(r01)
    back28 = complete - tail28
    unbought28 = max(tail28 - dep, 0.0)
    own = remove_earliest(C.PLAIN, C.I, unbought28 / tail28 * tail27 if tail28 else 0.0)
    frac = 0.0 if dep <= tail28 else min((dep - tail28) / back28, 1.0)
    pool = {y: u * frac for y, u in C.BACKSTOP.items()}
    R = dep - complete if dep >= complete else 0.0
    fac = facility(R, dep, float(C.zero_per_dollar(E.J28, -s)), float(C.zero_per_dollar(E.J31, -s)),
                   S0["fF"] - s, S0["fM"] - s)
    # cross-check against plan.run + completion.rule on the same path
    rr = C.rule(r, -s, -s)
    chk = {"floor_pays_planrun": float(r["floor"]), "top_planrun": float(rr["top"]), "bottom_planrun": float(rr["bottom"])}
    return {"completion_ladder_jan2028": tail28, "completion_standard_jan2028": complete,
            "ladder_unbought_jan2028": unbought28, "extra_treasuries_share_bought": frac,
            "adequacy": adequacy(own, pool, C.I, E.Reinvest(c, "shift", s)), "facility": fac, "check_planrun": chk}


out = {"stamp": {"run": "Sun 29 Nov 2026 (Sydney)", "curve": "6 Nov 2026 close", "engine": "keel/final_report/numbers",
                 "path": "central: VT 7.5% a year; rates at forwards of the (shifted) curve after the fall"},
       "A_fall_before_jan2027": {}, "B_fall_during_2027": {}}
for s in FALLS:
    for dep in DEPOSITS:
        key = f"fall_{int(round(s*1e4))}bp_deposit_{int(dep)}"
        out["A_fall_before_jan2027"][key] = case_A(s, dep)
        out["B_fall_during_2027"][key] = case_B(s, dep)

# reproduce the register (NUMBERS 5, results_2026-11-17.json C6) where it overlaps
reg = json.load(open(C.HERE / "results_2026-11-17.json"))["C6"]
diffs = []
for s in FALLS:
    rk = f"fall_{int(round(s*1e4))}bp"
    for dep in (150_000.0, 112_500.0, 75_000.0):
        mine = out["A_fall_before_jan2027"][f"{rk}_deposit_{int(dep)}"]["facility"]
        theirs = reg[rk][str(int(dep))]
        for a, b_ in (("floor_money", "floor_money"), ("floor_pays", "floor_payout"), ("bottom", "stated_bottom")):
            diffs.append(abs(mine[a] - theirs[b_]))
    diffs.append(abs(out["A_fall_before_jan2027"][f"{rk}_deposit_150000"]["completion_standard_jan2028"] - reg[rk]["with_standard"]))
for s in (0.005, 0.01, 0.02):
    diffs.append(abs(out["B_fall_during_2027"][f"fall_{int(s*1e4)}bp_deposit_150000"]["completion_standard_jan2028"]
                     - reg[f"fall_during_2027_{int(s*1e4)}bp"]["completion_jan2028"]))
out["register_check_max_abs_diff_dollars"] = max(diffs)

(HERE / "results_inv1.json").write_text(json.dumps(out, indent=1, default=str))

print("register check, largest difference:", fmt(out["register_check_max_abs_diff_dollars"]))
for case in ("A_fall_before_jan2027", "B_fall_during_2027"):
    print(f"\n{case}")
    print("fall | deposit | completion (std) | ten short at fwd / zero / std (first year) | left for bldg | floor $ | VT | "
          "floor pays | range | contribution | flexibility")
    for key, v in out[case].items():
        a, f = v["adequacy"], v["facility"]
        sh = " / ".join(f"{fmt(a[w]['short_total'])}" + (f" ({a[w]['first_year_short']})" if a[w]['first_year_short'] else "")
                        for w in ("forwards", "zero", "standard"))
        rng = (f"{fmt(f['bottom'])}-{fmt(f['top'])}" if f["top"] > f["bottom"] else fmt(f["bottom"])) if f["top"] else "-"
        print(key, "|", fmt(v["completion_standard_jan2028"]), "|", sh, "|", fmt(f["left_for_building"]), "|",
              fmt(f["floor_money"]), "|", fmt(f["vt_bought"]), "|", fmt(f["floor_pays"]), "|", rng, "|",
              fmt(f["contribution"]), "|", fmt(f["flexibility"]))
