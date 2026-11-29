# Three checks on the Final Report's numbers (Sun 29 Nov 2026, Sydney)

**What was asked.** Caplet asked for three checks on the latest draft (the "big w's big w" tab, read only; the doc was not
touched):
1. Treasury yields 50, 100 and 200 basis points lower before the purchases, crossed with a 2028 deposit of $150,000,
   $112,500, $75,000 or $0.
2. The chance that Laura's actual 2033 contribution falls inside the range she announces under the 2031 rule.
3. The $445,655 reserve and exactly what it holds before the first payment.

**Ground rules.** The IPS's rules are kept as written: the ten payments first, then "most" of what is left to the
late-2032 fund, half of VT moved into Treasuries before the 2031 meetings, the other half promised to no one, and only two
reasons to change (a missed deposit, a Treasury default). Every figure is MODEL, on the 6 Nov 2026 curve, from the
register's own engine (`keel/final_report/numbers/`: `engine.py`, `plan.py`, `completion.py`). None of that code was
changed.

**Reproduce.** From the repo root (about 30 seconds in all):

```
python3 -I keel/final_report/models/sensitivity_2026-11-29/inv1_yield_deposit.py    # writes results_inv1.json
python3 -I keel/final_report/models/sensitivity_2026-11-29/inv2_range_confidence.py # writes results_inv2.json
python3 -I keel/final_report/models/sensitivity_2026-11-29/inv3_reserve.py          # writes results_inv3.json
```

**Checks against existing outputs.**
- Every overlapping figure matches the register to the dollar: `NUMBERS.md` sections 4, 5 and 8h, and
  `results_2026-11-17.json` / `results_reserve_2026-11-17.json`.
- Each script prints or stores its own check (`register_check_max_abs_diff_dollars` = $0 in `results_inv1.json`; the
  `checks` block in `results_inv3.json`).
- The 0.75% cost test reproduces the register's "about 1 in 17" and the earlier audit's "1 in 9 for either end" and
  "$447".

---

## 1. Lower yields and a smaller second deposit

**Two timings, because "before the 2027 and 2028 purchases" can mean either.**
- **A.** The fall comes before 1 Jan 2027 and lasts, so the ten, the extra Treasuries and the floor are all bought lower.
  This is register section 5, priced exactly.
- **B.** The ten are bought on the 6 Nov curve, and the fall comes during 2027, before the January 2028 purchases.

