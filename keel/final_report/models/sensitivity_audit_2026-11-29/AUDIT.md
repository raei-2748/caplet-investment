# Independent audit of the 29 Nov sensitivity checks (Sun 29 Nov 2026, Sydney)

**What was audited.** `keel/final_report/models/sensitivity_2026-11-29/` (RESULTS.md and its three scripts, PR #240),
against the register engine (`keel/final_report/numbers/`), `NUMBERS.md`, the submitted IPS and Big W's draft (the
"big w's big w" tab, read only, not edited). Wharton's asks are from `CASE_MAP.md` section E: 3a "recommend an
appropriate operating reserve" (size, composition, how it changes) and 3c "a credible dollar range" with "the level of
confidence associated with that range and the factors that could affect it".

**What was rerun.** All three scripts were rerun from a clean checkout; their outputs match the committed JSON byte for
byte. New tests are in `audit_checks.py` (results in `results_audit.json`, about 20 seconds). They reuse the register
engine, so they test what the results *mean*, not whether the engine is right. The engine itself was rebuilt
independently on Sat 28 Nov (`keel/final_report/AUDIT_2026-11-28.md`) and agreed within about 2%.

All figures are MODEL, on the 6 Nov 2026 curve.

---

## 1. Is "100% inside the range" a measure of confidence?

**No. It is true by construction, so it measures nothing.** Two facts make it certain before a single path is drawn:

- The stated top is the zero-interest payout less 0.5%, rounded down. So the top can never be above the zero-interest
  payout less 0.5%. In 200,000 house paths and 1,770 history windows this held in every case.
- The modelled payout earns the path's own interest, which the engine floors above zero. So the payout can never be
  below the zero-interest payout. The lowest payout was 0.7% above it.

Since the contribution is the lower of the payout and the top, it equals the top in every path. The 200,000 paths add
precision to an identity. The history set is weaker still: rates are held at today's forwards, so every window has the
same bottom ($95,000). Its "100%" only varies VT.

**The "1 in 17" at 0.75% is the rounding, not the risk.** At zero interest and 0.75% costs, the top fails exactly when
rounding down to $5,000 left less than 0.25% of the payout (about $290) of slack. The two tests agree in 100% of paths.
Rounding slack is spread fairly evenly between $0 and $5,000, so the chance is about $290 / $5,000. A $1,000 step would
give a different "frequency" for the same plan.

**What does measure confidence.** Once bought, the range depends on the funds, not on markets. The useful number is how
much extra fund cost each end survives:

| Cost beyond the 0.07% fee that the end survives (house model) | Lowest path | 1 in 100 | 1 in 20 | Median |
|---|---|---|---|---|
| Top, if nothing earns interest | 0.50% | 0.54% | 0.71% | 2.60% |
| Top, at each path's own rates | 1.68% | 3.48% | 4.20% | 6.47% |
| Bottom, if nothing earns interest | 0.61% | 9.45% | 12.14% | 18.73% |

So the honest statement of confidence is: once announced, neither end depends on the markets. The top holds at least
against costs of 0.5% beyond the fees even if nothing earns interest, and in practice against several times that. The
other factors are an early end of the fund (at most $4,589 off the top, register section 3) and a Treasury default.
Before 2031 the uncertainty is about *which* range she can announce. That is Table 3's job, and the draft already does it.

**Circularity to name.** The payout and the rule share one model of the fund (the engine's 4.25% coupon; IBTM's real
average coupon is 3.50%). A test inside that model cannot find an error in it. The register's `owned_test` checks the
real coupon separately.

## 2. Below the bottom against short of the top, at 0.75% costs

