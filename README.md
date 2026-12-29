China built about 34.5 million motor vehicles in 2025, 36% of the world's 96 million, up from 3% in 1999. This dataset has OICA's annual production figures for every country, by vehicle type, from 1999, and its sales (registrations of new vehicles) from 2005.

## What stands out

- **China makes more than a third of the world's vehicles.** 34.5 million of 96 million in 2025, against 1.8 million of 56 million in 1999. Its share passed 20% in 2009 and has risen overall since, with dips in a few years.
- **China builds more than the next five countries put together.** The United States (10.2 million), Japan (8.4 million), India (6.5 million), Germany (4.1 million, cars only) and South Korea (4.1 million) add up to about 33 million.
- **World output is back near its peak.** About 96 million vehicles in 2025, just under the 97 million of 2018 and 2017. It fell by a sixth in 2020, to 77 million.
- **India has gone from also-ran to fourth.** 0.8 million vehicles in 2000, 6.5 million in 2025.
- **The old producers are making fewer.** The United States built 12.8 million in 2000 and 10.2 million in 2025; Japan peaked at 11.6 million in 2007 and made 8.4 million in 2025.
- **China is also the biggest market.** About 27 million new vehicles were sold there in 2025, against 16.7 million in the United States and 5.5 million in India. OICA's own figure for China, 34.4 million, is what makers in China sold, including the [7.1 million they exported](https://www.miit.gov.cn/jgsj/zbys/qcgy/art/2026/art_4c5ed7009d21485da32b2a01abcf2819.html).

## Stories from this data

- [Why is the world filling up with Chinese cars?](https://datahub.io/blog/china-car-factory): Britain, Brazil, Russia and Australia are taking Chinese cars by the hundred thousand. Part of the reason is that the cars are good and cheap. The other part is what happened to drivers in China.

## Data

All figures are from OICA's annual tables, taken from its correspondents' surveys of national industry associations. One row per country, year and vehicle type; OICA's own totals are kept separately.

- `data/production-by-country.csv`: vehicles built, 1999 to 2025 (3,700 rows). Columns: `year`, `country`, `iso3`, `vehicle_type` (`all_vehicles`, `cars`, `light_commercial_vehicles`), `units`, `note`.
- `data/production-totals.csv`: OICA's world total and regional totals (Europe, NAFTA, Asia-Oceania and so on) for the same years and types. `World total` is OICA's own figure, not the sum of the country rows (it removes double counts).
- `data/sales-by-country.csv`: new vehicles sold or registered, 2005 to 2025 (7,200 rows). Types are `all_vehicles`, `cars` and `commercial_vehicles`.
- `data/sales-totals.csv`: OICA's world and regional sales totals.
- `data/china-share.csv`: China's share of world production by year (computed here from the two production files above).
- `data/top-producers-latest.csv`: the ten largest producers in the latest year (computed here).

Country names are harmonised across years (Czech Republic and Czechia are both Czechia, Slovak Republic is Slovakia, USA is the United States). The `note` column keeps OICA's coverage qualifier for a row, such as `cars only`.

## Caveats

- **Some country rows are partial counts.** OICA's all-vehicles tables count Germany's and France's cars and light commercial vehicles only from 2011 (OICA's notes say "as of 2011"), and Germany's cars only in most years from 2016. Heavy trucks and buses built in those two countries are missing from their rows (OICA's world total may still include them). A few smaller producers (Sweden, the Netherlands, Finland) are reported as cars only or once a year. The `note` column gives OICA's wording for each row; the rows without a note are full counts.
- **Vehicle types follow OICA's tables.** `all_vehicles` is OICA's headline figure (cars, light and heavy commercial vehicles, buses and coaches). The files give cars and light commercial vehicles separately; heavy trucks and buses are not split out here. The United States split (1.3 million cars and 8.7 million light commercial vehicles in 2025) shows OICA counts light trucks such as pickups and SUVs as light commercial vehicles there, so it is not comparable with Europe's.
- **Later releases revise earlier years.** For each year this dataset uses OICA's latest table that contains it. OICA estimates some countries, and figures it marks N/A or Confidential are left out, so country coverage changes over time: in the all-vehicles tables Ukraine's rows stop after 2021 and Belarus's after 2022 (some car and light commercial rows run later).
- **A jump in China in 2009.** OICA's tables show China at 9.3 million in 2008 and 13.8 million in 2009. The dataset keeps the figures as published.
- **Sales are registrations or estimates.** Many countries' sales figures are estimates rounded to the nearest thousand.
- **China's sales include exports.** OICA uses the Chinese makers' total sales, not vehicles registered in China. Exported vehicles are probably counted again where they are registered, so OICA's world sales total is likely to be too high too. Exports were small until 2021.
- **Region names change.** The EU grew from 15 to 27 members and lost the UK, and OICA relabels its regions, so compare a named region across years with care. Use the country rows for long series.
- **Years before 1999 are not here.** OICA's per-country tables start in 1999 for production and 2005 for sales; its 1999 cars and vans by manufacturer table is not by country.

## Source and licence

International Organization of Motor Vehicle Manufacturers (OICA), [Production Statistics](https://oica.net/production-statistics/) and [Sales Statistics](https://oica.net/sales-statistics/), retrieved 2026-12-10 (see `archive/PROVENANCE.md`). Please cite: "Source: OICA – www.oica.net".

These are not open terms. OICA's [legal notice](https://oica.net/legal-notice/) says: "All reproduction rights are reserved, including for downloadable documents. The rights of use, reproduction, and distribution are strictly reserved to OICA. Reproduction of all or part of the site on any electronic medium is strictly prohibited unless expressly authorized by OICA." Its [pricing terms](https://oica.net/wp-content/uploads/2025/11/Commercial-Use-of-OICA-World-Sales-and-Production-Statistics.pdf) for commercial use of its statistics (February 2025) offer paid licences: internal use (EUR 7,500 a year), publication in reports (EUR 22,000) and redistribution in paid products (EUR 35,000: "Data must be protected (no open redistribution)"), and state "No reselling of raw data files unless explicitly licensed" and "All public use must cite 'Source: OICA – www.oica.net'".

This dataset is DataHub's tidy compilation of national production and sales counts, which are facts, published here with credit to OICA. It is not an OICA product and OICA has not authorised it; check OICA's terms before commercial use, and note the licence shown above is OICA's reservation of rights, not an open licence.

## Upkeep

This dataset is updated annually, when OICA publishes a new year (production tables usually appear in the autumn, sales in spring). A GitHub Actions job runs monthly: it asks OICA's site for the list of years and files (the same requests the page's year picker makes), downloads any new files and re-fetches the latest two years' files, rebuilds, passes the data gate and commits to the main branch when the data changed, with an issue flagging the figures quoted on this page and in the charts for an agent to update. The job fails, and publishes nothing, if OICA's page changes shape, a download is broken or the rebuilt data shrinks or changes columns. Everything in `data/` is rebuilt from `archive/raw` by `scripts/build.py`.
