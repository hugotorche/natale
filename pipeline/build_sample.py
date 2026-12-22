#!/usr/bin/env python3
"""Build the country files from official registers.

France: INSEE, chart years 1970–2025.
England and Wales: ONS 1996–2025, plus the historical top 100 through 1984.
Austria: Statistik Austria, chart years 2010–2025. District rows are summed.
Sweden: SCB table of newborns, 1998–2022. Later Skatteverket years are not joined.
Switzerland: BFS newborn cube, Switzerland only, from 2000.
Ireland: CSO VSA50 and VSA60, names given to at least three children, 1964–2025.
Poland: Ministry of Digital Affairs, first names, 2000–2025.

A quarter is produced only when all three months of that quarter were published.
None of these registers publish months, so every shipped series stays annual.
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


ORIGINS = {
    "Arabic",
    "English",
    "Greek or Arabic",
    "Hebrew",
    "International",
    "Irish",
    "Italian",
    "Latin",
    "Portuguese",
}


def load_rules() -> dict:
    rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))
    lists = {}
    origins = {}
    for iso, block in rules["countries"].items():
        lookup = {}
        origin_of = {}
        for cat in ("invented", "regional", "foreign"):
            for item in block[cat]:
                key = fold(item["name"])
                if key != item["name"]:
                    raise SystemExit(f"{iso} list name is not folded: {item['name']}")
                if key in lookup:
                    raise SystemExit(f"{iso} duplicate list name: {key}")
                lookup[key] = cat
                if cat == "foreign":
                    origin = item.get("origin")
                    if origin not in ORIGINS:
                        raise SystemExit(f"{iso} {key} has no usable origin: {origin!r}")
                    origin_of[key] = origin
        lists[iso] = lookup
        origins[iso] = origin_of
    return {"raw": rules, "lookup": lists, "origins": origins}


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


def origins_for(
    counts: dict[str, int],
    name_lists: dict[str, list[tuple[int, str]]],
    births: int,
    foreign_share: float,
) -> list[dict]:
    items = []
    for origin, count in counts.items():
        if count <= 0:
            continue
        share = round(count * 1000 / births) / 10 if births else 0.0
        items.append(
            {
                "origin": origin,
                "births": count,
                "share": share,
                "leaders": leaders_for(list(name_lists[origin]), births),
            }
        )
    items.sort(key=lambda item: (-item["births"], item["origin"]))
    if not items or foreign_share <= 0:
        return items
    target = int(round(foreign_share * 10))
    got = int(round(sum(item["share"] for item in items) * 10))
    drift = target - got
    adjusted = round(items[0]["share"] * 10 + drift) / 10
    if drift and adjusted >= 0:
        items[0]["share"] = adjusted
    return items


def series_from(
    window: dict[int, dict[str, int]],
    cat_of: dict[str, str],
    origin_of: dict[str, str],
) -> list[dict]:
    rows = []
    for year in sorted(window):
        counts = {cat: 0 for cat in CATS}
        names: dict[str, list[tuple[int, str]]] = {cat: [] for cat in CATS}
        origin_counts: dict[str, int] = defaultdict(int)
        origin_names: dict[str, list[tuple[int, str]]] = defaultdict(list)
        for name, count in window[year].items():
            folded = fold(name)
            cat = cat_of[folded]
            counts[cat] += count
            names[cat].append((count, name))
            if cat != "foreign":
                continue
            origin = origin_of.get(folded)
            if not origin:
                raise SystemExit(f"foreign name has no origin: {name}")
            origin_counts[origin] += count
            origin_names[origin].append((count, name))
        births = sum(counts.values())
        if births <= 0:
            continue
        if sum(origin_counts.values()) != counts["foreign"]:
            raise SystemExit(f"{year} foreign origins do not add up")
        shares = tenths(counts)
        rows.append(
            {
                "period": str(year),
                "births": births,
                **shares,
                "leaders": {
                    cat: leaders_for(names[cat], births) for cat in CATS
                },
                "origins": origins_for(origin_counts, origin_names, births, shares["foreign"]),
            }
        )
    return rows


def show_name(name: str) -> str:
    name = name.strip()
    letters = [ch for ch in name if ch.isalpha()]
    if letters and all(ch.isupper() for ch in letters):
        return prettify_upper(name)
    return name


def classify(folded_year: dict, lookup: dict[str, str], baseline: int, threshold: int) -> dict[str, str]:
    cat_of = {}
    for folded, years in folded_year.items():
        if residual(folded):
            cat_of[folded] = "unclassified"
            continue
        if folded in lookup:
            cat_of[folded] = lookup[folded]
            continue
        if years.get(baseline, 0) >= threshold:
            cat_of[folded] = "traditional"
            continue
        if any(year > baseline and count >= threshold for year, count in years.items()):
            cat_of[folded] = "modern"
            continue
        cat_of[folded] = "unclassified"
    return cat_of


def assert_sex(all_rows: list[dict], girl_rows: list[dict], boy_rows: list[dict], label: str) -> None:
    periods = [row["period"] for row in all_rows]
    if periods != [row["period"] for row in girl_rows] or periods != [row["period"] for row in boy_rows]:
        raise SystemExit(f"{label} girls or boys do not cover the same periods as the total")
    for all_row, girl_row, boy_row in zip(all_rows, girl_rows, boy_rows):
        if girl_row["births"] + boy_row["births"] != all_row["births"]:
            raise SystemExit(
                f"{label} {all_row['period']} sexes "
                f"{girl_row['births']}+{boy_row['births']} != {all_row['births']}"
            )


def quarters_from_months(
    monthly: dict[tuple[int, int], dict[str, int]],
) -> tuple[dict[str, dict[str, int]], list[str]]:
    """Sum published months into calendar quarters.

    A quarter is kept only when all three of its months are present.
    A missing month is not filled. A quarter with some months and not
    all three is listed in the omitted result and dropped.
    """
    present: dict[str, set[int]] = defaultdict(set)
    sums: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for (year, month), counts in monthly.items():
        if month < 1 or month > 12:
            raise ValueError(f"month out of range: {month}")
        quarter = (month - 1) // 3 + 1
        key = f"{year}-Q{quarter}"
        present[key].add(month)
        for name, count in counts.items():
            if count > 0:
                sums[key][name] += count
    kept: dict[str, dict[str, int]] = {}
    omitted: list[str] = []
    for key in sorted(sums):
        if len(present[key]) == 3:
            kept[key] = dict(sums[key])
        else:
            omitted.append(key)
    return kept, omitted


def check_quarters() -> None:
    kept, omitted = quarters_from_months(
        {
            (2020, 1): {"A": 1},
            (2020, 2): {"A": 2, "B": 4},
            (2020, 3): {"A": 3},
            (2020, 4): {"A": 9},
            (2020, 5): {"A": 1},
            (2020, 10): {"A": 1},
            (2020, 11): {"A": 1},
            (2020, 12): {"A": 1},
        }
    )
    if set(kept) != {"2020-Q1", "2020-Q4"} or kept["2020-Q1"] != {"A": 6, "B": 4}:
        raise SystemExit(f"quarter sum failed: {kept}")
    if omitted != ["2020-Q2"]:
        raise SystemExit(f"incomplete quarter was not dropped: {omitted}")
    kept_one, omitted_one = quarters_from_months({(2021, 7): {"A": 5}})
    if kept_one or omitted_one != ["2021-Q3"]:
        raise SystemExit("a single month was turned into a quarter")
    print("quarter check ok")


def with_sex(payload: dict, girl_rows: list[dict], boy_rows: list[dict]) -> dict:
    payload["by_sex"] = {"girls": girl_rows, "boys": boy_rows}
    return payload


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


def build_france(lookup: dict[str, str], origin_of: dict[str, str]) -> dict:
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
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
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
        sex = (row.get("sexe") or "").strip()
        if sex not in {"1", "2"}:
            raise SystemExit(f"FR unexpected sex {sex!r} for {name}")
        year = int(period)
        folded = fold(name)
        bucket = boys if sex == "1" else girls
        if residual(folded):
            if 1970 <= year <= 2025:
                shown = prettify_upper(name)
                window[year][shown] += count
                bucket[year][shown] += count
            continue
        folded_year[folded][year] += count
        if year == 1950:
            baseline[folded] += count
        if 1970 <= year <= 2025:
            shown = prettify_upper(name)
            window[year][shown] += count
            bucket[year][shown] += count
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

    rows = series_from(window, cat_of, origin_of)
    girl_rows = series_from(girls, cat_of, origin_of)
    boy_rows = series_from(boys, cat_of, origin_of)
    assert_span(rows, 1970, 2025, "FR")
    assert_sex(rows, girl_rows, boy_rows, "FR")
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
            "Girls and boys use those same categories. The 100-child test is run on both sexes together, and the buttons then split the counts.",
        ],
        "categories": CATS,
        "ruleset": "v1",
        "vintage_note": "Traditional means at least 100 children in 1950, both sexes together. Another register on this page uses its own baseline.",
        "series": rows,
        "by_sex": {"girls": girl_rows, "boys": boy_rows},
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


def build_england(lookup: dict[str, str], historical: set[str], origin_of: dict[str, str]) -> dict:
    import openpyxl

    download(ONS_URL, ONS_XLSX)
    book = openpyxl.load_workbook(ONS_XLSX, read_only=True, data_only=True)
    folded_year = defaultdict(lambda: defaultdict(int))
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))

    for sheet in ("Table_1", "Table_2"):
        bucket = girls if sheet == "Table_1" else boys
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
                bucket[year][name] += count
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

    rows = series_from(window, cat_of, origin_of)
    girl_rows = series_from(girls, cat_of, origin_of)
    boy_rows = series_from(boys, cat_of, origin_of)
    assert_span(rows, 1996, 2025, "EW")
    assert_sex(rows, girl_rows, boy_rows, "EW")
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
            "Girls are ONS Table 1 and boys are Table 2. They use the same categories. The traditional test and the 100-birth test are run on both sexes together.",
        ],
        "categories": CATS,
        "ruleset": "v1",
        "vintage_note": "Traditional means the exact spelling is in the ONS top 100 at a ten-year point from 1904 through 1984. It is not the French test of 100 children in 1950.",
        "series": rows,
        "by_sex": {"girls": girl_rows, "boys": boy_rows},
    }


def finish_register(
    label: str,
    window: dict,
    girls: dict,
    boys: dict,
    cat_of: dict[str, str],
    start: int,
    end: int,
    expect: dict[str, str],
    low: int,
    high: int,
    origin_of: dict[str, str],
) -> tuple[list[dict], list[dict], list[dict]]:
    for year_rows in window.values():
        for name in year_rows:
            cat_of.setdefault(fold(name), "unclassified")
    rows = series_from(window, cat_of, origin_of)
    girl_rows = series_from(girls, cat_of, origin_of)
    boy_rows = series_from(boys, cat_of, origin_of)
    assert_span(rows, start, end, label)
    assert_sex(rows, girl_rows, boy_rows, label)
    assert_births(rows, low, high, label)
    for row in rows:
        if not str(row["period"]).isdigit():
            raise SystemExit(f"{label} {row['period']} is not a published year")
    for name, cat in expect.items():
        if cat_of.get(name) != cat:
            raise SystemExit(f"{label} {name} is {cat_of.get(name)}, expected {cat}")
    return rows, girl_rows, boy_rows


def assert_births(rows: list[dict], low: int, high: int, label: str) -> None:
    for row in rows:
        if not low <= row["births"] <= high:
            raise SystemExit(f"{label} {row['period']} births {row['births']} outside {low}–{high}")


def read_text_csv(path: Path, delimiter: str = ","):
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    return csv.DictReader(text.splitlines(), delimiter=delimiter)


AT_CSV = RAW / "OGDEXT_VORNAMEN_1.csv"
AT_URL = "https://data.statistik.gv.at/data/OGDEXT_VORNAMEN_1.csv"
SE_DIR = RAW / "sweden"
SE_URL = "https://api.scb.se/OV0104/v1/doris/en/ssd/BE/BE0001/BE0001D/BE0001Nyfodda"
CH_GIRLS = RAW / "ch-girls.csv"
CH_BOYS = RAW / "ch-boys.csv"
CH_GIRLS_URL = (
    "https://disseminate.stats.swiss/rest/data/CH1.BEVNAT,DF_BEVNAT_PRENOMS_2,1.0.0/"
    "8100..A.COUNT?startPeriod=2000&endPeriod=2025"
)
CH_BOYS_URL = (
    "https://disseminate.stats.swiss/rest/data/CH1.BEVNAT,DF_BEVNAT_PRENOMS_1,1.0.0/"
    "8100..A.COUNT?startPeriod=2000&endPeriod=2025"
)


def download_labeled(url: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size > 100_000:
        return
    import urllib.request

    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "natale-sample/0.2",
            "Accept": "application/vnd.sdmx.data+csv;labels=both",
        },
    )
    print(f"downloading {dest.name}")
    with urllib.request.urlopen(req, timeout=180) as response, dest.open("wb") as handle:
        handle.write(response.read())


def ensure_sweden() -> None:
    parts = sorted(SE_DIR.glob("part*.csv"))
    if parts and sum(path.stat().st_size for path in parts) > 1_000_000:
        return
    import urllib.request

    print("downloading Sweden metadata")
    req = urllib.request.Request(SE_URL, headers={"User-Agent": "natale-sample/0.2"})
    with urllib.request.urlopen(req, timeout=60) as response:
        meta = json.loads(response.read().decode("utf-8"))
    names = next(item["values"] for item in meta["variables"] if item["code"] == "Tilltalsnamn")
    SE_DIR.mkdir(parents=True, exist_ok=True)
    for index in range(0, len(names), 2000):
        chunk = names[index : index + 2000]
        dest = SE_DIR / f"part{index // 2000:02d}.csv"
        body = {
            "query": [
                {"code": "Tilltalsnamn", "selection": {"filter": "item", "values": chunk}},
                {"code": "Kon", "selection": {"filter": "all", "values": ["*"]}},
                {"code": "ContentsCode", "selection": {"filter": "item", "values": ["000004F5"]}},
                {"code": "Tid", "selection": {"filter": "all", "values": ["*"]}},
            ],
            "response": {"format": "csv"},
        }
        post = urllib.request.Request(
            SE_URL,
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json", "User-Agent": "natale-sample/0.2"},
        )
        print(f"downloading {dest.name}")
        with urllib.request.urlopen(post, timeout=180) as response:
            dest.write_bytes(response.read())


def build_austria(lookup: dict[str, str], origin_of: dict[str, str]) -> dict:
    download(AT_URL, AT_CSV)
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    for row in read_text_csv(AT_CSV, ";"):
        try:
            year = int(row["C-JAHR-0"])
            count = int(row["F-ANZAHL_LGEB"])
        except (TypeError, ValueError):
            continue
        if year < 2010 or year > 2025 or count <= 0:
            continue
        sex = row["C-GESCHLECHT-0"].strip()
        if sex not in {"1", "2"}:
            raise SystemExit(f"AT unexpected sex {sex!r}")
        shown = show_name(row["F-VORNAME_NORMALISIERT"])
        if not shown:
            continue
        window[year][shown] += count
        (boys if sex == "1" else girls)[year][shown] += count
        folded_year[fold(shown)][year] += count
    cat_of = classify(folded_year, lookup, 2010, 100)
    rows, girl_rows, boy_rows = finish_register(
        "AT", window, girls, boys, cat_of, 2010, 2025,
        {
            "ANNA": "traditional",
            "MARIA": "traditional",
            "PAUL": "traditional",
            "LIAM": "modern",
            "JAYDEN": "invented",
            "MOHAMMED": "foreign",
        },
        65_000, 100_000, origin_of,
    )
    print("AT unmatched list names:", ", ".join(sorted(name for name in lookup if name not in folded_year)) or "none")
    print_snapshot("AT", rows, (2010, 2024, 2025))
    return with_sex(
        {
            "iso2": "AT",
            "name": "Austria",
            "granularity": "year",
            "confidence": "A",
            "confidence_note": "Official birth register, Statistik Austria. The categories are ruleset v1, not an official classification.",
            "grain_note": "Annual register. The file has a year and a district, not a month. No quarter was added.",
            "vintage_note": "Traditional means at least 100 children in 2010, both sexes together. It is not the French test of 100 children in 1950.",
            "denominator": "Published counts for babies in Austria, both sexes. District rows and the GEH bucket are added once. A name under the disclosure rule is absent.",
            "sources": [
                {
                    "label": "Statistik Austria, first names of newborns, OGDEXT_VORNAMEN_1",
                    "url": "https://data.statistik.gv.at/web/meta.jsp?dataset=OGDEXT_VORNAMEN_1",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are Statistik Austria’s open file of first names given to newborns. Each row is a year, a district, a sex, a normalized spelling, and a count. This chart adds every district, and the GEH bucket, once. GEH holds counts the office does not show on a district. It is not a second copy of the national total.",
                "From 1984 to 2009 the file counts Austrian citizens. From 2010 it counts every baby in Austria. The chart starts in 2010. The earlier years are a different population, so they are not spliced on.",
                "The office publishes a year, not a month or a quarter. The grain is the year. No year from 2010 to 2025 is missing, and none was filled in.",
                "The spelling is the normalized form the office publishes. Noah and a different spelling stay apart. The 100-child test adds both sexes, and spellings that fold to the same letters, before the chart splits them again.",
                "The bands are ruleset v1. Invented, regional, and foreign lists win first. The regional list for Austria is empty, so that band is zero. That is an empty list, not a finding that no regional name was given. Otherwise a name given to at least 100 children in 2010 is traditional, including one that already looked international by then. A name that reaches 100 children in a later year is modern. The rest is unclassified.",
                "Girls and boys use those same categories. Sex 1 in the file is boys and sex 2 is girls.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


def build_sweden(lookup: dict[str, str], origin_of: dict[str, str]) -> dict:
    ensure_sweden()
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    seen = set()
    parts = sorted(SE_DIR.glob("part*.csv"))
    if not parts:
        raise SystemExit("Sweden files are missing")
    for path in parts:
        for row in read_text_csv(path):
            name = show_name(row["first name normally used"])
            sex = row["sex"].strip()
            if sex not in {"girls", "boys"}:
                raise SystemExit(f"SE unexpected sex {sex!r}")
            key = (name, sex)
            if key in seen:
                raise SystemExit(f"SE duplicate row {key}")
            seen.add(key)
            bucket = girls if sex == "girls" else boys
            for year in range(1998, 2023):
                cell = (row.get(f"Number {year}") or "").strip()
                if cell in {"", "..", "."}:
                    continue
                try:
                    count = int(cell)
                except ValueError:
                    raise SystemExit(f"SE bad count {cell!r} for {name} {year}")
                if count <= 0:
                    continue
                window[year][name] += count
                bucket[year][name] += count
                folded_year[fold(name)][year] += count
    cat_of = classify(folded_year, lookup, 1998, 100)
    rows, girl_rows, boy_rows = finish_register(
        "SE", window, girls, boys, cat_of, 1998, 2022,
        {
            "ERIK": "traditional",
            "ANNA": "traditional",
            "WILLIAM": "traditional",
            "NOAH": "modern",
            "LIAM": "modern",
            "MOHAMMED": "foreign",
            "JAYDEN": "invented",
        },
        70_000, 130_000, origin_of,
    )
    print("SE unmatched list names:", ", ".join(sorted(name for name in lookup if name not in folded_year)) or "none")
    print_snapshot("SE", rows, (1998, 2004, 2022))
    return with_sex(
        {
            "iso2": "SE",
            "name": "Sweden",
            "granularity": "year",
            "confidence": "A",
            "confidence_note": "Official newborn statistics, Statistics Sweden. The categories are ruleset v1, not an SCB classification.",
            "grain_note": "Annual register, 1998 to 2022. SCB publishes a year. No quarter was added. Years after 2022 are a different publication and are not joined on.",
            "vintage_note": "Traditional means at least 100 children in 1998, both sexes together. It is not the French test of 100 children in 1950. An old name already under 100 in 1998 stays unclassified.",
            "denominator": "Published counts of the first name normally used, both sexes. A cell printed as .. is left out. It is not treated as zero.",
            "sources": [
                {
                    "label": "Statistics Sweden, children born by first name normally used, 1998–2022",
                    "url": "https://www.statistikdatabasen.scb.se/goto/en/ssd/BE0001Nyfodda",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are SCB table BE0001Nyfodda: children born, by the first name normally used, sex, and year, 1998 to 2022. Spellings stay separate. Aarón and Aaron are not merged on the chart.",
                "SCB prints .. where it does not publish the count. Those births are left out of the denominator, not set to zero. The published total steps up in 2004, when more small counts start to appear. That step is the publication rule. It was not smoothed into the years before it.",
                "The table stops in 2022. Skatteverket publishes later years for tilltalsnamn on a different basis. Those years are not added.",
                "The file has a year, not a month or a quarter. The grain is the year. No year from 1998 to 2022 is missing, and none was filled in.",
                "The bands are ruleset v1. Invented and foreign lists win first. The regional list for Sweden is empty, so that band is zero. That is an empty list, not a finding that no regional name was given. Otherwise a name given to at least 100 children in 1998 is traditional. A name that reaches 100 in a later year is modern. A name that was already uncommon in 1998, and stays under 100, is unclassified even if it was common before this file begins. Lars is in that last group.",
                "Girls and boys use those same categories. The 100-child test is run on both sexes together.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


def code_label(cell: str) -> tuple[str, str]:
    if ":" not in cell:
        text = cell.strip()
        return text, text
    code, label = cell.split(":", 1)
    return code.strip(), label.strip()


def field(row: dict, prefix: str) -> str:
    for key, value in row.items():
        if key == prefix or key.startswith(prefix + ":"):
            return value
    raise SystemExit(f"CH column {prefix} is missing")


def build_switzerland(lookup: dict[str, str], origin_of: dict[str, str]) -> dict:
    download_labeled(CH_GIRLS_URL, CH_GIRLS)
    download_labeled(CH_BOYS_URL, CH_BOYS)
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    files = ((CH_GIRLS, "DF_BEVNAT_PRENOMS_2", girls), (CH_BOYS, "DF_BEVNAT_PRENOMS_1", boys))
    for path, flow, bucket in files:
        for row in read_text_csv(path):
            if flow not in field(row, "DATAFLOW"):
                raise SystemExit(f"CH {path.name} is not {flow}")
            geo_code, geo_label = code_label(field(row, "GEO"))
            if geo_code != "8100" or geo_label != "Switzerland":
                raise SystemExit(f"CH row is not Switzerland: {geo_code} {geo_label}")
            freq_code, _freq_label = code_label(field(row, "FREQ"))
            if freq_code != "A":
                raise SystemExit(f"CH frequency is not annual: {freq_code}")
            unit_code, _unit_label = code_label(field(row, "UNIT"))
            if unit_code != "COUNT":
                continue
            try:
                count = int(float(field(row, "OBS_VALUE")))
                year = int(code_label(field(row, "TIME_PERIOD"))[0])
            except ValueError:
                continue
            if count <= 0:
                continue
            _name_code, name = code_label(field(row, "NAME"))
            shown = show_name(name)
            if not shown:
                continue
            window[year][shown] += count
            bucket[year][shown] += count
            folded_year[fold(shown)][year] += count
    years = sorted(window)
    if years[0] != 2000:
        raise SystemExit(f"CH does not start in 2000: {years[:3]}")
    cat_of = classify(folded_year, lookup, 2000, 100)
    rows, girl_rows, boy_rows = finish_register(
        "CH", window, girls, boys, cat_of, 2000, years[-1],
        {
            "ANNA": "traditional",
            "LEA": "traditional",
            "NOAH": "traditional",
            "LUCA": "traditional",
            "MARIA": "modern",
            "LIAM": "modern",
            "MOHAMMED": "foreign",
            "JAYDEN": "invented",
        },
        55_000, 95_000, origin_of,
    )
    print("CH unmatched list names:", ", ".join(sorted(name for name in lookup if name not in folded_year)) or "none")
    print_snapshot("CH", rows, (2000, 2015, years[-1]))
    return with_sex(
        {
            "iso2": "CH",
            "name": "Switzerland",
            "granularity": "year",
            "confidence": "A",
            "confidence_note": "Official newborn statistics, Federal Statistical Office. The categories are ruleset v1, not an FSO classification.",
            "grain_note": "Annual register. The cube’s frequency is the year. Language regions and cantons are in the same file and were not added. No quarter was added.",
            "vintage_note": "Traditional means at least 100 children in 2000, both sexes together. It is not the French test of 100 children in 1950. An old name already under 100 in 2000 stays unclassified.",
            "denominator": "Published positive counts for Switzerland, both sexes. A count of zero is not added. Cantons are not added on top of the national row.",
            "sources": [
                {
                    "label": "FSO, first names of newborns, Switzerland, girls, 2000–2025",
                    "url": "https://statistik.admin.ch/en/asset/36758579",
                },
                {
                    "label": "FSO, first names of newborns, Switzerland, boys, 2000–2025",
                    "url": "https://statistik.admin.ch/en/asset/36758563",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the FSO newborn cubes, girls (DF_BEVNAT_PRENOMS_2) and boys (DF_BEVNAT_PRENOMS_1). Only the Switzerland row is used, geography code 8100. The same cube also has language regions and cantons. Adding those would count a child twice, so they are left out.",
                "The frequency on every row is annual. The cube does not publish a month or a quarter, so the grain is the year. A count of zero means the name was not given that year in this extract. It is not added. No missing year was filled in.",
                "The denominator is the published positive counts. It sits below the count of all live births, because a name with no row is absent.",
                "The bands are ruleset v1. Invented and foreign lists win first. The regional list for Switzerland is empty, so that band is zero. That is an empty list, not a finding that no regional name was given. Otherwise a name given to at least 100 children in 2000 is traditional. A name that reaches 100 in a later year is modern. Hans and Peter are unclassified: by 2000 they were already under 100, and this cube does not carry an earlier stock.",
                "The national total mixes German, French, Italian, and Romansh. This chart does not split them. Luca is traditional here because it was already common in 2000, not because Italian is foreign in Switzerland.",
                "Girls and boys use those same categories. The 100-child test is run on both sexes together.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


LOCAL_BANDS = ("traditional", "modern", "regional")
CONTINUITY_NOTE = (
    "Continuity is the share of published births in traditional, modern local, and regional. "
    "The shift is that share in the last year minus the same share in the first year of this file. "
    "It describes the ruleset. It does not describe ancestry, and it is not a verdict on the country."
)
ORIGIN_NOTE = (
    "Foreign origins split only the names on the foreign list. "
    "Each of those names has one origin in the ruleset. "
    "A name in another band is not given an origin."
)


def local_share(row: dict) -> float:
    return round(sum(row[band] for band in LOCAL_BANDS), 1)


def attach_reading(payload: dict) -> dict:
    rows = payload["series"]
    opening = local_share(rows[0])
    latest = local_share(rows[-1])
    payload["continuity"] = {
        "bands": list(LOCAL_BANDS),
        "opening": {"period": rows[0]["period"], "share": opening},
        "latest": {"period": rows[-1]["period"], "share": latest},
        "shift": round(latest - opening, 1),
    }
    payload["origin_note"] = ORIGIN_NOTE
    method = payload.setdefault("methodology", [])
    for sentence in (ORIGIN_NOTE, CONTINUITY_NOTE):
        if sentence not in method:
            method.append(sentence)
    return payload


IE_BOYS = RAW / "ireland" / "VSA50.json"
IE_GIRLS = RAW / "ireland" / "VSA60.json"
IE_BOYS_URL = "https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/VSA50/JSON-stat/2.0/en"
IE_GIRLS_URL = "https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/VSA60/JSON-stat/2.0/en"
PL_DIR = RAW / "poland"
PL_HIST = PL_DIR / "2000-2019.csv"
PL_HIST_URL = "https://api.dane.gov.pl/media/resources/20200129/Imiona_nadane_wPolsce_w_latach_2000-2019.csv"


def read_jsonstat_counts(path: Path, stat_code: str) -> dict[int, dict[str, int]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    dims = data["dimension"]

    def codes(dim: str) -> list[str]:
        index = dims[dim]["category"]["index"]
        if isinstance(index, list):
            return list(index)
        return [code for code, _ in sorted(index.items(), key=lambda item: item[1])]

    stats, years, names = (codes(dim) for dim in data["id"])
    labels = dims[data["id"][2]]["category"]["label"]
    stat_index = stats.index(stat_code)
    n_names = len(names)
    n_years = len(years)
    values = data["value"]
    window: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for year_index, year_code in enumerate(years):
        year = int(year_code)
        base = stat_index * n_years * n_names + year_index * n_names
        for name_index, code in enumerate(names):
            value = values[base + name_index]
            if not value:
                continue
            count = int(value)
            if count <= 0:
                continue
            shown = show_name(labels[code])
            if shown:
                window[year][shown] += count
    return window


def build_ireland(lookup: dict[str, str], origin_of: dict[str, str]) -> dict:
    download(IE_BOYS_URL, IE_BOYS)
    download(IE_GIRLS_URL, IE_GIRLS)
    boys = read_jsonstat_counts(IE_BOYS, "VSA50C01")
    girls = read_jsonstat_counts(IE_GIRLS, "VSA60C01")
    window: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    folded_year: dict[str, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    for source in (boys, girls):
        for year, names in source.items():
            for name, count in names.items():
                window[year][name] += count
                folded_year[fold(name)][year] += count
    cat_of = classify(folded_year, lookup, 1964, 100)
    rows, girl_rows, boy_rows = finish_register(
        "IE", window, girls, boys, cat_of, 1964, 2025,
        {
            "JOHN": "traditional",
            "MARY": "traditional",
            "JAMES": "traditional",
            "LIAM": "traditional",
            "JACK": "modern",
            "OISIN": "modern",
            "MUHAMMAD": "foreign",
            "LUCA": "foreign",
            "JAYDEN": "invented",
        },
        35_000, 80_000, origin_of,
    )
    print("IE unmatched list names:", ", ".join(sorted(name for name in lookup if name not in folded_year)) or "none")
    print_snapshot("IE", rows, (1964, 1995, 2025))
    return with_sex(
        {
            "iso2": "IE",
            "name": "Ireland",
            "confidence": "A",
            "granularity": "year",
            "grain_note": "The CSO publishes a year. Names given to fewer than three children are omitted, not set to zero. No quarter was estimated.",
            "vintage_note": "Traditional means at least 100 children in 1964, both sexes together. Liam is traditional here because Ireland already had 111 children of that name in 1964.",
            "confidence_note": "Badge A is the Central Statistics Office register. The categories are ruleset v1, not a CSO classification.",
            "denominator": "The denominator is the sum of names the CSO publishes for that year. A name given once or twice is absent. The share is not a share of every live birth.",
            "sources": [
                {
                    "label": "CSO, boys' names with 3 or more occurrences, 1964–2025 (VSA50)",
                    "url": "https://data.cso.ie/table/VSA50",
                },
                {
                    "label": "CSO, girls' names with 3 or more occurrences, 1964–2025 (VSA60)",
                    "url": "https://data.cso.ie/table/VSA60",
                },
            ],
            "methodology": [
                "Counts are CSO VSA50 (boys) and VSA60 (girls). A name given to fewer than three children in a year is not published. Those children are left out of the denominator. They are not treated as zero, and the missing tail is not filled.",
                "The chart runs from 1964 to 2025 because that is the span of these two tables. No year in that span is missing.",
                "The bands are ruleset v1. Invented and foreign lists win first. The regional list for Ireland is empty, so that band is zero. That is an empty list, not a finding that Irish-language names are absent. Those names stay in the vintage test.",
                "Otherwise a name given to at least 100 children in 1964 is traditional. Liam is in that group. A name that reaches 100 in a later year is modern, including Jack and Oisín. Muhammad is on the foreign list, so it stays foreign even after it passes 100. Luca is on the Italian list. Jayden is on the invented list. Aiden is not: in this register it is an Irish name, so it takes the vintage test instead of the coinage list.",
                "Girls and boys use those same categories. The 100-child test is run on both sexes together.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


def ensure_poland() -> None:
    download(PL_HIST_URL, PL_HIST)
    # The annual workbooks for 2020–2025 are saved by hand from dane.gov.pl when the
    # historical CSV stops. The builder does not guess a new URL. A missing file stops the build.
    missing = [f"{year}-{sex}.xlsx" for year in range(2020, 2026) for sex in ("K", "M") if not (PL_DIR / f"{year}-{sex}.xlsx").exists()]
    if missing:
        raise SystemExit(f"Poland annual files missing: {', '.join(missing)}")


def read_poland_sheet(path: Path) -> list[tuple[str, str, int]]:
    import openpyxl

    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheet = book.active
    rows = sheet.iter_rows(values_only=True)
    header = [str(cell).strip().upper().replace(" ", "_") if cell is not None else "" for cell in next(rows)]
    name_at = next(index for index, cell in enumerate(header) if "IMI" in cell)
    count_at = next(index for index, cell in enumerate(header) if "LICZBA" in cell)
    sex_at = next(index for index, cell in enumerate(header) if cell.startswith("P"))
    parsed = []
    for row in rows:
        if not row or row[name_at] is None:
            continue
        try:
            count = int(row[count_at])
        except (TypeError, ValueError):
            continue
        if count <= 0:
            continue
        sex = str(row[sex_at]).strip().upper()
        if sex in {"K", "KOBIETA"}:
            sex = "K"
        elif sex in {"M", "MĘŻCZYZNA", "MEZCZYZNA"}:
            sex = "M"
        else:
            book.close()
            raise SystemExit(f"{path.name} unexpected sex {sex!r}")
        shown = show_name(str(row[name_at]))
        if shown:
            parsed.append((shown, sex, count))
    book.close()
    return parsed


def build_poland(lookup: dict[str, str], origin_of: dict[str, str]) -> dict:
    ensure_poland()
    window: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    girls: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    boys: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    folded_year: dict[str, dict[int, int]] = defaultdict(lambda: defaultdict(int))

    def add(year: int, shown: str, sex: str, count: int) -> None:
        window[year][shown] += count
        (boys if sex == "M" else girls)[year][shown] += count
        folded_year[fold(shown)][year] += count

    for row in read_text_csv(PL_HIST):
        try:
            year = int(row["Rok"])
            count = int(row["Liczba"])
        except (TypeError, ValueError, KeyError):
            continue
        if year < 2000 or year > 2019 or count <= 0:
            continue
        sex = (row.get("Płeć") or "").strip().upper()
        if sex not in {"M", "K"}:
            raise SystemExit(f"PL unexpected sex {sex!r}")
        shown = show_name(row["Imię"])
        if shown:
            add(year, shown, sex, count)
    for year in range(2020, 2026):
        for sex_file, expect in (("K", "K"), ("M", "M")):
            for shown, sex, count in read_poland_sheet(PL_DIR / f"{year}-{sex_file}.xlsx"):
                if sex != expect:
                    raise SystemExit(f"PL {year}-{sex_file} contains {sex}")
                add(year, shown, sex, count)
    cat_of = classify(folded_year, lookup, 2000, 100)
    rows, girl_rows, boy_rows = finish_register(
        "PL", window, girls, boys, cat_of, 2000, 2025,
        {
            "JAKUB": "traditional",
            "ANNA": "traditional",
            "JAN": "traditional",
            "LEON": "modern",
            "LIAM": "modern",
            "NOAH": "unclassified",
            "MUHAMMAD": "foreign",
            "JAYDEN": "invented",
        },
        200_000, 500_000, origin_of,
    )
    print("PL unmatched list names:", ", ".join(sorted(name for name in lookup if name not in folded_year)) or "none")
    print_snapshot("PL", rows, (2000, 2013, 2025))
    return with_sex(
        {
            "iso2": "PL",
            "name": "Poland",
            "confidence": "A",
            "granularity": "year",
            "grain_note": "The ministry publishes a year. Half-year files are not used. No quarter was estimated.",
            "vintage_note": "Traditional means at least 100 children in 2000, both sexes together. Leon is modern: 32 children in 2000, then well above 100. Noah stays unclassified because it never reaches 100.",
            "confidence_note": "Badge A is the Ministry of Digital Affairs name register, from the PESEL file published on dane.gov.pl. The categories are ruleset v1, not a ministry classification.",
            "denominator": "The denominator is the sum of published first-name counts. From 2013 the file prints names given twice or more; before that the smallest printed counts are higher. The missing tail is not filled.",
            "sources": [
                {
                    "label": "Ministry of Digital Affairs, first names given in Poland, 2000–2019",
                    "url": "https://dane.gov.pl/pl/dataset/219,imiona-nadawane-dzieciom-w-polsce",
                },
                {
                    "label": "Same register, national first-name workbooks, 2020–2025",
                    "url": "https://dane.gov.pl/pl/dataset/219,imiona-nadawane-dzieciom-w-polsce",
                },
            ],
            "methodology": [
                "Counts are the first given name only. Second names are not added. Voivodeship files are not added on top of the national file. Half-year releases are left out once the full year exists.",
                "The 2000–2019 CSV is one file. Each later year is the national girls' workbook plus the national boys' workbook. The published total falls from about 450,000 to about 246,000. That fall is in the file. It is not smoothed.",
                "In 2013 the number of distinct printed names jumps, while the published total of children does not. Smaller counts start to be printed. The step is left as it is.",
                "The bands are ruleset v1. Invented and foreign lists win first. The regional list for Poland is empty, so that band is zero. That is an empty list, not a finding about regional names. Otherwise a name given to at least 100 children in 2000 is traditional. A name that reaches 100 later is modern. Liam does that, so Liam is modern, not foreign. Noah never reaches 100, so Noah stays unclassified.",
                "Girls and boys use those same categories. The 100-child test is run on both sexes together. The grain is the year.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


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
    check_quarters()
    rules = load_rules()
    france = build_france(rules["lookup"]["FR"], rules["origins"]["FR"])
    download(HIST_URL, HIST_XLSX)
    historical = read_historical(HIST_XLSX)
    print(f"historical stock through 1984: {len(historical)} folded names")
    england = build_england(rules["lookup"]["EW"], historical, rules["origins"]["EW"])
    austria = build_austria(rules["lookup"]["AT"], rules["origins"]["AT"])
    sweden = build_sweden(rules["lookup"]["SE"], rules["origins"]["SE"])
    switzerland = build_switzerland(rules["lookup"]["CH"], rules["origins"]["CH"])
    ireland = build_ireland(rules["lookup"]["IE"], rules["origins"]["IE"])
    poland = build_poland(rules["lookup"]["PL"], rules["origins"]["PL"])
    payloads = (france, ireland, england, austria, switzerland, poland, sweden)
    for payload in payloads:
        if payload["granularity"] != "year":
            raise SystemExit(f"{payload['iso2']} is not annual. A quarter needs three published months.")
        if any("-Q" in row["period"] for row in payload["series"]):
            raise SystemExit(f"{payload['iso2']} contains a quarter that was not published as three months")
        attach_reading(payload)
        write_country(payload)
    index = {
        "featured": "FR",
        "ruleset": "v1",
        "updated": "2026-12-22",
        "sample": True,
        "grain_rule": (
            "A quarter is kept only when the register publishes all three months. "
            "These registers publish a year, so the grain stays the year. No quarter was estimated."
        ),
        "continuity_rule": CONTINUITY_NOTE,
        "origin_rule": ORIGIN_NOTE,
        "countries": [
            {
                "iso2": payload["iso2"],
                "name": payload["name"],
                "confidence": payload["confidence"],
                "granularity": payload["granularity"],
                "from": payload["series"][0]["period"],
                "to": payload["series"][-1]["period"],
                "continuity": payload["continuity"]["latest"]["share"],
                "opening": payload["continuity"]["opening"]["share"],
                "shift": payload["continuity"]["shift"],
                "traditional": payload["series"][-1]["traditional"],
                "foreign": payload["series"][-1]["foreign"],
                "unclassified": payload["series"][-1]["unclassified"],
            }
            for payload in payloads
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
