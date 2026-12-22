#!/usr/bin/env python3
"""Build the sample country files from two official registers.

France: INSEE national file, chart years 1970–2025.
England and Wales: ONS 1996–2025 workbook, plus the historical top 100
through 1984 as the traditional-stock test.

The raw files stay in pipeline/raw and are not committed.
"""

from __future__ import annotations

import csv
import json
import sys
import unicodedata
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "pipeline" / "raw"
RULES_PATH = ROOT / "pipeline" / "ruleset_v1.json"
DATA = ROOT / "data"

CATS = [
    "traditional",
    "modern",
    "regional",
    "foreign",
    "invented",
    "unclassified",
]

FR_ZIP = RAW / "prenoms-2025-nat_csv.zip"
FR_URL = "https://www.insee.fr/fr/statistiques/fichier/8595130/prenoms-2025-nat_csv.zip"
ONS_XLSX = RAW / "babynames1996to2025.xlsx"
ONS_URL = (
    "https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/"
    "birthsdeathsandmarriages/livebirths/datasets/"
    "babynamesinenglandandwalesfrom1996/1996to2025/babynames1996to2025.xlsx"
)
HIST_XLSX = RAW / "historicalnames2024.xlsx"
HIST_URL = (
    "https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/"
    "birthsdeathsandmarriages/livebirths/datasets/"
    "babynamesenglandandwalestop100babynameshistoricaldata/1904to2024/"
    "historicalnames2024.xlsx"
)

GITHUB_RULES = "https://github.com/hugotorche/natale/blob/main/pipeline/ruleset_v1.json"


def fold(name: str) -> str:
    text = name.strip().upper()
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return text.replace("Œ", "OE").replace("Æ", "AE")


def residual(folded: str) -> bool:
    return (
        not folded
        or folded.startswith("_")
        or "PRENOM" in folded
        or folded in {"RARES", "ABRARE"}
    )


def prettify_upper(name: str) -> str:
    parts = []
    for part in name.split("-"):
        if not part:
            parts.append(part)
            continue
        parts.append(part[:1].upper() + part[1:].lower())
    return "-".join(parts)


def load_rules() -> dict:
    rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))
    lists = {}
    for iso, block in rules["countries"].items():
        lookup = {}
        for cat in ("invented", "regional", "foreign"):
            for item in block[cat]:
                key = fold(item["name"])
                if key != item["name"]:
                    raise SystemExit(f"{iso} list name is not folded: {item['name']}")
                if key in lookup:
                    raise SystemExit(f"{iso} duplicate list name: {key}")
                lookup[key] = cat
        lists[iso] = lookup
    return {"raw": rules, "lookup": lists}


def tenths(counts: dict[str, int]) -> dict[str, float]:
    total = sum(counts.values())
    if total <= 0:
        return {cat: 0.0 for cat in CATS}
    raw = {cat: counts[cat] * 1000 / total for cat in CATS}
    rounded = {cat: int(round(raw[cat])) for cat in CATS}
    drift = 1000 - sum(rounded.values())
    if drift != 0:
        target = max(CATS, key=lambda cat: (raw[cat], -CATS.index(cat)))
        rounded[target] += drift
    return {cat: rounded[cat] / 10 for cat in CATS}


def leaders_for(pairs: list[tuple[int, str]], births: int) -> list[dict]:
    pairs.sort(key=lambda item: (-item[0], item[1]))
    out = []
    for count, name in pairs[:3]:
        if count <= 0:
            continue
        share = round(count * 1000 / births) / 10 if births else 0.0
        out.append({"name": name, "births": count, "share": share})
    return out


def series_from(window: dict[int, dict[str, int]], cat_of: dict[str, str]) -> list[dict]:
    rows = []
    for year in sorted(window):
        counts = {cat: 0 for cat in CATS}
        names: dict[str, list[tuple[int, str]]] = {cat: [] for cat in CATS}
        for name, count in window[year].items():
            cat = cat_of[fold(name)]
            counts[cat] += count
            names[cat].append((count, name))
        births = sum(counts.values())
        if births <= 0:
            continue
        shares = tenths(counts)
        rows.append(
            {
                "period": str(year),
                "births": births,
                **shares,
                "leaders": {
                    cat: leaders_for(names[cat], births) for cat in CATS
                },
            }
        )
    return rows


