# Natale

You are alive, what is your name?

This cut is a sample. It is not the 50-country panel. The page is static and is meant for GitHub Pages. The chart is one line per band. Sources sit on their own tab.

## In this cut

- **France.** INSEE national file, 1900–2025. Annual. Confidence A. Traditional means at least 100 children in 1950.
- **Ireland.** Central Statistics Office, names given to three or more children, 1964–2025. Annual. Confidence A.
- **England and Wales.** ONS birth registration, 1996–2025. Annual. Confidence A. `EW` is the code used on the page. It is not an ISO country code, and it is not Great Britain. Wales is not published apart from England.
- **Scotland.** National Records of Scotland, full list, 1974–2024. Annual. Confidence A. `SC` is not an ISO code. Counts of 2 or fewer are left out.
- **Northern Ireland.** NISRA, full list, 1997–2025. Annual. Confidence A. `NI` is not an ISO code. Counts under 3 are left out.
- **Austria.** Statistik Austria, 2010–2025. Annual. Confidence A. Earlier years count citizens only and are not on the chart.
- **Switzerland.** Federal Statistical Office, newborns, 2000–2025. Annual. Confidence A. The national row only.
- **Poland.** Ministry of Digital Affairs, first names, 2000–2025. Annual. Confidence A. National files only.
- **Sweden.** Statistics Sweden, newborns, 1998–2022. Annual. Confidence A. Later years are a different publication and are not joined on.
- **Slovenia.** SURS, live births, 1992–2025. Annual. Confidence A. A count under 5 is left out. The commonness bar is 40.
- **Latvia.** CSP, children under one year old in the resident population on 1 January, 2012–2026. Annual. Confidence A. The national row only. The year on the chart is that 1 January.

All, girls, and boys use the same categories. The link is the country, `#/FR` or `#/FR/sources`. `?country=FR` opens the chart. The map and the ranking open a register. There is no second finder.

A quarter is kept only when a register publishes all three months of that quarter. These eleven do not, so the grain stays the year. A missing period stays blank.

The bands are ruleset v1, kept in `pipeline/ruleset_v1.json`. They are not an official classification. Common means the share of 100 children in France in 1950, scaled to that register, and never fewer than 40 children. Names under that bar stay in Unclassified. An empty regional list leaves that band at zero. Each foreign name has one origin, and that origin is its own line when it reaches 0.2. An origin is not a religion and not a race.

Continuity is the share in traditional, modern local, and regional. The ranking places that share next to the foreign share and the unclassified share. It describes the ruleset. It is not a measure of ancestry, and it is not a verdict.

The Europe drawing selects a register. A country with no file stays dim. Scotland, Northern Ireland, and England and Wales are separate shapes. Wales is drawn with England, because the register is not split. On a wide screen the sentence stays on one line. The map fills a square, the ranking beside it is numbered, and the chart fills the width under them.

## Run it

Open `index.html` through a local server. Fetching the JSON from a `file://` page will fail.

```bash
python3 -m http.server 8765
```

Then open http://127.0.0.1:8765/

## Rebuild the sample

The raw registers are downloaded into `pipeline/raw/` and are not committed.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python pipeline/build_sample.py
```

The script stops if a year is missing, a share does not sum to 100, or a known name lands in the wrong band.
