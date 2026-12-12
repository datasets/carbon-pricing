# Fact check: carbon-pricing (round 2)

Round 1 (Codex Sol) failed on: Washington scheme identity, Alberta tax after 2019 (federal), Alberta TIER predecessors, New Brunswick 2019-2020 federal prices, start years (NB tax, NS OBPS, Querétaro), Canada federal charge jurisdictions, counting unit, price wording, and ICAP redistribution terms. Fixes: ICAP prices removed entirely; corrections listed in README "Changes made here" and in scripts/build.py (NAME, START, JURISDICTION, DROP_YEARS).

Check: rebuild `python3 scripts/build.py` leaves `data/` unchanged; every number in README, datapackage.json description and the view recomputed from the CSVs and spot-checked against `archive/wcpd-v2025.0.0/`; that each round-1 finding is resolved; that no ICAP-derived value remains; that the corrections are right; licence statement against `archive/wcpd-v2025.0.0/LICENSE`.

## Round 2 result and fixes (no third round; fixes verified by the wrangler)

Codex Sol round 2: FAIL on 32 rows in WCPD's own price files whose source cites ICAP, Germany 2024 (30, should be 45), Montenegro start year (2020) and 2023 price (0, should be 24), and price-type wording. Fixed: every row citing ICAP dropped (Germany 2024 goes with them), Montenegro start 2020 and 2023 row dropped, fixed sale prices named. Verified: `grep -ic icap data/*.csv` = 0; counts 24 by 2012, 83 by 2024 (47 tax, 36 ETS), 59 after 2012, 26 in Canada and Mexico (21 subnational); RGGI 5.03 (2018) to 22.62 (2024); Swiss ETS 6.57 (2018), 81.08 (2023), 60.19 (2024); 92 allowance rows, 18 schemes.