def assert_span(rows: list[dict], start: int, end: int, label: str) -> None:
    years = [int(row["period"]) for row in rows]
    expect = list(range(start, end + 1))
    if years != expect:
        missing = sorted(set(expect) - set(years))
        extra = sorted(set(years) - set(expect))
        raise SystemExit(f"{label} years are not {start}–{end}. missing={missing} extra={extra}")
    for row in rows:
        total = sum(row[cat] for cat in CATS)
        if abs(total - 100) > 0.05:
            raise SystemExit(f"{label} {row['period']} shares sum to {total}")
        if any(row[cat] < 0 for cat in CATS):
            raise SystemExit(f"{label} {row['period']} has a negative share")


def download(url: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size > 0:
        return
    import urllib.request

    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "natale-sample/0.1"})
    print(f"downloading {dest.name}")
    with urllib.request.urlopen(req, timeout=120) as response, dest.open("wb") as handle:
        handle.write(response.read())


def build_france(lookup: dict[str, str]) -> dict:
    download(FR_URL, FR_ZIP)
    with zipfile.ZipFile(FR_ZIP) as archive:
        names = [name for name in archive.namelist() if name.endswith(".csv")]
        if len(names) != 1:
            raise SystemExit(f"expected one CSV in the INSEE zip, found {names}")
        raw = archive.read(names[0])

    text = raw.decode("utf-8-sig")
    reader = csv.DictReader(text.splitlines(), delimiter=";")
    baseline = defaultdict(int)
    folded_year = defaultdict(lambda: defaultdict(int))
    window = defaultdict(lambda: defaultdict(int))
    display = {}

    for row in reader:
        name = (row.get("prenom") or "").strip()
        period = (row.get("periode") or "").strip()
        if not name or not period.isdigit():
            continue
        try:
            count = int(row["valeur"])
        except (TypeError, ValueError):
            continue
        if count <= 0:
            continue
        year = int(period)
        folded = fold(name)
        if residual(folded):
            if 1970 <= year <= 2025:
                window[year][prettify_upper(name)] += count
            continue
        folded_year[folded][year] += count
        if year == 1950:
            baseline[folded] += count
        if 1970 <= year <= 2025:
            shown = prettify_upper(name)
            window[year][shown] += count
            display[shown] = shown

    cat_of = {}
    for folded, years in folded_year.items():
        if folded in lookup:
            cat_of[folded] = lookup[folded]
            continue
        if baseline[folded] >= 100:
            cat_of[folded] = "traditional"
            continue
        if any(year > 1950 and count >= 100 for year, count in years.items()):
            cat_of[folded] = "modern"
            continue
        cat_of[folded] = "unclassified"

    for name in list(window[2025].keys()) if 2025 in window else []:
        cat_of.setdefault(fold(name), "unclassified")
    # Any residual or unseen spelling in the window still needs a category.
    for year_rows in window.values():
        for name in year_rows:
            cat_of.setdefault(fold(name), "unclassified")

    rows = series_from(window, cat_of)
    assert_span(rows, 1970, 2025, "FR")
    births_2025 = next(row["births"] for row in rows if row["period"] == "2025")
    if not 400_000 <= births_2025 <= 900_000:
        raise SystemExit(f"FR 2025 published births look wrong: {births_2025}")
    expect = {
        "GABRIEL": "traditional",
        "MARIE": "traditional",
        "JEAN": "traditional",
        "LOUIS": "traditional",
        "LEO": "modern",
        "ARTHUR": "modern",
        "MAEL": "regional",
        "KEVIN": "foreign",
        "NOAH": "foreign",
        "ENZO": "foreign",
    }
    for name, cat in expect.items():
        if cat_of.get(name) != cat:
            raise SystemExit(f"FR {name} is {cat_of.get(name)}, expected {cat}")

    unmatched = sorted(name for name in lookup if name not in folded_year)
    print("FR unmatched list names:", ", ".join(unmatched) or "none")
    print_snapshot("FR", rows, (1970, 1990, 2005, 2025))

    return {
        "iso2": "FR",
        "name": "France",
        "granularity": "year",
        "confidence": "A",
        "confidence_note": "Official national civil register, INSEE. The categories are ruleset v1, not an INSEE classification.",
        "grain_note": "Annual register. Quarters are not published, and none were added.",
        "denominator": "Published national counts for that year, both sexes. INSEE rounds each cell to the nearest 5.",
        "sources": [
            {
                "label": "INSEE, Fichier des prénoms, national file, 1900–2025 edition",
                "url": "https://www.insee.fr/fr/statistiques/8595130?sommaire=8595113",
            },
            {"label": "Ruleset v1", "url": GITHUB_RULES},
        ],
        "methodology": [
            "The counts are the INSEE national file of names given to children born in France, the edition that runs from 1900 to 2025. Each published count is already rounded to the nearest 5. Before 2012 the file leaves out Mayotte.",
            "The chart uses 1970 to 2025. INSEE publishes a year, not a quarter, so the grain is the year. No year in that span is missing, and none was filled in.",
            "The denominator is every published count that year, boys and girls together. Spellings are not merged: Noah and Noé stay apart. The 100-child test below adds both sexes, and spellings that fold to the same letters, before the chart splits them again.",
            "The bands are ruleset v1. A name on the invented, regional, or foreign list stays there. Otherwise a name given to at least 100 children in 1950 is traditional. A name that reaches 100 children in any later year is modern, including a name that had already been common before 1950 and then fell away. Anything else is unclassified, including residual rows such as RARES.",
            "A name keeps one category in every year. The lists, with a one-line note each, are pipeline/ruleset_v1.json.",
        ],
        "categories": CATS,
        "ruleset": "v1",
        "series": rows,
        "_display": display,
    }


