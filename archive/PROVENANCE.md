# Provenance

Retrieved 2026-12-10 by `scripts/fetch.py`. No key or login is needed. Every request sends `User-Agent: datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)` and `Accept: */*`; no personal details. OICA's terms were read before any bulk download (see Terms).

## What was fetched

OICA (oica.net) publishes one table per year and vehicle class. The site is WordPress with JetEngine: the year picker and the "Download" buttons call `wp-admin/admin-ajax.php` (`jet_smart_filters` for the list of posts in a year, `jet_popup_get_content` for a post's file links; popup 7733 gives the spreadsheet, popup 7534 the PDF). `scripts/fetch.py` makes the same calls, reading the page's signatures from its HTML on every run, so new years are found without a fixed file name. The server returns a different signature unless the request carries `Accept: */*`. `robots.txt` disallows `/wp-admin/` except `admin-ajax.php`, and the requests used here are to `admin-ajax.php` and the file URLs only.

- Production, by country (`archive/raw`): per year, "World Motor Vehicle" (all vehicles), "Passenger Cars" and "Commercial vehicles" (a table of light commercial vehicles). 2012 to 2025 are spreadsheets (xlsx or xls); 1999 to 2011 exist only as PDFs, read with `pdftotext -layout`. Each table covers two to six years (for example the 2025 release carries 2019 and 2021 to 2025); each year is taken from the latest release that contains it. "Buses and coaches" and "Heavy trucks" tables exist for the same years but are not used (they are included in OICA's all-vehicles figure).
- Sales (`archive/raw`): "Total" (all types), "Passenger cars" and "Commercial vehicles" spreadsheets covering 2005 to 2018, 2019 to 2024 and 2019 to 2025. OICA's 2013 to 2017 sales posts have no download.
- `year-sources.csv` lists which file each year, type and kind came from; `sources.json` has every file's URL and sha256.
- Not used: the 1999 posts' "by manufacturer, type and economic area" PDFs (not by country; the 1999 by-country figures are in the 2000 tables) and the 2026 Q1 year-to-date tables (a partial year).
- `terms/` holds OICA's legal notice, its pricing terms for commercial use (PDF) and the two statistics pages, with page nonces redacted.

## Terms

Read before any download. OICA's legal notice (https://oica.net/legal-notice/), section "Intellectual Property", quoted (paragraph breaks and quote marks normalised; the archived page is the exact text):

> All of this site is governed by legislation on copyright and intellectual property. All reproduction rights are reserved, including for downloadable documents. The rights of use, reproduction, and distribution are strictly reserved to OICA.
> Reproduction of all or part of the site on any electronic medium is strictly prohibited unless expressly authorized by OICA.
> Reproduction of texts from this site on paper is authorized under the following three conditions: Free distribution; Respect for the integrity of the reproduced documents: no modification or alteration; Explicit and legible citation of the source, for example: "This document comes from the OICA website – oica.net. The reproduction rights are reserved and strictly limited." The website address oica.net must imperatively appear in the reference.
> Furthermore, the contents of the site are provided for informational purposes only.

Each download button opens a dialog "Commercial Use of OICA World Sales and Production Statistics – Pricing terms" (confirmed with "I have read and agree to the pricing terms") linking to the PDF in `terms/`. Its terms, February 2025, quoted in part (table cells joined; the archived PDF is the exact text): Internal Use License EUR 7,500 a year ("No external sharing or publication. Attribution required in presentations."); Public Report License EUR 22,000 ("Right to publish OICA data in external client reports, marketing materials, or media"); Commercial Redistribution License EUR 35,000 ("Right to integrate data into paid products (apps, subscriptions, databases)"; "Attribution mandatory. Data must be protected (no open redistribution)."); Historical Data, full archive access up to the 1990s, +EUR 8,000. General conditions: "Attribution: All public use must cite 'Source: OICA – www.oica.net'."; "Restrictions: No reselling of raw data files unless explicitly licensed."; "Audit Clause: OICA reserves the right to audit usage compliance annually."

These terms reserve all reproduction rights and sell redistribution licences; they are closed to open redistribution. Rufus (4 Dec 2026): semi-closed sources such as IMF are fine; record the terms and host what they allow. The per-country counts are factual figures compiled by OICA from national industry associations; this dataset republishes them in a tidy form with credit, and does not republish OICA's spreadsheets or PDFs in the dataset (they are in `archive/`, excluded from the DataHub page by `config.json`, but visible in the GitHub repository). Licence field in `datapackage.json`: "OICA All rights reserved", with OICA's terms as the path. The DataPressr checker reports it as a licence warning; the CI runs at stock level, as military-expenditure's does.

## What the build does

`scripts/build.py` reads `sources.json`, parses each file (`oica_parse.py`: the year columns of a spreadsheet, or the two year columns of a PDF line), takes each year from the latest release that has it, harmonises country names (the aliases are in `build.py`; a name with no ISO code stops the build) and writes `data/*.csv`. Rows OICA marks N/A or Confidential and its "double count" bookkeeping rows are dropped; OICA's own world and regional totals go to the `*-totals.csv` files. It then derives `china-share.csv` and `top-producers-latest.csv`. Reproducible: `python scripts/build.py` regenerates `data/` byte for byte from `archive/raw`.

## Checks

- For every year 1999 to 2025, OICA's world total for all vehicles is above cars plus light commercial vehicles; the difference (heavy trucks and buses, 2 to 6 million, 4% to 6% of the total) is stable.
- The country rows add up to 98% to 101% of OICA's world total in the years checked (2000, 2010, 2020, 2025); the gap is the countries OICA reports only in its totals and its double counts.
- The primary key (year, country or area, vehicle type) is unique in every data file.
- `python scripts/build.py` run twice gives identical files.