| At 0.75% costs, no interest (house model) | Share | Largest gap |
|---|---|---|
| Contribution below the stated bottom (the range was wrong) | 6 in 200,000 | $123 |
| Contribution inside the range but below the top | 5.8% (1 in 17) | $447 |
| Either end short, counting the floor alone against the bottom (the draft's "one case in ten") | 10.4% | $447 |

The draft's "one case in ten" counts the floor alone falling under the bottom (4.8% of paths). That never reaches what
co-sponsors receive, because the moved half is paid too. It is the wrong count for the sentence it is in.

**Which matters for Wharton.** The case's test is credibility: "If Laura promises more than she can ultimately
contribute, she could damage her credibility." A contribution below the bottom would mean the announced range was
wrong. That is the failure that matters, and it is negligible (6 in 200,000, $123 at most). A contribution between the
ends is inside what she said. But funders book the top (`research/panel/funder_test_2026-11-16/`), so falling short of
it by up to $447 is a small gap against the figure they plan on. What she keeps is $16,176 even in the worst 1 in 20 of
futures, which covers it many times. The draft does not say she would make it up, and it does not need to.

**A missing check.** The ten payments draw on the same funds. At 0.75% costs they also fall short on Table 2's strict
standard, by $593 (in 2036-37). With cash earning nothing but no 0.15% fee, the shortfall is $25. At forward rates
nothing is short. The draft's condition "the funds pay within our estimates" (Section 3, "Ten Januaries") already
covers this. No new text is needed, but nobody should claim the 0.75% case leaves the payments untouched.

## 3. Yields and the purchase schedule

The audited results are consistent with the schedule:
- In January 2027 the $300,000 buys the ten at plain size, except $2,287 of the 2033 rung.
- The zero-interest standard needs the extra Treasuries, bought in January 2028.
- So from January 2027 only the first $39,162 of the second deposit is still exposed to yields.

Case B (a fall during 2027) prices exactly that. A 2-point fall raises it to $46,351, costing the building $7,189 and
the payments nothing. Case A (a fall before January 2027) reprices everything, but it is the relevant case for only the
weeks before the first purchase.

Two cautions:
- Neither table is a forecast. RESULTS.md's odds are the house model's 0.9-point volatility, and the register says "no
  odds in prose".
- At a $75,000 deposit, the IPS's own words ("most of the 2028 deposit" to the late-2032 fund) send all of the $35,838
  to the floor. The draft's "left for the building and shares" is wrong on that reading. Under the frozen book's
  73.3% split about $9,600 would go to VT, but the register does not use that reading.

## 4. Is the $445,655 consistent with the conservative assumptions?

**No.** It is a market value at today's forward rates, so it assumes waiting cash earns forward short rates from 2027
to 2032. That is exactly what Table 2, printed just before it, refuses to assume. The two bases differ:

| | Basis | Value |
|---|---|---|
| Draft's figure | Coupons 2027-32 earn forwards | $445,655 |
| Table 2's basis | Cash earns nothing and pays 0.15% | $426,371 |
| Difference | Interest the draft elsewhere declines to count | $19,284 |

Two further points:
- **Neither value is locked.** The holdings still unpaid in January 2033 ($301,146) are worth whatever 2033's yields
  make them: $458,418 if yields are 1 point lower then, $433,595 if 1 point higher. What is locked is what they pay. On
  Table 2's standard that is exactly $500,000.
- **The 111.7% is not a surplus.** It is the extra Treasuries ($46,566, 11.7% of the payments' $399,089 value), bought
  as insurance against zero interest. At the conservative standard there is nothing to spare.

The reserve the case asks for is best described by what it pays and what it holds, not by a market value. Laura invests
$339,162, and the draft already prints that. The reserve holds $50,000 for 2033 and nine Treasury holdings for
2034-2042, with proceeds waiting in a Treasury-bill ETF.

## 5. $28,600 against $28,700

They are different statistics, and both are right:
- **$28,682 ("about $28,700") is the central path**: shares at 7.5% a year and rates at forwards. It is the half kept
  ($21,179) plus the excess above the top ($7,503) (NUMBERS section 4).
- **$28,624 is the median of 200,000 simulated futures.** The medians of its parts ($20,486 and $7,975) do not add up
  to it, and they need not.

The two are close by coincidence: 50.2% of futures fall below the central figure. The draft's "about $28,700 left in
our central case" is correctly labelled. Do not introduce $28,600.

## Where my own method could mislead

- I reuse the register engine, so an engine error would pass through me unseen. Sat 28 Nov's separate rebuild is the
  check on that.
- The house model's yields move in parallel and independently of shares. The history set holds rates fixed. The joint
  replay's 585 windows overlap, so they are not 585 independent cases.
- The cost-tolerance table cuts every payout in proportion. A lumpy loss, such as an early fund end, is the separate
  $4,589 risk above.

---

## Recommendations: what earns a place in a draft at the page limit

Every item below replaces text. Items 1-3 together save about ten words; item 4 costs about one line.

**1. Replace the 0.75% paragraph ("Fund payouts remain uncertain." and the two sentences after it, 51 words). Most
important.** This is the draft's only statement of confidence, Wharton asks for one by name (3c), and its "one case in
ten" uses the wrong count. Suggested (48 words; it drops "We would revisit these estimates with Laura before the meeting", which the diary's January 2031 entry already covers):

> Once bought, these figures no longer depend on markets: they are what the funds would pay if nothing earned interest,
> less 0.5% for unforeseen costs. Were those costs 0.75% instead, Laura could fall short of her top by about $450 at
> most, and almost never below her bottom.

Do **not** print "inside the range in every one of 200,000 futures" (RESULTS.md's preferred sentence). It is true by
construction, and a quantitative judge who notices will read it as circular. Do not print "1 in 17" either: it is an
artefact of rounding.

**2. Remove the reserve's market value from "By January 2033, we expect Laura's operating reserve to be worth
$445,655, ..." (32 words to 27).** The figure is on the forward-rate basis the draft rejects one table earlier,
and it is not locked. Suggested:

> By January 2033, Laura's operating reserve will hold $50,000 for the first payment and Treasuries that, on Table 2's
> terms, provide for the nine Januaries that follow.

Do not add RESULTS.md's composition sentence: it costs a line to print another market value.

**3. "...still have $35,838 left for the building and shares" becomes "...left for the building" (saves two words).**
The IPS's "most of the 2028 deposit" sends it all to the floor.

**4. Optional, about one line: the purchase schedule's protection.** Replace "If yields fall before she invests, there
will be less to spare." with:

> A fall in yields would cost most before January 2027; after that only $39,162 remains to buy, so even a two-point
> fall would take about $7,200, all of it from the building.

This is real analysis: it shows the order of purchase protecting the payments, which the judges' "what if" questions
probe. It adds 20 words; items 1-3 pay for about ten of them, so about ten words (under one line) must come from elsewhere.

**Leave out:** the 3.1% against 1.5% (Table 3 already labels its 1.5% as facility proceeds, which is correct); $28,600;
the reserve's cash-and-funds split; case A's grid; any odds.

**Already right and worth keeping:** "about $28,700 ... in our central case"; the $450 maximum; Table 3 as labelled;
"lose the entire value of her shares and still ... contribute $95,000".
