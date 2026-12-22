# natale — agent guide

Read this file, `BACKLOG.md`, and the latest `FEATURES.md` entry before a change. Nothing ships without Hugo’s agreement.

## What it is

Natale shows how the mix of names given at birth changes, one country at a time. The public page is a static site on GitHub Pages: https://hugotorche.github.io/natale/ The repo is `hugotorche/natale`. The interface is English.

A country leads the view. The home opens on a featured country so the chart is there without an extra choice. The lead is "You are alive, what is your name?" On a wide screen that sentence stays on one line. Chart and Sources are the two tabs in the header. `#/FR` is the chart. `#/FR/sources` is the method. Staying on Sources while changing country keeps that tab. The map and the ranking select a register. There is no second country finder. Scotland, Northern Ireland, and England and Wales are separate shapes. Wales is drawn with England, because the ONS file is not split, so that file is not renamed Great Britain. A country with no file stays dim. The drawing is not coloured by the score. The address bar is the link to a country. `?country=FR` opens the same view. The hash does not carry the sex. All, girls, and boys use one category per name.

There is no account and no payment. Do not add a search by individual name. Do not turn the map into a choropleth of risk.

## Data

GitHub Pages is static. The page reads `data/index.json` and `data/countries/<iso>.json`. Do not invent a count, a quarter, or a year. If a register publishes only years, `granularity` stays `year` and the page says so. `quarters_from_months` keeps a quarter only when all three months are present. An incomplete quarter is dropped and named. It is not filled.

This cut is eleven official registers, all annual:

- France, INSEE, 1900–2025, confidence A. No year in that span is missing. Mayotte stays out before 2012. Traditional means at least 100 children in 1950. That 100 is the reference for the other registers. A name already under 100 in 1950 stays unclassified, including one that was common in 1900.
- England and Wales, ONS, 1996–2025, confidence A. The series starts in 1996 because the workbook does. `EW` is not an ISO code. Traditional means the ONS historical top 100 through 1984. Modern uses the scaled bar on the 1996 published total, which is 70 children.
- Scotland, NRS full list, 1974–2024, confidence A. `SC` is not an ISO code. Counts of 2 or fewer are suppressed, not set to zero. NRS already drops accents, so Chloé and Chloe are one row here. The regional list is empty. Aidan takes the vintage test. It is not on the coinage list. The file stops in 2024.
- Northern Ireland, NISRA full list, 1997–2025, confidence A. `NI` is not an ISO code. Tables 1 and 2 are the counts. Tables 3 and 4 are ranks and are not used. A cell printed as `..` is under 3 and is left out. A dash is zero and is not added. The regional list is empty. Aiden takes the vintage test.
- Ireland, CSO VSA50 and VSA60, 1964–2025, confidence A. A name given to fewer than three children is omitted, not set to zero. Liam is traditional here. Aiden takes the vintage test. It is an Irish name in this file, not the coinage list.
- Austria, Statistik Austria, 2010–2025, confidence A. Sum every district and the GEH bucket once. 1984–2009 count citizens only and are not on the chart. Liam had 63 children in 2010, so the scaled bar counts him as traditional.
- Switzerland, FSO newborns, 2000–2025, confidence A. Geography 8100 only. Do not add cantons or language regions on top of it. Maria and Liam clear the scaled bar in 2000. Hans and Peter stay under it.
- Poland, Ministry of Digital Affairs, first names, 2000–2025, confidence A. National first-name files only. Do not add second names or voivodeships. Half-year files are not used. The 2013 jump in how many names are printed is left as published. Noah reaches 66 in 2025 and is modern. He is not on the foreign list. Liam is modern here too.
- Sweden, SCB newborns, 1998–2022, confidence A. A cell printed as `..` is left out, not set to zero. Do not join Skatteverket’s later years. Noah and Liam already clear the bar in 1998, so both are traditional. Lars stays under it.
- Slovenia, SURS live-birth cubes 05X2001S and 05X2002S, 1992–2025, confidence A. A compound name is one name. From 1999 a name must occur at least 5 times in one year to be listed. From 1992 to 1998 the threshold is 6. A cell printed as `-` is under 5, or the name was not given. It is left out, not set to zero. The bar is the floor of 40. Luka and Ana are traditional. Nik, Zala, Liam, and Adam are modern. Noah peaks at 11 and stays unclassified. Muhamed is the Arabic spelling in the file. The regional list is empty.
- Latvia, CSP table CIJV01, confidence A. A row is a child who on 1 January of the labelled year is under one year old and in the permanent resident population. The chart year is that 1 January, not the calendar birth year. The span is 2012–2026, and 2026 is the complete snapshot. Keep code `LV` only. Do not add Riga or the historical lands on top of it: those rows do not sum to the national total. CSP keeps the first given name only. Artūrs and Arturs stay separate spellings. The vintage test folds accents and does not strip the Latvian ending. A name whose total is three or fewer is omitted. The 2023 and 2024 snapshots are the revised file. Do not splice the older release. Jānis, Anna, Emīlija, and Olivers are traditional. Teodors is modern. Liams reaches 20 and stays unclassified. Aidens is the coinage list. Amina and Leila are the Arabic spellings the file prints. The regional list is empty. Do not use the separate 100-year top-100 tool.

