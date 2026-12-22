# natale — agent guide

Read this file, `BACKLOG.md`, and the latest `FEATURES.md` entry before a change. Nothing ships without Hugo’s agreement.

## What it is

Natale shows how the mix of names given at birth changes, one country at a time. The public page is a static site on GitHub Pages: https://hugotorche.github.io/natale/ The repo is `hugotorche/natale`. The interface is English.

A country leads the view. The home opens on a featured country so the chart is there without an extra choice. The selector filters the countries that have a file. Copy link copies `#/FR` or `#/AT`. `?country=FR` opens the same view. The hash does not carry the sex. All, girls, and boys use one category per name.

There is no account, no map, and no payment. Do not add a world map or a search by individual name until the country view is the thing Hugo wants to keep.

## Data

GitHub Pages is static. The page reads `data/index.json` and `data/countries/<iso>.json`. Do not invent a count, a quarter, or a year. If a register publishes only years, `granularity` stays `year` and the page says so. `quarters_from_months` keeps a quarter only when all three months are present. An incomplete quarter is dropped and named. It is not filled.

This cut is five official registers, all annual:

- France, INSEE, 1970–2025, confidence A. The source file runs from 1900. The chart does not. Traditional means at least 100 children in 1950.
- Austria, Statistik Austria, 2010–2025, confidence A. Sum every district and the GEH bucket once. 1984–2009 count citizens only and are not on the chart. Traditional means at least 100 children in 2010.
- England and Wales, ONS, 1996–2025, confidence A. The series starts in 1996 because the workbook does. `EW` is not an ISO code. Traditional means the ONS historical top 100 through 1984.
- Sweden, SCB newborns, 1998–2022, confidence A. A cell printed as `..` is left out, not set to zero. Do not join Skatteverket’s later years. Traditional means at least 100 children in 1998.
- Switzerland, FSO newborns, 2000–2025, confidence A. Geography 8100 only. Do not add cantons or language regions on top of it. Traditional means at least 100 children in 2000.

Ruleset v1 lives in `pipeline/ruleset_v1.json`. A listed name is invented, regional, or foreign before any vintage test. Everything else is traditional, modern, or unclassified, as `pipeline/build_sample.py` describes. Unclassified stays on the chart. An empty regional list leaves that band at zero, and the page says the list is empty. The badge grades the register, not the categories. The page says the categories are ours. The vintage sentence is per register.

Raw downloads stay in `pipeline/raw/` and out of git. Rebuild with the venv and `pipeline/build_sample.py`. The script exits if the span has a hole, a share misses 100, the sexes do not add up, or a pinned name is in the wrong band.

The United States file from the SSA returned 403 from this machine. Do not replace it with a third-party mirror unless Hugo asks. Statbel’s national workbook and the New Zealand catalogue also blocked this machine. Do not replace them with a mirror. Norway’s SSB table is names already used by at least 200 people, and the definition changes in 2021. Do not put it on the chart as if it were every birth.

## Look

One column, thick borders, large type, large buttons. Pine `#14452f` is the accent, on cream `#faf8f4` and ink `#111827`. Holly `#a62639` and gold `#b8860b` are secondary. The header dot is pine. Same restraint as Ruby Red, with this palette.

## Deploy

Push to `main` updates GitHub Pages from the repository root. There is no build step on GitHub. Commit the JSON the script writes. Do not enable Jekyll.

## Leave alone

- Do not crawl a 50-country panel in this repo until Hugo asks. The backlog names the next registers.
- Do not backfill a quarter or a missing year. A year is not four points.
- Do not present ruleset labels as the register’s own classification.
