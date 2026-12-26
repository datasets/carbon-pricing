Putting a price on carbon is mostly a recent idea. Finland started the first carbon tax in 1990, and by 2012 the World Carbon Pricing Database lists 24 carbon taxes and emissions trading schemes. By 2024 it lists 83, 59 of them started after 2012. This dataset gives all 90 schemes in the database, national and regional, with when they started, their tax rates by fuel each year from 1990 to 2024, and yearly allowance prices for the emissions trading schemes where the database has a price from a source other than ICAP.

## What stands out

- **Most schemes are young.** 24 schemes had started by 2012 and 83 by 2024: 47 carbon taxes and 36 emissions trading schemes. Of the 59 that started after 2012, 26 are in Canada and Mexico, most of them (21) run by provinces and states.
- **Sweden's carbon tax is almost six times what it was in 1991**: 1,451 kronor a tonne in 2024, from 250 kronor. Switzerland's rose from 12 to 120 francs between 2008 and 2022, and Canada's federal fuel charge from 20 to 80 dollars between 2019 and 2024. Canada [ended that charge](https://www.canada.ca/en/department-finance/news/2025/03/removing-the-consumer-carbon-price-effective-april-1-2025.html) on 1 April 2025, after this data stops.
- **Trading prices have climbed too.** The northeastern US states' RGGI allowances went from 5 dollars a tonne in 2018 to 23 dollars in 2024. Switzerland's emissions trading price rose from 7 francs in 2018 to 81 francs in 2023, then fell to 60 in 2024.

## Data

- `data/carbon-pricing-schemes.csv`: one row per scheme (90): name, carbon tax or emissions trading, where it applies, start year, the years with a price, and the gases covered.
- `data/carbon-tax-rates.csv`: tax rates per tonne in local currency, by scheme, year, gas and fuel (1,558 rows, 1990 to 2024). Where the rate differs within a fuel group, the highest rate.
- `data/allowance-prices.csv`: yearly allowance price per tonne in local currency for 18 emissions trading schemes (92 rows, 2007 to 2024): auction or market averages, fixed sale prices (Germany, Austria), or for baseline-and-credit systems the compliance price.
- `data/schemes-started-by-year.csv`: how many carbon taxes and emissions trading schemes started each year, and the running total.

## Caveats

- **No prices here for the EU, China, Korea or New Zealand markets, or for years the database took from ICAP** (for example California 2015 to 2022 and the UK from 2022). ICAP's Allowance Price Explorer terms need its written permission to redistribute; see [ICAP](https://icapcarbonaction.com/en/ets-prices).
- **Prices are in each scheme's own currency and not adjusted for inflation**, so compare schemes only after converting them. A tax rate is before exemptions and says nothing about how much of a country's emissions it covers.
- **Counts are of schemes as the database lists them.** Canada's federal fuel charge appears twice, once for most provinces and once for Yukon and Nunavut, and six schemes have no start year. Some schemes that still run, such as Norway's tax and Mexico's national tax, have no price after 2022 in this release, so `last_price_year` is not an end date.

## Source and licence

Geoffroy Dolphin and Qinhan Xiahou, [World Carbon Pricing Database](https://github.com/g-dolphin/WorldCarbonPricingDatabase), release [v2025.0.0](https://github.com/g-dolphin/WorldCarbonPricingDatabase/releases/tag/v2025.0.0) (12 May 2025): the scheme list (`_raw/_aux_files/scheme_description.csv`) and the database's own price files (`_raw/price/`). Retrieved 13 December 2026; the files used are archived in `archive/`. Method: Dolphin, G., Xiahou, Q. [World carbon pricing database: sources and methods](https://doi.org/10.1038/s41597-022-01659-x). Scientific Data 9, 573 (2022).

Licence: the database is licensed under [Creative Commons Attribution-NonCommercial-ShareAlike 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) (CC BY-NC-SA 4.0). You may share and adapt it for non-commercial purposes, with credit, and must share adaptations under the same licence; this dataset is shared under it.

Changes made here: one table per kind of record, scheme ids matched across files, jurisdiction names added, identical duplicate rows removed, and these corrections: Washington's scheme named as the Cap-and-Invest Program (the database calls it "Washington CAR"); Alberta's industrial scheme named for its three stages (SGER from 2007, CCIR, TIER from 2020); start years for New Brunswick's tax (2020), Nova Scotia's output-based system (2023), Querétaro's tax (2022) and Montenegro's emissions trading (2020); Alberta tax rates after 2019 and New Brunswick prices for 2019 (tax) and 2019-2020 (industry) dropped, because they are federal charges; Montenegro's 2023 price (recorded as 0; its auctions cleared at 24 euros) dropped. The authors have not endorsed these changes.

## Upkeep

Frozen snapshot of WCPD release v2025.0.0 (tarball SHA-256 `328e63b6522e651dd6fc0499d7e03f02f1c07cd89f8a380485fd81ed45bcb7ab`), retrieved 13 December 2026. The database moved to worldcarbonpricing.org in May 2026 and its GitHub repository no longer carries data. `scripts/build.py` rebuilds every CSV from `archive/`.