def read_historical(path: Path) -> set[str]:
    import openpyxl

    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    found = set()
    for sheet in ("Table_1", "Table_2"):
        ws = book[sheet]
        header = None
        for row in ws.iter_rows(values_only=True):
            if row and row[0] == "Rank":
                header = row
                continue
            if header is None or row is None:
                continue
            for cell, year in zip(row[1:], header[1:]):
                if not isinstance(year, int) or year > 1984:
                    continue
                if isinstance(cell, str) and cell.strip():
                    found.add(fold(cell))
    book.close()
    if len(found) < 200:
        raise SystemExit(f"historical top 100 parse looks short: {len(found)} names")
    return found


def build_england(lookup: dict[str, str], historical: set[str]) -> dict:
    import openpyxl

    download(ONS_URL, ONS_XLSX)
    book = openpyxl.load_workbook(ONS_XLSX, read_only=True, data_only=True)
    folded_year = defaultdict(lambda: defaultdict(int))
    window = defaultdict(lambda: defaultdict(int))

    for sheet in ("Table_1", "Table_2"):
        ws = book[sheet]
        header = None
        columns = []
        for row in ws.iter_rows(values_only=True):
            if not row:
                continue
            if row[0] == "Name":
                header = row
                columns = []
                for index, cell in enumerate(header):
                    if isinstance(cell, str) and cell.strip().endswith("Count"):
                        year = int(cell.strip().split()[0])
                        columns.append((index, year))
                continue
            if header is None or not isinstance(row[0], str):
                continue
            name = row[0].strip()
            if not name or name.lower().startswith("note"):
                continue
            folded = fold(name)
            for index, year in columns:
                value = row[index] if index < len(row) else None
                if isinstance(value, bool) or not isinstance(value, (int, float)):
                    continue
                count = int(value)
                if count <= 0:
                    continue
                folded_year[folded][year] += count
                window[year][name] += count
    book.close()

    cat_of = {}
    for folded, years in folded_year.items():
        if residual(folded):
            cat_of[folded] = "unclassified"
            continue
        if folded in lookup:
            cat_of[folded] = lookup[folded]
            continue
        if folded in historical:
            cat_of[folded] = "traditional"
            continue
        if any(count >= 100 for count in years.values()):
            cat_of[folded] = "modern"
            continue
        cat_of[folded] = "unclassified"
    for year_rows in window.values():
        for name in year_rows:
            cat_of.setdefault(fold(name), "unclassified")

    rows = series_from(window, cat_of)
    assert_span(rows, 1996, 2025, "EW")
    births_2025 = next(row["births"] for row in rows if row["period"] == "2025")
    if not 300_000 <= births_2025 <= 800_000:
        raise SystemExit(f"EW 2025 published births look wrong: {births_2025}")
    expect = {
        "WILLIAM": "traditional",
        "MARY": "traditional",
        "MUHAMMAD": "foreign",
        "DYLAN": "regional",
        "NEVAEH": "invented",
    }
    for name, cat in expect.items():
        if cat_of.get(name) != cat:
            raise SystemExit(f"EW {name} is {cat_of.get(name)}, expected {cat}")

    latest = next(row for row in rows if row["period"] == "2025")
    foreign_names = [item["name"] for item in latest["leaders"]["foreign"]]
    if "Muhammad" not in foreign_names:
        raise SystemExit(f"EW 2025 foreign leaders do not include Muhammad: {foreign_names}")

    unmatched = sorted(name for name in lookup if name not in folded_year)
    print("EW unmatched list names:", ", ".join(unmatched) or "none")
    print_snapshot("EW", rows, (1996, 2010, 2025))

    return {
        "iso2": "EW",
        "name": "England and Wales",
        "granularity": "year",
        "confidence": "A",
        "confidence_note": "Official birth registration, ONS, for England and Wales. The categories are ruleset v1, not an ONS classification.",
        "grain_note": "Annual register, from 1996. Quarters are not published, and none were added.",
        "denominator": "Published counts for that year, both sexes. A name given to 2 children or fewer is redacted by ONS and is not in the denominator.",
        "sources": [
            {
                "label": "ONS, Baby names in England and Wales, 1996 to 2025",
                "url": "https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/datasets/babynamesinenglandandwalesfrom1996",
            },
            {
                "label": "ONS, Top 100 baby names at ten-year intervals, 1904 to 2024",
                "url": "https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/datasets/babynamesenglandandwalestop100babynameshistoricaldata",
            },
            {"label": "Ruleset v1", "url": GITHUB_RULES},
        ],
        "methodology": [
            "The counts are ONS Table 1 (girls) and Table 2 (boys) for England and Wales, 1996 to 2025, taken from birth registration. A name given to 2 children or fewer is redacted and is left out of the denominator. The exact spelling on the certificate is kept.",
            "The chart starts in 1996 because that is the first year of this file. Earlier decades are not estimated. No year from 1996 to 2025 is missing, and none was filled in.",
            "Traditional means the exact spelling, ignoring case, appears in the ONS top 100 at a ten-year point from 1904 through 1984. That file is a ranking, not a full count, so an old name can miss it.",
            "Foreign, regional, and invented are applied first, from the lists in pipeline/ruleset_v1.json. A name that is on none of those lists, is absent from the 1904–1984 top 100, and reaches 100 published births in a year from 1996 to 2025 is modern. The rest is unclassified.",
            "England and Wales is not the United Kingdom. Scotland and Northern Ireland keep their own registers and are not in this cut. EW is the code used on this page. It is not an ISO country code.",
        ],
        "categories": CATS,
        "ruleset": "v1",
        "series": rows,
    }