**The order of purchase.**
- The deposit first finishes the ten.
- It then buys the extra Treasuries (Table 2's $57,070 of receipts).
- Then it buys the floor and VT.
- If the deposit cannot finish the ten, the earliest rungs are the ones left unbought, because the longest are bought
  first (register section 1).

**How shortfalls are measured.** Each payment shortfall is given three ways:
- at the curve's forward rates;
- with waiting cash earning nothing;
- on Table 2's own standard: nothing earned, 0.15% a year on waiting cash, and every fund payout 0.5% smaller.

The central path assumes VT grows 7.5% a year.

### A. Yields lower before January 2027 (the fall lasts)

| Fall | 2028 deposit | Taken by the ten (Jan 2028) | Ten short: forwards / no interest / Table 2 standard | Left for the building | Floor / VT | Range announced in 2031 | 2033 contribution | Laura keeps |
|---|---|---|---|---|---|---|---|---|
| None | $150,000 | $39,162 | $0 / $0 / $0 | $110,838 | $81,244 / $29,594 | $95,000-$115,000 | $115,000 | $28,682 |
| None | $112,500 | $39,162 | $0 / $0 / $0 | $73,338 | $56,251 / $17,087 | $65,000-$75,000 | $75,000 | $19,730 |
| None | $75,000 | $39,162 | $0 / $0 / $0 | $35,838 | $35,838 / $0 | $40,000 | $40,000 | $5,155 |
| None | $0 | - | $3,016 / $57,455 / $59,912 | $0 | - | none | $0 | $0 |
| 0.5 pt | $150,000 | $52,449 | $0 / $0 / $0 | $97,551 | $75,001 / $22,550 | $85,000-$100,000 | $100,000 | $23,564 |
| 0.5 pt | $112,500 | $52,449 | $0 / $0 / $0 | $60,051 | $56,251 / $3,800 | $65,000 | $65,000 | $9,452 |
| 0.5 pt | $75,000 | $52,449 | $0 / $0 / $0 | $22,551 | $22,551 / $0 | $25,000 | $25,000 | $2,731 |
| 0.5 pt | $0 | - | $22,722 / $69,981 / $72,323 | $0 | - | none | $0 | $0 |
| 1 pt | $150,000 | $66,368 | $0 / $0 / $0 | $83,632 | $75,001 / $8,631 | $85,000-$90,000 | $90,000 | $11,945 |
| 1 pt | $112,500 | $66,368 | $0 / $0 / $0 | $46,132 | $46,132 / $0 | $50,000 | $50,000 | $5,362 |
| 1 pt | $75,000 | $66,368 | $0 / $0 / $0 | $8,632 | $8,632 / $0 | $5,000 | $5,000 | $5,359 |
| 1 pt | $0 | - | $42,389 / $82,914 / $85,139 | $0 | - | none | $0 | $0 |
| 2 pt | $150,000 | $96,303 | $0 / $0 / $0 | $53,697 | $53,697 / $0 | $55,000 | $55,000 | $6,363 |
| 2 pt | $112,500 | $96,303 | $0 / $0 / $0 | $16,197 | $16,197 / $0 | $15,000 | $15,000 | $3,509 |
| 2 pt | $75,000 | $96,303 (only $75,000 there) | $0 / $25,597 / $28,089 | $0 | - | none | $0 | $0 |
| 2 pt | $0 | - | $82,642 / $110,787 / $112,759 | $0 | - | none | $0 | $0 |

Every shortfall shown falls first on the 2033 payment.

### B. The ten bought on the 6 Nov curve; yields lower during 2027

| Fall | 2028 deposit | Taken by the ten | Ten short: forwards / no interest / Table 2 standard | Left for the building | Range | Contribution | Laura keeps |
|---|---|---|---|---|---|---|---|
| 0.5 pt | $150,000 | $40,821 | $0 / $0 / $0 | $109,179 | $90,000-$110,000 | $110,000 | $28,871 |
| 0.5 pt | $112,500 | $40,821 | $0 / $0 / $0 | $71,679 | $65,000-$75,000 | $75,000 | $15,577 |
| 0.5 pt | $75,000 | $40,821 | $0 / $0 / $0 | $34,179 | $40,000 | $40,000 | $2,010 |
| 0.5 pt | $0 | - | $9,195 / $57,455 / $59,912 | $0 | none | $0 | $0 |
| 1 pt | $150,000 | $42,569 | $0 / $0 / $0 | $107,431 | $90,000-$105,000 | $105,000 | $29,091 |
| 1 pt | $112,500 | $42,569 | $0 / $0 / $0 | $69,931 | $60,000-$70,000 | $70,000 | $16,367 |
| 1 pt | $75,000 | $42,569 | $0 / $0 / $0 | $32,431 | $35,000 | $35,000 | $3,887 |
| 1 pt | $0 | - | $15,155 / $57,455 / $59,912 | $0 | none | $0 | $0 |
| 2 pt | $150,000 | $46,351 | $0 / $0 / $0 | $103,649 | $80,000-$100,000 | $100,000 | $24,609 |
| 2 pt | $112,500 | $46,351 | $0 / $0 / $0 | $66,149 | $60,000-$65,000 | $65,000 | $12,748 |
| 2 pt | $75,000 | $46,351 | $0 / $0 / $0 | $28,649 | $30,000 | $30,000 | $2,691 |
| 2 pt | $0 | - | $26,458 / $57,455 / $59,912 | $0 | none | $0 | $0 |

### What this shows

**The order of purchase does its job.**
- In every case with a deposit of $112,500 or more, all ten payments meet Table 2's standard, and the building takes the
  whole loss.
- The payments miss that standard only in two cases: a missed deposit, or a 2-point fall before 2027 together with the
  deposit halved.
- In that second case all ten are still paid in full at forward rates, so they fail only the zero-interest standard.

**When yields fall matters more than how far.**
- A fall before January 2027 reprices all ten payments.
  - After 2 points, the full deposit leaves $53,697 for the building, and the range collapses to one figure, $55,000.
- A fall during 2027 reprices only the $39,162 still to be bought.
  - The same 2 points then leaves $103,649 and a range of $80,000 to $100,000.
- **The first deposit, once spent, is the plan's best protection against falling yields.**

**Keel's reading of "most" sets how a smaller deposit is split.** Once the floor takes just over half the deposit, VT
shrinks first. From a $75,000 deposit down, all that is left goes to the floor and VT gets nothing. So "half of the
shares" has nothing to apply to, and the range is a single figure.

**How likely the falls are (house model; MODEL).**
- Before 1 Jan 2027, the 0.9-point yearly spread makes a fall of 0.5 points about 7.8% likely, 1 point about 0.2%, and
  2 points effectively nil.
  - History is more generous to large falls near today's yields (register section 5(d)).
- Over 2027, 0.5 points is 29%, 1 point 13%, and 2 points 1.3%.
- These are the model's odds, not a forecast. The report should not print them (register 5, "no odds in prose").

### Limits
- Central path only: VT at 7.5% a year, and rates following the shifted curve's forwards.
- Falls are parallel. The register's key-rate check (5(d)) shows that a real move's shape changes the 0.5-point
  thresholds by small amounts.
- Case B prices the unbought tail by its duration, as the register does. The extra Treasuries are repriced exactly.
- A smaller deposit that still finishes the ten buys the same share of each extra Treasury (run_numbers.py's
  convention). A cheaper mix might do better.
- The register's rounding down to $5,000 makes small amounts lumpy. For example, $10,359 of floor payout states only $5,000.

---

## 2. Will the 2033 contribution land inside the range announced in 2031?

**The rule, unchanged** (register section 4; `completion.rule`).
- Nothing is stated before the January 2031 move.
- The bottom is the floor's no-further-interest payout after fees, less 0.5%, rounded down to $5,000.
- The top adds the moved half of VT, measured the same way.
- The contribution is the lower of what the two fund purchases pay and the stated top. Anything above the top joins the
  half kept.

So the contribution can never exceed the top. It lands inside the range whenever the funds pay at least the bottom, and
it equals the top whenever they pay at least the top.

**Futures tested.** Three sets, each built by the register's own functions (`range_margin.py`'s world code, reused from
its source):
- the house model: 200,000 paths;
- US stock history: 1,770 five-year windows since 1871;
- the joint rates-and-stocks replay: 585 windows.

