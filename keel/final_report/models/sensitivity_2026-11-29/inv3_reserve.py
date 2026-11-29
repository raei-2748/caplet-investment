"""Investigation 3 (Sun 29 Nov 2026): the operating reserve on 1 Jan 2033, before the first payment: its value and its
precise composition, holding by holding. MODEL.

Run from the repo root:  python3 -I keel/final_report/models/sensitivity_2026-11-29/inv3_reserve.py
Writes results_inv3.json beside this file.

The design is the register's call (completion.py, H_plain): the ten rungs bought in January 2027 at their plain size
(the 2033 rung's last $2,287 completed in January 2028) and the extra Treasuries bought with the first $36,774 of the
January 2028 deposit (more IBTQ, IBTR and the five bonds). Values follow reserve.py exactly (money already received,
grown at the rate locked when it arrived; flows still to come, discounted on the 6 Nov 2026 curve's forwards), so the
total reproduces results_reserve_2026-11-17.json's $445,655. What is new here is the split that reserve.py lumps
together: each holding's own position (its flows still to come) apart from the cash its coupons and distributions have
already paid, which the plan keeps in the Treasury-bill ETF (NUMBERS 0, "Where waiting money sits").

Also reported: the same split on Figure 1's basis (cash waiting earns nothing and pays 0.15% a year), face values, and
the reconciliations to Table 2 ($442,930 + $57,070 = $500,000) and to the register's $399,089 / $46,566.
"""
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import E, C, HERE, NUM, fmt   # noqa: E402

c, I, Y = C.c, C.I, C.Y
D = C.design()
OWN, POOL = D["own"], D["pool"]
ON = E.J33
TICK = {2038: "912810PT9", 2039: "912810PX0", 2040: "912810QD3", 2041: "912810QL5", 2042: "912810QT8"}


def split(y, u, world):
    """(cash already received and grown to ON, value of flows still to come at forwards, of which final payout)."""
    cash = fut = 0.0
    for d, a, k in E.rung_flows(I[y], world):
        if d <= ON:
            cash += u * a * world.grow(d, ON)
        else:
            fut += u * a * c.P(d) / c.P(ON)
    return cash, fut


def composition(world):
    rows = []
    for y in Y:
        for role, units in (("own rung", OWN), ("extra Treasuries", POOL)):
            u = units.get(y, 0.0)
            if u <= 0.5:
                continue
            cash, fut = split(y, u, world)
            if role == "extra Treasuries":
                cash = 0.0       # the extra Treasuries' received money is pooled; counted once below from ledger buckets
            rows.append({"payment": y, "holding": I[y].name, "identifier": E.FUNDS.get(y, TICK.get(y)), "role": role,
                         "type": "iBond ETF" if y in E.FUNDS else "Treasury bond",
                         "units_or_face": u, "cost_jan2027_money": u * I[y].price,
                         "matures_or_ends": I[y].end.isoformat(), "position_value": fut, "cash_received": cash})
    pooled_cash = C.pool_buckets(POOL, world)[2033]   # extra Treasuries' flows 2027-2032, held for the 2033 payment
    return rows, pooled_cash


out = {"stamp": {"run": "Sun 29 Nov 2026 (Sydney)", "design": D["label"], "valued": "1 Jan 2033, before the payment"}}
for wname, w in (("forwards", C.BASE), ("figure1_fee_basis", C.FEEW)):
    rows, pooled = composition(w)
    pos = sum(r["position_value"] for r in rows)
    own_cash = sum(r["cash_received"] for r in rows)
    ibtm = next(r for r in rows if r["payment"] == 2033)
    total = pos + own_cash + pooled
    by = {
        "IBTM payout and distributions, cash for the 2033 payment": ibtm["cash_received"],
        "iBond funds IBTO-IBTR, positions still held": sum(r["position_value"] for r in rows if r["type"] == "iBond ETF"),
        "Treasury bonds, positions still held (incl. accrued coupon)": sum(r["position_value"] for r in rows if r["type"] == "Treasury bond"),
        "Cash from coupons and distributions of IBTO-IBTR and the five bonds' own rungs, 2027-2032": own_cash - ibtm["cash_received"],
        "Cash from the extra Treasuries' coupons and distributions, 2027-2032": pooled,
    }
    out[wname] = {"rows": rows, "pooled_cash": pooled, "total": total, "by_part": {k: {"value": v, "share": v / total} for k, v in by.items()},
                  "own_rungs_total": pos - sum(r["position_value"] for r in rows if r["role"] != "own rung") + own_cash,
                  "extra_treasuries_total": sum(r["position_value"] for r in rows if r["role"] != "own rung") + pooled}

reg = json.load(open(NUM / "results_reserve_2026-11-17.json"))
f = out["forwards"]
out["checks"] = {
    "register_total_1jan2033": reg["composition_1jan2033_total"], "this_total": f["total"],
    "register_own_rungs": reg["own_rungs_value_1jan2033"], "this_own_rungs": f["own_rungs_total"],
    "register_extra": reg["margin_value_1jan2033_at_forwards"], "this_extra": f["extra_treasuries_total"],
    "register_fee_basis_total": reg["fee"][0]["value_before_payment"], "this_fee_basis_total": out["figure1_fee_basis"]["total"],
    "register_by_type": reg["composition_1jan2033_by_type"],
    "table2_own": reg["fee_and_margin"]["own_total"], "table2_extra": reg["fee_and_margin"]["backstop_total"],
    "forward_value_of_ten_payments_1jan2033": sum(E.PAYMENT * c.P(date(y, 1, 1)) / c.P(ON) for y in Y),
    "left_after_2042_at_forwards": reg["base_left_after_2042"],
}
out["checks"]["reserve_over_payments"] = f["total"] / out["checks"]["forward_value_of_ten_payments_1jan2033"]
(HERE / "results_inv3.json").write_text(json.dumps(out, indent=1))

for wname in ("forwards", "figure1_fee_basis"):
    o = out[wname]
    print(f"\n== {wname}: total {fmt(o['total'])} (own rungs {fmt(o['own_rungs_total'])}, extra {fmt(o['extra_treasuries_total'])})")
    for k, v in o["by_part"].items():
        print(f"  {fmt(v['value']):>10s} {v['share']:6.1%}  {k}")
    if wname == "forwards":
        print("  holding | role | units/face | position | cash received")
        for r in o["rows"]:
            print(f"  {r['payment']} {r['holding'][:26]:26s} {r['role']:16s} {fmt(r['units_or_face']):>9s} {fmt(r['position_value']):>9s} {fmt(r['cash_received']):>8s}")
print("\nchecks:", {k: (round(v, 2) if isinstance(v, float) else "...") for k, v in out["checks"].items()})
