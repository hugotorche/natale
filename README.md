# Natale

How the names given at birth shift, one country at a time.

This cut is a sample. It is not the 50-country panel. The page is static and is meant for GitHub Pages.

## In this cut

- **France.** INSEE national file, 1970–2025. Annual. Confidence A.
- **Austria.** Statistik Austria, 2010–2025. Annual. Confidence A. Earlier years count citizens only and are not on the chart.
- **England and Wales.** ONS birth registration, 1996–2025. Annual. Confidence A. `EW` is the code used on the page. It is not an ISO country code.
- **Sweden.** Statistics Sweden, newborns, 1998–2022. Annual. Confidence A. Later years are a different publication and are not joined on.
- **Switzerland.** Federal Statistical Office, newborns, 2000–2025. Annual. Confidence A. The national row only.
- **Ireland.** Central Statistics Office, names given to three or more children, 1964–2025. Annual. Confidence A.
- **Poland.** Ministry of Digital Affairs, first names, 2000–2025. Annual. Confidence A. National files only.

All, girls, and boys use the same categories. The link is the country, `#/FR` or `?country=FR`.

A quarter is kept only when a register publishes all three months of that quarter. These seven do not, so the grain stays the year. A missing period stays blank.

The bands are ruleset v1, kept in `pipeline/ruleset_v1.json`. They are not an official classification. The traditional test is written on each country, because 1950 in France is not 2010 in Austria. Names the ruleset does not claim stay in Unclassified. An empty regional list leaves that band at zero. Each foreign name has one origin, and that origin splits only the foreign band.

Continuity is the share in traditional, modern local, and regional. The ranking places that share next to the foreign share and the unclassified share. It describes the ruleset. It is not a measure of ancestry, and it is not a verdict.

The Europe drawing selects a register. A country with no file stays dim. The United Kingdom shape opens England and Wales.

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