def print_snapshot(label: str, rows: list[dict], years: tuple[int, ...]) -> None:
    wanted = {str(year) for year in years}
    for row in rows:
        if row["period"] not in wanted:
            continue
        bits = " ".join(f"{cat[:3]} {row[cat]:5.1f}" for cat in CATS)
        print(f"{label} {row['period']} births {row['births']:7d}  {bits}")
        for cat in ("traditional", "modern", "regional", "foreign", "invented"):
            names = ", ".join(item["name"] for item in row["leaders"][cat]) or "—"
            print(f"    {cat}: {names}")


def write_country(payload: dict) -> None:
    payload.pop("_display", None)
    path = DATA / "countries" / f"{payload['iso2'].lower()}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size} bytes)")


def main() -> None:
    rules = load_rules()
    france = build_france(rules["lookup"]["FR"])
    download(HIST_URL, HIST_XLSX)
    historical = read_historical(HIST_XLSX)
    print(f"historical stock through 1984: {len(historical)} folded names")
    england = build_england(rules["lookup"]["EW"], historical)
    write_country(france)
    write_country(england)
    index = {
        "featured": "FR",
        "ruleset": "v1",
        "updated": "2026-12-22",
        "sample": True,
        "countries": [
            {
                "iso2": payload["iso2"],
                "name": payload["name"],
                "confidence": payload["confidence"],
                "granularity": payload["granularity"],
                "from": payload["series"][0]["period"],
                "to": payload["series"][-1]["period"],
            }
            for payload in (france, england)
        ],
    }
    (DATA / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("wrote data/index.json")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