Common means the share of 100 children in France in 1950 (881,650 published births), scaled to that register’s baseline year, and never fewer than 40 children. `common_bar` in `pipeline/build_sample.py` is that rule. A name under the bar stays unclassified. The tail is those names. It is not a missing label, and it is not the foreign list. Do not drop the floor to 20 to make the tail disappear.

Ruleset v1 lives in `pipeline/ruleset_v1.json`. A listed name is invented, regional, or foreign before any vintage test. Each foreign name has one origin. That origin splits the foreign band only. A name in another band is not given an origin. Everything else is traditional, modern, or unclassified, as `pipeline/build_sample.py` describes. Unclassified stays on the chart. An empty regional list leaves that band at zero, and the page says the list is empty. The badge grades the register, not the categories. The page says the categories are ours. The vintage sentence is per register.

Continuity is the share in traditional, modern local, and regional. The shift is the last year minus the first year of that file. The ranking shows that number beside traditional, foreign, and unclassified. A low local stock is often the unclassified tail. The page says the figure is not ancestry and not a verdict. Do not rename it harmony, and do not colour a country as a civilizational risk. Do not relabel a name’s language as the child’s religion or race. Arabic is not Muslim.

Raw downloads stay in `pipeline/raw/` and out of git. Rebuild with the venv and `pipeline/build_sample.py`. The script exits if the span has a hole, a share misses 100, the sexes do not add up, or a pinned name is in the wrong band.

The United States file from the SSA returned 403 from this machine. Do not replace it with a third-party mirror unless Hugo asks. Statbel’s national workbook and the New Zealand catalogue also blocked this machine. Do not replace them with a mirror. Norway’s SSB table is names already used by at least 200 people, and the definition changes in 2021. Do not put it on the chart as if it were every birth. Spain’s newborn file is the 100 most frequent names. Portugal’s IRN file is a top 10 or top 20. Italy’s ISTAT file is a top 50, and the full list is not released. Germany has no national birth-name cube. Denmark publishes a top 50 with spellings grouped. Luxembourg’s published names are the top of a brochure. Czechia publishes ranks. None of these is a quarter, and none of them belongs in the ranking.

## Look

Natale has its own page. It is not the Ruby Red layout. The field is near-black `#0c100e`, the type is cream `#ebe4d6`, and the rules are gold `#d4af5a`. Pine `#3dbe78` is traditional. Holly `#e15b6a` is modern. The wordmark is a serif. The figures are monospace. The chart is one line per band, and one line per foreign origin that reaches 0.2 in some year. The lines are not stacked. Unclassified is a thin dashed line with no fill. Legend chips sit above the plot. A dashed guide and a dot mark the active year. The tooltip is a dark card and hides when the pointer leaves. Leaving the chart does not jump the year back. On a wide screen the year detail sits to the right of the chart. The continuity number stays above that detail. On a desktop the chart view fills the window. The map card is a square and the drawing fills it. The ranking is the same height, wider, and numbered from 1. The chart uses the width under them and shows the whole curve. The year list scrolls inside the rail. Sources may scroll. The map keeps Europe’s shape. It is not stretched and it is not cropped. The method, the vintage test, and the every-year table live on the Sources tab. The map note lives there too.

## Deploy

Push to `main` updates GitHub Pages from the repository root. There is no build step on GitHub. Commit the JSON the script writes. Do not enable Jekyll.

## Leave alone

- Do not crawl a 50-country panel in this repo until Hugo asks. The backlog names the next registers.
- Do not backfill a quarter or a missing year. A year is not four points.
- Do not present ruleset labels as the register’s own classification.