### After the announcement: the contribution against its range

| What the funds actually pay | House: inside the range / equals the top | History | Joint replay |
|---|---|---|---|
| Each future's own rates | 100% / 100% | 100% / 100% | 100% / 100% |
| Cash waiting earns nothing (the rule's basis) | 100% / 100% | 100% / 100% | 100% / 100% |
| The same, fund costs 0.5% beyond the fee (the rule's allowance) | 100% / 100% | 100% / 100% | 100% / 100% |
| No interest, fund costs 0.75% | 99.997% (6 of 200,000, at most $123 under the bottom) / 94.2% (at most $447 under the top) | 100% / 94.1% | 100% / 95.7% |
| No interest, fund costs 1% | 99.995% / 88.2% (at most $899) | 100% / 88.1% | 100% / 89.9% |
| No interest, fund costs 2% | 99.985% / 64.2% (at most $2,754) | 100% / 63.7% | 100% / 64.3% |
| Each future's own rates, fund costs 2% | 99.9995% / 99.99% | 100% / 100% | 100% / 98.8% |

**Answer.** On the plan's own allowance, the contribution falls inside the announced range, and in fact equals its top,
in every simulated future and every historical window. The range is not a forecast with a hit rate. Laura states it only
once the Treasuries that pay it are bought.

Even with fund costs half again as large as allowed (0.75%), and nothing earned on waiting cash:
- the contribution misses the top in about 1 future in 17, by at most about $450;
- it falls below the bottom in 6 of 200,000.

### Before the announcement: which range she will be able to announce

| Seen from today | House model | History | Joint replay |
|---|---|---|---|
| Exactly $95,000-$115,000 (the central case) | 5.4% | 36.4% | 7.0% |
| Top of at least $115,000 | 57.2% | 74.2% | 60.7% |
| Contribution of at least $95,000 | 96.9% | 100% | 96.8% |
| Top (and so the contribution) below $95,000 | 3.1% | 0% | 3.2% |
| What the funds pay is below $95,000 (Table 3's "1.5%") | 1.5% | 0% | 2.1% |
| Announced bottom / top, 5th-50th-95th | $80k-$95k-$115k / $95k-$115k-$140k | $95k throughout / $110k-$115k-$125k | $80k-$95k-$115k / $95k-$115k-$140k |

### What she has against what she gives (house model, 5th / median / 95th percentile)

| | 5th | Median | 95th |
|---|---|---|---|
| Money for the building on 1 Jan 2033 (the funds' payout plus the half of VT kept) | $112,375 | $144,499 | $186,194 |
| The contribution | $95,000 | $115,000 | $140,000 |
| What Laura keeps (the half kept plus anything above the top) | $16,176 | $28,624 | $49,901 |
| Share contributed | 72% | 80% | 86% |
| Paid above the top, joining what she keeps | $4,649 | $7,975 | $11,573 |

The history windows give the same picture: median $146,897 available, $115,000 contributed and $31,308 kept.

**Why the 3.1% differs from Table 3's 1.5%.**
- Table 3 counts what the funds pay, which is wealth.
- The contribution is the stated top, worked out with no further interest and less 0.5%, then rounded down.
- So in 3.1% of futures, Laura announces a top below $95,000 even though in only 1.5% do the funds pay less than $95,000.
- In those futures she gives less than she has, and keeps the difference.

### Limits
- The house model assumes yields move in parallel, independent of shares, with a 0.9-point yearly spread. Shares follow
  J.P. Morgan's 7.5% median and 17.88% spread.
- History uses US stocks as a proxy for VT, and today's forward rates.
- The joint replay starts in 1962-2010 only.
- The fund-cost cases cut every payout in proportion. A sudden early end of the fund while cash earns nothing is a
  separate risk, of at most $4,589 to the top (register section 3). It is outside these figures.
- "Inside the range" assumes Laura gives the lower of what the funds pay and her stated top, as the register defines
  it. If she chose to make up a shortfall from her own money, the contribution would equal the top in every case above.
  The draft does not say she would.

---

## 3. The reserve on 1 January 2033, before the first payment

**Verified: $445,655.**
- It is the market value at today's forward rates.
- It is made up of the ten own rungs ($399,089) and the extra Treasuries ($46,566).
- It matches `results_reserve_2026-11-17.json` to the cent, and the earlier audit.
- It is 111.7% of the $399,089 the ten payments are worth on the same curve that day.

**Its exact composition.** Each holding is shown apart from the cash its coupons and distributions have already paid. The
plan keeps every waiting dollar in the Treasury-bill ETF (register section 0).

| Part | Value | Share |
|---|---|---|
| Cash for the 2033 payment (IBTM's payout of 15 Dec 2032 and its distributions) | $50,000 | 11.2% |
| Coupons and distributions already received, 2027-2032, from IBTO-IBTR and the five bonds' own rungs | $83,466 | 18.7% |
| The same from the extra Treasuries | $11,044 | 2.5% |
| **Cash in the Treasury-bill ETF, in all** | **$144,509** | **32.4%** |
| iBond funds still held: IBTO $35,973, IBTP $34,543, IBTQ $33,668, IBTR $34,862 | $139,046 | 31.2% |
| Treasury bonds still held, at value with accrued interest: Feb 2037 $34,571, May 2038 $33,458, Nov 2039 $32,002, Nov 2040 $31,529, Nov 2041 $30,541 | $162,100 | 36.4% |
| **Treasuries still held, in all** | **$301,146** | **67.6%** |
| **Reserve before the first payment** | **$445,655** | **100%** |

**Holdings by face value or fund units, own rung plus extra.**
- IBTO 36,065;
- IBTP 34,300;
- IBTQ 32,588 + 1,023;
- IBTR 30,922 + 4,342;
- Feb 2037 $28,930 + $5,603;
- May 2038 $28,483 + $6,003;
- Nov 2039 $27,536 + $6,152;
- Nov 2040 $26,550 + $7,284;
- Nov 2041 $29,021 + $7,304.

These are in 1 Jan 2027 fund dollars or face. Values for each holding are in `results_inv3.json`.

**Other bases.**
- If waiting cash earns nothing and pays the 0.15% fee from 2027 (Figure 1's basis), the same holdings are worth
  $426,371.
- That figure is $47,338 of cash for 2033, $81,332 of other cash, $135,601 of funds and $162,100 of bonds.
- On Table 2's standard the reserve pays exactly $500,000: $442,930 from the own rungs and $57,070 from the extra
  Treasuries, with nothing left.
- At forward rates it pays $500,000 and leaves $75,934 after 2042.

### Limits
- The split between "cash already received" and "positions still held" rests on the engine's fund coupons. These are
  the curve's par yield to each fund's average maturity. IBTM's real average coupon is 3.50%, against 4.25% modelled.
- With real, lower coupons, a little less would sit as cash and a little more in the funds. The total market value
  barely changes.
- The model pays fund coupons twice a year. The real funds distribute monthly.

---

## Inconsistencies found

1. **The composition table in the earlier audit and in register section 8h is labelled by type but mixes positions with
   cash.**
   - Its "iBond funds $181,685" and "Bonds $202,926" include $83,466 of coupons and distributions already paid out and
     waiting in the Treasury-bill ETF.
   - So the ETF holds $144,509 on 1 Jan 2033, not $61,044 ($50,000 + $11,044).
   - The total is right. The labels are not. Nothing in the draft prints the split, so the draft is not wrong.
2. **The draft gives "$445,655" with no basis, directly after Table 2's no-interest standard.**
   - It is a value at today's forward rates.
   - On the no-interest basis the same reserve is worth $426,371.
   - The register's own words are "at market value", or "at today's forward rates".
3. **The draft's 0.75% sentence ("shortfalls occurring in roughly one case in ten") counts a future as a shortfall if
   either end is short.**
   - That includes the floor alone falling under the bottom, which never reaches the contribution while the moved half
     is there.
   - For what co-sponsors receive, the figure is about 1 in 17 under the top (5.8%) and 6 in 200,000 under the bottom.
   - The "$450" is right ($447).
   - The register (section 4) says "about 1 house path in 17", and the earlier audit's "1 in 9" was for either end.
   - Both are true. They answer different questions.
4. **Table 3's "Simulations below $95,000: 1.5%" is what the funds pay, not what Laura contributes.**
   - The contribution is below $95,000 in 3.1% of futures.
   - Not an error, but it is the wealth-against-contribution distinction this check was asked to draw.
5. **The draft says that with half the second deposit Laura "would still have $35,838 left for the building and
   shares".**
   - Under the register's reading of "most", all $35,838 buys the floor and none buys shares.
   - The range is then one figure, $40,000.
   - The frozen book's 73.3% split would keep about $9,600 in VT. That is the other reading, which the register lists and
     does not use.
6. **No result here differs from the register.** Every overlapping figure matches to the dollar.

## Candidate sentences for the report (at most three per check; each needs a cut elsewhere, since the draft is over length)

**1. Yields and the deposit.** These replace the paragraph that begins "Were Laura able to invest only half...". They are
about the same length, so no extra lines.

> Because the ten Januaries are bought first, a fall in yields or a smaller second deposit comes out of the building
> before it touches a payment. Had yields fallen two points before January 2027, the full deposit would still secure all
> ten payments but leave only $53,697 for the building; the same fall during 2027, with the ladder already bought, would
> still leave $103,649. Only a missed deposit, or a fall of that size before 2027 together with a halved deposit, would
> leave the payments relying on interest.

**2. Confidence in the range.** These replace the 0.75% paragraph and add one line.

> Once Laura announces her range, her contribution falls inside it, at its top, in every one of our 200,000 simulated
> futures and every historical window. Were the funds to cost 0.75% rather than the 0.5% we allow, with no interest on
> early receipts, she would fall short of the top in about one future in seventeen, by at most about $450. The
> uncertainty lies in what she will be able to announce: in about 3% of futures the top itself would be below $95,000,
> though she would still keep whatever the Treasuries paid above it.

**3. The reserve.** This replaces "which we expect to be worth $445,655" and its next sentence. It adds about one line.

> We recommend that Laura establish an operating reserve in January 2033 worth $445,655 at today's forward rates: $50,000
> in cash for that month's payment, $94,509 of coupons and distributions already received and waiting in a Treasury-bill
> ETF, and $301,146 in the four remaining Treasury funds and five bonds.

Keel's recommendation for the most consequential, if only one is used: the first sentence of 2. It answers the case's
"confidence" question in the report's own terms, and corrects the draft's "one case in ten". Next in order is 1, which
the judges' "what if the deposit is smaller" question needs.
