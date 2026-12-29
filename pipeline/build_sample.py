#!/usr/bin/env python3
"""Build the country files from official registers.

France: INSEE, chart years 1900–2025.
England and Wales: ONS 1996–2025, plus the historical top 100 through 1984.
Scotland: NRS full list, 1974–2024. Northern Ireland: NISRA full list, 1997–2025.
Austria: Statistik Austria, chart years 1984–2025. District rows are summed. 1984–2009 count Austrian citizens. From 2010 the file counts every baby. The vintage bar stays on 2010.
Sweden: SCB table of newborns, 1998–2022. Later Skatteverket years are not joined.
Switzerland: BFS newborn cube, Switzerland only, from 2000.
Ireland: CSO VSA50 and VSA60, names given to at least three children, 1964–2025.
Poland: Ministry of Digital Affairs, first names, 2000–2025.
Slovenia: SURS live-birth names, 1992–2025. A dash is under 5 and is left out.
Latvia: CSP residents under one year old on 1 January, 2012–2026. The Latvia row only.
Denmark: Statistics Denmark top list, 1985–2025. Counts, not every birth.
Germany: GfdS first-name top 10, 2019–2025. Percentages, not a headcount.
Spain: INE national top 100 of newborns, 1996–2025. Counts of that top, not every birth.
Italy: ISTAT Conta nomi, national top 50, 1999–2025. Counts of that top, not every birth.
Netherlands: SVB, every name given at least 10 times, 2017–2025. Counts of that list, not every birth.
Slovakia: Interior Ministry top 50, 1980–2025. Counts of that top, not every birth. The 2026 column stops on 9 December and is left out.
Hungary: Interior Ministry top 100 of first given names, birth years 2010–2025. Counts of that top, not every birth. The living-name stock and the second given name are not used.
Finland: Digital and Population Data Services Agency, Finnish-speaking children, top 50 of first given names, 2021–2025. The Swedish-speaking list and the other-language list are not added. All given names, which include a second given name, are not used.
Czech Republic: Czech Statistical Office national top 100, births in 2025. Counts of that top, not every birth. The kraj file is not added. The 2022–2024 workbooks are ranks without a count and are not used.
Croatia: Ministry of Justice, Public Administration and Digital Transformation, annual national top 50, 2017–2025. Counts of that top, not every birth. The 2016 issue is a top 10 and is left out. A quarterly issue and the 2026 half-year are not used. A county is not added.
Portugal: IRN national top 20, 2017–2023. The justice host and the open-data proxy did not return the workbook. The counts are that top as reprinted, not every birth. A November press list is not used.
Luxembourg: STATEC brochure, national total column of the top 5, 2024–2025. A tie at the boundary is kept. The nationality split is not added.
Iceland: Registers Iceland, sexed top 10 of first given names, 2025. Counts come from the same page’s full list. The names that page does not sex stay off. The living-name stock is not used.
Brazil: Portal da Transparência do Registro Civil, national top 50, 2015–2025, one reading on 23 December 2026. 2015–2019 are a smaller pool and stay on the chart. The vintage bar stays on 2020. Years before 2015 are not a usable top. 2026 is not closed. The portal does not publish sex. Girls and boys are read from the spelling, and All stays the published total.
Japan: Meiji Yasuda kanji best 100, boys and girls, survey years 2011–2025. A reading is not the count. pipeline/jp_readings.py writes the first printed reading for display. The list is the insurer’s customers, not every birth. 2010 cannot be read, so 2006–2009 stay off. The vintage bar stays on 2020. 2026 on the website is still being surveyed.
Chile: Registro Civil, national top 100 of inscriptions by sex, 2018–2025. Counts of that top, not every birth. The vintage bar is 2018. 2026 is not in the names table.
South Korea: Supreme Court family-registration statistics, national top 20 of each sex, 2008–2025. Counts of that top, not every birth. The row 기타 is everyone else and is left out. The vintage bar is 2008. The service starts in 2008. pipeline/kr_readings.py writes a Revised Romanization for display. The count stays the hangul. 2026 is not closed.
Argentina: Dirección Nacional de Población, given-name frequency by province and year, 2012–2024. The 24 provinces and Sin determinar are one partition and are added once. A second given name is its own row. The row NOMBRE UNICO is not a name and stays on All. The file does not publish sex. Girls and boys are read from the spelling. The vintage bar is 2012. 2025 is not in the file.
Belgium: Statbel, national first names of newborns, girls and boys, 1995–2025. Counts from 5. The Belgique column only. A region is not added. The vintage bar is 1995. 2026 is not in the file.
Ecuador: INEC first given names on DIGERCIC birth inscriptions, 1900–2025, including people who have died. Every place is added once. The year is the inscription, not the birth. 1900–2024 is the legal name at the close of 2024. From 2025 the name stays as inscribed. The vintage bar is 1900. 2026 is not in the file.
South Africa: Statistics South Africa P0305, national top 10 of first forenames, girls and boys, 2017–2024. A second forename and a surname are not used. 2014–2016 did not split first from middle. 2025 was not opened. A province is not added. The vintage bar is 2017. The page lists Africa only when at least five African registers are listed.
United States: Social Security Administration national file, names given at least five times, 1880–2025. Card applications, not every birth. The office zip returned 403. The counts are the national year files of that release. A state file is not added. A territory file is not added. The vintage bar is 1880.

A quarter is produced only when all three months of that quarter were published.
None of these registers publish months, so every shipped series stays annual.
The raw files stay in pipeline/raw and are not committed.
"""

from __future__ import annotations

import csv
import json
import re
import sys
import unicodedata
import zipfile
from collections import defaultdict
from pathlib import Path

from name_sex import sex_of
from reading import settle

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

# One hundred children in France in 1950 is the reference for "common".
# Other registers scale that share. The floor is 40, so a handful of
# children is never called common. Names under the bar are still read.
FRANCE_1950_BIRTHS = 881_650


def common_bar(baseline_births: int) -> int:
    if baseline_births <= 0:
        raise SystemExit("the commonness bar needs the baseline year's published births")
    return max(40, round(baseline_births * 100 / FRANCE_1950_BIRTHS))


def bar_sentence(bar: int, year: int) -> str:
    return (
        f"Traditional means at least {bar} children in {year}, both sexes together. "
        "That bar is the share of 100 children in France in 1950, scaled to this register, "
        "and it is never under 40. A name under it is still read: a language of the country "
        "stays local, and another language is foreign."
    )


def fold(name: str) -> str:
    text = name.strip().upper()
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return text.replace("Œ", "OE").replace("Æ", "AE")


def group_fold(name: str) -> str:
    """One key for a published group whose label swaps order across years.

    Hannah/Hanna and Hanna/Hannah are the same GfdS row. The parts are not
    split into two names.
    """
    parts = [fold(part) for part in name.split("/") if part.strip()]
    if len(parts) > 1:
        return "/".join(sorted(parts))
    return fold(name)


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


def classify(
    folded_year: dict,
    lookup: dict[str, str],
    baseline: int,
    threshold: int,
    country: str,
    origin_of: dict[str, str],
) -> dict[str, str]:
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
        cat_of[folded] = settle(folded, years, baseline, country, origin_of)
    return cat_of


def fill_gaps(window: dict, cat_of: dict[str, str], country: str, origin_of: dict[str, str]) -> None:
    """Classify a spelling that reached the chart without a category.

    The history passed to the reader is empty, so a local spelling is modern.
    A residual bucket stays unclassified.
    """
    for year_rows in window.values():
        for name in year_rows:
            folded = fold(name)
            if folded in cat_of:
                continue
            if residual(folded):
                cat_of[folded] = "unclassified"
                continue
            cat_of[folded] = settle(folded, {}, 0, country, origin_of)


def read_https(url: str, timeout: int, headers: dict[str, str], data: bytes | None = None) -> bytes:
    if not url.startswith("https://"):
        raise SystemExit(f"refusing a download that is not https: {url}")
    import urllib.request

    request = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = response.read()
    head = body[3:] if body.startswith(b"\xef\xbb\xbf") else body
    head = head.lstrip()[:64].lower()
    if not body or head.startswith((b"<", b"<!doctype")):
        raise SystemExit(f"download is empty or an HTML page, not the register: {url}")
    return body


def read_marked(
    url: str,
    timeout: int,
    marker: bytes,
    data: bytes | None = None,
) -> bytes:
    """Download an official table that is published as HTML.

    read_https refuses every HTML body so a challenge page cannot be saved
    as a register. Denmark and Germany publish the table itself as HTML.
    The marker is text a challenge page does not contain.
    """
    if not url.startswith("https://"):
        raise SystemExit(f"refusing a download that is not https: {url}")
    import urllib.request

    request = urllib.request.Request(
        url,
        data=data,
        headers={"User-Agent": "natale-sample/0.1"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = response.read()
    head = body[:1500].lower()
    if (
        not body
        or marker.lower() not in body.lower()
        or b"just a moment" in head
        or b"attention required" in head
        or b"access denied" in head
    ):
        raise SystemExit(f"download is empty, a challenge page, or not the table: {url}")
    return body


def ensure_marked(url: str, dest: Path, marker: bytes, data: bytes | None = None) -> None:
    if dest.exists() and dest.stat().st_size > 500 and marker.lower() in dest.read_bytes().lower():
        return
    print(f"downloading {dest.name}")
    body = read_marked(url, 60, marker, data)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(body)


def assert_sex(
    all_rows: list[dict],
    girl_rows: list[dict],
    boy_rows: list[dict],
    label: str,
    slack: dict[str, int] | None = None,
) -> None:
    if not girl_rows and not boy_rows:
        return
    periods = [row["period"] for row in all_rows]
    if periods != [row["period"] for row in girl_rows] or periods != [row["period"] for row in boy_rows]:
        raise SystemExit(f"{label} girls or boys do not cover the same periods as the total")
    for all_row, girl_row, boy_row in zip(all_rows, girl_rows, boy_rows):
        extra = 0 if slack is None else slack[all_row["period"]]
        if girl_row["births"] + boy_row["births"] + extra != all_row["births"]:
            raise SystemExit(
                f"{label} {all_row['period']} sexes "
                f"{girl_row['births']}+{boy_row['births']}+{extra} != {all_row['births']}"
            )


def split_by_name(window: dict, label: str) -> tuple[dict, dict, dict[str, int]]:
    """Split an unsexed file by the spelling. NOMBRE UNICO stays out."""
    girls: dict = defaultdict(lambda: defaultdict(int))
    boys: dict = defaultdict(lambda: defaultdict(int))
    slack: dict[str, int] = {}
    for year, counts in window.items():
        left = 0
        for name, count in counts.items():
            sex = sex_of(name)
            if sex == "g":
                girls[year][name] = count
            elif sex == "b":
                boys[year][name] = count
            elif fold(name) == "NOMBRE UNICO":
                left += count
            else:
                raise SystemExit(f"{label} {year} {name!r} has no sex")
        slack[str(year)] = left
    return girls, boys, slack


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
    print(f"downloading {dest.name}")
    body = read_https(url, 120, {"User-Agent": "natale-sample/0.1"})
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(body)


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
    baseline_births = 0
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
        if year == 1950:
            baseline_births += count
        folded = fold(name)
        bucket = boys if sex == "1" else girls
        if residual(folded):
            if 1900 <= year <= 2025:
                shown = prettify_upper(name)
                window[year][shown] += count
                bucket[year][shown] += count
            continue
        folded_year[folded][year] += count
        if year == 1950:
            baseline[folded] += count
        if 1900 <= year <= 2025:
            shown = prettify_upper(name)
            window[year][shown] += count
            bucket[year][shown] += count
            display[shown] = shown

    if baseline_births != FRANCE_1950_BIRTHS:
        raise SystemExit(f"FR 1950 published births changed: {baseline_births}")
    bar = common_bar(baseline_births)
    if bar != 100:
        raise SystemExit(f"FR commonness bar should stay 100, got {bar}")
    cat_of = classify(folded_year, lookup, 1950, bar, "FR", origin_of)
    fill_gaps(window, cat_of, "FR", origin_of)

    rows = series_from(window, cat_of, origin_of)
    girl_rows = series_from(girls, cat_of, origin_of)
    boy_rows = series_from(boys, cat_of, origin_of)
    assert_span(rows, 1900, 2025, "FR")
    assert_sex(rows, girl_rows, boy_rows, "FR")
    for row in rows:
        if not 200_000 <= row["births"] <= 1_000_000:
            raise SystemExit(f"FR {row['period']} published births look wrong: {row['births']}")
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
    print_snapshot("FR", rows, (1900, 1950, 1970, 2005, 2025))
    write_roster("FR", window, girls, boys, cat_of, origin_of)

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
                "label": "INSEE, national first-name file, 1900–2025 edition",
                "url": "https://www.insee.fr/fr/statistiques/8595130?sommaire=8595113",
            },
            {"label": "Ruleset v1", "url": GITHUB_RULES},
        ],
        "methodology": [
            "The counts are the INSEE national file of names given to children born in France, the edition that runs from 1900 to 2025. Each published count is already rounded to the nearest 5. Before 2012 the file leaves out Mayotte.",
            "The chart uses 1900 to 2025. INSEE publishes a year, not a quarter, so the grain is the year. No year in that span is missing, and none was filled in.",
            "The denominator is every published count that year, boys and girls together. Spellings are not merged: Noah and Noé stay apart. The commonness test adds both sexes, and spellings that fold to the same letters, before the chart splits them again.",
            "The bands are ruleset v1. A name on the invented, regional, or foreign list stays there. Otherwise a name given to at least 100 children in 1950 is traditional. That 100 is the reference for every register on this page. A name that reaches 100 children in any later year is modern. A name under that bar is still read. A French spelling already given in 1950 or earlier is traditional, including one that had been common in 1900. A French spelling that appears only later is modern. A spelling from another language is foreign. Residual rows such as RARES are not names and stay out of those bands.",
            "A name keeps one category in every year. The lists, with a one-line note each, are pipeline/ruleset_v1.json.",
            "Girls and boys use those same categories. The 100-child test is run on both sexes together, and the buttons then split the counts.",
        ],
        "categories": CATS,
        "ruleset": "v1",
        "vintage_note": "Traditional means at least 100 children in 1950, both sexes together. That 100 is the reference. Other registers scale the same share to their own baseline year, and the bar is never under 40 children.",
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

    bar = common_bar(sum(window[1996].values()))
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
        if any(count >= bar for count in years.values()):
            cat_of[folded] = "modern"
            continue
        cat_of[folded] = settle(folded, years, 1996, "EW", origin_of, historical=True)
    fill_gaps(window, cat_of, "EW", origin_of)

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
    write_roster("EW", window, girls, boys, cat_of, origin_of)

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
            f"Foreign, regional, and invented are applied first, from the lists in pipeline/ruleset_v1.json. A name that is on none of those lists, is absent from the 1904–1984 top 100, and reaches {bar} published births in a year from 1996 to 2025 is modern. A name under that bar is still read. An English spelling, or another language of England and Wales, is modern, because traditional is reserved for the old top 100. A spelling from another language is foreign. {bar} is the French reference scaled to 1996.",
            "England and Wales is not Great Britain. Scotland and Northern Ireland are separate registers on this page. Wales is not published apart from England, so this file is not renamed. EW is the code used here. It is not an ISO country code.",
            f"Girls are ONS Table 1 and boys are Table 2. They use the same categories. The traditional test and the {bar}-child test are run on both sexes together.",
        ],
        "categories": CATS,
        "ruleset": "v1",
        "vintage_note": f"Traditional means the exact spelling is in the ONS top 100 at a ten-year point from 1904 through 1984. Modern means at least {bar} children in any year from 1996. That number is 100 children in France in 1950, scaled to 1996.",
        "series": rows,
        "by_sex": {"girls": girl_rows, "boys": boy_rows},
    }


def sex_pairs(window: dict, girls: dict, boys: dict):
    """The published sexes, or the one list when the file does not split them.

    An unsexed list is stored as girls so the names tab can read it while
    sex stays All. It is not a claim that the children are girls.
    """
    def filled(table: dict) -> bool:
        return any(counts for counts in table.values() if counts)

    if filled(girls) or filled(boys):
        return (("g", girls), ("b", boys))
    return (("g", window),)


def write_roster(
    iso: str,
    window: dict,
    girls: dict,
    boys: dict,
    cat_of: dict[str, str],
    origin_of: dict[str, str],
) -> None:
    """Latest published year, every name the file prints.

    The chart keeps three leaders per band. The names tab needs the list.
    """
    if not window:
        raise SystemExit(f"{iso} roster has no year")
    year = max(int(key) for key in window)
    names = []
    for sex, table in sex_pairs(window, girls, boys):
        for name, count in table.get(year, {}).items():
            if count <= 0:
                continue
            folded = fold(name)
            cat = cat_of.get(folded)
            if not cat or cat == "unclassified" or residual(folded):
                continue
            origin = origin_of.get(folded, "") if cat == "foreign" else ""
            names.append([name, int(count), sex, cat, origin])
    if len(names) < 2:
        raise SystemExit(f"{iso} roster for {year} has {len(names)} names")
    names.sort(key=lambda item: (-item[1], item[0], item[2]))
    path = DATA / "rosters" / f"{iso.lower()}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps({"year": year, "names": names}, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    print(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size} bytes, {len(names)} names, {year})")
    write_tracks(iso, window, girls, boys, cat_of, origin_of)
    write_history(iso, window, girls, boys, cat_of, origin_of)


def series_key(name: str) -> str:
    """Published spelling. A slash label that only swaps order is one row."""
    if "/" in name:
        return "\t" + group_fold(name)
    return name


def write_tracks(
    iso: str,
    window: dict,
    girls: dict,
    boys: dict,
    cat_of: dict[str, str],
    origin_of: dict[str, str],
) -> None:
    """Yearly counts for names still printed in the latest year.

    A year that does not print the name is omitted. It is not stored as zero.
    """
    years = sorted(int(year) for year in window)
    if not years:
        raise SystemExit(f"{iso} tracks have no year")

    def accept(name: str, count: int) -> bool:
        if count <= 0:
            return False
        folded = fold(name)
        cat = cat_of.get(folded)
        return bool(cat) and cat != "unclassified" and not residual(folded)

    def collect(table: dict) -> tuple[list[int], dict]:
        totals = []
        kept: dict[str, dict] = {}
        last = len(years) - 1
        for index, year in enumerate(years):
            seen: dict[str, int] = {}
            total = 0
            for name, count in table.get(year, {}).items():
                count = int(count)
                if not accept(name, count):
                    continue
                key = series_key(name)
                if key in seen:
                    if seen[key] != count:
                        raise SystemExit(
                            f"{iso} {year} {name!r} disagrees with the same row ({count} vs {seen[key]})"
                        )
                    continue
                seen[key] = count
                total += count
                slot = kept.setdefault(key, {"counts": {}, "label": name, "cat": "", "origin": ""})
                slot["counts"][index] = count
                folded = fold(name)
                cat = cat_of[folded]
                slot["cat"] = cat
                slot["origin"] = origin_of.get(folded, "") if cat == "foreign" else ""
                if index == last:
                    slot["label"] = name
            totals.append(total)
        return totals, kept

    if sex_pairs(window, girls, boys) == (("g", window),):
        totals_g, girls_kept = collect(window)
        totals_b = [0 for _ in years]
        boys_kept = {}
    else:
        totals_g, girls_kept = collect(girls)
        totals_b, boys_kept = collect(boys)
    last = len(years) - 1
    rows = []
    for code, kept in (("g", girls_kept), ("b", boys_kept)):
        for slot in kept.values():
            if last not in slot["counts"]:
                continue
            trail = []
            for index in sorted(slot["counts"]):
                trail.extend((index, slot["counts"][index]))
            rows.append([slot["label"], code, slot["cat"], slot["origin"], *trail])
    if len(rows) < 2:
        raise SystemExit(f"{iso} tracks have {len(rows)} names")
    got_g = sum(item[-1] for item in rows if item[1] == "g")
    got_b = sum(item[-1] for item in rows if item[1] == "b")
    if got_g != totals_g[-1] or got_b != totals_b[-1]:
        raise SystemExit(f"{iso} track totals {got_g}+{got_b} != {totals_g[-1]}+{totals_b[-1]}")
    rows.sort(key=lambda item: (-item[-1], item[0], item[1]))
    path = DATA / "tracks" / f"{iso.lower()}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"years": years, "g": totals_g, "b": totals_b, "rows": rows}
    path.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    print(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size} bytes, {len(rows)} names, {years[0]}–{years[-1]})")


def write_history(
    iso: str,
    window: dict,
    girls: dict,
    boys: dict,
    cat_of: dict[str, str],
    origin_of: dict[str, str],
) -> None:
    """Every name printed in any covered year, for Across countries only.

    The ranking, This country, and Compare keep the latest roster and the
    tracks of names still printed in that latest year. A year that does not
    print the name is omitted. It is not stored as zero.
    """
    years = sorted(int(year) for year in window)
    if not years:
        raise SystemExit(f"{iso} history has no year")

    def accept(name: str, count: int) -> bool:
        if count <= 0:
            return False
        folded = fold(name)
        cat = cat_of.get(folded)
        return bool(cat) and cat != "unclassified" and not residual(folded)

    def collect(table: dict) -> tuple[list[int], dict]:
        totals = []
        kept: dict[str, dict] = {}
        for year in years:
            seen: dict[str, int] = {}
            total = 0
            for name, count in table.get(year, {}).items():
                count = int(count)
                if not accept(name, count):
                    continue
                key = series_key(name)
                if key in seen:
                    if seen[key] != count:
                        raise SystemExit(
                            f"{iso} {year} {name!r} disagrees with the same row ({count} vs {seen[key]})"
                        )
                    continue
                seen[key] = count
                total += count
                slot = kept.setdefault(key, {"first": year, "last": year, "count": count, "label": name})
                slot["first"] = min(slot["first"], year)
                slot["last"] = year
                slot["count"] = count
                slot["label"] = name
            totals.append(total)
        return totals, kept

    if sex_pairs(window, girls, boys) == (("g", window),):
        totals_g, girls_kept = collect(window)
        totals_b = [0 for _ in years]
        boys_kept = {}
    else:
        totals_g, girls_kept = collect(girls)
        totals_b, boys_kept = collect(boys)
    rows = []
    for code, kept in (("g", girls_kept), ("b", boys_kept)):
        for slot in kept.values():
            rows.append([slot["label"], code, slot["first"], slot["last"], slot["count"]])
    if len(rows) < 2:
        raise SystemExit(f"{iso} history has {len(rows)} names")
    rows.sort(key=lambda item: (-item[4], item[0], item[1]))
    path = DATA / "history" / f"{iso.lower()}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "from": years[0],
        "to": years[-1],
        "years": years,
        "g": totals_g,
        "b": totals_b,
        "names": rows,
    }
    path.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    print(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size} bytes, {len(rows)} names, {years[0]}–{years[-1]})")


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
    slack: dict[str, int] | None = None,
) -> tuple[list[dict], list[dict], list[dict]]:
    fill_gaps(window, cat_of, label, origin_of)
    rows = series_from(window, cat_of, origin_of)
    girl_rows = series_from(girls, cat_of, origin_of)
    boy_rows = series_from(boys, cat_of, origin_of)
    assert_span(rows, start, end, label)
    assert_sex(rows, girl_rows, boy_rows, label, slack)
    assert_births(rows, low, high, label)
    for row in rows:
        if not str(row["period"]).isdigit():
            raise SystemExit(f"{label} {row['period']} is not a published year")
    for name, cat in expect.items():
        if cat_of.get(name) != cat:
            raise SystemExit(f"{label} {name} is {cat_of.get(name)}, expected {cat}")
    write_roster(label, window, girls, boys, cat_of, origin_of)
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
    print(f"downloading {dest.name}")
    body = read_https(
        url,
        180,
        {
            "User-Agent": "natale-sample/0.2",
            "Accept": "application/vnd.sdmx.data+csv;labels=both",
        },
    )
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(body)


def ensure_sweden() -> None:
    parts = sorted(SE_DIR.glob("part*.csv"))
    if parts and sum(path.stat().st_size for path in parts) > 1_000_000:
        return
    print("downloading Sweden metadata")
    meta = json.loads(read_https(SE_URL, 60, {"User-Agent": "natale-sample/0.2"}).decode("utf-8"))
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
        print(f"downloading {dest.name}")
        dest.write_bytes(read_https(
            SE_URL,
            180,
            {"Content-Type": "application/json", "User-Agent": "natale-sample/0.2"},
            json.dumps(body).encode(),
        ))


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
        if year < 1984 or year > 2025 or count <= 0:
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
    bar = common_bar(sum(window[2010].values()))
    cat_of = classify(folded_year, lookup, 2010, bar, "AT", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "AT", window, girls, boys, cat_of, 1984, 2025,
        {
            "ANNA": "traditional",
            "MARIA": "traditional",
            "PAUL": "traditional",
            "LIAM": "traditional",
            "JAYDEN": "invented",
            "MOHAMMED": "foreign",
        },
        64_000, 90_000, origin_of,
    )
    print("AT unmatched list names:", ", ".join(sorted(name for name in lookup if name not in folded_year)) or "none")
    print_snapshot("AT", rows, (1984, 2009, 2010, 2025))
    return with_sex(
        {
            "iso2": "AT",
            "name": "Austria",
            "granularity": "year",
            "confidence": "A",
            "confidence_note": "Official birth register, Statistik Austria. The categories are ruleset v1, not an official classification.",
            "grain_note": "Annual register, 1984 to 2025. The file has a year and a district, not a month. No quarter was added.",
            "vintage_note": bar_sentence(bar, 2010) + " Liam had 63 children in 2010, so Liam is traditional.",
            "denominator": "Published counts, both sexes. From 1984 to 2009 the file counts babies with Austrian citizenship. From 2010 it counts every baby. District rows and the GEH bucket are added once. A name under the disclosure rule is absent.",
            "sources": [
                {
                    "label": "Statistik Austria, first names of newborns, OGDEXT_VORNAMEN_1",
                    "url": "https://data.statistik.gv.at/web/meta.jsp?dataset=OGDEXT_VORNAMEN_1",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are Statistik Austria’s open file of first names given to newborns. Each row is a year, a district, a sex, a normalized spelling, and a count. This chart adds every district, and the GEH bucket, once. GEH holds counts the office does not show on a district. It is not a second copy of the national total.",
                "From 1984 to 2009 the file counts Austrian citizens. From 2010 it counts every baby in Austria. Both spans are on the chart. In 2009 the published total is 64,457 children. In 2010 it is 77,126. The vintage bar stays on 2010, the first year that counts every baby. Liam had 63 children that year, so Liam is traditional.",
                "The office publishes a year, not a month or a quarter. The grain is the year. No year from 1984 to 2025 is missing, and none was filled in. From 2015 the register also counts babies born abroad to mothers living in Austria. That year is already inside the all-babies span.",
                "The spelling is the normalized form the office publishes. Noah and a different spelling stay apart. The commonness test adds both sexes, and spellings that fold to the same letters, before the chart splits them again.",
                f"The bands are ruleset v1. Invented, regional, and foreign lists win first. The regional list for Austria is empty, so that band is zero. That is an empty list, not a finding that no regional name was given. Otherwise a name given to at least {bar} children in 2010 is traditional, including one that already looked international by then. Liam had 63 children in 2010, so Liam is traditional. A name that reaches {bar} children in a later year is modern. A name under that bar is still read: a German spelling already given in 2010 stays traditional, and a spelling from another language is foreign. The old absolute bar of 100 made this tail look larger than the same rarity in France, and it had left Liam modern until 2012.",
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
    bar = common_bar(sum(window[1998].values()))
    cat_of = classify(folded_year, lookup, 1998, bar, "SE", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "SE", window, girls, boys, cat_of, 1998, 2022,
        {
            "ERIK": "traditional",
            "ANNA": "traditional",
            "WILLIAM": "traditional",
            "NOAH": "traditional",
            "LIAM": "traditional",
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
            "vintage_note": bar_sentence(bar, 1998) + " Noah had 54 children in 1998 and Liam had 57, so both are traditional. Lars never reaches the bar.",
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
                f"The bands are ruleset v1. Invented and foreign lists win first. The regional list for Sweden is empty, so that band is zero. That is an empty list, not a finding that no regional name was given. Otherwise a name given to at least {bar} children in 1998 is traditional. Noah had 54 that year and Liam had 57, so both are traditional. A name that reaches {bar} in a later year is modern. A Scandinavian spelling already given in 1998 stays traditional even under the bar. Lars had 35 in 1998 and is traditional. A spelling from another language is foreign.",
                "Girls and boys use those same categories. The commonness test is run on both sexes together.",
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
    bar = common_bar(sum(window[2000].values()))
    cat_of = classify(folded_year, lookup, 2000, bar, "CH", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "CH", window, girls, boys, cat_of, 2000, years[-1],
        {
            "ANNA": "traditional",
            "LEA": "traditional",
            "NOAH": "traditional",
            "LUCA": "traditional",
            "MARIA": "traditional",
            "LIAM": "traditional",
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
            "vintage_note": bar_sentence(bar, 2000) + " Maria had 74 children in 2000 and Liam had 46, so both are traditional. Hans and Peter stayed under the bar and are spellings of the country, so both are traditional.",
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
                f"The bands are ruleset v1. Invented and foreign lists win first. The regional list for Switzerland is empty, so that band is zero. That is an empty list, not a finding that no regional name was given. Otherwise a name given to at least {bar} children in 2000 is traditional. Maria had 74 children that year and Liam had 46, so both are traditional. A name that reaches {bar} in a later year is modern. A name under that bar is still read. German, French, and Italian are languages of the country, so Hans and Peter stay traditional. A spelling from another language, such as Arabic or English, is foreign.",
                "The national total mixes German, French, Italian, and Romansh. This chart does not split them. Luca is traditional here because it was already common in 2000, not because Italian is foreign in Switzerland.",
                "Girls and boys use those same categories. The commonness test is run on both sexes together.",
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
    "Each foreign name has one language origin. "
    "Listed names keep the origin written in the ruleset. "
    "A name under the commonness bar is read the same way: a language of the country stays local, and another language becomes that origin. "
    "An origin is a reading of the spelling. It is not a religion and not a race."
)


def local_share(row: dict) -> float:
    return round(sum(row[band] for band in LOCAL_BANDS), 1)


def study_points(payload: dict) -> list[dict]:
    points = []
    for row in payload["series"]:
        points.append({
            "y": int(str(row["period"])[:4]),
            "c": local_share(row),
            "t": row["traditional"],
            "f": row["foreign"],
        })
    return points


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
    bar = common_bar(sum(window[1964].values()))
    cat_of = classify(folded_year, lookup, 1964, bar, "IE", origin_of)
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
            "vintage_note": bar_sentence(bar, 1964) + " Liam is traditional here because Ireland already had 111 children of that name in 1964.",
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
                f"Otherwise a name given to at least {bar} children in 1964 is traditional. Liam is in that group. A name that reaches {bar} in a later year is modern, including Jack and Oisín. Muhammad is on the foreign list, so it stays foreign even after it passes the bar. Luca is on the Italian list. Jayden is on the invented list. Aiden is not: in this register it is an Irish name, so it takes the vintage test instead of the coinage list.",
                "Girls and boys use those same categories. The commonness test is run on both sexes together.",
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
    bar = common_bar(sum(window[2000].values()))
    cat_of = classify(folded_year, lookup, 2000, bar, "PL", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "PL", window, girls, boys, cat_of, 2000, 2025,
        {
            "JAKUB": "traditional",
            "ANNA": "traditional",
            "JAN": "traditional",
            "LEON": "modern",
            "LIAM": "modern",
            "NOAH": "modern",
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
            "vintage_note": bar_sentence(bar, 2000) + " Leon is modern: 32 children in 2000, then past the bar. Noah is modern too: 66 children in 2025, and Noah is not on the foreign list.",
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
                f"The bands are ruleset v1. Invented and foreign lists win first. The regional list for Poland is empty, so that band is zero. That is an empty list, not a finding about regional names. Otherwise a name given to at least {bar} children in 2000 is traditional. A name that reaches {bar} later is modern. Liam does that, so Liam is modern, not foreign. Noah reaches 66 in 2025, which clears the bar, so Noah is modern. It is not on the foreign list.",
                "Girls and boys use those same categories. The commonness test is run on both sexes together. The grain is the year.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


SC_ZIP = RAW / "scotland" / "full-list-1974-2024.zip"
SC_URL = "https://www.nrscotland.gov.uk/media/hlmdqoat/full-list-1974-2024.zip"
NI_XLSX = RAW / "northern-ireland" / "Full_Name_List_NI_97_25.xlsx"
NI_URL = "https://www.nisra.gov.uk/files/nisra/documents/2026-04/Full_Name_List_NI_97_25.xlsx"


def build_scotland(lookup: dict[str, str], origin_of: dict[str, str]) -> dict:
    download(SC_URL, SC_ZIP)
    with zipfile.ZipFile(SC_ZIP) as archive:
        raw = archive.read("full-list-1974-2024.csv")
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    for row in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        try:
            year = int(row["Year"])
            count = int(row["Number"])
        except (TypeError, ValueError, KeyError):
            continue
        if count <= 0:
            continue
        sex = (row.get("Sex") or "").strip()
        if sex not in {"Boy", "Girl"}:
            raise SystemExit(f"SC unexpected sex {sex!r}")
        shown = show_name(row["Name"])
        if not shown:
            continue
        window[year][shown] += count
        (boys if sex == "Boy" else girls)[year][shown] += count
        folded_year[fold(shown)][year] += count
    bar = common_bar(sum(window[1974].values()))
    cat_of = classify(folded_year, lookup, 1974, bar, "SC", origin_of)
    if cat_of.get("AIDAN") == "invented" or cat_of.get("AIDEN") == "invented":
        raise SystemExit("SC Aidan was put on the coinage list")
    rows, girl_rows, boy_rows = finish_register(
        "SC", window, girls, boys, cat_of, 1974, 2024,
        {
            "JAMES": "traditional",
            "MARY": "traditional",
            "MUHAMMAD": "foreign",
            "LUCA": "foreign",
            "JAYDEN": "invented",
        },
        30_000, 80_000, origin_of,
    )
    print("SC unmatched list names:", ", ".join(sorted(name for name in lookup if name not in folded_year)) or "none")
    print_snapshot("SC", rows, (1974, 2000, 2024))
    return with_sex(
        {
            "iso2": "SC",
            "name": "Scotland",
            "granularity": "year",
            "confidence": "A",
            "confidence_note": "Official birth registration, National Records of Scotland. The categories are ruleset v1, not an NRS classification.",
            "grain_note": "Annual register, 1974 to 2024. NRS publishes a year. Names given to 2 children or fewer are suppressed, not set to zero. No quarter was added. 2025 is not in this file.",
            "vintage_note": bar_sentence(bar, 1974) + " Scottish and Gaelic names take that test. The regional list is empty.",
            "denominator": "Published counts for births registered in Scotland, both sexes. A name given to 2 children or fewer is left out. NRS already ignores accents, so Chloé and Chloe are one row here.",
            "sources": [
                {
                    "label": "NRS, full list of babies' first names, 1974 to 2024",
                    "url": "https://www.nrscotland.gov.uk/publications/babies-first-names-2024/",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the NRS full list of first forenames on birth registrations in Scotland, 1974 to 2024. There is no council column in this file, so a child is counted once. The series stops in 2024 because that is the last year of the full-list archive.",
                "NRS suppresses a name given to 2 children or fewer. Those births are left out of the denominator, not set to zero. Accents are already ignored by NRS, unlike the other registers on this page, which keep spellings apart.",
                "The office publishes a year, not a month. The grain is the year. No year from 1974 to 2024 is missing, and none was filled in.",
                f"The bands are ruleset v1. Invented and foreign lists win first. The regional list is empty, so that band is zero. That is an empty list, not a finding that Scottish names are absent. Those names take the vintage test. Aidan is not on the coinage list. Otherwise a name given to at least {bar} children in 1974 is traditional. A name that reaches {bar} later is modern. Muhammad and Luca are on the foreign list, so they stay there.",
                "Girls and boys use those same categories. The commonness test is run on both sexes together. Scotland is not merged with England and Wales.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


def read_ni_counts(path: Path, sheet: str) -> dict[int, dict[str, int]]:
    import openpyxl

    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = book[sheet]
    window: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    columns: list[tuple[int, int, int]] = []
    for row in ws.iter_rows(values_only=True):
        head = row[0] if row else None
        if isinstance(head, str) and len(head) >= 8 and head[:4].isdigit() and head.endswith(" Name"):
            columns = []
            for index, cell in enumerate(row):
                if isinstance(cell, str) and len(cell) >= 8 and cell[:4].isdigit() and cell.endswith(" Name"):
                    columns.append((index, index + 1, int(cell[:4])))
            continue
        if not columns:
            continue
        for name_i, count_i, year in columns:
            name = row[name_i] if name_i < len(row) else None
            value = row[count_i] if count_i < len(row) else None
            if not isinstance(name, str) or not name.strip():
                continue
            if value in (None, "-", "..") or (isinstance(value, str) and value.strip() in {"-", "..", ""}):
                continue
            if isinstance(value, str):
                try:
                    value = int(value.replace(",", ""))
                except ValueError:
                    continue
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                continue
            count = int(value)
            if count <= 0:
                continue
            shown = show_name(name)
            if shown:
                window[year][shown] += count
    book.close()
    if not columns:
        raise SystemExit(f"NI {sheet} has no year headers")
    return window


def build_northern_ireland(lookup: dict[str, str], origin_of: dict[str, str]) -> dict:
    download(NI_URL, NI_XLSX)
    boys = read_ni_counts(NI_XLSX, "Table 1")
    girls = read_ni_counts(NI_XLSX, "Table 2")
    window: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    folded_year: dict[str, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    for source in (boys, girls):
        for year, names in source.items():
            for name, count in names.items():
                window[year][name] += count
                folded_year[fold(name)][year] += count
    bar = common_bar(sum(window[1997].values()))
    cat_of = classify(folded_year, lookup, 1997, bar, "NI", origin_of)
    if cat_of.get("AIDAN") == "invented" or cat_of.get("AIDEN") == "invented":
        raise SystemExit("NI Aiden was put on the coinage list")
    rows, girl_rows, boy_rows = finish_register(
        "NI", window, girls, boys, cat_of, 1997, 2025,
        {
            "JAMES": "traditional",
            "MUHAMMAD": "foreign",
            "LUCA": "foreign",
            "JAYDEN": "invented",
        },
        12_000, 30_000, origin_of,
    )
    print("NI unmatched list names:", ", ".join(sorted(name for name in lookup if name not in folded_year)) or "none")
    print_snapshot("NI", rows, (1997, 2010, 2025))
    return with_sex(
        {
            "iso2": "NI",
            "name": "Northern Ireland",
            "granularity": "year",
            "confidence": "A",
            "confidence_note": "Official birth registration, NISRA. The categories are ruleset v1, not a NISRA classification.",
            "grain_note": "Annual register of births registered in Northern Ireland, 1997 to 2025. Counts under 3 are suppressed, not set to zero. Rank tables in the same workbook are not used. No quarter was added.",
            "vintage_note": bar_sentence(bar, 1997) + " Irish-language names take that test. The regional list is empty. Aiden is not on the coinage list.",
            "denominator": "Published counts for first forenames, both sexes. A count under 3 is shown as .. and is left out. A dash is zero and is not added. NISRA records accents without the accent.",
            "sources": [
                {
                    "label": "NISRA, full list of first forenames, 1997 to 2025",
                    "url": "https://www.nisra.gov.uk/publications/baby-names-2025",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are NISRA Table 1 (boys) and Table 2 (girls), the full lists of first forenames registered in Northern Ireland from 1997 to 2025. Tables 3 and 4 are ranks without counts, so they are not used.",
                "A cell printed as .. is a count under 3. It is left out, not set to zero. A dash is zero and is not added. Different spellings stay apart. Accents were already removed by NISRA.",
                "The figures are registrations in the year, not the date of birth. The office publishes a year, not a month. No year from 1997 to 2025 is missing, and none was filled in.",
                f"The bands are ruleset v1. Invented and foreign lists win first. The regional list is empty, so that band is zero. That is an empty list, not a finding that Irish-language names are absent. Those names take the vintage test. Aiden is not on the coinage list. Otherwise a name given to at least {bar} children in 1997 is traditional. A name that reaches {bar} later is modern.",
                "Girls and boys use those same categories. The commonness test is run on both sexes together. Northern Ireland is not merged into England and Wales, and it is not Great Britain.",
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


SI_DIR = RAW / "slovenia"
SI_BOYS = "05X2001S"
SI_GIRLS = "05X2002S"
LV_CSV = RAW / "latvia" / "names.csv"
LV_URL = "https://stat.gov.lv/system/files/other_format/2026-09/dzimuso_vardi_vest_zemes_2012-2026.csv"


def ensure_slovenia() -> None:
    SI_DIR.mkdir(parents=True, exist_ok=True)

    tables = (("boys", SI_BOYS), ("girls", SI_GIRLS))
    for label, table in tables:
        data_path = SI_DIR / f"{label}.json"
        meta_path = SI_DIR / f"{label}-meta.json"
        base = f"https://pxweb.stat.si/SiStatData/api/v1/en/Data/{table}.px"
        if not meta_path.exists() or meta_path.stat().st_size < 1_000:
            print(f"downloading Slovenia {label} metadata")
            meta_path.write_bytes(read_https(base, 120, {"User-Agent": "natale-sample/0.5"}))
        if data_path.exists() and data_path.stat().st_size > 100_000:
            continue
        body = {
            "query": [
                {"code": "IME", "selection": {"filter": "all", "values": ["*"]}},
                {"code": "MERITVE", "selection": {"filter": "item", "values": ["1"]}},
                {"code": "LETO", "selection": {"filter": "all", "values": ["*"]}},
            ],
            "response": {"format": "json"},
        }
        print(f"downloading Slovenia {label}")
        data_path.write_bytes(read_https(
            base,
            180,
            {"Content-Type": "application/json", "User-Agent": "natale-sample/0.5"},
            json.dumps(body).encode(),
        ))


def read_slovenia(label: str) -> dict[int, dict[str, int]]:
    meta = json.loads((SI_DIR / f"{label}-meta.json").read_text(encoding="utf-8"))
    data = json.loads((SI_DIR / f"{label}.json").read_text(encoding="utf-8"))
    codes = None
    years = None
    for var in meta["variables"]:
        if var["code"] == "IME":
            codes = dict(zip(var["values"], var["valueTexts"]))
        elif var["code"] == "LETO":
            years = [int(value) for value in var["values"]]
    if codes is None or years != list(range(1992, 2026)):
        raise SystemExit(f"SI {label} metadata is not 1992–2025")
    window: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for row in data["data"]:
        code, measure, year_text = row["key"]
        if measure != "1":
            raise SystemExit(f"SI {label} measure is not the count: {measure}")
        raw = (row["values"][0] or "").strip()
        if raw in {"", "-", ".", ".."}:
            continue
        try:
            count = int(raw)
            year = int(year_text)
        except ValueError:
            raise SystemExit(f"SI bad cell {raw!r} for {code} {year_text}")
        if count <= 0:
            continue
        if year not in years:
            raise SystemExit(f"SI year outside the cube: {year}")
        shown = show_name(codes[code])
        if not shown:
            raise SystemExit(f"SI blank name {code}")
        window[year][shown] += count
    return window


def build_slovenia(lookup: dict[str, str], origin_of: dict[str, str]) -> dict:
    ensure_slovenia()
    boys = read_slovenia("boys")
    girls = read_slovenia("girls")
    window: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    folded_year: dict[str, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    for year in range(1992, 2026):
        if year not in boys or year not in girls:
            raise SystemExit(f"SI {year} is missing a sex")
        for name, count in boys[year].items():
            window[year][name] += count
            folded_year[fold(name)][year] += count
        for name, count in girls[year].items():
            window[year][name] += count
            folded_year[fold(name)][year] += count
    bar = common_bar(sum(window[1992].values()))
    cat_of = classify(folded_year, lookup, 1992, bar, "SI", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "SI", window, girls, boys, cat_of, 1992, 2025,
        {
            "LUKA": "traditional",
            "ANA": "traditional",
            "NIK": "modern",
            "ZALA": "modern",
            "LIAM": "modern",
            "ADAM": "modern",
            "MUHAMED": "foreign",
        },
        11_000, 25_000, origin_of,
    )
    print("SI unmatched list names:", ", ".join(sorted(name for name in lookup if name not in folded_year)) or "none")
    print_snapshot("SI", rows, (1992, 1999, 2025))
    return with_sex(
        {
            "iso2": "SI",
            "name": "Slovenia",
            "granularity": "year",
            "confidence": "A",
            "confidence_note": "Official live-birth names, Statistical Office of the Republic of Slovenia. The categories are ruleset v1, not a SURS classification.",
            "grain_note": "Annual register, 1992 to 2025. SURS publishes a year. No quarter was added.",
            "vintage_note": (
                bar_sentence(bar, 1992)
                + " Luka had 310 children in 1992 and Ana had 250, so both are traditional. "
                "Nik had 36 and Zala had 37, under the bar, so both are modern once they clear it. "
                "Liam is absent in 1992 and is modern. Noah stays under the bar and is Hebrew, so he is foreign."
            ),
            "denominator": "Published counts of the legal first name, both sexes. A cell printed as - is under 5 or absent, and is left out. It is not treated as zero.",
            "sources": [
                {
                    "label": "SURS, baby boys' first names, 1992–2025",
                    "url": "https://pxweb.stat.si/SiStatData/pxweb/en/Data/-/05X2001S.px",
                },
                {
                    "label": "SURS, baby girls' first names, 1992–2025",
                    "url": "https://pxweb.stat.si/SiStatData/pxweb/en/Data/-/05X2002S.px",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are SURS cubes 05X2001S (boys) and 05X2002S (girls): the legal first name of a live birth, as written in the Central Population Register. A compound such as Žan Luka is one name. The rank measure in the same cube is not used.",
                "From 1999 the cube lists a name that occurs at least 5 times in at least one year. From 1992 to 1998 the threshold is 6. A cell printed as - is under 5, or the name was not given. It is left out of the denominator, not set to zero. The published total is below all live births. That omission is the publication rule. It was not filled in.",
                "The cubes run from 1992 to 2025. No year in that span is missing, and none was estimated. The file has a year, not a month or a quarter. The grain is the year.",
                f"The bands are ruleset v1. Invented and foreign lists win first. The regional list for Slovenia is empty, so that band is zero. That is an empty list, not a finding that no regional name was given. Otherwise a name given to at least {bar} children in 1992 is traditional. Luka had 310 that year and Ana had 250. Nik had 36 and Zala had 37, so the bar leaves them modern. Liam is absent in 1992 and later clears the bar, so he is modern. A name under {bar} is read by language. Noah peaks at 11 and is the Hebrew spelling, so he is foreign.",
                "Muhamed is the Arabic spelling in this file. Mohammed and Muhammad are not separate rows. Girls and boys use the same categories. The commonness test is run on both sexes together.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


def ensure_latvia() -> None:
    if LV_CSV.exists() and LV_CSV.stat().st_size > 100_000:
        return
    LV_CSV.parent.mkdir(parents=True, exist_ok=True)
    print("downloading Latvia")
    LV_CSV.write_bytes(read_https(LV_URL, 180, {"User-Agent": "natale-sample/0.5"}))


def build_latvia(lookup: dict[str, str], origin_of: dict[str, str]) -> dict:
    ensure_latvia()
    text = LV_CSV.read_bytes().decode("utf-8-sig")
    window: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    girls: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    boys: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    folded_year: dict[str, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    seen = set()
    kept = 0
    for row in csv.DictReader(text.splitlines(), delimiter=";"):
        if row["Code"] != "LV" or row["Hist_region_EN"] != "Latvia":
            continue
        sex = row["Sex"].strip()
        if sex not in {"F", "M"}:
            raise SystemExit(f"LV unexpected sex {sex!r}")
        try:
            year = int(row["Year"])
            count = int(row["Numb"])
        except ValueError:
            raise SystemExit(f"LV bad row {row}")
        if count <= 0:
            continue
        shown = " ".join(show_name(part) for part in row["Name"].split())
        key = (year, sex, shown)
        if key in seen:
            raise SystemExit(f"LV duplicate row {key}")
        seen.add(key)
        bucket = girls if sex == "F" else boys
        window[year][shown] += count
        bucket[year][shown] += count
        folded_year[fold(shown)][year] += count
        kept += 1
    if kept < 1000:
        raise SystemExit("LV national rows did not load")
    years = sorted(window)
    if years != list(range(2012, 2027)):
        raise SystemExit(f"LV years are not 2012–2026: {years[0]}–{years[-1]} ({len(years)})")
    bar = common_bar(sum(window[2012].values()))
    cat_of = classify(folded_year, lookup, 2012, bar, "LV", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "LV", window, girls, boys, cat_of, 2012, 2026,
        {
            "JANIS": "traditional",
            "ANNA": "traditional",
            "EMILIJA": "traditional",
            "OLIVERS": "traditional",
            "TEODORS": "modern",
            "AMINA": "foreign",
            "LEILA": "foreign",
            "AIDENS": "invented",
        },
        8_000, 26_000, origin_of,
    )
    print("LV unmatched list names:", ", ".join(sorted(name for name in lookup if name not in folded_year)) or "none")
    print_snapshot("LV", rows, (2012, 2024, 2026))
    return with_sex(
        {
            "iso2": "LV",
            "name": "Latvia",
            "granularity": "year",
            "confidence": "A",
            "confidence_note": "Official resident-infant names, Central Statistical Bureau of Latvia. The categories are ruleset v1, not a CSP classification.",
            "grain_note": "One row per 1 January, 2012 to 2026. CSP does not publish a month or a quarter. No quarter was added.",
            "vintage_note": (
                bar_sentence(bar, 2012)
                + " In this file, 2012 means children under one year old on 1 January 2012. "
                "Jānis had 140, Anna had 196, and Olivers had 49, so they are traditional. "
                "Teodors had 17 and is modern. Liams reaches 20. The Latvian ending stays, and the name is read as the Irish import, so it is foreign."
            ),
            "denominator": "Published counts for Latvia, code LV, first name only, children under one on 1 January. Historical lands are not added. A name CSP does not print is left out, not set to zero.",
            "sources": [
                {
                    "label": "CSP, newborn names by historical land, Latvia row, 2012–2026",
                    "url": "https://stat.gov.lv/lv/statistikas-temas/iedzivotaji/vardi-uzvardi/cits/21452-jaundzimuso-vardi",
                },
                {
                    "label": "CSP, metadata for the name statistics",
                    "url": "https://stat.gov.lv/lv/metadati/22266-vardi",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are CSP table CIJV01. A row is a child who, on 1 January of the labelled year, was under one year old and in the permanent resident population. The year on the chart is that 1 January. It is not the calendar year of the birth registration. The 2026 point is the snapshot of 1 January 2026.",
                "Only the Latvia row is used, code LV. The same file has Riga, Vidzeme, Kurzeme, Zemgale, Latgale, and Sēlija. Those rows do not add up to the Latvia total, and adding them would count a child twice, so they are left out.",
                "Where the register holds two given names, CSP keeps the first only. Luīze Lote is counted as Luīze. Artūrs and Arturs stay separate spellings on the chart. The vintage test folds accents, so those two share one category. The test does not strip the Latvian ending.",
                "CSP omits a name whose total in that territory is three or fewer. The download note says greater than three, and the metadata says a total under three is hidden. This file is used as published. A missing name is not set to zero. The 2023 and 2024 snapshots were republished after a change in the population estimate. Those years are the revised file. They were not spliced with the older release, and they were not smoothed.",
                "The file has a year, not a month or a quarter. No 1 January from 2012 to 2026 is missing, and none was filled in.",
                f"The bands are ruleset v1. Invented and foreign lists win first. The regional list for Latvia is empty, so that band is zero. That is an empty list, not a finding that no regional name was given. Otherwise a name given to at least {bar} children on 1 January 2012 is traditional. Jānis had 140, Anna had 196, and Olivers had 49. Teodors had 17 and later clears the bar, so he is modern. Liams reaches 20. The Latvian ending stays on the spelling, and the name is read as the Irish import, so it is foreign. Aidens is the coinage list. Amina and Leila are the Arabic spellings this file actually prints.",
                "Girls and boys use those same categories. The commonness test is run on both sexes together.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


NO_CSV = RAW / "norway.csv"
NO_URL = (
    "https://data.ssb.no/api/pxwebapi/v2/tables/10467/data?lang=en"
    "&valueCodes[Fornavn]=*&valueCodes[ContentsCode]=Personer"
    "&valueCodes[Tid]=from(1990)&outputFormat=csv&outputFormatParams=separatorsemicolon"
)


def build_norway(origin_of: dict[str, str]) -> dict:
    download(NO_URL, NO_CSV)
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    with NO_CSV.open(encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle, delimiter=";")
        header = next(reader)
        years = [int(cell.strip().split()[-1]) for cell in header[1:]]
        if years[0] != 1990 or years[-1] != 2025:
            raise SystemExit(f"NO years are not 1990–2025: {years[0]}–{years[-1]}")
        for row in reader:
            code = (row[0] or "").strip()
            if len(code) < 2 or code[0] not in {"1", "2"}:
                raise SystemExit(f"NO name code is not a sex prefix: {code!r}")
            shown = show_name(code[1:].replace("_", "-"))
            if not shown:
                continue
            bucket = girls if code[0] == "1" else boys
            folded = fold(shown)
            for year, cell in zip(years, row[1:]):
                text = (cell or "").strip()
                if text in {"", ".", ".."}:
                    continue
                count = int(text)
                if count <= 0:
                    continue
                window[year][shown] += count
                bucket[year][shown] += count
                folded_year[folded][year] += count
    bar = common_bar(sum(window[1990].values()))
    # Already common in 1990, and not Norwegian stock. The bar would call them traditional.
    for name in (
        "MOHAMMED", "MUHAMMAD", "MUHAMMED", "MOHAMMAD", "MOHAMED",
        "AHMED", "AHMAD", "ALI", "KATARZYNA", "JESSICA",
    ):
        origin_of[name] = "Polish" if name == "KATARZYNA" else "English" if name == "JESSICA" else "Arabic"
    lookup = {name: "foreign" for name in origin_of}
    cat_of = classify(folded_year, lookup, 1990, bar, "NO", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "NO", window, girls, boys, cat_of, 1990, 2025,
        {"ANNA": "traditional", "NORA": "traditional", "MOHAMMED": "foreign"},
        35_000, 80_000, origin_of,
    )
    print("NO unmatched pins checked")
    print_snapshot("NO", rows, (1990, 2010, 2021, 2025))
    return with_sex(
        {
            "iso2": "NO",
            "name": "Norway",
            "granularity": "year",
            "confidence": "B",
            "coverage": "≥200",
            "confidence_note": "Official population statistics, Statistics Norway. The categories are a reading of the spellings, not an SSB classification.",
            "grain_note": "Annual table. Before 2021 the year is the year of birth. From 2021 it is the year the name was given. Counts under 4 are hidden and left out.",
            "vintage_note": bar_sentence(bar, 1990) + " The list is names used by at least 200 people the previous year, so it is not every birth.",
            "denominator": "Published counts in table 10467, both sexes. A cell printed as . or .. is under 4 and is left out. Names used by fewer than 200 people the previous year are not in the table.",
            "sources": [
                {
                    "label": "Statistics Norway, table 10467, names of persons born, 1990–2025",
                    "url": "https://www.ssb.no/en/statbank/table/10467",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are SSB table 10467, girls and boys, from 1990 to 2025. A name stays on the list when at least 200 people used it the previous year. A count under 4 is printed as a dot and is left out, not set to zero.",
                "Before 2021 the year is the year of birth. From 2021 SSB counts the year the name was given. Both parts are the same published table. Neither was rewritten to match the other.",
                "The denominator is the published counts, not every live birth. The names that never reach the 200-person list are absent.",
                f"The bands are ruleset v1. A short foreign list keeps spellings that were already common in 1990 and are not Norwegian stock: Mohammed and the other Arabic spellings of that name, Ahmed, Ahmad, Ali, Katarzyna, and Jessica. A name given to at least {bar} children in 1990 is otherwise traditional. A name that reaches {bar} later is modern. A name under that bar is still read. Scandinavian and the shared European stock stay local. Another language is foreign.",
                "Girls are the codes that start with 1 and boys are the codes that start with 2. They use the same categories. The commonness test is run on both sexes together.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


DK_DIR = RAW / "denmark"
DK_TOP_URL = (
    "https://www.dst.dk/DstDk-Global/sider/ajax.aspx"
    "?controlid=%7BE53ECEF3-D45A-4245-9544-1DE42E43A5D6%7D"
)
DE_DIR = RAW / "germany"


def ensure_denmark() -> None:
    DK_DIR.mkdir(parents=True, exist_ok=True)
    for year in range(1985, 2026):
        # The widget's own menu: 2000–2025 are *_2, 1985–1999 are *_1.
        code = f"{year}_2" if year >= 2000 else f"{year}_1"
        ensure_marked(
            DK_TOP_URL,
            DK_DIR / f"{year}.html",
            b"Pigenavne",
            data=f"p1={code}".encode(),
        )


def parse_denmark(path: Path) -> tuple[dict[str, int], dict[str, int]]:
    year = int(path.stem)
    text = path.read_text(encoding="utf-8")
    chunks = re.split(r'class="names__headerName">', text)[1:]
    expect = 25 if year <= 1992 else 50
    girls: dict[str, int] = {}
    boys: dict[str, int] = {}
    found = set()
    for chunk in chunks:
        sex = chunk.split("<", 1)[0].strip()
        if sex not in {"Pigenavne", "Drengenavne"}:
            continue
        found.add(sex)
        bucket = girls if sex == "Pigenavne" else boys
        triples = re.findall(
            r"<td>\s*(\d+)\s*</td>\s*<td>([^<]+)</td>\s*<td>([^<]+)</td>",
            chunk,
        )
        if len(triples) != expect:
            raise SystemExit(f"DK {year} {sex} has {len(triples)} rows, expected {expect}")
        for _rank, name, count in triples:
            name = name.strip()
            if not name or name in bucket:
                raise SystemExit(f"DK {year} {sex} bad name {name!r}")
            bucket[name] = int(count.strip())
            if bucket[name] <= 0:
                raise SystemExit(f"DK {year} {name} is not a positive count")
    if found != {"Pigenavne", "Drengenavne"}:
        raise SystemExit(f"DK {year} is missing a sex table: {found}")
    return girls, boys


def build_denmark() -> dict:
    ensure_denmark()
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    for year in range(1985, 2026):
        girl_rows, boy_rows = parse_denmark(DK_DIR / f"{year}.html")
        for name, count in girl_rows.items():
            window[year][name] += count
            girls[year][name] += count
            folded_year[fold(name)][year] += count
        for name, count in boy_rows.items():
            window[year][name] += count
            boys[year][name] += count
            folded_year[fold(name)][year] += count
    bar = common_bar(sum(window[1985].values()))
    # Already in the published top, and not Danish stock. The bar would call
    # them modern, which would hide them inside the local share.
    origin_of: dict[str, str] = {
        "MOHAMMAD": "Arabic",
        "MOHAMED": "Arabic",
        "AYA": "Arabic",
    }
    lookup = {name: "foreign" for name in origin_of}
    cat_of = classify(folded_year, lookup, 1985, bar, "DK", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "DK", window, girls, boys, cat_of, 1985, 2025,
        {
            "LOUISE": "traditional",
            "ALMA": "modern",
            "NOAH": "modern",
            "LIAM": "modern",
            "MOHAMMAD": "foreign",
            "MOHAMED": "foreign",
            "AYA": "foreign",
        },
        20_000, 60_000, origin_of,
    )
    print("DK unmatched pins checked")
    print_snapshot("DK", rows, (1985, 1993, 2010, 2025))
    return with_sex(
        {
            "iso2": "DK",
            "name": "Denmark",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 50",
            "confidence_note": "Official name statistics, Statistics Denmark, from the civil register. The file is the published top, not every birth. The categories are a reading of the spellings, not a DST classification.",
            "grain_note": "Annual top list. 1985–1992 are the top 25. From 1993 the list is the top 50. Spellings are grouped and shown with the most-used spelling. Before 1996 the list is Danish citizens only.",
            "vintage_note": bar_sentence(bar, 1985) + " The denominator is the published top, not every birth. 1985–1992 are the top 25 and later years are the top 50. Before 1996 only Danish citizens are counted.",
            "denominator": "Published counts in the Statistics Denmark top list, both sexes. 1985–1992 are the top 25. From 1993 the list is the top 50. A name that never reaches the list is absent, not set to zero.",
            "sources": [
                {
                    "label": "Statistics Denmark, top names for newborns, 1985–2025",
                    "url": "https://www.dst.dk/en/Statistik/emner/borgere/navne/navne-til-nyfoedte",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the Statistics Denmark top list of first names given to newborns, girls and boys, from 1985 to 2025. The source is the civil register. 1985–1992 publish the top 25 of each sex. From 1993 the list is the top 50. Spellings of one name are grouped and shown with the most-used spelling. This page does not group them any further.",
                "Before 1996 the list counts Danish citizens only. From 1996 it counts children resident in Denmark. Both parts are the same published series. Neither was rewritten to match the other.",
                "The denominator is the published top, not every live birth. A name that never reaches the list is absent, not set to zero. The office does not put this series in StatBank.",
                f"The bands are ruleset v1. A short foreign list keeps three spellings that are in the top and are not Danish stock: Mohammad, Mohamed, and Aya. A name given to at least {bar} children in 1985 is otherwise traditional. A name that reaches {bar} later is modern. Noah and Liam are modern on that test. A name under the bar is still read. Scandinavian and the shared European stock stay local.",
                "Girls are the Pigenavne table and boys are the Drengenavne table. They use the same categories. The commonness test is run on both sexes together.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


def ensure_germany() -> None:
    DE_DIR.mkdir(parents=True, exist_ok=True)
    for year in range(2019, 2026):
        ensure_marked(
            f"https://gfds.de/die-beliebtesten-vornamen-{year}/",
            DE_DIR / f"{year}.html",
            b"Erstname",
        )


def _table_cells(table: str) -> list[str]:
    cells = []
    for cell in re.findall(r"<t[dh][^>]*>([\s\S]*?)</t[dh]>", table, flags=re.I):
        cell = re.sub(r"<[^>]+>", " ", cell)
        cell = re.sub(r"&nbsp;|&#\d+;", " ", cell)
        cell = re.sub(r"\s+", " ", cell).strip()
        cells.append(cell)
    return cells


def _clean_german_name(cell: str) -> str:
    cell = re.sub(r"^\d+\.\s*", "", cell.strip())
    cell = re.sub(r"\s*\(\d+\)\s*$", "", cell)
    return cell.strip()


def parse_germany(path: Path) -> tuple[list[tuple[str, int]], list[tuple[str, int]]]:
    """The national first-name top 10, as published percentages.

    The percentage is of that sex's first names. A following-name table on
    the same page is not used. A rank without a percentage is not used.
    """
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"(<table[\s\S]*?</table>)", text, flags=re.I)
    chosen: list[str] | None = None
    for index, part in enumerate(parts):
        if not part.lower().startswith("<table"):
            continue
        previous = re.sub(r"<[^>]+>", " ", parts[index - 1] if index else "").lower()
        tail = previous[-1500:]
        if "erstname" not in tail and "erstvorname" not in tail:
            continue
        if "folgenamen" in tail[-700:] or "zweitnamen" in tail[-700:]:
            continue
        chosen = _table_cells(part)
        break
    if not chosen:
        raise SystemExit(f"DE {path.stem} has no first-name percentage table")
    width = 6 if any(cell.lower().startswith("gesamt") for cell in chosen[:6]) else 4
    girls: list[tuple[str, int]] = []
    boys: list[tuple[str, int]] = []
    for start in range(width, len(chosen), width):
        row = chosen[start : start + width]
        if len(row) < width:
            break
        if width == 4:
            girl, girl_pct, boy, boy_pct = row
        else:
            girl, _rank, girl_pct, boy, _rank, boy_pct = row
        if not re.match(r"^\d+\.", girl):
            break
        if not re.fullmatch(r"\d{1,2},\d{2}", girl_pct) or not re.fullmatch(r"\d{1,2},\d{2}", boy_pct):
            raise SystemExit(f"DE {path.stem} percentage is not a published figure: {row}")
        girl_name = _clean_german_name(girl)
        boy_name = _clean_german_name(boy)
        if not girl_name or not boy_name:
            raise SystemExit(f"DE {path.stem} blank name in {row}")
        girls.append((girl_name, int(girl_pct.replace(",", ""))))
        boys.append((boy_name, int(boy_pct.replace(",", ""))))
    if len(girls) != 10 or len(boys) != 10:
        raise SystemExit(f"DE {path.stem} is not a top 10: {len(girls)} girls, {len(boys)} boys")
    return girls, boys


def build_germany() -> dict:
    ensure_germany()
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    for year in range(2019, 2026):
        girl_rows, boy_rows = parse_germany(DE_DIR / f"{year}.html")
        for name, weight in girl_rows:
            window[year][name] += weight
            girls[year][name] += weight
            folded_year[group_fold(name)][year] += weight
        for name, weight in boy_rows:
            window[year][name] += weight
            boys[year][name] += weight
            folded_year[group_fold(name)][year] += weight
    bar = common_bar(sum(window[2019].values()))
    origin_of: dict[str, str] = {}
    cat_of = classify(folded_year, {}, 2019, bar, "DE", origin_of)
    for year_rows in window.values():
        for name in year_rows:
            raw = fold(name)
            key = group_fold(name)
            cat_of[raw] = cat_of[key]
            if key in origin_of:
                origin_of[raw] = origin_of[key]
    rows, girl_rows, boy_rows = finish_register(
        "DE", window, girls, boys, cat_of, 2019, 2025,
        {
            "EMMA": "traditional",
            "NOAH": "traditional",
            "SOPHIA/SOFIA": "traditional",
            "HANNAH/HANNA": "traditional",
            "THEO": "modern",
            "LIAM": "modern",
            "LIA/LIAH": "modern",
        },
        1_800, 4_000, origin_of,
    )
    print("DE unmatched pins checked")
    print_snapshot("DE", rows, (2019, 2022, 2025))
    return with_sex(
        {
            "iso2": "DE",
            "name": "Germany",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 10",
            "figures": "weights",
            "confidence_note": "Press list from the Gesellschaft für deutsche Sprache, from voluntary registry-office returns. Not a Destatis register. The categories are a reading of the spellings, not a GfdS classification.",
            "grain_note": "Annual first-name top 10, 2019–2025. The figures are published percentages, not headcounts. Earlier percentage tables are the combined list and are not used. A Land is not added.",
            "vintage_note": "Traditional means the spelling is already in the 2019 top 10. A name that enters the list later is modern. Every published name clears the commonness floor of 40. The figures are the published percentages, not a headcount, and the denominator is that top 10, not every birth.",
            "denominator": "Published percentages of the national first-name top 10, stored in hundredths of a point. Not a count of births. Girls and boys are added as percentage points. Länder are not added.",
            "sources": [
                {
                    "label": "GfdS, most popular first names, 2025",
                    "url": "https://gfds.de/die-beliebtesten-vornamen-2025/",
                },
                {
                    "label": "GfdS, most popular first names, 2019",
                    "url": "https://gfds.de/die-beliebtesten-vornamen-2019/",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The figures are the Gesellschaft für deutsche Sprache top 10 of first names, girls and boys, from 2019 to 2025. Each number is the published percentage of that sex's first names, kept in hundredths of a point. It is not a headcount. Girls and boys are added as percentage points.",
                "The returns come from registry offices that answer the GfdS. Recent years cover about nine in ten names given. Destatis does not publish a national name cube, and a Land's list is not added on top of this one.",
                "2019 is the first year the percentage table is the first-name list. Earlier pages print a percentage for the combined list, or a rank for first names without a percentage. A rank is not turned into a weight, so those years are not on the chart. The paid top-200 booklet is not used.",
                "Lookalike spellings stay in the one row GfdS prints, such as Sophia/Sofia. The row is not split. Hannah/Hanna and Hanna/Hannah are the same row when only the order changes. A cell is kept as printed, including the 2023 anchor that reads Liah, Liah.",
                "The denominator is the published top 10, not every birth. The other names are absent, not left as an unclassified band.",
                "The bands are ruleset v1. Germany has no foreign list on this top 10. A name already in the 2019 list is traditional. Emma, Noah, and Sophia/Sofia are. A name that joins the list later is modern. Theo, Liam, and Lia/Liah are. German and the shared European stock stay local.",
                "The same categories apply to girls and boys. The commonness test is run on both sexes together.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


ES_DIR = RAW / "spain"
ES_LATER_FOREIGN = {
    "AMIRA": "Arabic",
    "ANAS": "Arabic",
    "AYA": "Arabic",
    "IMRAN": "Arabic",
    "LAYAN": "Arabic",
    "MOHAMED": "Arabic",
    "NOUR": "Arabic",
    "OMAR": "Arabic",
    "RAYAN": "Arabic",
    "SALMA": "Arabic",
    "YOUSSEF": "Arabic",
    "YASMIN": "Persian",
}


def ensure_spain() -> None:
    ES_DIR.mkdir(parents=True, exist_ok=True)
    for year in range(1996, 2026):
        download(
            f"https://www.ine.es/daco/daco42/nombyapel/nomnac{year % 100:02d}.xlsx",
            ES_DIR / f"{year}.xlsx",
        )


def parse_spain(path: Path, year: int) -> tuple[dict[str, int], dict[str, int]]:
    import openpyxl

    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    if str(year) not in wb.sheetnames[0]:
        raise SystemExit(f"ES {year} workbook is {wb.sheetnames[0]!r}")
    try:
        sheet = next(name for name in wb.sheetnames if name.lower() == "total")
    except StopIteration:
        raise SystemExit(f"ES {year} has no national sheet")
    girls: dict[str, int] = {}
    boys: dict[str, int] = {}
    started = False
    for row in wb[sheet].iter_rows(values_only=True):
        cells = list(row[:6])
        while len(cells) < 6:
            cells.append(None)
        label = cells[0]
        if isinstance(label, str) and label.strip().upper() == "TOTAL" and isinstance(cells[1], (int, float)):
            started = True
            continue
        if not started:
            continue
        if not isinstance(label, str) or not label.strip():
            break
        boy = label.strip()
        girl = cells[3].strip() if isinstance(cells[3], str) else ""
        if not girl or not isinstance(cells[1], (int, float)) or not isinstance(cells[4], (int, float)):
            raise SystemExit(f"ES {year} bad national row {cells[:6]!r}")
        if boy in boys or girl in girls:
            raise SystemExit(f"ES {year} repeats {boy!r} or {girl!r}")
        if int(cells[1]) <= 0 or int(cells[4]) <= 0:
            raise SystemExit(f"ES {year} {boy}/{girl} is not a positive count")
        boys[boy] = int(cells[1])
        girls[girl] = int(cells[4])
    wb.close()
    if len(boys) != 100 or len(girls) != 100:
        raise SystemExit(f"ES {year} is {len(boys)}+{len(girls)}, not the national top 100")
    return girls, boys


def build_spain() -> dict:
    ensure_spain()
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    for year in range(1996, 2026):
        girl_rows, boy_rows = parse_spain(ES_DIR / f"{year}.xlsx", year)
        for name, count in girl_rows.items():
            window[year][name] += count
            girls[year][name] += count
            folded_year[fold(name)][year] += count
        for name, count in boy_rows.items():
            window[year][name] += count
            boys[year][name] += count
            folded_year[fold(name)][year] += count
    bar = common_bar(sum(window[1996].values()))
    origin_of = dict(ES_LATER_FOREIGN)
    lookup = {name: "foreign" for name in origin_of}
    cat_of = classify(folded_year, lookup, 1996, bar, "ES", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "ES", window, girls, boys, cat_of, 1996, 2025,
        {
            "MARIA": "traditional",
            "LUCIA": "traditional",
            "DANIEL": "traditional",
            "MATEO": "modern",
            "HUGO": "modern",
            "SOFIA": "traditional",
            "LIAM": "modern",
            "NOAH": "modern",
            "LUCA": "modern",
            "MOHAMED": "foreign",
            "AYA": "foreign",
            "YASMIN": "foreign",
        },
        40_000, 320_000, origin_of,
    )
    print("ES unmatched pins checked")
    print_snapshot("ES", rows, (1996, 2000, 2010, 2025))
    return with_sex(
        {
            "iso2": "ES",
            "name": "Spain",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 100",
            "confidence_note": "Official birth statistics, INE. The file is the national top 100 for each sex, not every birth. The categories are a reading of the spellings, not an INE classification.",
            "grain_note": "Annual national top 100, girls and boys, 1996–2025. The regional sheets in the same workbook are not added.",
            "vintage_note": bar_sentence(bar, 1996) + " The denominator is that national top 100, not every birth. A name already in the 1996 top stays traditional. A later arrival that is not on the foreign list is modern.",
            "denominator": "Published counts in the INE national top 100, both sexes. The workbook also prints the total of all births. That total is not the denominator. A name outside the top 100 is absent, not set to zero. Autonomous communities are not added.",
            "sources": [
                {
                    "label": "INE, 100 most frequent names of newborns, national total, 1996–2025",
                    "url": "https://www.ine.es/dyngs/INEbase/operacion.htm?c=Estadistica_C&cid=1254736177009&menu=resultados&idp=1254735572981",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the INE national top 100 of names given to newborns, girls and boys, from 1996 to 2025. Each year is the sheet marked Total in that year’s workbook. The regional sheets are not added.",
                "The same sheet prints a total of all births. The chart does not use it. The denominator is the published top 100. A name that never reaches that list is absent, not set to zero.",
                f"The bands are ruleset v1. A name given to at least {bar} children in 1996 is traditional. María, Lucía, Daniel, and Sofía are. Every published name clears that floor, so a name that joins the top later is modern unless it is on the foreign list. Mateo, Hugo, Liam, Noah, and Luca are modern. Names already in the 1996 top stay traditional even when a language list would call the spelling Arabic or another language.",
                "The foreign list is the later spellings the language reading calls Arabic or Persian. The bar would otherwise call them modern and hide them in the local share. Mohamed, Aya, and Yasmin are on it. Liam, Noah, and Luca are not.",
                "Girls and boys use the same categories. The commonness test is run on both sexes together. Spellings are not merged: Sofia stays as the file prints it.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows, boy_rows,
    )


IT_DIR = RAW / "italy"
IT_URL = "https://www.istat.it/wp-content/themes/EGPbs5-child/contanomi/nati/index2022.php"


def _istat_payload(query: str):
    body = read_https(
        IT_URL + "?" + query,
        90,
        {"User-Agent": "natale-sample/0.1"},
    )
    text = body.decode("utf-8")
    start = text.find("(")
    end = text.rfind(")")
    if start < 0 or not text[:start].startswith("callback") or end <= start:
        raise SystemExit("ISTAT name service did not return the ranking")
    return json.loads(text[start + 1 : end])


def ensure_italy() -> None:
    IT_DIR.mkdir(parents=True, exist_ok=True)
    published = _istat_payload("type=years&callback=callbackY")
    if published[:1] != [1999] or published[-1:] != [2025] or published != list(range(1999, 2026)):
        raise SystemExit(f"ISTAT years are {published[:1]}…{published[-1:]}, not 1999–2025")
    for year in range(1999, 2026):
        dest = IT_DIR / f"{year}.json"
        if dest.exists() and dest.stat().st_size > 200:
            continue
        payload = _istat_payload(f"type=list&limit=50&year={year}&callback=callback")
        dest.write_text(json.dumps(payload), encoding="utf-8")


def parse_italy(path: Path, year: int) -> tuple[dict[str, int], dict[str, int]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("years") != [year]:
        raise SystemExit(f"IT {year} file is years {data.get('years')!r}")
    sexes = {"0": ("m", {}), "1": ("f", {})}
    for key, (gender, bucket) in sexes.items():
        rows = data.get(key)
        if not isinstance(rows, list):
            raise SystemExit(f"IT {year} has no {gender} list")
        for row in rows:
            if row.get("year") != year or row.get("gender") != gender:
                raise SystemExit(f"IT {year} row is not {gender} {year}: {row!r}")
            name = row.get("name")
            count = row.get("count")
            if not isinstance(name, str) or not name.strip() or not isinstance(count, int) or count <= 0:
                raise SystemExit(f"IT {year} bad count {row!r}")
            name = name.strip()
            if name in bucket:
                raise SystemExit(f"IT {year} repeats {name}")
            bucket[name] = count
        if len(bucket) != 50:
            raise SystemExit(f"IT {year} {gender} is {len(bucket)}, not the top 50")
    return sexes["1"][1], sexes["0"][1]


def build_italy() -> dict:
    ensure_italy()
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    for year in range(1999, 2026):
        girl_rows, boy_rows = parse_italy(IT_DIR / f"{year}.json", year)
        for name, count in girl_rows.items():
            window[year][name] += count
            girls[year][name] += count
            folded_year[fold(name)][year] += count
        for name, count in boy_rows.items():
            window[year][name] += count
            boys[year][name] += count
            folded_year[fold(name)][year] += count
    bar = common_bar(sum(window[1999].values()))
    origin_of: dict[str, str] = {}
    cat_of = classify(folded_year, {}, 1999, bar, "IT", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "IT", window, girls, boys, cat_of, 1999, 2025,
        {
            "FRANCESCO": "traditional",
            "GIULIA": "traditional",
            "SOFIA": "traditional",
            "LEONARDO": "traditional",
            "EMMA": "modern",
            "LIAM": "modern",
            "NOAH": "modern",
            "CHLOE": "modern",
        },
        140_000, 380_000, origin_of,
    )
    print("IT unmatched pins checked")
    print_snapshot("IT", rows, (1999, 2010, 2025))
    return with_sex(
        {
            "iso2": "IT",
            "name": "Italy",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 50",
            "confidence_note": "Official birth statistics, ISTAT. The file is the national top 50 for each sex, not every birth. The categories are a reading of the spellings, not an ISTAT classification.",
            "grain_note": "Annual national top 50, girls and boys, 1999–2025. A region is not added.",
            "vintage_note": bar_sentence(bar, 1999) + " The denominator is that national top 50, not every birth. A name already in the 1999 top stays traditional. A later arrival is modern. This top 50 has no foreign list.",
            "denominator": "Published counts in the ISTAT national top 50, both sexes. The service also prints a percentage of all births of that sex. That percentage is not the denominator. A name outside the top 50 is absent, not set to zero. Regions are not added.",
            "sources": [
                {
                    "label": "ISTAT, Conta nomi, 50 most frequent names of newborns, 1999–2025",
                    "url": "https://www.istat.it/dati/calcolatori/contanomi/",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the ISTAT national top 50 of names given to newborns, girls and boys, from 1999 to 2025. They come from the Conta nomi service of the survey of children registered at birth. A region is not added.",
                "The same service prints each name as a percentage of all births of that sex. The chart does not use that percentage. The denominator is the published top 50. A name that never reaches that list is absent, not set to zero.",
                f"The bands are ruleset v1. A name given to at least {bar} children in 1999 is traditional. Francesco, Giulia, Sofia, and Leonardo are. Every published name clears that floor, so a name that joins the top later is modern. Emma, Liam, Noah, and Chloe are modern.",
                "The published top 50 does not contain a spelling the foreign list would keep. Liam, Noah, and Chloe stay modern. They are not moved to foreign.",
                "Girls and boys use the same categories. The commonness test is run on both sexes together. Spellings are not merged.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows, boy_rows,
    )


# The SVB serves this JSON to a browser and answers 403 to the short sample agent.
BROWSER = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

NL_DIR = RAW / "netherlands"
# Later spellings the reader calls Arabic or Persian. The 2017 bar would
# otherwise call them modern. Mohamed, Aya, and Noor already clear that bar.
NL_LATER_FOREIGN = {
    "ALIYAH": "Arabic",
    "AYAAN": "Arabic",
    "AYAN": "Arabic",
    "IDRIS": "Arabic",
    "ISMAIL": "Arabic",
    "LAYAN": "Arabic",
    "MUSA": "Arabic",
    "REDA": "Arabic",
    "YASIN": "Arabic",
    "ARMIN": "Persian",
}


def ensure_netherlands() -> None:
    NL_DIR.mkdir(parents=True, exist_ok=True)
    for year in range(2017, 2026):
        for sex in ("jongensnamen", "meisjesnamen"):
            dest = NL_DIR / f"{sex}-{year}.json"
            if dest.exists() and dest.stat().st_size > 1000:
                continue
            url = f"https://www.svb.nl/nl/media/{sex}-{year}-10-populair-json.txt"
            body = read_https(url, 60, {"User-Agent": BROWSER})
            if b'"data"' not in body[:80]:
                raise SystemExit(f"NL {year} {sex} is not the name table")
            dest.write_bytes(body)


def parse_netherlands(path: Path, year: int) -> dict[str, int]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    rows = data.get("data") if isinstance(data, dict) else None
    if not isinstance(rows, list) or len(rows) < 500:
        raise SystemExit(f"NL {year} {path.name} is not the list of names given at least 10 times")
    out: dict[str, int] = {}
    for row in rows:
        if not isinstance(row, list) or len(row) < 2:
            raise SystemExit(f"NL {year} bad row {row!r}")
        name, count = row[0], row[1]
        if not isinstance(name, str) or not name.strip() or not isinstance(count, int) or count < 10:
            raise SystemExit(f"NL {year} bad count {row!r}")
        name = name.strip()
        if name in out:
            raise SystemExit(f"NL {year} repeats {name}")
        out[name] = count
    return out


def build_netherlands() -> dict:
    ensure_netherlands()
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    for year in range(2017, 2026):
        boy_rows = parse_netherlands(NL_DIR / f"jongensnamen-{year}.json", year)
        girl_rows = parse_netherlands(NL_DIR / f"meisjesnamen-{year}.json", year)
        for name, count in girl_rows.items():
            window[year][name] += count
            girls[year][name] += count
            folded_year[fold(name)][year] += count
        for name, count in boy_rows.items():
            window[year][name] += count
            boys[year][name] += count
            folded_year[fold(name)][year] += count
    if boys_check(boys, 2017, "Noah") < 600 or girls_check(girls, 2017, "Emma") < 700:
        raise SystemExit("NL 2017 is not the SVB list")
    if boys_check(boys, 2025, "Noah") < 800 or girls_check(girls, 2025, "Noor") < 600:
        raise SystemExit("NL 2025 is not the SVB list")
    bar = common_bar(sum(window[2017].values()))
    origin_of = dict(NL_LATER_FOREIGN)
    lookup = {name: "foreign" for name in origin_of}
    cat_of = classify(folded_year, lookup, 2017, bar, "NL", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "NL", window, girls, boys, cat_of, 2017, 2025,
        {
            "NOAH": "traditional",
            "EMMA": "traditional",
            "LIAM": "traditional",
            "LIO": "modern",
            "LEO": "modern",
            "MOHAMED": "traditional",
            "AYA": "traditional",
            "NOOR": "traditional",
            "MUSA": "foreign",
            "AYAN": "foreign",
            "LAYAN": "foreign",
        },
        110_000, 150_000, origin_of,
    )
    print("NL unmatched pins checked")
    print_snapshot("NL", rows, (2017, 2020, 2025))
    return with_sex(
        {
            "iso2": "NL",
            "name": "Netherlands",
            "granularity": "year",
            "confidence": "B",
            "coverage": "≥10",
            "confidence_note": "Official child-benefit register, SVB. The file is every name given at least 10 times, not every birth. The categories are a reading of the spellings, not an SVB classification.",
            "grain_note": "Annual national list, girls and boys, 2017–2025. A name given fewer than 10 times is absent. A province is not added.",
            "vintage_note": bar_sentence(bar, 2017) + " The denominator is the published list, not every birth. A name already in the 2017 list stays where that list and the bar put it. A later arrival that clears the bar is modern unless it is on the foreign list.",
            "denominator": "Published counts of names given at least 10 times, both sexes. The SVB does not print a name given fewer than 10 times. That name is absent, not set to zero. The total of all births is not the denominator. Provinces are not added.",
            "sources": [
                {
                    "label": "SVB, names given to newborns at least 10 times, 2017–2025",
                    "url": "https://www.svb.nl/nl/kindernamen/namen/jongens-populariteit",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the SVB list of names given to newborns at least 10 times, girls and boys, from 2017 to 2025. The bank pays the child benefit, and the list is that register. A province is not added. Spellings are not merged.",
                "A name given fewer than 10 times is absent, not set to zero. The denominator is the published list, not every birth.",
                f"The bands are ruleset v1. A name given to at least {bar} children in 2017 is traditional. Noah, Emma, Liam, and Sophie are. A name that joins the list later and clears that bar is modern. Lio and Leo are modern. Mohamed, Aya, and Noor already clear the 2017 bar, so they stay traditional even though a language list would call the spelling Arabic.",
                "The foreign list is the later spellings the language reading calls Arabic or Persian. The bar would otherwise call them modern and hide them in the local share. Musa, Ayan, and Layan are on it. Liam and Noah are not.",
                "Girls and boys use the same categories. The commonness test is run on both sexes together. A name under the bar is still read.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


def boys_check(rows: dict, year: int, name: str) -> int:
    return rows[year].get(name, 0)


def girls_check(rows: dict, year: int, name: str) -> int:
    return rows[year].get(name, 0)


SK_ZIP = RAW / "slovakia" / "mena_statistika_1980_2026.zip"
SK_URL = "https://www.minv.sk/swift_data/source/images/mena_statistika_1980_2026.zip"


def ensure_slovakia() -> None:
    SK_ZIP.parent.mkdir(parents=True, exist_ok=True)
    if SK_ZIP.exists() and SK_ZIP.stat().st_size > 10_000 and SK_ZIP.read_bytes()[:2] == b"PK":
        return
    body = read_https(SK_URL, 60, {"User-Agent": BROWSER})
    if not body.startswith(b"PK"):
        raise SystemExit("Slovakia archive is not the workbook")
    SK_ZIP.write_bytes(body)


def parse_slovakia(path: Path) -> tuple[dict[int, dict[str, int]], dict[int, dict[str, int]]]:
    import io
    import zipfile

    import openpyxl

    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if names != ["mena_statistika_1980_2026.xlsx"]:
            raise SystemExit(f"Slovakia archive is {names!r}")
        blob = archive.read(names[0])
    wb = openpyxl.load_workbook(io.BytesIO(blob), data_only=True, read_only=True)
    rows = list(wb[wb.sheetnames[0]].iter_rows(values_only=True))
    wb.close()
    year_row = next(i for i, row in enumerate(rows) if any(cell == 1980 for cell in row))
    found = [cell for cell in rows[year_row] if isinstance(cell, int)]
    if found != list(range(1980, 2027)):
        raise SystemExit(f"Slovakia years are {found[:1]}…{found[-1:]}, not 1980–2026")
    columns = {cell: index for index, cell in enumerate(rows[year_row]) if isinstance(cell, int)}
    labels = rows[year_row + 1]
    girls: dict[int, dict[str, int]] = {}
    boys: dict[int, dict[str, int]] = {}
    for year in range(1980, 2026):
        col = columns[year]
        if labels[col:col + 4] != ("ženské", "početnosť", "mužské", "početnosť"):
            raise SystemExit(f"SK {year} headers are {labels[col:col + 4]!r}")
        girl_rows: dict[str, int] = {}
        boy_rows: dict[str, int] = {}
        for rank in range(1, 51):
            row = rows[year_row + 1 + rank]
            if row[0] != rank:
                raise SystemExit(f"SK {year} rank {row[0]!r} is not {rank}")
            girl, girl_count, boy, boy_count = row[col:col + 4]
            if not isinstance(girl, str) or not isinstance(boy, str):
                raise SystemExit(f"SK {year} rank {rank} is not two names")
            if not isinstance(girl_count, int) or not isinstance(boy_count, int):
                raise SystemExit(f"SK {year} rank {rank} is not two counts")
            if girl_count < 40 or boy_count < 40:
                raise SystemExit(f"SK {year} {girl}/{boy} is under the floor of 40")
            girl, boy = girl.strip(), boy.strip()
            if girl in girl_rows or boy in boy_rows:
                raise SystemExit(f"SK {year} repeats {girl!r} or {boy!r}")
            girl_rows[girl] = girl_count
            boy_rows[boy] = boy_count
        girls[year] = girl_rows
        boys[year] = boy_rows
    if girls[1980].get("Zuzana") != 3293 or boys[1980].get("Peter") != 5128:
        raise SystemExit("SK 1980 is not the ministry top")
    if girls[2024].get("Sofia") != 626 or girls[2025].get("Sofia") != 486 or boys[2025].get("Jakub") != 728:
        raise SystemExit("SK 2024 or 2025 is not the ministry top")
    return girls, boys


def build_slovakia() -> dict:
    ensure_slovakia()
    girl_years, boy_years = parse_slovakia(SK_ZIP)
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    for year in range(1980, 2026):
        for name, count in girl_years[year].items():
            window[year][name] += count
            girls[year][name] += count
            folded_year[fold(name)][year] += count
        for name, count in boy_years[year].items():
            window[year][name] += count
            boys[year][name] += count
            folded_year[fold(name)][year] += count
    bar = common_bar(sum(window[1980].values()))
    origin_of: dict[str, str] = {}
    cat_of = classify(folded_year, {}, 1980, bar, "SK", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "SK", window, girls, boys, cat_of, 1980, 2025,
        {
            "ZUZANA": "traditional",
            "PETER": "traditional",
            "SOFIA": "modern",
            "JAKUB": "modern",
            "EMMA": "modern",
            "LIAM": "modern",
        },
        20_000, 90_000, origin_of,
    )
    print("SK unmatched pins checked")
    print_snapshot("SK", rows, (1980, 2000, 2025))
    return with_sex(
        {
            "iso2": "SK",
            "name": "Slovakia",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 50",
            "confidence_note": "Official civil register, Ministry of the Interior. The file is the national top 50 for each sex, not every birth. The categories are a reading of the spellings, not a ministry classification.",
            "grain_note": "Annual national top 50, girls and boys, 1980–2025. The 2026 column stops on 9 December and is left out. A region is not added.",
            "vintage_note": bar_sentence(bar, 1980) + " The denominator is that national top 50, not every birth. A name already in the 1980 top stays traditional. A later arrival is modern. This top 50 has no foreign list.",
            "denominator": "Published counts in the ministry’s national top 50, both sexes. A name outside the top 50 is absent, not set to zero. The 2026 column is counted through 9 December and is not used. Regions are not added.",
            "sources": [
                {
                    "label": "Ministry of the Interior, 50 most frequent names of newborns, 1980–2025",
                    "url": "https://www.minv.sk/?tlacove-spravy&sprava=aj-v-roku-2026-su-najpopularnejsimi-menami-novonarodenych-deti-sofia-a-jakub",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the Interior Ministry’s national top 50 of names given to newborns, girls and boys, from 1980 to 2025. The workbook also has a 2026 column, counted through 9 December. That column is left out. A region is not added.",
                "The denominator is the published top 50. A name that never reaches that list is absent, not set to zero. The total of all births is not the denominator.",
                f"The bands are ruleset v1. A name given to at least {bar} children in 1980 is traditional. Zuzana and Peter are. Every published name clears that floor, so a name that joins the top later is modern. Sofia, Jakub, Emma, and Liam are modern.",
                "The published top 50 does not contain a spelling the foreign list would keep. Liam stays modern. It is not moved to foreign.",
                "Girls and boys use the same categories. The commonness test is run on both sexes together. Spellings are not merged: Ema and Emma stay as the file prints them.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


HU_DIR = RAW / "hungary"
HU_PAGE = "https://kormany.hu/nyilvantartasok/statisztika/lakossagi-szamadatok"
# The catalogue page is HTML, so the builder keeps the workbook addresses.
# The label year is the 1 January snapshot. The births are the previous year.
HU_FILES = (
    (2011, "xls", "https://cdn.kormany.hu/uploads/document/8/8a/8ab/8abc82b1e6d5856189c5ed55e2d36db69cfc5bf3.xls"),
    (2012, "xls", "https://cdn.kormany.hu/uploads/document/0/07/07f/07ff8f53a80157cff111b192ef9c2ad5fe55692c.xls"),
    (2013, "xls", "https://cdn.kormany.hu/uploads/document/e/e1/e1b/e1b695d9a63bf1423ada380547bc4997ca3775f4.xls"),
    (2014, "xls", "https://cdn.kormany.hu/uploads/document/8/80/802/802a7f375ead9faa18bab7727d477123e6be73ba.xls"),
    (2015, "xls", "https://cdn.kormany.hu/uploads/document/e/e8/e8f/e8fe4a3475dcf745841383e87d29d70891df6ee3.xls"),
    (2016, "xls", "https://cdn.kormany.hu/uploads/document/5/5a/5ac/5acb762468ec168aaac80fece3d663d83e6207a4.xls"),
    (2017, "xlsx", "https://cdn.kormany.hu/uploads/document/9/90/905/90596e49ab0415ecf1a0680ba26feddd36410440.xlsx"),
    (2018, "xlsx", "https://cdn.kormany.hu/uploads/document/7/7f/7fb/7fb6612f97cb22235ca8425daa2496eb4f8db2e0.xlsx"),
    (2019, "xlsx", "https://cdn.kormany.hu/uploads/document/c/cd/cd1/cd1c0a4fe1773692fa24aff871653680bf0fc4e4.xlsx"),
    (2020, "xlsx", "https://cdn.kormany.hu/uploads/document/2/2c/2c9/2c9328c7edfa3cfd078547a315622af9d7e7dfc6.xlsx"),
    (2021, "xlsx", "https://cdn.kormany.hu/uploads/document/5/5c/5c5/5c5802dbb1958533c94c841c6e50ee983c4a6545.xlsx"),
    (2022, "xlsx", "https://cdn.kormany.hu/uploads/document/c/c8/c81/c81b3db2cc12aaf296cb9073d6a9c88df2b0fcf1.xlsx"),
    (2023, "xlsx", "https://cdn.kormany.hu/uploads/document/6/6b/6ba/6bab7fc734cb4a0860e84d6060830c6f0420bd6b.xlsx"),
    (2024, "xlsx", "https://cdn.kormany.hu/uploads/document/6/6e/6e1/6e18b3e008e2c06756adb4c584bd2df1e80e0766.xlsx"),
    (2025, "xlsx", "https://cdn.kormany.hu/uploads/document/1/1b/1b7/1b75a80763df72c82f1460a0a922c9f81dcd75d3.xlsx"),
    (2026, "xlsx", "https://cdn.kormany.hu/uploads/document/c/cf/cf4/cf4316e4063d00f1dffb83c5e61b6cea1cd5954e.xlsx"),
)
# Later spellings the reader does not call Hungarian. The 2010 bar would
# otherwise call them modern. Luca, Amira, and Armin already clear that bar.
HU_LATER_FOREIGN = {
    "ELIOT": "English",
    "ELIZA": "English",
    "AURORA": "English",
    "ZORA": "Slavic",
    "NATAN": "Hebrew",
    "LAURENT": "French",
    "IVAN": "Russian",
    "KONRAD": "German",
}


def ensure_hungary() -> None:
    HU_DIR.mkdir(parents=True, exist_ok=True)
    for label, ext, url in HU_FILES:
        dest = HU_DIR / f"{label}.{ext}"
        magic = b"PK" if ext == "xlsx" else b"\xd0\xcf\x11\xe0"
        if dest.exists() and dest.stat().st_size > 8000 and dest.read_bytes().startswith(magic):
            continue
        body = read_https(url, 60, {"User-Agent": BROWSER})
        if not body.startswith(magic):
            raise SystemExit(f"HU {label} is not the workbook")
        dest.write_bytes(body)


def _hungary_rows(path: Path) -> list[list]:
    if path.suffix == ".xlsx":
        import openpyxl

        wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
        sheet = wb[wb.sheetnames[0]]
        rows = [list(row) for row in sheet.iter_rows(values_only=True)]
        wb.close()
        return rows
    if path.suffix == ".xls":
        import xlrd

        book = xlrd.open_workbook(path)
        sheet = book.sheet_by_index(0)
        return [
            [sheet.cell_value(row, col) for col in range(sheet.ncols)]
            for row in range(sheet.nrows)
        ]
    raise SystemExit(f"HU {path.name} is not an xls or xlsx")


def _hungary_text(cell) -> str:
    if cell is None:
        return ""
    return str(cell).replace("\n", " ").strip()


def _hungary_count(cell) -> int | None:
    if isinstance(cell, bool) or cell is None:
        return None
    if isinstance(cell, int):
        return cell
    if isinstance(cell, float) and cell.is_integer():
        return int(cell)
    return None


def parse_hungary(path: Path, birth_year: int) -> tuple[dict[str, int], dict[str, int]]:
    rows = _hungary_rows(path)
    header = None
    columns = None
    for row in rows:
        hits = [index for index, cell in enumerate(row) if "első" in _hungary_text(cell).lower()]
        if len(hits) >= 2:
            header = row
            columns = hits[:2]
            break
    if header is None or columns is None:
        raise SystemExit(f"HU {path.name} has no first-name columns")
    found_years = []
    for col in columns:
        match = re.search(r"(20\d{2})-(?:ben|ban)", _hungary_text(header[col]).lower())
        if not match:
            raise SystemExit(f"HU {path.name} birth year is missing in {_hungary_text(header[col])!r}")
        found_years.append(int(match.group(1)))
    if found_years != [birth_year, birth_year]:
        raise SystemExit(f"HU {path.name} is births {found_years}, not {birth_year}")
    boy_name_at = columns[0] - 1
    girl_name_at = columns[1] - 1
    if boy_name_at < 0 or girl_name_at < 0:
        raise SystemExit(f"HU {path.name} name column is missing")
    girls: dict[str, int] = {}
    boys: dict[str, int] = {}
    started = False
    for row in rows:
        if row is header:
            started = True
            continue
        if not started:
            continue
        boy_raw = _hungary_text(row[boy_name_at]) if boy_name_at < len(row) else ""
        girl_raw = _hungary_text(row[girl_name_at]) if girl_name_at < len(row) else ""
        if not boy_raw and not girl_raw:
            continue
        boy_count = _hungary_count(row[columns[0]]) if columns[0] < len(row) else None
        girl_count = _hungary_count(row[columns[1]]) if columns[1] < len(row) else None
        if not boy_raw or not girl_raw or boy_count is None or girl_count is None:
            raise SystemExit(f"HU {birth_year} bad row {row!r}")
        if boy_count < 40 or girl_count < 40:
            raise SystemExit(f"HU {birth_year} {boy_raw}/{girl_raw} is under the floor of 40")
        boy = show_name(boy_raw)
        girl = show_name(girl_raw)
        if boy in boys or girl in girls:
            raise SystemExit(f"HU {birth_year} repeats {boy!r} or {girl!r}")
        boys[boy] = boy_count
        girls[girl] = girl_count
        if len(boys) > 100 or len(girls) > 100:
            raise SystemExit(f"HU {birth_year} has more than the top 100")
    if len(boys) != 100 or len(girls) != 100:
        raise SystemExit(f"HU {birth_year} is {len(boys)}+{len(girls)}, not the top 100")
    return girls, boys


def build_hungary() -> dict:
    ensure_hungary()
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    girl_years: dict[int, dict[str, int]] = {}
    boy_years: dict[int, dict[str, int]] = {}
    for label, ext, _url in HU_FILES:
        birth_year = label - 1
        girl_rows, boy_rows = parse_hungary(HU_DIR / f"{label}.{ext}", birth_year)
        girl_years[birth_year] = girl_rows
        boy_years[birth_year] = boy_rows
        shared = set(girl_rows) & set(boy_rows)
        if shared:
            raise SystemExit(f"HU {birth_year} uses one spelling for both sexes: {sorted(shared)[:5]}")
        for name, count in girl_rows.items():
            window[birth_year][name] += count
            girls[birth_year][name] += count
            folded_year[fold(name)][birth_year] += count
        for name, count in boy_rows.items():
            window[birth_year][name] += count
            boys[birth_year][name] += count
            folded_year[fold(name)][birth_year] += count
    if boys_check(boy_years, 2010, "Bence") != 1801 or girls_check(girl_years, 2010, "Jázmin") != 1248:
        raise SystemExit("HU 2010 is not the ministry top")
    if boys_check(boy_years, 2010, "Béla") != 70 or girls_check(girl_years, 2010, "Cintia") != 105:
        raise SystemExit("HU 2010 rank 100 is not the ministry top")
    if boys_check(boy_years, 2015, "Bence") != 1689 or girls_check(girl_years, 2015, "Hanna") != 1682:
        raise SystemExit("HU 2015 is not the ministry top")
    if boys_check(boy_years, 2025, "Dominik") != 1019 or girls_check(girl_years, 2025, "Hanna") != 743:
        raise SystemExit("HU 2025 is not the ministry top")
    if sum(window[2010].values()) != 72858 or sum(window[2025].values()) != 54891:
        raise SystemExit(
            f"HU sums are {sum(window[2010].values())} and {sum(window[2025].values())}"
        )
    bar = common_bar(sum(window[2010].values()))
    origin_of = dict(HU_LATER_FOREIGN)
    lookup = {name: "foreign" for name in origin_of}
    cat_of = classify(folded_year, lookup, 2010, bar, "HU", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "HU", window, girls, boys, cat_of, 2010, 2025,
        {
            "BENCE": "traditional",
            "MATE": "traditional",
            "LEVENTE": "traditional",
            "DOMINIK": "traditional",
            "ANNA": "traditional",
            "HANNA": "traditional",
            "JAZMIN": "traditional",
            "EMMA": "traditional",
            "NOEL": "traditional",
            "ZOE": "traditional",
            "LUCA": "traditional",
            "AMIRA": "traditional",
            "ARMIN": "traditional",
            "ELIOT": "foreign",
            "ELIZA": "foreign",
            "AURORA": "foreign",
            "ZORA": "foreign",
            "NATAN": "foreign",
            "LAURENT": "foreign",
            "IVAN": "foreign",
            "KONRAD": "foreign",
        },
        50_000, 80_000, origin_of,
    )
    print("HU unmatched pins checked")
    print_snapshot("HU", rows, (2010, 2015, 2020, 2025))
    return with_sex(
        {
            "iso2": "HU",
            "name": "Hungary",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 100",
            "confidence_note": "Official civil register, Ministry of the Interior. The file is the national top 100 of first given names, not every birth. The categories are a reading of the spellings, not a ministry classification.",
            "grain_note": "Annual national top 100 of first given names, girls and boys, 2010–2025. The workbook year is the 1 January snapshot, and the births are the previous year. The living-name stock and the second given name are not used.",
            "vintage_note": bar_sentence(bar, 2010) + " The denominator is that national top 100 of first given names, not every birth. A name already in the 2010 top stays traditional. A later arrival that is not on the foreign list is modern.",
            "denominator": "Published counts in the ministry’s national top 100 of first given names, both sexes. The second-given-name column is how often the spelling is a middle name, and it is not added. The stock of names in the living register is not a birth series. A name outside the top 100 is absent, not set to zero. A region is not added.",
            "sources": [
                {
                    "label": "Ministry of the Interior, 100 most frequent first names of children born the previous year, 2010–2025",
                    "url": HU_PAGE,
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the Interior Ministry’s national top 100 of first given names of children born the previous year, girls and boys. The file labelled 1 January of year Y counts births of Y−1, from 2010 to 2025. The neighbouring workbook of the 100 most common names in the living register is not used. The statistics office’s chart and its two-year comparisons are not used. A region is not added.",
                "Each row has a count for the name as a first given name and a count for the same spelling as a second given name. Only the first-given-name count is kept. The denominator is that top 100. A name that never reaches the list is absent, not set to zero. The total of all births is not the denominator.",
                f"The bands are ruleset v1. A name given to at least {bar} children in 2010 is traditional. Bence, Anna, Hanna, and Jázmin are. Every published name clears that floor, so a name that joins the top later is modern unless it is on the foreign list. Luca, Amira, and Armin already clear the 2010 bar, so they stay traditional even though a language list would call the spelling Italian, Arabic, or Persian.",
                "The foreign list is the later spellings the language reading does not call Hungarian. The bar would otherwise call them modern and hide them in the local share. Eliot, Eliza, Aurora, Zora, Nátán, Laurent, Ivan, and Konrad are on it. Liam and Noah are not in this top 100.",
                "Girls and boys use the same categories. The commonness test is run on both sexes together. The two sexes do not share a spelling in this file. Spellings are not merged.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


FI_DIR = RAW / "finland"
FI_PAGE = "https://dvv.fi/suosituimmat-lasten-nimet"
# The catalogue page is HTML. Each workbook is the year's published tops.
# Only the Finnish-speaking sheet is read, and only its first-given-name columns.
FI_FILES = (
    (2021, "https://dvv.fi/documents/16079645/21810433/Etunimet+2021.xlsx/4ab2db23-8e9e-0438-e26a-768e233d26c0?t=1649741640124"),
    (2022, "https://dvv.fi/documents/16079645/21810433/2022+suosituimmat+lasten+etunimet.xlsx/47b16d11-f4d6-3580-6ce6-5f6fc2b90fca?t=1681360853878"),
    (2023, "https://dvv.fi/documents/16079645/208402458/Nimitilasto_2023.xlsx/34d8e7df-d586-29d0-0ad1-643e4eed22f5?t=1713175646195"),
    (2024, "https://dvv.fi/documents/16079645/237889989/Vuonna%202024%20syntyneiden%20lasten%20suosituimmat%20etunimet.xlsx/5349a2aa-7963-b407-1dae-872242412506?t=1744316519060"),
    (2025, "https://dvv.fi/documents/16079645/21810433/Suosituimmat%20lasten%20nimet%202025.xlsx/515140ce-67fb-0974-bf75-d3954901fee3?t=1777014514808"),
)


def ensure_finland() -> None:
    FI_DIR.mkdir(parents=True, exist_ok=True)
    for year, url in FI_FILES:
        dest = FI_DIR / f"{year}.xlsx"
        if dest.exists() and dest.stat().st_size > 8000 and dest.read_bytes().startswith(b"PK"):
            continue
        body = read_https(url, 60, {"User-Agent": BROWSER})
        if not body.startswith(b"PK"):
            raise SystemExit(f"FI {year} is not the workbook")
        dest.write_bytes(body)


def parse_finland(path: Path, year: int) -> tuple[dict[str, int], dict[str, int]]:
    import openpyxl

    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    if "Suomenkieliset" not in wb.sheetnames:
        wb.close()
        raise SystemExit(f"FI {year} has no Finnish-speaking sheet")
    rows = [list(row) for row in wb["Suomenkieliset"].iter_rows(values_only=True)]
    wb.close()
    title = _hungary_text(rows[0][0]) if rows and rows[0] else ""
    if f"Vuonna {year}" not in title or "suomenkielisten" not in title.lower():
        raise SystemExit(f"FI {path.name} title is {title!r}, not Finnish-speaking {year}")
    if len(rows) < 3 or _hungary_text(rows[1][9]) != "Ensimmäiset etunimet":
        raise SystemExit(f"FI {year} has no first-given-name block")
    girls: dict[str, int] = {}
    boys: dict[str, int] = {}
    ranks: list[int] = []
    for row in rows:
        if not row or not isinstance(row[0], int):
            continue
        rank = row[0]
        if rank < 1 or rank > 50:
            raise SystemExit(f"FI {year} rank {rank} is outside the top 50")
        girl = _hungary_text(row[9])
        boy = _hungary_text(row[13])
        girl_count = _hungary_count(row[10])
        boy_count = _hungary_count(row[14])
        if not girl or not boy or girl_count is None or boy_count is None:
            raise SystemExit(f"FI {year} rank {rank} is not a first-name count")
        if girl_count < 1 or boy_count < 1:
            raise SystemExit(f"FI {year} {girl}/{boy} is not a positive count")
        if girl in girls or boy in boys:
            raise SystemExit(f"FI {year} repeats {girl!r} or {boy!r}")
        girls[girl] = girl_count
        boys[boy] = boy_count
        ranks.append(rank)
    if ranks != list(range(1, 51)) or len(girls) != 50 or len(boys) != 50:
        raise SystemExit(f"FI {year} is {len(girls)}+{len(boys)}, not the top 50")
    totals = [
        row for row in rows
        if len(row) > 14 and _hungary_text(row[1]) == "Yhteensä"
    ]
    if len(totals) != 1:
        raise SystemExit(f"FI {year} total row is missing")
    if _hungary_count(totals[0][10]) != sum(girls.values()) or _hungary_count(totals[0][14]) != sum(boys.values()):
        raise SystemExit(f"FI {year} first-name totals do not match the rows")
    return girls, boys


def build_finland() -> dict:
    ensure_finland()
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    girl_years: dict[int, dict[str, int]] = {}
    boy_years: dict[int, dict[str, int]] = {}
    for year, _url in FI_FILES:
        girl_rows, boy_rows = parse_finland(FI_DIR / f"{year}.xlsx", year)
        girl_years[year] = girl_rows
        boy_years[year] = boy_rows
        shared = set(girl_rows) & set(boy_rows)
        if shared:
            raise SystemExit(f"FI {year} uses one spelling for both sexes: {sorted(shared)[:5]}")
        for name, count in girl_rows.items():
            window[year][name] += count
            girls[year][name] += count
            folded_year[fold(name)][year] += count
        for name, count in boy_rows.items():
            window[year][name] += count
            boys[year][name] += count
            folded_year[fold(name)][year] += count
    if girls_check(girl_years, 2021, "Olivia") != 312 or boys_check(boy_years, 2021, "Leo") != 397:
        raise SystemExit("FI 2021 is not the first-name top")
    if girls_check(girl_years, 2021, "Neela") != 92 or boys_check(boy_years, 2021, "Urho") != 116:
        raise SystemExit("FI 2021 rank 50 is not the first-name top")
    if girls_check(girl_years, 2023, "Aino") != 264 or boys_check(boy_years, 2023, "Eino") != 376:
        raise SystemExit("FI 2023 is not the first-name top")
    if girls_check(girl_years, 2025, "Olivia") != 262 or boys_check(boy_years, 2025, "Eino") != 375:
        raise SystemExit("FI 2025 is not the first-name top")
    if girls_check(girl_years, 2025, "Viivi") != 78 or boys_check(boy_years, 2025, "Jooa") != 95:
        raise SystemExit("FI 2025 rank 50 is not the first-name top")
    if sum(window[2021].values()) != 17901 or sum(window[2024].values()) != 14877 or sum(window[2025].values()) != 15446:
        raise SystemExit(
            f"FI sums are {sum(window[2021].values())}, {sum(window[2024].values())}, {sum(window[2025].values())}"
        )
    # The all-given-names block puts Maria and Olavi first because a second
    # given name is counted. Those columns are not the first-name top.
    if girl_years[2021].get("Maria") == 1294 or boy_years[2021].get("Olavi") == 1318:
        raise SystemExit("FI 2021 used the all-given-names columns")
    bar = common_bar(sum(window[2021].values()))
    origin_of: dict[str, str] = {}
    lookup = {name: "foreign" for name in origin_of}
    cat_of = classify(folded_year, lookup, 2021, bar, "FI", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "FI", window, girls, boys, cat_of, 2021, 2025,
        {
            "OLIVIA": "traditional",
            "EINO": "traditional",
            "LEO": "traditional",
            "AURORA": "traditional",
            "HUGO": "traditional",
            "JASPER": "traditional",
            "LEON": "modern",
            "ALVA": "modern",
            "LUUKAS": "modern",
            "STELLA": "modern",
        },
        14_000, 20_000, origin_of,
    )
    print("FI unmatched pins checked")
    print_snapshot("FI", rows, (2021, 2023, 2025))
    return with_sex(
        {
            "iso2": "FI",
            "name": "Finland",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 50",
            "confidence_note": "Official population register, Digital and Population Data Services Agency. The file is the top 50 of first given names of Finnish-speaking children, not every birth. The categories are a reading of the spellings, not an agency classification.",
            "grain_note": "Annual top 50 of first given names of Finnish-speaking children, girls and boys, 2021–2025. The Swedish-speaking list and the other-language list are not added. All given names, including a second given name, are not used.",
            "vintage_note": bar_sentence(bar, 2021) + " The denominator is that Finnish-speaking first-name top 50, not every birth. A name already in the 2021 top stays traditional. A later arrival is modern. This top has no foreign list.",
            "denominator": "Published counts in the agency’s top 50 of first given names of Finnish-speaking children, both sexes. The neighbouring columns count every given name, including a second given name, and are not added. The Swedish-speaking top and the other-language top are separate lists and are not added. A name outside this top is absent, not set to zero. A city is not added. The stock of names among living citizens is not a birth series.",
            "sources": [
                {
                    "label": "Digital and Population Data Services Agency, 50 most common first names of Finnish-speaking children, 2021–2025",
                    "url": FI_PAGE,
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the agency’s national top 50 of first given names of Finnish-speaking children, girls and boys, from 2021 to 2025. The workbook also publishes the same top for Swedish-speaking children and for children of another language, and a block of all given names in which a second given name is counted. Those lists are not added. A city table is not added. The 2020 release is three PDFs in the same split and is not on the chart. The open file of names among living citizens is not a birth series.",
                "The denominator is the published Finnish-speaking first-name top 50. A name that never reaches that list is absent, not set to zero. The total of all births is not the denominator. In 2021 the published top is 17,901 children. In 2025 it is 15,446.",
                f"The bands are ruleset v1. A name given to at least {bar} children in 2021 is traditional. Olivia, Eino, and Leo are. Aurora, Hugo, and Jasper already clear that bar, so they stay traditional. A name that joins the top later is modern. Leon, Alva, and Luukas are modern. This top has no foreign list.",
                "Girls and boys use the same categories. The commonness test is run on both sexes together. The two sexes do not share a spelling in this file. Spellings are not merged.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


CZ_DIR = RAW / "czechia"
CZ_PAGE = (
    "https://csu.gov.cz/produkty/"
    "viktorie-byla-vubec-poprve-nejoblibenejsi-jakub-prvenstvi-obhajil-tesne"
)
# The product page is HTML. The national top 100 for 2025 is this workbook.
# The kraj workbook on the same page is not read. 2022–2024 are ranks only.
CZ_FILE = (
    "https://csu.gov.cz/docs/107508/0a6170f4-bc53-7d35-afe2-3d5fcd0acb47/"
    "data_detska_jmena_top_100_cesko_2025.xlsx?version=1.0"
)
CZ_YEAR = 2025


def ensure_czechia() -> None:
    CZ_DIR.mkdir(parents=True, exist_ok=True)
    dest = CZ_DIR / f"{CZ_YEAR}.xlsx"
    if dest.exists() and dest.stat().st_size > 8000 and dest.read_bytes().startswith(b"PK"):
        return
    body = read_https(CZ_FILE, 60, {"User-Agent": BROWSER})
    if not body.startswith(b"PK"):
        raise SystemExit("CZ 2025 is not the workbook")
    dest.write_bytes(body)


def parse_czechia(path: Path, year: int) -> tuple[dict[str, int], dict[str, int]]:
    import openpyxl

    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    if wb.sheetnames != ["Chlapci", "Dívky"]:
        names = wb.sheetnames
        wb.close()
        raise SystemExit(f"CZ {year} sheets are {names}, not the national boys and girls")
    parsed: dict[str, dict[str, int]] = {}
    for sheet in ("Chlapci", "Dívky"):
        rows = [list(row) for row in wb[sheet].iter_rows(values_only=True)]
        header = tuple(_hungary_text(cell) for cell in (rows[0][:3] if rows else ()))
        if header != ("Jméno", "Počet", "Pořadí"):
            wb.close()
            raise SystemExit(f"CZ {year} {sheet} header is {header}, not a count table")
        counts: dict[str, int] = {}
        for row in rows[1:]:
            if not row or all(cell is None or _hungary_text(cell) == "" for cell in row[:3]):
                continue
            raw_name = _hungary_text(row[0])
            count = _hungary_count(row[1] if len(row) > 1 else None)
            rank = row[2] if len(row) > 2 else None
            if not raw_name or count is None or count < 1 or rank is None or _hungary_text(rank) == "":
                wb.close()
                raise SystemExit(f"CZ {year} {sheet} row {row[:3]!r} is not a count")
            name = show_name(raw_name)
            if name in counts:
                wb.close()
                raise SystemExit(f"CZ {year} {sheet} repeats {name}")
            counts[name] = count
        parsed[sheet] = counts
    wb.close()
    boys, girls = parsed["Chlapci"], parsed["Dívky"]
    if len(boys) != 101 or len(girls) != 100:
        raise SystemExit(f"CZ {year} is {len(boys)}+{len(girls)}, not the published top")
    if boys.get("Jakub") != 1320 or boys.get("Matyáš") != 1302 or boys.get("Jan") != 1010:
        raise SystemExit("CZ 2025 boys are not the national top")
    if boys.get("Oliver") != 788 or boys.get("Kristian") != 50 or boys.get("Timotej") != 50:
        raise SystemExit("CZ 2025 boys cutoff is not the national top")
    if girls.get("Viktorie") != 1193 or girls.get("Eliška") != 1125 or girls.get("Sofie") != 1003:
        raise SystemExit("CZ 2025 girls are not the national top")
    if girls.get("Ema") != 694 or girls.get("Emma") != 485 or girls.get("Sofia") != 221:
        raise SystemExit("CZ 2025 keeps Ema, Emma, Sofie, and Sofia as published")
    if boys.get("Nezjištěno") != 104 or girls.get("Nezjištěno") != 90:
        raise SystemExit("CZ 2025 Nezjištěno is not the published unknown row")
    if sum(boys.values()) != 31378 or sum(girls.values()) != 26230:
        raise SystemExit(f"CZ sums are {sum(boys.values())} and {sum(girls.values())}")
    shared = set(boys) & set(girls)
    if shared != {"Nezjištěno"}:
        raise SystemExit(f"CZ {year} shares a spelling across the sexes: {sorted(shared)[:5]}")
    return girls, boys


def build_czechia() -> dict:
    ensure_czechia()
    girl_rows, boy_rows = parse_czechia(CZ_DIR / f"{CZ_YEAR}.xlsx", CZ_YEAR)
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    for name, count in girl_rows.items():
        window[CZ_YEAR][name] += count
        girls[CZ_YEAR][name] += count
        folded_year[fold(name)][CZ_YEAR] += count
    for name, count in boy_rows.items():
        window[CZ_YEAR][name] += count
        boys[CZ_YEAR][name] += count
        folded_year[fold(name)][CZ_YEAR] += count
    if fold("Nezjištěno") != "NEZJISTENO":
        raise SystemExit("CZ unknown row did not fold")
    bar = common_bar(sum(window[CZ_YEAR].values()))
    if bar != 40:
        raise SystemExit(f"CZ bar is {bar}, not the floor of 40")
    origin_of: dict[str, str] = {}
    lookup = {"NEZJISTENO": "unclassified"}
    cat_of = classify(folded_year, lookup, CZ_YEAR, bar, "CZ", origin_of)
    rows, girl_series, boy_series = finish_register(
        "CZ", window, girls, boys, cat_of, CZ_YEAR, CZ_YEAR,
        {
            "JAKUB": "traditional",
            "MATYAS": "traditional",
            "VIKTORIE": "traditional",
            "ELISKA": "traditional",
            "SOFIE": "traditional",
            "SOFIA": "traditional",
            "ANNA": "traditional",
            "OLIVER": "traditional",
            "EMA": "traditional",
            "EMMA": "traditional",
            "NEZJISTENO": "unclassified",
        },
        55_000, 60_000, origin_of,
    )
    print("CZ unmatched pins checked")
    print_snapshot("CZ", rows, (CZ_YEAR,))
    return with_sex(
        {
            "iso2": "CZ",
            "name": "Czech Republic",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 100",
            "confidence_note": "Official statistical office, Czech Statistical Office. The file is the national top 100 of children born in 2025, not every birth. The categories are a reading of the spellings, not an office classification.",
            "grain_note": "Annual national top 100 of children born in 2025, girls and boys. A tie at the last place is kept. The 2022–2024 workbooks are ranks without a count and are not on the chart.",
            "vintage_note": bar_sentence(bar, CZ_YEAR) + " The denominator is that national top 100, not every birth. The file is one year, so a published name stays traditional. Oliver clears the bar. Ema and Emma stay separate, and Sofie and Sofia stay separate. The row Nezjištěno is not a given name and stays unclassified. This top has no foreign list.",
            "denominator": "Published counts in the office’s national top 100 for children born in Czechia in 2025, both sexes. A tie at the cutoff is kept. A name outside this top is absent, not set to zero. The row Nezjištěno is the not-ascertained bucket and is not a given name. A kraj is not added. The 2022–2024 national workbooks print ranks and no counts, so those years are not on the chart. A chart of earlier generations counts people still living and is not a birth series.",
            "sources": [
                {
                    "label": "Czech Statistical Office, 100 most frequent children’s names in Czechia, 2025",
                    "url": CZ_PAGE,
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the Czech Statistical Office’s national top 100 of children born in Czechia in 2025, girls and boys, from the basic population register. The workbook of the 20 most frequent names by kraj is not added. The 2022, 2023, and 2024 national workbooks on the same press series print a rank and a name, and no count. A rank is not turned into a weight, so those years are not on the chart. Charts of names by generation before that count people born in Czechia who were still living, and that stock is not a birth series.",
                "The denominator is the published top 100. A name that never reaches the list is absent, not set to zero. The total of all births is not the denominator. A tie at the last place is kept, so the boys’ sheet has 101 rows and the girls’ sheet has 100. In 2025 the published top is 57,608 children.",
                f"The bands are ruleset v1. A name given to at least {bar} children in 2025 is traditional. Jakub, Viktorie, Eliška, Sofie, and Anna are. Every published name clears that floor. Oliver clears it, so he stays traditional. The file has no later year, so nothing in it is modern. Ema and Emma stay separate spellings. Sofie and Sofia stay separate. This top has no foreign list.",
                "The row Nezjištěno is the office’s not-ascertained bucket, 104 boys and 90 girls. It is not a given name, so it stays unclassified.",
                "Girls and boys use the same categories. The commonness test is run on both sexes together. Apart from the unknown row, the two sexes do not share a spelling. Spellings are not merged.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_series,
        boy_series,
    )


HR_DIR = RAW / "croatia"
HR_PAGE = (
    "https://mpudt.gov.hr/istaknute-teme-11/statisticki-prikaz/"
    "statisticki-prikaz-kroz-godine-po-brojevima/30554"
)
# One full calendar year per file. Broj 5 (2016) is a top 10 and is not listed.
# Quarterly issues and the 2026 half-year (broj 39, through 30 June) are not listed.
# The county table in the same PDF is not read. The all-birth total above the
# name table is not the denominator.
HR_FILES = (
    (2017, "09", "https://mpudt.gov.hr/UserDocsImages/MURH-%20arhiva/Istaknute%20teme/Statisti%C4%8Dki%20prikaz%20%20Ministarstva%20uprave%20-%20broj%209.pdf"),
    (2018, "13", "https://mpudt.gov.hr/UserDocsImages/MURH-%20arhiva/Istaknute%20teme/Statisti%C4%8Dki%20prikaz%20%20Ministarstva%20uprave%20-%20broj%2013.pdf"),
    (2019, "17", "https://mpudt.gov.hr/UserDocsImages/MURH-%20arhiva/Istaknute%20teme/Statisti%C4%8Dki%20prikaz%20ministarstva%20uprave%20broj%2017.pdf"),
    (2020, "20", "https://mpudt.gov.hr/UserDocsImages/dokumenti/Statisti%C4%8Dki%20prikaz/MPU_javna%20uprava%20vama%20na%20usluzi_statisticki%20prikaz%2020%20.pdf"),
    (2021, "23", "https://mpudt.gov.hr/UserDocsImages/dokumenti/Statisti%C4%8Dki%20prikaz/Statisti%C4%8Dki%20prikaz%20Ministarstva%20pravosu%C4%91a%20i%20uprave%20-%20broj%2023..pdf"),
    (2022, "27", "https://mpudt.gov.hr/UserDocsImages/dokumenti/Statisti%C4%8Dki%20prikaz/Statisti%C4%8Dki%20prikaz%20broj%2027n_veljaca%202023%20(1).pdf"),
    (2023, "31", "https://mpudt.gov.hr/UserDocsImages/dokumenti/Statisti%C4%8Dki%20prikaz/statisticki%20prikaz%20broj%2031_o%C5%BEujak%202024.pdf"),
    (2024, "35", "https://mpudt.gov.hr/UserDocsImages/dokumenti/Statisti%C4%8Dki%20prikaz/statisticki%20prikaz%20broj%2035_o%C5%BEujak%202025n.pdf"),
    (2025, "38", "https://mpudt.gov.hr/UserDocsImages/dokumenti/Statisti%C4%8Dki%20prikaz/statisticki%20prikaz%20broj%2038_ozujak%202026.pdf"),
)
_HR_PAIR = re.compile(r"([A-ZČĆŽŠĐ][A-ZČĆŽŠĐa-zčćžšđ]*)\s+(\d{2,4})")
HR_SUMS = {
    2017: 25411,
    2018: 26883,
    2019: 22818,
    2020: 22344,
    2021: 22572,
    2022: 20794,
    2023: 19791,
    2024: 19334,
    2025: 19671,
}


def ensure_croatia() -> None:
    HR_DIR.mkdir(parents=True, exist_ok=True)
    for year, issue, url in HR_FILES:
        dest = HR_DIR / f"{issue}.pdf"
        if dest.exists() and dest.stat().st_size > 100_000 and dest.read_bytes().startswith(b"%PDF-"):
            continue
        body = read_https(url, 120, {"User-Agent": BROWSER})
        if not body.startswith(b"%PDF-"):
            raise SystemExit(f"HR {year} is not a PDF")
        dest.write_bytes(body)


def parse_croatia_year(path: Path, year: int) -> tuple[dict[str, int], dict[str, int]]:
    from pypdf import PdfReader

    reader = PdfReader(path)
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    start = text.rfind("Tablica 2.")
    if start < 0:
        raise SystemExit(f"HR {year} has no Tablica 2")
    chunk = text[start:]
    end = chunk.find("Izvor")
    if end < 0:
        raise SystemExit(f"HR {year} Tablica 2 has no source line")
    chunk = chunk[:end]
    if "Deset naj" in chunk:
        raise SystemExit(f"HR {year} is a top 10, not the annual top 50")
    if "50 naj" not in chunk or "31.12" not in chunk or str(year) not in chunk:
        raise SystemExit(f"HR {year} is not the full-year top 50")
    if "30.6" in chunk or "31.3" in chunk or "30.9" in chunk:
        raise SystemExit(f"HR {year} looks like a partial year")
    pairs = [
        (show_name(name), int(count))
        for name, count in _HR_PAIR.findall(chunk)
        if name.upper() != "BROJ"
    ]
    if len(pairs) != 100:
        raise SystemExit(f"HR {year} has {len(pairs)} name rows, not 100")
    boys: dict[str, int] = {}
    girls: dict[str, int] = {}
    for index, (name, count) in enumerate(pairs):
        target = boys if index % 2 == 0 else girls
        if name in target:
            raise SystemExit(f"HR {year} repeats {name}")
        if count < 40:
            raise SystemExit(f"HR {year} {name} is under the floor of 40")
        target[name] = count
    if len(boys) != 50 or len(girls) != 50:
        raise SystemExit(f"HR {year} is {len(boys)}+{len(girls)}, not 50 and 50")
    shared = set(boys) & set(girls)
    if shared:
        raise SystemExit(f"HR {year} shares a spelling across the sexes: {sorted(shared)[:5]}")
    return girls, boys


def parse_croatia() -> tuple[dict[int, dict[str, int]], dict[int, dict[str, int]]]:
    girls: dict[int, dict[str, int]] = {}
    boys: dict[int, dict[str, int]] = {}
    for year, issue, _url in HR_FILES:
        girls[year], boys[year] = parse_croatia_year(HR_DIR / f"{issue}.pdf", year)
        total = sum(girls[year].values()) + sum(boys[year].values())
        if total != HR_SUMS[year]:
            raise SystemExit(f"HR {year} sum is {total}, not {HR_SUMS[year]}")
    if boys[2017].get("Luka") != 961 or girls[2017].get("Mia") != 718:
        raise SystemExit("HR 2017 is not the ministry top")
    if boys[2018].get("Luka") != 1158 or girls[2018].get("Mia") != 791:
        raise SystemExit("HR 2018 is not the ministry top")
    if boys[2020].get("Luka") != 870 or boys[2021].get("Luka") != 867 or girls[2021].get("Mia") != 539:
        raise SystemExit("HR 2020 or 2021 is not the ministry top")
    if boys[2024].get("Luka") != 603 or girls[2024].get("Mia") != 377:
        raise SystemExit("HR 2024 is not the ministry top")
    if boys[2024].get("Jakov") != 468 or boys[2024].get("David") != 420:
        raise SystemExit("HR 2024 Jakov or David is not the ministry top")
    if boys[2025].get("Luka") != 622 or boys[2025].get("Jakov") != 514 or girls[2025].get("Nika") != 372:
        raise SystemExit("HR 2025 is not the ministry top")
    if girls[2025].get("Mia") != 355 or girls[2025].get("Ema") != 281:
        raise SystemExit("HR 2025 Mia or Ema is not the ministry top")
    if girls[2025].get("Sofia") != 166 or girls[2025].get("Sofija") != 127:
        raise SystemExit("HR 2025 keeps Sofia and Sofija as published")
    if boys[2025].get("Erik") != 72 or girls[2025].get("Bruna") != 94:
        raise SystemExit("HR 2025 cutoff is not the ministry top")
    liam = [boys[year].get("Liam") for year in range(2017, 2026)]
    if liam != [None, None, None, 95, 117, 145, 149, 125, 143]:
        raise SystemExit(f"HR Liam is {liam}")
    noa = [boys[year].get("Noa") for year in range(2017, 2026)]
    if noa != [347, 361, 331, 357, 337, 282, 279, 300, 339]:
        raise SystemExit(f"HR Noa is {noa}")
    if "Ema" not in girls[2017]:
        raise SystemExit("HR 2017 Ema is missing, so Ema would not stay traditional")
    for year in range(2017, 2026):
        if "Emma" in girls[year] or "Emma" in boys[year]:
            raise SystemExit(f"HR {year} prints Emma")
        if girls[year].get("Sofia") and girls[year].get("Sofija") and fold("Sofia") == fold("Sofija"):
            raise SystemExit("HR Sofia and Sofija folded together")
    folded: dict[str, str] = {}
    for sex_years in (girls, boys):
        for rows in sex_years.values():
            for name in rows:
                key = fold(name)
                previous = folded.get(key)
                if previous and previous != name:
                    raise SystemExit(f"HR fold collision {previous} / {name}")
                folded[key] = name
    return girls, boys


def build_croatia() -> dict:
    ensure_croatia()
    girl_years, boy_years = parse_croatia()
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    for year in range(2017, 2026):
        for name, count in girl_years[year].items():
            window[year][name] += count
            girls[year][name] += count
            folded_year[fold(name)][year] += count
        for name, count in boy_years[year].items():
            window[year][name] += count
            boys[year][name] += count
            folded_year[fold(name)][year] += count
    bar = common_bar(sum(window[2017].values()))
    if bar != 40:
        raise SystemExit(f"HR bar is {bar}, not the floor of 40")
    origin_of: dict[str, str] = {}
    cat_of = classify(folded_year, {}, 2017, bar, "HR", origin_of)
    bands: dict[str, int] = {}
    for cat in cat_of.values():
        bands[cat] = bands.get(cat, 0) + 1
    if bands != {"traditional": 100, "modern": 31} or origin_of:
        raise SystemExit(f"HR categories are {bands}, origins {origin_of}")
    rows, girl_rows, boy_rows = finish_register(
        "HR", window, girls, boys, cat_of, 2017, 2025,
        {
            "LUKA": "traditional",
            "MIA": "traditional",
            "DAVID": "traditional",
            "NOA": "traditional",
            "EMA": "traditional",
            "LIAM": "modern",
            "SOFIA": "modern",
            "SOFIJA": "modern",
            "OLIVER": "modern",
            "AURORA": "modern",
            "EMILI": "modern",
        },
        18_000, 28_000, origin_of,
    )
    by_period = {row["period"]: row for row in rows}
    if by_period["2017"]["traditional"] != 100.0 or by_period["2017"]["modern"] != 0.0:
        raise SystemExit(f"HR 2017 bands are not all traditional: {by_period['2017']}")
    if by_period["2021"]["traditional"] != 93.7 or by_period["2021"]["modern"] != 6.3:
        raise SystemExit(f"HR 2021 bands drifted: {by_period['2021']['traditional']} {by_period['2021']['modern']}")
    if (
        by_period["2025"]["births"] != 19671
        or by_period["2025"]["traditional"] != 88.5
        or by_period["2025"]["modern"] != 11.5
        or by_period["2025"]["foreign"] != 0.0
        or by_period["2025"]["unclassified"] != 0.0
    ):
        raise SystemExit(
            "HR 2025 bands drifted: "
            f"{by_period['2025']['births']} {by_period['2025']['traditional']} {by_period['2025']['modern']}"
        )
    print("HR unmatched pins checked")
    print_snapshot("HR", rows, (2017, 2021, 2025))
    return with_sex(
        {
            "iso2": "HR",
            "name": "Croatia",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 50",
            "confidence_note": "Official civil register, Ministry of Justice, Public Administration and Digital Transformation. The file is the national top 50 for each sex, not every birth. The categories are a reading of the spellings, not a ministry classification.",
            "grain_note": "Annual national top 50, girls and boys, 2017–2025. The 2016 issue is a top 10 and is left out. A quarterly issue and the 2026 half-year are not used. A county is not added.",
            "vintage_note": bar_sentence(bar, 2017) + " The denominator is that national top 50, not every birth. A name already in the 2017 top stays traditional. A later arrival is modern. Liam, Sofia, Sofija, Oliver, Aurora, and Emili are modern. Noa is already in the 2017 top, so Noa stays traditional. Sofia and Sofija stay separate. Ema is in the top. Emma is not. This top 50 has no foreign list.",
            "denominator": "Published counts in the ministry’s national top 50, both sexes. A name outside the top 50 is absent, not set to zero. The count of all births printed above the name table is not the denominator. The 2016 issue is a top 10 and is not used. A quarterly issue is not used, and the 2026 issue that stops on 30 June is not used. Counties are not added.",
            "sources": [
                {
                    "label": "Ministry of Justice, Public Administration and Digital Transformation, 50 most frequent names of newborns, 2017–2025",
                    "url": HR_PAGE,
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the ministry’s annual national top 50 of names given to newborns, girls and boys, from 2017 to 2025. The source is the birth register, Matica rođenih. The 2016 issue prints only the ten most frequent names and is left out. A quarterly issue is not used, and the 2026 issue that stops on 30 June is left out. A county is not added.",
                "The denominator is the published top 50. A name that never reaches that list is absent, not set to zero. The total of all births is not the denominator. In 2017 the published top is 25,411 children. In 2025 it is 19,671.",
                f"The bands are ruleset v1. A name given to at least {bar} children in 2017 is traditional. Luka, Mia, David, Noa, and Ema are. Every published name clears that floor, so a name that joins the top later is modern. Liam, Sofia, Sofija, Oliver, Aurora, and Emili are modern. Noa is already in the 2017 top, so Noa stays traditional.",
                "The published top 50 does not contain a spelling the foreign list would keep. Liam, Sofia, and Oliver stay modern. They are not moved to foreign.",
                "Girls and boys use the same categories. The commonness test is run on both sexes together. The two sexes do not share a spelling in this file. Spellings are not merged: Sofia and Sofija stay as the file prints them. Ema is in the top. Emma is not.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


PT_DIR = RAW / "portugal"
PT_SUMS = {
    2017: 47330,
    2018: 46279,
    2019: 45173,
    2020: 43012,
    2021: 39878,
    2022: 40529,
    2023: 39251,
}


def ensure_portugal() -> None:
    """Keep the reprinted IRN top 20. The office file itself did not download."""
    PT_DIR.mkdir(parents=True, exist_ok=True)
    for year in range(2017, 2024):
        dest = PT_DIR / f"{year}.html"
        marker = f"Top names Portugal {year}".encode()
        if (
            dest.exists()
            and dest.stat().st_size > 50_000
            and marker in dest.read_bytes()
            and b"Source: IRN" in dest.read_bytes()
            and b"Girl names" in dest.read_bytes()
        ):
            continue
        url = f"https://namiiz.com/top/portugal/{year}"
        print(f"downloading {dest.name}")
        body = read_marked(url, 60, marker)
        if b"Source: IRN" not in body or b"Girl names" not in body:
            raise SystemExit(f"PT {year} is not the reprinted top 20")
        dest.write_bytes(body)


def parse_portugal_year(html: str, year: int) -> tuple[dict[str, int], dict[str, int]]:
    parsed: dict[str, dict[str, int]] = {}
    for sex, sid in (("girls", "tp-f"), ("boys", "tp-m")):
        start = html.find(f'id="{sid}"')
        if start < 0:
            raise SystemExit(f"PT {year} has no {sid} list")
        end = html.find('id="tp-', start + 5)
        chunk = html[start:end if end > 0 else None]
        pairs = re.findall(
            r'class="tp-name">([^<]+)</span>\s*<span class="tp-births">([0-9,]+)</span>',
            chunk,
        )
        if len(pairs) != 20:
            raise SystemExit(f"PT {year} {sex} has {len(pairs)} names, not 20")
        counts: dict[str, int] = {}
        for raw_name, raw_count in pairs:
            name = show_name(raw_name)
            count = int(raw_count.replace(",", ""))
            if count <= 0 or not name or name in counts:
                raise SystemExit(f"PT {year} bad row {raw_name} {raw_count}")
            counts[name] = count
        parsed[sex] = counts
    if set(parsed["girls"]) & set(parsed["boys"]):
        raise SystemExit(f"PT {year} shares a spelling across sexes")
    total = sum(parsed["girls"].values()) + sum(parsed["boys"].values())
    if total != PT_SUMS[year]:
        raise SystemExit(f"PT {year} sums to {total}, not {PT_SUMS[year]}")
    return parsed["girls"], parsed["boys"]


def build_portugal() -> dict:
    ensure_portugal()
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    for year in range(2017, 2024):
        html = (PT_DIR / f"{year}.html").read_text(encoding="utf-8")
        girl_year, boy_year = parse_portugal_year(html, year)
        for name, count in girl_year.items():
            window[year][name] += count
            girls[year][name] += count
            folded_year[fold(name)][year] += count
        for name, count in boy_year.items():
            window[year][name] += count
            boys[year][name] += count
            folded_year[fold(name)][year] += count
    if girls[2023]["Maria"] != 5299 or boys[2023]["Francisco"] != 1533:
        raise SystemExit("PT 2023 leaders drifted")
    if boys[2017]["Santiago"] != 1933 or boys[2017]["Afonso"] != 1504:
        raise SystemExit("PT 2017 pins drifted")
    if boys[2022]["Francisco"] != 1826 or girls[2023]["Matilde"] != 1145:
        raise SystemExit("PT Matilde or Francisco pin drifted")
    bar = common_bar(sum(window[2017].values()))
    if bar != 40:
        raise SystemExit(f"PT bar is {bar}, not the floor of 40")
    origin_of: dict[str, str] = {}
    cat_of = classify(folded_year, {}, 2017, bar, "PT", origin_of)
    bands: dict[str, int] = {}
    for cat in cat_of.values():
        bands[cat] = bands.get(cat, 0) + 1
    if bands != {"traditional": 40, "modern": 10} or origin_of:
        raise SystemExit(f"PT categories are {bands}, origins {origin_of}")
    rows, girl_rows, boy_rows = finish_register(
        "PT", window, girls, boys, cat_of, 2017, 2023,
        {
            "MARIA": "traditional",
            "FRANCISCO": "traditional",
            "SANTIAGO": "traditional",
            "AFONSO": "traditional",
            "LEONOR": "traditional",
            "MATILDE": "traditional",
            "ALICE": "traditional",
            "AURORA": "modern",
            "OLIVIA": "modern",
            "VICENTE": "modern",
            "MATEUS": "modern",
        },
        35_000, 50_000, origin_of,
    )
    by_period = {row["period"]: row for row in rows}
    if by_period["2017"]["births"] != 47330 or by_period["2017"]["traditional"] != 100.0:
        raise SystemExit(f"PT 2017 drifted: {by_period['2017']['births']} {by_period['2017']['traditional']}")
    if by_period["2020"]["traditional"] != 94.2 or by_period["2020"]["modern"] != 5.8:
        raise SystemExit(f"PT 2020 bands drifted: {by_period['2020']['traditional']} {by_period['2020']['modern']}")
    if (
        by_period["2023"]["births"] != 39251
        or by_period["2023"]["traditional"] != 88.9
        or by_period["2023"]["modern"] != 11.1
        or by_period["2023"]["foreign"] != 0.0
        or by_period["2023"]["unclassified"] != 0.0
    ):
        raise SystemExit(f"PT 2023 drifted: {by_period['2023']}")
    print("PT unmatched pins checked")
    print_snapshot("PT", rows, (2017, 2020, 2023))
    return with_sex(
        {
            "iso2": "PT",
            "name": "Portugal",
            "granularity": "year",
            "confidence": "C",
            "coverage": "top 20",
            "confidence_note": "Grade C. The IRN workbook did not download from this machine. These counts are the national top 20, girls and boys, as reprinted from that file for 2017–2023. Two reprints agree, and the 2023 leaders match the full-year figures carried by the press. This is not the office file, and it is not every birth. The categories are a reading of the spellings, not an IRN classification.",
            "grain_note": "Annual national top 20, girls and boys, 2017–2023. The office file did not download. A press list that stops in November is left out.",
            "vintage_note": bar_sentence(bar, 2017) + " The denominator is that national top 20, not every birth. A name already in the 2017 top stays traditional. Aurora, Olívia, Vicente, and Mateus join later and stay modern. Maria and Francisco are already in the 2017 top.",
            "denominator": "Published counts in the IRN national top 20, both sexes, taken from a reprint because the workbook did not download. A name outside the top 20 is absent, not set to zero. A list that stops in November is not a year. Districts are not added.",
            "sources": [
                {
                    "label": "Namiiz, reprint of the IRN top 20, 2017–2023",
                    "url": "https://namiiz.com/top/portugal/2023",
                },
                {
                    "label": "Antroponimia.pt, the same top 20, used as a check",
                    "url": "https://antroponimia.pt/guias/nomes-populares-portugal/",
                },
                {
                    "label": "dados.gov.pt, IRN top 20 of boys. The file did not download",
                    "url": "https://dados.gov.pt/pt/datasets/nomesmasculino-2/",
                },
                {
                    "label": "dados.gov.pt, IRN top 20 of girls. The file did not download",
                    "url": "https://dados.gov.pt/pt/datasets/nomesfeminino-2/",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the IRN national top 20 of given names registered in Portugal, girls and boys, for each full year from 2017 to 2023. The justice host did not answer from this machine, and the dados.gov.pt proxy returned 502. The series is the reprint of that top on namiiz.com. The same counts for Maria, Francisco, Santiago, Afonso, Leonor, Matilde, and Alice match the lines on antroponimia.pt. In 2023 Maria is 5,299 and Francisco is 1,533, which is the full-year table, not the November press.",
                "A press list that stops in November is not used. That window is a different count from the full-year top. 2024, 2025, and 2026 stay off. A district is not added. The number of all births is not the denominator.",
                "The denominator is the published top 20. A name outside that list is absent, not set to zero. In 2017 the published top is 47,330 children. In 2023 it is 39,251.",
                f"The bands are ruleset v1. A name given to at least {bar} children in 2017 is traditional. Every published name clears that floor. Maria, Francisco, Santiago, Afonso, Leonor, Matilde, and Alice are traditional. A name that joins the top later is modern. Aurora, Olívia, Vicente, and Mateus are modern. This top has no foreign name.",
                "Girls and boys use the same categories. The commonness test is run on both sexes together. The two sexes do not share a spelling in this top. Spellings are not merged.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


# National total column only. The brochure also prints a split by nationality.
# Those rows are not added: the total is already the national count.
LU_GIRLS = {
    2024: {"Emma": 43, "Olivia": 33, "Charlotte": 32, "Chloé": 26, "Mia": 26, "Eva": 23},
    2025: {"Sofia": 43, "Olivia": 40, "Emma": 36, "Mia": 33, "Alice": 27},
}
LU_BOYS = {
    2024: {"Noah": 61, "Gabriel": 50, "Matteo": 47, "Liam": 40, "Leo": 39},
    2025: {"Noah": 55, "Gabriel": 39, "Louis": 39, "Liam": 38, "Leo": 36, "Matteo": 35},
}

# Sexed top 10 on the 2025 Registers Iceland page, joined to that page's
# count list. The rest of the list has a count and no sex, so it stays off.
IS_GIRLS_2025 = {
    "Matthildur": 34, "Embla": 25, "Salka": 23, "Emma": 21, "Sóldís": 19,
    "Andrea": 18, "Viktoría": 18, "Hildur": 17, "Sóley": 17, "Emilía": 17,
}
IS_BOYS_2025 = {
    "Birnir": 33, "Matthías": 29, "Jökull": 26, "Emil": 26, "Aron": 24,
    "Ýmir": 23, "Óliver": 23, "Jón": 21, "Björn": 20, "Stefán": 20,
}


def _fill_sex(window, girls, boys, folded_year, year, girl_rows, boy_rows) -> None:
    shared = set(girl_rows) & set(boy_rows)
    if shared:
        raise SystemExit(f"a spelling is in both sexes: {sorted(shared)}")
    for name, count in girl_rows.items():
        window[year][name] += count
        girls[year][name] += count
        folded_year[fold(name)][year] += count
    for name, count in boy_rows.items():
        window[year][name] += count
        boys[year][name] += count
        folded_year[fold(name)][year] += count


def build_luxembourg() -> dict:
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    for year in (2024, 2025):
        _fill_sex(window, girls, boys, folded_year, year, LU_GIRLS[year], LU_BOYS[year])
    if girls[2024]["Emma"] != 43 or boys[2024]["Noah"] != 61:
        raise SystemExit("LU 2024 leaders drifted")
    if girls[2025]["Sofia"] != 43 or boys[2025]["Noah"] != 55 or boys[2025]["Louis"] != 39:
        raise SystemExit("LU 2025 leaders drifted")
    if sum(window[2024].values()) != 420 or sum(window[2025].values()) != 421:
        raise SystemExit("LU published top drifted")
    bar = common_bar(sum(window[2024].values()))
    if bar != 40:
        raise SystemExit(f"LU bar is {bar}, not the floor of 40")
    origin_of: dict[str, str] = {}
    cat_of = classify(folded_year, {}, 2024, bar, "LU", origin_of)
    if origin_of:
        raise SystemExit(f"LU origins {origin_of}")
    rows, girl_rows, boy_rows = finish_register(
        "LU", window, girls, boys, cat_of, 2024, 2025,
        {
            "EMMA": "traditional",
            "NOAH": "traditional",
            "GABRIEL": "traditional",
            "LIAM": "traditional",
            "LEO": "traditional",
            "OLIVIA": "modern",
            "SOFIA": "modern",
            "ALICE": "modern",
            "LOUIS": "modern",
        },
        400, 450, origin_of,
    )
    by_period = {row["period"]: row for row in rows}
    if by_period["2024"]["births"] != 420 or by_period["2024"]["traditional"] != 92.1 or by_period["2024"]["modern"] != 7.9:
        raise SystemExit(f"LU 2024 drifted: {by_period['2024']}")
    if (
        by_period["2025"]["births"] != 421
        or by_period["2025"]["traditional"] != 64.6
        or by_period["2025"]["modern"] != 35.4
        or by_period["2025"]["foreign"] != 0.0
    ):
        raise SystemExit(f"LU 2025 drifted: {by_period['2025']}")
    print("LU pins checked")
    print_snapshot("LU", rows, (2024, 2025))
    return with_sex(
        {
            "iso2": "LU",
            "name": "Luxembourg",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 5",
            "confidence_note": "Grade B. STATEC publishes the national top 5 of newborn names, with a count. A tie at the last place is kept. This is not every birth. The categories are a reading of the spellings, not a STATEC classification.",
            "grain_note": "Annual national top 5, girls and boys, 2024–2025. The total column is the national count. The split by nationality is not added.",
            "vintage_note": bar_sentence(bar, 2024) + " The denominator is that top, not every birth. Emma, Noah, Gabriel, and Liam clear the bar in 2024 and stay traditional. Olivia is already in the 2024 top, under the bar, and reaches 40 in 2025, so the bar counts her as modern. Sofia, Alice, and Louis join the published top in 2025.",
            "denominator": "Published counts in the STATEC national total column of the top 5, both sexes. A tie at the boundary is kept. A name outside that top is absent, not set to zero. The rows split by nationality are not added. The count of all births is not the denominator.",
            "sources": [
                {
                    "label": "STATEC, La démographie luxembourgeoise en chiffres, 2026 edition, births in 2025",
                    "url": "https://statistiques.public.lu/dam-assets/catalogue-publications/en-chiffres/2026/demographie-en-chiffres-2026-statec.pdf",
                },
                {
                    "label": "STATEC, La démographie luxembourgeoise en chiffres, 2025 edition, births in 2024",
                    "url": "https://statistiques.public.lu/dam-assets/catalogue-publications/en-chiffres/2025/population-chiffres-2025.pdf",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the STATEC national top of names given to newborns, girls and boys, for 2024 and 2025. The figure is the Total column. STATEC calls it a top 5. A tie at the boundary is kept, so 2024 has six girls’ names and 2025 has six boys’ names.",
                "The same table splits the top by nationality, Luxembourgish and foreign. Those rows are not added. The total is already the national count. Different spellings stay apart: Leo is the spelling in the total column, and STATEC says Leo and Léo are counted separately.",
                "The denominator is that published top, not the 6,459 births of 2024 or the 6,439 births of 2025. A name outside the top is absent, not set to zero. In 2024 the published top is 420 children. In 2025 it is 421.",
                f"The bands are ruleset v1. A name given to at least {bar} children in 2024 is traditional. Emma, Noah, Gabriel, Matteo, and Liam clear that bar. Olivia is in the 2024 top with 33 children, under the bar, and reaches 40 in 2025, so she is modern. Sofia, Alice, and Louis are outside the 2024 top and modern. This top has no foreign name.",
                "Girls and boys use the same categories. The commonness test is run on both sexes together. The two sexes do not share a spelling in this top.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


def build_iceland() -> dict:
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    _fill_sex(window, girls, boys, folded_year, 2025, IS_GIRLS_2025, IS_BOYS_2025)
    if girls[2025]["Matthildur"] != 34 or boys[2025]["Birnir"] != 33:
        raise SystemExit("IS 2025 leaders drifted")
    if boys[2025]["Matthías"] != 29 or girls[2025]["Embla"] != 25:
        raise SystemExit("IS 2025 second names drifted")
    if len(IS_GIRLS_2025) != 10 or len(IS_BOYS_2025) != 10 or sum(window[2025].values()) != 454:
        raise SystemExit("IS published top drifted")
    if "Heiðar" in window[2025]:
        raise SystemExit("IS included a name the sexed top does not list")
    bar = common_bar(sum(window[2025].values()))
    if bar != 40:
        raise SystemExit(f"IS bar is {bar}, not the floor of 40")
    origin_of: dict[str, str] = {}
    cat_of = classify(folded_year, {}, 2025, bar, "IS", origin_of)
    if origin_of or any(cat != "traditional" for cat in cat_of.values()):
        raise SystemExit(f"IS categories drifted: {cat_of} {origin_of}")
    rows, girl_rows, boy_rows = finish_register(
        "IS", window, girls, boys, cat_of, 2025, 2025,
        {
            "MATTHILDUR": "traditional",
            "BIRNIR": "traditional",
            "EMBLA": "traditional",
            "EMMA": "traditional",
            "OLIVER": "traditional",
        },
        400, 500, origin_of,
    )
    by_period = {row["period"]: row for row in rows}
    if (
        by_period["2025"]["births"] != 454
        or by_period["2025"]["traditional"] != 100.0
        or by_period["2025"]["modern"] != 0.0
        or by_period["2025"]["foreign"] != 0.0
    ):
        raise SystemExit(f"IS 2025 drifted: {by_period['2025']}")
    print("IS pins checked")
    print_snapshot("IS", rows, (2025,))
    return with_sex(
        {
            "iso2": "IS",
            "name": "Iceland",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 10",
            "confidence_note": "Grade B. Registers Iceland publishes the sexed top 10 and, on the same page, a count for every first name. The count list does not give the sex. This series is the sexed top 10, with those counts. It is not every birth. The categories are a reading of the spellings, not a Registers Iceland classification.",
            "grain_note": "Sexed top 10 of first given names, girls and boys, 2025. Counts are from the same official page. Names that page does not sex stay off.",
            "vintage_note": bar_sentence(bar, 2025) + " Every name in this top is under 40, so the bar does not move them. Each one is already in 2025, and the reading keeps it in the local stock. The denominator is this top 10, not every birth.",
            "denominator": "Published counts of the sexed top 10, both sexes, taken from the count list on the same Registers Iceland page. A name outside that top is absent, not set to zero. The longer list has counts and no sex, and it is not used. The stock of living people is not a birth series. 4,439 records and 4,227 children who received a first name are not the denominator.",
            "sources": [
                {
                    "label": "Registers Iceland, most popular first names of children born in 2025",
                    "url": "https://www.skra.is/gogn/thjodskrargattin/vinsaelustu-nofnin/vinsaelustu-nofnin-2025/",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the Registers Iceland top 10 of first given names for girls and for boys born in 2025. The rank table gives the sex. The count list on the same page gives the number. Matthildur is 34 and Birnir is 33. Matthías is 29 and Embla is 25.",
                "The same page lists every first name with a count and does not give the sex. A sex is not guessed for those rows, so they stay off. Heiðar has 20 children, the same count as Björn and Stefán, and is not in the sexed top, so Heiðar stays off. The stock of names among living people is not used. A second given name is not added.",
                "The denominator is this published top, not the 4,439 records and not the 4,227 children who received a first name. A name outside the top 10 is absent, not set to zero. In 2025 the published top is 454 children.",
                f"The bands are ruleset v1. The bar is {bar}. Every name in this top is under it. One year is the baseline, the reading keeps each spelling in the local stock, and the foreign share is 0. Matthildur, Birnir, Embla, and Emma are traditional.",
                "Girls and boys use the same categories. The commonness test is run on both sexes together. The two sexes do not share a spelling in this top. Spellings are not merged.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


# NSI infographic for 2025, national newborn top 10. The 2015 column on the
# same sheet is those 2025 names looked up in 2015: several 2015 top-10
# ranks are missing, so 2015 is not a year. The living-stock page is not used.
BG_GIRLS_2025 = {
    "София": 472, "Мария": 460, "Виктория": 445, "Рая": 429, "Никол": 380,
    "Дария": 277, "Габриела": 276, "Елена": 269, "Александра": 268, "Михаела": 262,
}
BG_BOYS_2025 = {
    "Александър": 666, "Георги": 662, "Калоян": 577, "Мартин": 576, "Теодор": 506,
    "Даниел": 500, "Никола": 491, "Димитър": 468, "Борис": 435, "Самуил": 428,
}

# Evidența Populației national top 10 for 2025, as printed by ProTV and
# reprinted with the same counts. A compound stays one name. The sentence
# "over 4,000 girls named Maria" adds the compounds and is not the Maria row.
RO_GIRLS_2025 = {
    "Eva-Maria": 815, "Sofia-Maria": 718, "Maria": 654, "Anastasia-Maria": 546,
    "Selena-Maria": 377, "Anastasia": 376, "Ilinca-Maria": 336, "Sofia": 333,
    "Antonia-Maria": 332, "Iris-Maria": 313,
}
RO_BOYS_2025 = {
    "Matei": 627, "David": 492, "Andrei": 436, "David-Andrei": 382, "Luca": 368,
    "Alexandru": 338, "Filip": 288, "Tudor": 275, "Dominic-Andrei": 259, "Ștefan": 256,
}


def build_bulgaria() -> dict:
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    _fill_sex(window, girls, boys, folded_year, 2025, BG_GIRLS_2025, BG_BOYS_2025)
    if girls[2025]["София"] != 472 or boys[2025]["Александър"] != 666:
        raise SystemExit("BG 2025 leaders drifted")
    if boys[2025]["Георги"] != 662 or girls[2025]["Виктория"] != 445 or girls[2025]["Мария"] != 460:
        raise SystemExit("BG 2025 second names drifted")
    if len(BG_GIRLS_2025) != 10 or len(BG_BOYS_2025) != 10:
        raise SystemExit("BG top is not 10 and 10")
    if sum(girls[2025].values()) != 3538 or sum(boys[2025].values()) != 5309:
        raise SystemExit("BG sex sums drifted")
    if sum(window[2025].values()) != 8847:
        raise SystemExit("BG published top drifted")
    bar = common_bar(sum(window[2025].values()))
    if bar != 40:
        raise SystemExit(f"BG bar is {bar}, not the floor of 40")
    origin_of: dict[str, str] = {}
    cat_of = classify(folded_year, {}, 2025, bar, "BG", origin_of)
    if origin_of or any(cat != "traditional" for cat in cat_of.values()):
        raise SystemExit(f"BG categories drifted: {cat_of} {origin_of}")
    rows, girl_rows, boy_rows = finish_register(
        "BG", window, girls, boys, cat_of, 2025, 2025,
        {
            "СОФИЯ": "traditional",
            "АЛЕКСАНДЪР": "traditional",
            "ГЕОРГИ": "traditional",
            "ВИКТОРИЯ": "traditional",
            "МАРИЯ": "traditional",
        },
        8_000, 10_000, origin_of,
    )
    by_period = {row["period"]: row for row in rows}
    leaders = [item["name"] for item in by_period["2025"]["leaders"]["traditional"]]
    if leaders != ["Александър", "Георги", "Калоян"]:
        raise SystemExit(f"BG leaders drifted: {leaders}")
    if (
        by_period["2025"]["births"] != 8847
        or by_period["2025"]["traditional"] != 100.0
        or by_period["2025"]["modern"] != 0.0
        or by_period["2025"]["foreign"] != 0.0
        or by_period["2025"]["unclassified"] != 0.0
    ):
        raise SystemExit(f"BG 2025 drifted: {by_period['2025']}")
    print("BG pins checked")
    print_snapshot("BG", rows, (2025,))
    return with_sex(
        {
            "iso2": "BG",
            "name": "Bulgaria",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 10",
            "confidence_note": "Grade B. The National Statistical Institute publishes the national top 10 of newborn names for 2025, with a count. This is not every birth. The categories are a reading of the spellings, not an NSI classification.",
            "grain_note": "National top 10 of newborn names, girls and boys, 2025. The 2015 column on the same sheet is not a 2015 top 10.",
            "vintage_note": bar_sentence(bar, 2025) + " Every name in this top clears the bar, and 2025 is the only year, so each one is traditional. The denominator is this top 10, not every birth.",
            "denominator": "Published counts of the NSI national top 10 for children born in 2025, both sexes. A name outside that top is absent, not set to zero. The 2015 column looks up the 2025 names and leaves other 2015 ranks out, so it is not a year. The stock of living people, and the name-day totals, are not a birth series.",
            "sources": [
                {
                    "label": "NSI, names in Bulgaria in 2025, infographic",
                    "url": "https://www.nsi.bg/file/33340/Имена-2025-Инфографика.pdf",
                },
                {
                    "label": "NSI, names in Bulgaria in 2025",
                    "url": "https://www.nsi.bg/news/imenata-v-balgariya-prez-2025-godina-9373",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the NSI national top 10 of names given to girls and to boys born in 2025. The infographic prints София 472 and Александър 666. Георги is 662 and Виктория is 445. Мария is 460.",
                "The same sheet prints those 2025 names again for 2015. Елена is rank 11 in 2015 and Михаела is rank 13. On the boys’ side Никола is rank 7, so ranks 5 and 6 are not on the sheet, and Калоян, Борис, Теодор, and Самуил sit outside the 2015 top 10. That column is not the 2015 top, so 2015 is not a year here. The 2024 office page gives Георги 782 and Виктория 538 and does not print the rest of that top, so 2024 stays off.",
                "A later page of the same file counts people alive at the end of 2025, and another counts name days. Those are a living stock. They are not births. The count of all live births is not the denominator. A name outside the 2025 top 10 is absent, not set to zero. In 2025 the published top is 8,847 children.",
                f"The bands are ruleset v1. The bar is {bar}. Every name in this top clears it. One year is the baseline, so София, Александър, Георги, Виктория, and Мария are traditional. The spellings stay in Cyrillic, as NSI printed them. This top has no foreign name.",
                "Girls and boys use the same categories. The commonness test is run on both sexes together. The two sexes do not share a spelling in this top.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


def build_romania() -> dict:
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    _fill_sex(window, girls, boys, folded_year, 2025, RO_GIRLS_2025, RO_BOYS_2025)
    if girls[2025]["Eva-Maria"] != 815 or girls[2025]["Maria"] != 654 or boys[2025]["Matei"] != 627:
        raise SystemExit("RO 2025 leaders drifted")
    if girls[2025]["Sofia"] != 333 or boys[2025]["David"] != 492 or boys[2025]["Ștefan"] != 256:
        raise SystemExit("RO 2025 second names drifted")
    if "Eva" in window[2025] or girls[2025]["Maria"] == 4000:
        raise SystemExit("RO split a compound or used the combined Maria sentence")
    if len(RO_GIRLS_2025) != 10 or len(RO_BOYS_2025) != 10:
        raise SystemExit("RO top is not 10 and 10")
    if sum(girls[2025].values()) != 4800 or sum(boys[2025].values()) != 3721:
        raise SystemExit("RO sex sums drifted")
    if sum(window[2025].values()) != 8521:
        raise SystemExit("RO published top drifted")
    bar = common_bar(sum(window[2025].values()))
    if bar != 40:
        raise SystemExit(f"RO bar is {bar}, not the floor of 40")
    origin_of: dict[str, str] = {}
    cat_of = classify(folded_year, {}, 2025, bar, "RO", origin_of)
    if origin_of or any(cat != "traditional" for cat in cat_of.values()):
        raise SystemExit(f"RO categories drifted: {cat_of} {origin_of}")
    rows, girl_rows, boy_rows = finish_register(
        "RO", window, girls, boys, cat_of, 2025, 2025,
        {
            "EVA-MARIA": "traditional",
            "MARIA": "traditional",
            "MATEI": "traditional",
            "SOFIA": "traditional",
            fold("Ștefan"): "traditional",
        },
        8_000, 9_000, origin_of,
    )
    by_period = {row["period"]: row for row in rows}
    leaders = [item["name"] for item in by_period["2025"]["leaders"]["traditional"]]
    if leaders != ["Eva-Maria", "Sofia-Maria", "Maria"]:
        raise SystemExit(f"RO leaders drifted: {leaders}")
    if (
        by_period["2025"]["births"] != 8521
        or by_period["2025"]["traditional"] != 100.0
        or by_period["2025"]["modern"] != 0.0
        or by_period["2025"]["foreign"] != 0.0
        or by_period["2025"]["unclassified"] != 0.0
    ):
        raise SystemExit(f"RO 2025 drifted: {by_period['2025']}")
    print("RO pins checked")
    print_snapshot("RO", rows, (2025,))
    return with_sex(
        {
            "iso2": "RO",
            "name": "Romania",
            "granularity": "year",
            "confidence": "C",
            "coverage": "top 10",
            "confidence_note": "Grade C. The population directorate’s 2025 top 10 was not on the office site from here. The counts are the list printed by ProTV and reprinted with the same figures. This is not every birth. The categories are a reading of the spellings, not an official classification.",
            "grain_note": "National top 10 of newborn names, girls and boys, 2025, collected from the press reprint of the population register. A compound name stays one row.",
            "vintage_note": bar_sentence(bar, 2025) + " Every name in this top clears the bar, and 2025 is the only year, so each one is traditional. The denominator is this top 10, not every birth.",
            "denominator": "Published counts of the reprinted national top 10 for children born in 2025, both sexes. A compound is one name: Eva-Maria is not Maria. A name outside that top is absent, not set to zero. A county list is not added. The count of all live births is not the denominator.",
            "sources": [
                {
                    "label": "ProTV, top names for babies in Romania, 2025, citing Evidența Populației",
                    "url": "https://stirileprotv.ro/divers/topul-numelor-pentru-bebelusi-in-romania-maria-si-matei-domina-clasamentul.html",
                },
                {
                    "label": "Copilul.ro, the same 2025 top with the same counts",
                    "url": "https://www.copilul.ro/stiri-copii/despre-copii/topul-numelor-pentru-copii-in-romania-parintii-aleg-masiv-un-singur-prenume-a39324.html",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the national top 10 of names given to girls and to boys born in 2025, as the population register’s list was printed by ProTV on 2 February 2026. Eva-Maria is 815, Maria alone is 654, and Matei is 627. David is 492, not the prose “almost 500”. Andrei is 436, not “over 430”.",
                "The same counts are reprinted by Copilul.ro and by Părinți și Pitici. A hyphenated name stays one row. Eva-Maria, Sofia-Maria, and Maria are three names. The sentence that more than 4,000 girls were named Maria adds those compounds together. It is not the Maria row, and it is not used. ProTV puts spaces around two hyphens. The other reprints do not. The series uses the hyphen with no spaces.",
                "The office file itself was not on this machine. This is a collected list, grade C. A Brașov list is one county and is not added. The count of all live births is not the denominator. A name outside the top 10 is absent, not set to zero. In 2025 the published top is 8,521 children.",
                f"The bands are ruleset v1. The bar is {bar}. Every name in this top clears it. One year is the baseline, so Eva-Maria, Maria, Matei, and Sofia are traditional. Sofia-Maria and Sofia stay separate. This top has no foreign name.",
                "Girls and boys use the same categories. The commonness test is run on both sexes together. The two sexes do not share a spelling in this top.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


def portal_name(name: str) -> str:
    """The portal prints capitals and no accent. Each word keeps a capital."""
    words = []
    for word in name.strip().split():
        parts = []
        for part in word.split("-"):
            if not part:
                parts.append(part)
                continue
            parts.append(part[:1].upper() + part[1:].lower())
        words.append("-".join(parts))
    return " ".join(words)


def load_brazil_year(year: int) -> list[dict]:
    dest = RAW / "brazil" / f"{year}.json"
    if not (dest.exists() and dest.stat().st_size > 200 and dest.read_bytes()[:1] == b"{"):
        url = (
            "https://transparencia.registrocivil.org.br/api/record/all-name"
            f"?start_date={year}-01-01&end_date={year}-12-31&translate=1"
        )
        print(f"downloading Brazil {year}")
        body = read_https(url, 60, {"User-Agent": BROWSER, "Accept": "application/json"})
        if not body.startswith(b"{"):
            raise SystemExit(f"BR {year} is not the portal JSON")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(body)
    payload = json.loads(dest.read_text(encoding="utf-8"))
    rows = payload.get("data")
    if not isinstance(rows, list) or len(rows) != 50:
        raise SystemExit(f"BR {year} is not a top 50")
    return rows


# Read before the 2020 bar. Not Portuguese, and not the shared European stock.
# Arthur, Alice, Theo, Aurora, Miguel, and Helena stay off this list.
BR_FOREIGN = {
    "RAVI": "Hindi",
    "NOAH": "Hebrew",
    "LEVI": "Hebrew",
    "ISAAC": "Hebrew",
    "ANTHONY": "English",
    "LIZ": "English",
    "GAEL": "Breton",
    "JADE": "French",
    "MATTEO": "Italian",
    "ANTONELLA": "Italian",
    "ISIS": "Greek",
    "MELISSA": "Greek",
    "MAITE": "Basque",
    "BENICIO": "Spanish",
}


def build_brazil() -> dict:
    """National top 50 from the civil-registry portal, one reading, 2015–2025.

    2015–2019 print fewer children in the same top 50. They stay on the chart.
    The vintage bar stays on 2020. Years before 2015 are not a usable top.
    2026 is not a closed year. The portal does not publish sex. Girls and boys
    are read from the spelling. All stays this top. A state is not added.
    """
    window = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    pinned = {
        2015: ("Maria Eduarda", 15359, 276258),
        2018: ("Enzo Gabriel", 18156, 417444),
        2019: ("Enzo Gabriel", 16672, 319047),
        2020: ("Miguel", 31786, 660256),
        2024: ("Helena", 25419, 608434),
        2025: ("Helena", 30387, 623428),
    }
    for year in range(2015, 2026):
        seen = set()
        for row in load_brazil_year(year):
            try:
                count = int(row["total"])
            except (KeyError, TypeError, ValueError):
                raise SystemExit(f"BR {year} row has no count: {row!r}")
            shown = portal_name(str(row.get("name") or ""))
            if count <= 0 or not shown:
                raise SystemExit(f"BR {year} dropped a row: {row!r}")
            if shown in seen:
                raise SystemExit(f"BR {year} repeats {shown}")
            seen.add(shown)
            window[year][shown] = count
            folded_year[fold(shown)][year] += count
        if len(window[year]) != 50:
            raise SystemExit(f"BR {year} kept {len(window[year])} names")
        if "Maria" in window[year] and "Maria Cecilia" in window[year]:
            raise SystemExit("BR split Maria Cecilia")
        total = sum(window[year].values())
        leader = max(window[year], key=lambda name: (window[year][name], name))
        expect = pinned.get(year)
        if expect and (leader != expect[0] or window[year][leader] != expect[1] or total != expect[2]):
            raise SystemExit(f"BR {year} drifted: {leader} {window[year][leader]} sum {total}")
        low, high = (250_000, 450_000) if year < 2020 else (550_000, 750_000)
        if not low <= total <= high:
            raise SystemExit(f"BR {year} published top {total} is outside {low}–{high}")
    if window[2020]["Helena"] != 25483 or window[2021]["Ravi"] != 11471 or window[2025]["Ravi"] != 23423:
        raise SystemExit("BR spellings drifted")
    if window[2025]["Miguel"] != 23201 or window[2025]["Maria Cecilia"] != 18265:
        raise SystemExit("BR 2025 Miguel or Maria Cecilia drifted")
    if window[2015]["Maria Júlia"] != 2495 or any(ord(ch) > 127 for name in window[2019] for ch in name):
        raise SystemExit("BR accents drifted")
    bar = common_bar(sum(window[2020].values()))
    girls, boys, slack = split_by_name(window, "BR")
    if any(slack.values()):
        raise SystemExit(f"BR sex split left names out: {slack}")
    if girls[2025].get("Helena") != 30387 or boys[2025].get("Miguel") != 23201:
        raise SystemExit("BR sex split drifted")
    if girls[2025].get("Miguel") or boys[2025].get("Helena"):
        raise SystemExit("BR put Helena or Miguel on the wrong sex")
    # The list wins before the bar. These spellings are not Portuguese and not
    # the shared European stock. Helena, Miguel, Arthur, Alice, Theo, and Aurora
    # stay where the bar puts them.
    origin_of = dict(BR_FOREIGN)
    lookup = {name: "foreign" for name in origin_of}
    cat_of = classify(folded_year, lookup, 2020, bar, "BR", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "BR", window, girls, boys, cat_of, 2015, 2025,
        {
            "HELENA": "traditional",
            "MIGUEL": "traditional",
            "MARIA CECILIA": "traditional",
            "ARTHUR": "traditional",
            "ALICE": "traditional",
            "THEO": "traditional",
            "AURORA": "modern",
            "GAEL": "foreign",
            "RAVI": "foreign",
            "NOAH": "foreign",
            "LEVI": "foreign",
            "MAITE": "foreign",
            "BENICIO": "foreign",
            "JADE": "foreign",
        },
        250_000, 750_000, origin_of, slack,
    )
    by_period = {row["period"]: row for row in rows}
    if (
        round(by_period["2025"]["traditional"], 1) != 60.0
        or round(by_period["2025"]["modern"], 1) != 10.8
        or round(by_period["2025"]["foreign"], 1) != 29.2
        or by_period["2025"]["unclassified"] != 0.0
    ):
        raise SystemExit(f"BR 2025 bands drifted: {by_period['2025']}")
    if (
        round(by_period["2020"]["traditional"], 1) != 91.8
        or by_period["2020"]["modern"] != 0.0
        or round(by_period["2020"]["foreign"], 1) != 8.2
    ):
        raise SystemExit(f"BR 2020 bands drifted: {by_period['2020']}")
    if by_period["2015"]["foreign"] != 0.0 or round(by_period["2015"]["traditional"], 1) != 94.4:
        raise SystemExit(f"BR 2015 bands drifted: {by_period['2015']}")
    print("BR pins checked")
    print_snapshot("BR", rows, (2015, 2019, 2020, 2025))
    return with_sex(
        {
            "iso2": "BR",
            "name": "Brazil",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 50",
            "continent": "south-america",
            "confidence_note": "Grade B. The national top 50 is the civil-registry portal’s own file, read on 23 December 2026. It is not every birth. The portal does not publish sex. Girls and boys on this page are read from the spelling. The categories are a reading of the spellings, not an Arpen classification.",
            "grain_note": "National top 50 of names registered in each year, 2015 to 2025, from one reading of the portal. 2015 to 2019 are a smaller pool. Years before 2015 are not a usable top. 2026 is not closed.",
            "vintage_note": bar_sentence(bar, 2020) + " Helena, Miguel, Arthur, Alice, and Maria Cecilia are already in the 2020 top, so they are traditional. Theo is in that top and stays traditional. Aurora joins later and is modern. A short foreign list is read before the bar: Gael is Breton, Maite is Basque, Ravi is Hindi, Noah, Levi, and Isaac are Hebrew, Anthony and Liz are English, Jade is French, Matteo and Antonella are Italian, Isis and Melissa are Greek, and Benicio is Spanish. The denominator is this top 50, not every birth.",
            "denominator": "Published counts of the national top 50, both sexes together, for registrations dated in that calendar year. Maria Cecilia is one name. Accents stay as printed through 2018 and are dropped in 2019. A name outside that top is absent, not set to zero. A state is not added. The count of all births is not the denominator. 2026 is left out because the year is not closed.",
            "sources": [
                {
                    "label": "Portal da Transparência do Registro Civil, national top 50, read 23 December 2026",
                    "url": "https://transparencia.registrocivil.org.br/inicio",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the national top 50 from the Portal da Transparência do Registro Civil, Arpen-Brasil. Each year is the same query: 1 January to 31 December, every region, accent distinction left as the portal returns it. From 2015 to 2018 the portal keeps accents. From 2019 it prints none. Maria Cecilia is one name.",
                "The file is the reading of 23 December 2026. A registration filed late can still change an earlier year, so this is one snapshot, not a mix with the 22 December 2025 press top 10. In that snapshot Helena is 25,483 in 2020 and 30,387 in 2025. Ravi is 23,423 in 2025 and is not in the 2020 top.",
                "2015 to 2019 are the same national top 50 and stay on the chart. In this reading the published top is 276,258 children in 2015 and 319,047 in 2019, then 660,256 in 2020. The portal keeps accents through 2018 and drops them in 2019. João and Joao fold to one category and stay separate spellings. Years before 2015 return a top whose counts are not this list, so they stay out. 2026 is not a closed year and is left out. A state is not added. The count of all births is not the denominator. A name outside the top 50 is absent, not set to zero.",
                f"The bands are ruleset v1. The bar is {bar}, scaled to the 2020 published top. Every name in that top clears it. Helena, Miguel, Arthur, Alice, Theo, and Maria Cecilia stay in the local stock. Aurora is absent in 2020 and clears the bar later, so Aurora is modern. The foreign list is read first: Gael, Maite, Benicio, Isaac, and Antonella are already in the 2020 top and stay foreign. Ravi, Noah, Levi, Anthony, Liz, Isis, Matteo, Melissa, and Jade are foreign too.",
                "The portal does not publish sex. Girls and boys are read from the spelling: Maria or Ana as the first name is a girl, Joao or Pedro as the first name is a boy, a name ending in A is a girl, and a name ending in O is a boy. Helena is a girl and Miguel is a boy. All stays the published top of both together. The commonness test is run on that top, not on one sex.",
            ],
            "categories": CATS,
            "sex_from_name": True,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


JP_EARLY_PDFS = {
    2011: "https://www.meijiyasuda.co.jp/profile/news/release/2011/pdf/20111209_1.pdf",
    2012: "https://www.meijiyasuda.co.jp/profile/news/release/2012/pdf/20121203_1.pdf",
    2013: "https://www.meijiyasuda.co.jp/profile/news/release/2013/pdf/20131129_01.pdf",
    2014: "https://www.meijiyasuda.co.jp/profile/news/release/2014/pdf/20141201_02.pdf",
    2015: "https://www.meijiyasuda.co.jp/profile/news/release/2015/pdf/20151203_02.pdf",
    2016: "https://www.meijiyasuda.co.jp/profile/news/release/2016/pdf/20161128_01.pdf",
    2017: "https://www.meijiyasuda.co.jp/profile/news/release/2017/pdf/20171128_01.pdf",
    2018: "https://www.meijiyasuda.co.jp/profile/news/release/2018/pdf/20181127_01.pdf",
    2019: "https://www.meijiyasuda.co.jp/profile/news/release/2019/pdf/20191129_01.pdf",
}

JP_PDFS = {
    2020: "https://www.meijiyasuda.co.jp/profile/news/release/2020/pdf/20201126_01.pdf",
    2021: "https://www.meijiyasuda.co.jp/profile/news/release/2021/pdf/20211129_01.pdf",
    2022: "https://www.meijiyasuda.co.jp/profile/news/release/2022/pdf/20221205_01.pdf",
    2023: "https://www.meijiyasuda.co.jp/profile/news/release/2023/pdf/20231204_01.pdf",
    2024: "https://www.meijiyasuda.co.jp/profile/news/release/2024/pdf/20241213_01.pdf",
    2025: "https://www.meijiyasuda.co.jp/profile/news/release/2025/pdf/20251209_01.pdf",
}


def load_japan_pdf(year: int) -> Path:
    dest = RAW / "japan" / f"{year}.pdf"
    if dest.exists() and dest.stat().st_size > 50_000 and dest.read_bytes()[:4] == b"%PDF":
        return dest
    print(f"downloading Japan {year}")
    url = JP_PDFS.get(year) or JP_EARLY_PDFS[year]
    body = read_https(url, 120, {"User-Agent": "natale-sample/0.1"})
    if not body.startswith(b"%PDF"):
        raise SystemExit(f"JP {year} is not the Meiji PDF")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(body)
    return dest


def _jp_tokens(line: str) -> list[tuple[int, str]]:
    out = []
    cur = ""
    start = None
    for index, ch in enumerate(line):
        if ch == " ":
            if cur:
                out.append((start, cur))
                cur = ""
                start = None
        else:
            if start is None:
                start = index
            cur += ch
    if cur:
        out.append((start, cur))
    return out


def _jp_collapse(text: str) -> str:
    return re.sub(
        r"(?<=[\u3040-\u30ff\u4e00-\u9fff\u3005])\s+(?=[\u3040-\u30ff\u4e00-\u9fff\u3005])",
        "",
        text,
    )


def _jp_clean(name: str) -> str:
    name = re.sub(r"[0-9.%※①②③④⑤\s]+", "", name)
    return name.replace("〃", "").replace("（", "").replace("）", "").replace("(", "").replace(")", "")


_JP_EARLY = False
_JP_ENTRY = re.compile(
    r"第\s*(\d+)\s*位\s*〃?\s*([^\d〃第]+?)\s*(\d+)\s*人|〃\s*([^\d〃第（(]+?)\s*〃"
)


def _jp_parse_blob(text: str, last: int | None) -> tuple[list[tuple[str, int]], int | None]:
    text = _jp_collapse(text)
    text = re.sub(r"（[^）]*）", "", text)
    text = re.sub(r"\([^)]*\)", "", text)
    found = []
    for match in _JP_ENTRY.finditer(text):
        if match.group(1):
            name = _jp_clean(match.group(2))
            count = int(match.group(3))
            if name and "第" not in name and "位" not in name:
                found.append((name, count))
                last = count
        else:
            name = _jp_clean(match.group(4) or "")
            if name and last and "第" not in name and "位" not in name:
                found.append((name, last))
    if not found:
        # Some 2016 layout lines print every token twice, so the rank regex
        # sees 葵葵 and never a single spelling.
        name_match = None
        for match in re.finditer(r"([\u3040-\u30ff\u4e00-\u9fff\u3005]{1,6})\1", text):
            if match.group(1) not in {"第", "位"}:
                name_match = match
                break
        count_match = re.search(r"(\d{2,3})人", text[name_match.end():]) if name_match else None
        if name_match and count_match:
            found.append((name_match.group(1), int(count_match.group(1))))
            last = found[-1][1]
    return found, last


def _jp_name_ditto_cut(toks: list[tuple[int, str]]) -> int | None:
    """A ditto that starts the right-hand name, not a count repeated on the left."""
    for index, (x, token) in enumerate(toks):
        if x < 320 or "〃" not in token:
            continue
        nxt = ""
        for later in range(index + 1, len(toks)):
            nxt = toks[later][1]
            if nxt:
                break
        if nxt and re.match(r"[\u3040-\u30ff\u4e00-\u9fff\u3005]", nxt):
            return x
    return None


def _jp_split_line(line: str) -> list[tuple[str, str]]:
    toks = _jp_tokens(line)
    if not toks:
        return []
    blob = "".join(token for _, token in toks)
    rank_x = [x for x, token in toks if token == "第"]
    if len(rank_x) >= 2:
        cut = rank_x[1]
        return [
            ("L", "".join(token for x, token in toks if x < cut)),
            ("R", "".join(token for x, token in toks if x >= cut)),
        ]
    name_cut = _jp_name_ditto_cut(toks) if _JP_EARLY else None
    left_rank = any(x < 200 and token == "第" for x, token in toks)
    if name_cut and left_rank:
        return [
            ("L", "".join(token for x, token in toks if x < name_cut)),
            ("R", "".join(token for x, token in toks if x >= name_cut)),
        ]
    right_ditto = min((x for x, token in toks if x >= 450 and "〃" in token), default=None)
    left_rank = any(x < 200 and token == "第" for x, token in toks)
    if right_ditto and left_rank:
        return [
            ("L", "".join(token for x, token in toks if x < right_ditto)),
            ("R", "".join(token for x, token in toks if x >= right_ditto)),
        ]
    right_rank = min((x for x in rank_x if x >= 450), default=None)
    left_ditto = any(x < 200 and "〃" in token for x, token in toks)
    if right_rank and left_ditto:
        return [
            ("L", "".join(token for x, token in toks if x < right_rank)),
            ("R", "".join(token for x, token in toks if x >= right_rank)),
        ]
    if "〃" in blob and not rank_x and "(第" not in blob and "（第" not in blob:
        collapsed = _jp_collapse(blob)
        marks = list(re.finditer(r"〃([^〃]+)〃〃", collapsed))
        if len(marks) >= 2:
            return [("L", marks[0].group(0)), ("R", "".join(mark.group(0) for mark in marks[1:]))]
        if len(marks) == 1:
            return [("L", marks[0].group(0))]
        return []
    if rank_x or (_JP_EARLY and "第" in blob) or "〃" in blob:
        return [("L", blob)]
    return []


def _jp_table_start(reader, sex: str) -> int:
    key = "男の子" if sex == "b" else "女の子"
    for index, page in enumerate(reader.pages):
        if index < 10:
            continue
        text = page.extract_text() or ""
        if "ベスト１００" in text and key in text and re.search(r"第\s*1\s*位", text):
            return index
    raise SystemExit(f"JP best 100 for {key} was not in the PDF")


def parse_japan_sex(path: Path, sex: str) -> dict[str, int]:
    from pypdf import PdfReader

    global _JP_EARLY
    _JP_EARLY = int(path.stem) < 2020
    reader = PdfReader(str(path))
    boys_at = _jp_table_start(reader, "b")
    girls_at = _jp_table_start(reader, "g")
    indexes = list(range(boys_at, girls_at)) if sex == "b" else [girls_at, girls_at + 1]
    last = {"L": None, "R": None}
    found: dict[str, int] = {}
    for index in indexes:
        text = reader.pages[index].extract_text(extraction_mode="layout") or ""
        for line in text.splitlines():
            for side, blob in _jp_split_line(line):
                rows, last[side] = _jp_parse_blob(blob, last[side])
                for name, count in rows:
                    if not re.fullmatch(r"[\u3040-\u30ff\u4e00-\u9fff\u3005]{1,8}", name):
                        raise SystemExit(f"JP {path.name} {sex} name is not a spelling: {name!r}")
                    if count < 3:
                        continue
                    if name in found:
                        if found[name] != count:
                            raise SystemExit(
                                f"JP {path.name} {sex} {name} is {count} and {found[name]}"
                            )
                        continue
                    found[name] = count
    if not 90 <= len(found) <= 160:
        raise SystemExit(f"JP {path.name} {sex} has {len(found)} spellings")
    return found


def japan_survey(path: Path) -> tuple[int, int]:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    trans = str.maketrans("０１２３４５６７８９，", "0123456789,")
    early_b = early_g = title_b = title_g = None
    for page in reader.pages:
        norm = (page.extract_text() or "").translate(trans)
        if early_b is None or early_g is None:
            boys = re.search(r"男の子\s*（\s*調査数\s*[：:]?\s*([0-9,]+)\s*人", norm)
            girls = re.search(r"女\s*の\s*子\s*（\s*調査数\s*[：:]?\s*([0-9,]+)\s*人", norm)
            if boys and early_b is None:
                early_b = int(boys.group(1).replace(",", ""))
            if girls and early_g is None:
                early_g = int(girls.group(1).replace(",", ""))
        if "ベスト１００" not in norm and "ベスト100" not in norm:
            continue
        boys = re.search(r"男の子）\s*（\s*調査数\s*[：:]?\s*([0-9,]+)\s*人", norm)
        girls = re.search(r"女の子）\s*（\s*調査数\s*[：:]?\s*([0-9,]+)\s*人", norm)
        if boys and title_b is None:
            title_b = int(boys.group(1).replace(",", ""))
        if girls and title_g is None:
            title_g = int(girls.group(1).replace(",", ""))
    boys_n = title_b if title_b is not None else early_b
    girls_n = title_g if title_g is not None else early_g
    if title_b is not None and early_b is not None and title_b != early_b:
        raise SystemExit(f"JP {path.name} boys survey is {title_b} and {early_b}")
    if title_g is not None and early_g is not None and title_g != early_g:
        raise SystemExit(f"JP {path.name} girls survey is {title_g} and {early_g}")
    if boys_n and girls_n:
        return boys_n, girls_n
    raise SystemExit(f"JP survey size missing in {path.name}")


def build_japan() -> dict:
    """Kanji spellings from Meiji Yasuda’s own best 100, 2011–2025.

    The reading table is a different list and is not added. 2010 cannot be
    read, so 2006–2009 are not joined across that hole. The vintage bar stays
    on 2020. 2026 on the website is the year still being surveyed, so it stays off.
    """
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    surveys = {}
    for year in range(2011, 2026):
        path = load_japan_pdf(year)
        boy_rows = parse_japan_sex(path, "b")
        girl_rows = parse_japan_sex(path, "g")
        surveys[year] = japan_survey(path)
        for name, count in boy_rows.items():
            boys[year][name] += count
            window[year][name] += count
            folded_year[fold(name)][year] += count
        for name, count in girl_rows.items():
            girls[year][name] += count
            window[year][name] += count
            folded_year[fold(name)][year] += count
        if sum(boy_rows.values()) + sum(girl_rows.values()) != sum(window[year].values()):
            raise SystemExit(f"JP {year} sexes do not add up")
    if surveys[2025] != (6312, 6193) or surveys[2021] != (8637, 8501):
        raise SystemExit(f"JP survey sizes drifted: {surveys}")
    if surveys[2024] != (7308, 7017) or surveys[2023] != (6957, 6951) or surveys[2022] != (8952, 8561):
        raise SystemExit(f"JP survey sizes drifted: {surveys}")
    if surveys[2020] != (9172, 8825):
        raise SystemExit(f"JP 2020 survey size drifted: {surveys[2020]}")
    if boys[2025]["湊"] != 38 or boys[2025]["伊織"] != 28 or boys[2025]["結翔"] != 28:
        raise SystemExit("JP 2025 boys drifted")
    if girls[2025]["翠"] != 41 or girls[2025]["陽葵"] != 33 or girls[2025]["紬"] != 28:
        raise SystemExit("JP 2025 girls drifted")
    if boys[2024]["陽翔"] != 40 or girls[2024]["紬"] != 39:
        raise SystemExit("JP 2024 leaders drifted")
    if boys[2020]["蒼"] != 48 or girls[2020]["陽葵"] != 47 or boys[2021]["蓮"] != 46:
        raise SystemExit("JP early leaders drifted")
    if surveys[2011] != (3648, 3503) or surveys[2016] != (8947, 8509) or surveys[2019] != (8455, 8407):
        raise SystemExit(f"JP early survey sizes drifted: {surveys[2011]} {surveys[2016]} {surveys[2019]}")
    if boys[2011]["大翔"] != 24 or boys[2011]["蓮"] != 24 or boys[2011]["レン"] != 6:
        raise SystemExit("JP 2011 boys drifted")
    if girls[2011]["陽菜"] != 19 or girls[2011]["結愛"] != 19:
        raise SystemExit("JP 2011 girls drifted")
    if boys[2012]["蓮"] != 20 or girls[2012]["結衣"] != 22:
        raise SystemExit("JP 2012 leaders drifted")
    if boys[2016]["大翔"] != 54 or girls[2016]["葵"] != 62:
        raise SystemExit("JP 2016 leaders drifted")
    if boys[2019]["蓮"] != 62 or girls[2019]["凛"] != 67:
        raise SystemExit("JP 2019 leaders drifted")
    if girls[2025].get("陽葵") != 33 or boys[2025].get("陽葵") != 6:
        raise SystemExit("JP 陽葵 is not kept in both sexes")
    if boys[2020]["湊"] != 35 or "翠" in window[2020]:
        raise SystemExit("JP 湊 or 翠 baseline drifted")
    bar = common_bar(sum(window[2020].values()))
    if bar != 40:
        raise SystemExit(f"JP bar is {bar}, not the floor of 40")
    origin_of: dict[str, str] = {}
    cat_of = classify(folded_year, {}, 2020, bar, "JP", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "JP", window, girls, boys, cat_of, 2011, 2025,
        {
            "蒼": "traditional",
            "陽葵": "traditional",
            "蓮": "traditional",
            "湊": "traditional",
            "陽翔": "traditional",
            "紬": "modern",
            "翠": "modern",
        },
        1_500, 4_500, origin_of,
    )
    by_period = {row["period"]: row for row in rows}
    if by_period["2025"]["foreign"] != 0.0 or by_period["2020"]["foreign"] != 0.0:
        raise SystemExit(f"JP foreign drifted: {by_period['2020']} {by_period['2025']}")
    if by_period["2025"]["births"] != 1304 + 1355:
        raise SystemExit(f"JP 2025 published top drifted: {by_period['2025']['births']}")
    print("JP pins checked", surveys)
    print_snapshot("JP", rows, (2011, 2016, 2020, 2025))
    return with_sex(
        {
            "iso2": "JP",
            "name": "Japan",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 100",
            "continent": "asia",
            "confidence_note": "Grade B. Meiji Yasuda prints the kanji best 100 of its own customers, with a headcount, for each survey year. It is not the civil registry and not every birth. The categories are a reading of the spellings, not a Meiji classification.",
            "grain_note": "Kanji spellings, best 100 of boys and of girls, survey years 2011 to 2025. A reading in kana is not this list. 2010 cannot be read, so earlier surveys stay off. 2026 on the website is still being surveyed and is left out.",
            "vintage_note": bar_sentence(bar, 2020) + " 蒼, 陽葵, 蓮, and 陽翔 clear that floor in 2020. 湊 is already in the 2020 list and stays under the floor, so 湊 stays traditional. 紬 clears the floor in 2021, and 翠 joins after 2020, so both are modern. The denominator is this best 100, not every birth.",
            "denominator": "Published headcounts of the kanji best 100, girls and boys, among policies on the books in September and surveyed that November. A tie at the boundary is kept. A reading is not added to a spelling. A name outside that list is absent, not set to zero. A prefecture is not added. The count of all births is not the denominator.",
            "sources": [
                {
                    "label": "Meiji Yasuda, name survey for children born in 2025, 9 December 2025",
                    "url": JP_PDFS[2025],
                },
                {
                    "label": "Meiji Yasuda, the same survey for 2011 to 2024",
                    "url": "https://www.meijiyasuda.co.jp/profile/news/release/",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are table 1 and table 2 of Meiji Yasuda’s own PDF, the kanji best 100 for boys and for girls. The reading tables in the same PDF are a different list. They are not added, and a reading is not used in place of the spelling.",
                "Each survey is the insurer’s policies on the books in September, counted in November, for children born that year. In 2025 that is 6,312 boys and 6,193 girls. In 2021 it is 8,637 boys and 8,501 girls. Those survey sizes are not the denominator. The denominator is the published best 100.",
                "2011 to 2025 are the closed survey years in hand. The 2010 PDF does not yield the names, so 2006 to 2009 are not joined across that hole. The 2026 list on the website is the year still being surveyed, and it is left out. A prefecture is not added. There is no national office file of given names behind this list. A name outside the best 100 is absent, not set to zero.",
                f"The bands are ruleset v1. The bar is {bar}. 蒼 is 48 in 2020, 陽葵 is 47, 蓮 is 47, and 陽翔 is 41, so they are traditional. 湊 is 35 in the 2020 list and never clears the floor, so 湊 stays traditional. 紬 is 34 in 2020 and 49 in 2021, so 紬 is modern. 翠 is not in the 2020 list, so 翠 is modern. Spellings stay as printed, including a hiragana spelling. 陽葵 is kept for boys and for girls when both lists print it.",
                "Girls and boys use the same categories. The commonness test is run on both sexes together. In 2025 the girls’ 翠 is 41 and the boys’ 翠 is 13, so the published top counts 翠 once for each sex.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


CL_DIR = RAW / "chile"
CL_CSV = CL_DIR / "names.csv"
CL_KEY = "4eb9b6d2-0449-4093-857e-56bfb1dd2fca"
CL_QUERY = "https://wabi-chile-central-a-primary-api.analysis.windows.net/public/reports/querydata?synchronous=true"
CL_TOTALS = {
    2018: 167_509,
    2019: 155_885,
    2020: 140_466,
    2021: 124_919,
    2022: 131_037,
    2023: 120_686,
    2024: 109_783,
    2025: 105_704,
}

KR_DIR = RAW / "korea"
KR_QUERY = "https://stfamily.scourt.go.kr/ds/report/query.do"
# Every sido code the court still publishes, including abolished offices.
# One national query passes them together. Summing each code's own top would double-count.
KR_SIDO = (
    "11", "12", "26", "27", "28", "30", "31", "36", "41", "43", "44", "47", "48",
    "50", "51", "52", "21", "22", "23", "24", "25", "29", "42", "45", "46",
)
KR_TOTALS = {
    2008: 74_726,
    2009: 75_990,
    2010: 81_456,
    2011: 83_729,
    2012: 86_530,
    2013: 81_445,
    2014: 87_229,
    2015: 87_074,
    2016: 78_094,
    2017: 69_234,
    2018: 66_340,
    2019: 61_993,
    2020: 57_831,
    2021: 58_241,
    2022: 57_334,
    2023: 52_213,
    2024: 53_215,
    2025: 58_985,
}


def decode_chile_names(payload: dict) -> list[tuple[int, str, str, int]]:
    """Power BI repeats a column by setting its bit in R. C holds the rest.

    A name is an index into the value dictionary, or the spelling itself
    once that dictionary is full. The four columns are name, sex, year, count.
    """
    ds = payload["results"][0]["result"]["data"]["dsr"]["DS"][0]
    rows_in = ds["PH"][0]["DM0"]
    dictionaries = ds["ValueDicts"]
    schema = rows_in[0].get("S") or []
    if len(schema) != 4:
        raise SystemExit("CL query does not have name, sex, year, and count")
    dict_for = {index: col["DN"] for index, col in enumerate(schema) if col.get("DN")}
    previous = None
    rows = []
    for item in rows_in:
        cells = list(item["C"])
        if "R" in item:
            mask = item["R"]
            values = []
            cursor = 0
            for column in range(4):
                if mask & (1 << column):
                    values.append(previous[column])
                else:
                    values.append(cells[cursor])
                    cursor += 1
            if cursor != len(cells):
                raise SystemExit(f"CL row does not match its repeat mask: {item}")
        else:
            values = cells
            if len(values) != 4:
                raise SystemExit(f"CL row is short: {item}")
        previous = values
        name, sex, year, count = values
        if isinstance(name, int):
            name = dictionaries[dict_for[0]][name]
        if isinstance(sex, int):
            sex = dictionaries[dict_for[1]][sex]
        if (
            not isinstance(name, str)
            or sex not in ("Femenino", "Masculino")
            or not isinstance(year, int)
            or not isinstance(count, int)
            or count <= 0
        ):
            raise SystemExit(f"CL row is not a counted name: {values}")
        rows.append((year, sex, name.strip(), count))
    return rows


def ensure_chile() -> None:
    if CL_CSV.exists() and CL_CSV.stat().st_size > 10_000:
        return
    print("downloading Chile names")
    query = {
        "version": "1.0.0",
        "queries": [{
            "Query": {
                "Commands": [{
                    "SemanticQueryDataShapeCommand": {
                        "Query": {
                            "Version": 2,
                            "From": [{"Name": "_", "Entity": "_Nombres mas Inscritos", "Type": 0}],
                            "Select": [
                                {"Column": {"Expression": {"SourceRef": {"Source": "_"}}, "Property": "Nombre"}, "Name": "Nombre"},
                                {"Column": {"Expression": {"SourceRef": {"Source": "_"}}, "Property": "Sexo"}, "Name": "Sexo"},
                                {"HierarchyLevel": {"Expression": {"Hierarchy": {"Expression": {"PropertyVariationSource": {"Expression": {"SourceRef": {"Source": "_"}}, "Name": "Variación", "Property": "Año"}}, "Hierarchy": "Jerarquía de fechas"}}, "Level": "Año"}, "Name": "Anio"},
                                {"Aggregation": {"Expression": {"Column": {"Expression": {"SourceRef": {"Source": "_"}}, "Property": "Cantidad"}}, "Function": 0}, "Name": "Cantidad"},
                            ],
                            "OrderBy": [{"Direction": 2, "Expression": {"Aggregation": {"Expression": {"Column": {"Expression": {"SourceRef": {"Source": "_"}}, "Property": "Cantidad"}}, "Function": 0}}}],
                        },
                        "Binding": {
                            "Primary": {"Groupings": [{"Projections": [0, 1, 2, 3]}]},
                            "DataReduction": {"DataVolume": 4, "Primary": {"Window": {"Count": 100000}}},
                            "Version": 1,
                        },
                        "ExecutionMetricsKind": 1,
                    }
                }]
            },
            "QueryId": "",
            "ApplicationContext": {
                "DatasetId": "209f77a0-c6b0-442e-94ab-52cdd52bc543",
                "Sources": [{"ReportId": "e2459ac2-4d02-43d3-9ff8-79538dffc33b", "VisualId": "5686043ed87b9ea17786"}],
            },
        }],
        "cancelQueries": [],
        "modelId": 16361,
    }
    body = read_https(CL_QUERY, 90, {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "ActivityId": "11111111-1111-4111-8111-111111111111",
        "RequestId": "44444444-4444-4444-8444-444444444444",
        "X-PowerBI-ResourceKey": CL_KEY,
        "User-Agent": BROWSER,
    }, json.dumps(query).encode())
    parsed = json.loads(body.decode("utf-8"))
    if not isinstance(parsed, dict) or "results" not in parsed:
        raise SystemExit("CL download is not the names table")
    decoded = decode_chile_names(parsed)
    CL_DIR.mkdir(parents=True, exist_ok=True)
    with CL_CSV.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["year", "sex", "name", "count"])
        for row in sorted(decoded):
            writer.writerow(row)


def load_chile() -> list[tuple[int, str, str, int]]:
    ensure_chile()
    rows = []
    for record in csv.DictReader(CL_CSV.read_text(encoding="utf-8").splitlines()):
        try:
            year = int(record["year"])
            count = int(record["count"])
        except (KeyError, TypeError, ValueError):
            raise SystemExit(f"CL row has no count: {record!r}")
        sex = record.get("sex") or ""
        name = (record.get("name") or "").strip()
        if sex not in ("Femenino", "Masculino") or not name or count <= 0:
            raise SystemExit(f"CL row is not a counted name: {record!r}")
        rows.append((year, sex, name, count))
    return rows


def build_chile() -> dict:
    """National top 100 of birth inscriptions, by sex, 2018–2025.

    The counts are inscriptions at the civil registry, not INE births.
    2026 is not in the names table. A region is not added.
    """
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    seen = set()
    for year, sex, name, count in load_chile():
        key = (year, sex, name)
        if key in seen:
            raise SystemExit(f"CL {year} {sex} repeats {name}")
        seen.add(key)
        if year == 2026:
            raise SystemExit("CL 2026 is open and is not stored")
        target = girls if sex == "Femenino" else boys
        target[year][name] += count
        window[year][name] += count
        folded_year[fold(name)][year] += count
    for year in range(2018, 2026):
        if len(girls[year]) != 100 or len(boys[year]) != 100:
            raise SystemExit(
                f"CL {year} kept {len(girls[year])} girls and {len(boys[year])} boys"
            )
        total = sum(window[year].values())
        if total != CL_TOTALS[year] or girls[year] and boys[year] and total != (
            sum(girls[year].values()) + sum(boys[year].values())
        ):
            raise SystemExit(f"CL {year} published top {total} drifted")
    if (
        girls[2018]["AGUSTINA"] != 3944
        or boys[2018]["MATEO"] != 4536
        or girls[2025]["EMMA"] != 2082
        or boys[2025]["MATEO"] != 2416
        or boys[2018]["LIAM"] != 652
        or boys[2025]["LIAM"] != 2120
        or boys[2019]["NOAH"] != 212
        or "NOAH" in {fold(name) for name in window[2018]}
    ):
        raise SystemExit("CL leaders drifted")
    if any(year < 2018 or year > 2025 for year in window):
        raise SystemExit(f"CL years drifted: {sorted(window)}")
    bar = common_bar(sum(window[2018].values()))
    if bar != 40:
        raise SystemExit(f"CL bar drifted to {bar}")
    origin_of: dict[str, str] = {}
    cat_of = classify(folded_year, {}, 2018, bar, "CL", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "CL", window, girls, boys, cat_of, 2018, 2025,
        {
            "MATEO": "traditional",
            "AGUSTINA": "traditional",
            "EMMA": "traditional",
            "LIAM": "traditional",
            "SOFIA": "traditional",
            "NOAH": "modern",
        },
        100_000, 180_000, origin_of,
    )
    by_period = {row["period"]: row for row in rows}
    if (
        by_period["2018"]["traditional"] != 100.0
        or by_period["2018"]["modern"] != 0.0
        or by_period["2018"]["foreign"] != 0.0
        or round(by_period["2025"]["traditional"], 1) != 91.2
        or round(by_period["2025"]["modern"], 1) != 8.8
        or by_period["2025"]["foreign"] != 0.0
        or by_period["2025"]["unclassified"] != 0.0
    ):
        raise SystemExit(f"CL bands drifted: {by_period['2018']} {by_period['2025']}")
    print("CL pins checked")
    print_snapshot("CL", rows, (2018, 2025))
    return with_sex(
        {
            "iso2": "CL",
            "name": "Chile",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 100",
            "continent": "south-america",
            "confidence_note": "Grade B. The national top 100 of each sex is the civil registry’s own file of birth inscriptions. It is not every birth, and it is not the INE birth count. The categories are a reading of the spellings, not a Registro Civil classification.",
            "grain_note": "National top 100 of names inscribed for each sex, 2018 to 2025. The dataset’s period note runs to March 2026, and 2026 is not in the names table.",
            "vintage_note": bar_sentence(bar, 2018) + " Mateo, Agustina, Emma, Sofía, and Liam are already in the 2018 top, so they are traditional. Noah joins in 2019 and is modern. Every published name clears the floor. The denominator is this top 100, not every inscription.",
            "denominator": "Published counts of the national top 100 of each sex, added together, for inscriptions dated in that calendar year. These are inscriptions, not INE births. A name outside that top is absent, not set to zero. A region is not added. 2026 is left out because the names table does not contain it.",
            "sources": [
                {
                    "label": "Registro Civil e Identificación, Catastro de nombres, top 100 by sex, 2018 to 2025",
                    "url": "https://datos.gob.cl/dataset/catastro-de-nombres",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the national table Nombres más inscritos in the Registro Civil open-data file. Each year keeps the 100 most inscribed names for girls and the 100 for boys. The figure is the inscription, not a birth counted by INE. A later correction can still change an earlier year.",
                "2018 to 2025 are the closed years in that table. The dataset describes the portal through March 2026, and the names table has no 2026 rows, so 2026 stays out. A region is not added. A name outside the top 100 is absent, not set to zero. Spellings stay in the capitals the table prints.",
                f"The bands are ruleset v1. The bar is {bar}, scaled to the 2018 published top. Every name in the file clears it. Mateo, Agustina, Emma, Sofía, and Liam are in the 2018 top, so they are traditional. Noah is absent in 2018 and clears the bar in 2019, so Noah is modern. No foreign list is added in front of the bar.",
                "Girls and boys use the same categories. The commonness test is run on both sexes together. A spelling that the table prints for both sexes is counted once for each sex.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


def korea_params(start: int, end: int, gender: str | None) -> dict:
    gender_value = ["_EMPTY_VALUE_"] if gender is None else [gender]
    return {
        "@MultiCandType": {"value": ["YY"], "type": "STRING", "defaultValue": ""},
        "@MultiCandStDt": {"value": [str(start)], "type": "STRING", "defaultValue": ""},
        "@MultiCandEdDt": {"value": [str(end)], "type": "STRING", "defaultValue": ""},
        "@SidoCd": {
            "value": list(KR_SIDO),
            "type": "STRING",
            "defaultValue": "[All]",
            "whereClause": "C.SIDO_CD",
        },
        "@CggCd": {
            "value": ["_EMPTY_VALUE_"],
            "type": "STRING",
            "defaultValue": "[All]",
            "whereClause": "D.CGG_CD",
        },
        "@UmdCd": {
            "value": ["_EMPTY_VALUE_"],
            "type": "STRING",
            "defaultValue": "[All]",
            "whereClause": "E.UMD_CD",
        },
        "@GenderCd": {
            "value": gender_value,
            "type": "STRING",
            "defaultValue": "[All]",
            "whereClause": "F.GENDER_CD",
        },
    }


def korea_fetch(start: int, end: int, gender: str | None) -> dict:
    form = urllib_korea_form(start, end, gender)
    body = read_https(KR_QUERY, 60, {
        "User-Agent": BROWSER,
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Referer": "https://stfamily.scourt.go.kr/ds/report/view.do",
        "X-Requested-With": "XMLHttpRequest",
        "Origin": "https://stfamily.scourt.go.kr",
    }, form)
    parsed = json.loads(body.decode("utf-8"))
    rows = parsed.get("data") if isinstance(parsed, dict) else None
    if not isinstance(rows, list) or not rows or "이름" not in rows[0] or "건수" not in rows[0]:
        raise SystemExit(f"KR {start} is not a name table")
    return parsed


def urllib_korea_form(start: int, end: int, gender: str | None) -> bytes:
    import urllib.parse

    fields = {
        "pid": "1811",
        "uid": "999999",
        "dsid": "1261",
        "dstype": "DS",
        "mapid": "7cbe6546-89a8-4378-b7d6-16f4bcd93d36",
        "sqlid": "1811-0",
        "params": json.dumps(korea_params(start, end, gender), ensure_ascii=False, separators=(",", ":")),
    }
    return urllib.parse.urlencode(fields).encode()


def ensure_korea() -> None:
    KR_DIR.mkdir(parents=True, exist_ok=True)
    missing = []
    for year in range(2008, 2026):
        for label, gender in (("boys", "1"), ("girls", "2")):
            path = KR_DIR / f"{year}-{label}.json"
            if not path.exists() or path.stat().st_size < 400:
                missing.append((year, label, gender, path))
    if not missing:
        return
    print("checking the Korea national file")
    check = korea_fetch(2008, 2009, None)
    minseo = [row for row in check["data"] if row.get("이름") == "민서"]
    if len(minseo) != 1 or int(minseo[0]["건수"]) != 7368:
        raise SystemExit("KR 2008–2009 national check failed")
    for year, label, gender, path in missing:
        print(f"downloading Korea {year} {label}")
        parsed = korea_fetch(year, year, gender)
        path.write_text(json.dumps(parsed, ensure_ascii=False), encoding="utf-8")


def load_korea_sex(year: int, label: str) -> list[tuple[str, int]]:
    payload = json.loads((KR_DIR / f"{year}-{label}.json").read_text(encoding="utf-8"))
    rows = payload.get("data")
    if not isinstance(rows, list):
        raise SystemExit(f"KR {year} {label} is not a name table")
    names = []
    other = None
    seen = set()
    for row in rows:
        name = str(row.get("이름") or "").strip()
        try:
            count = int(row["건수"])
        except (KeyError, TypeError, ValueError):
            raise SystemExit(f"KR {year} {label} row has no count: {row!r}")
        if name == "기타":
            other = count
            continue
        if not name or count <= 0 or name in seen:
            raise SystemExit(f"KR {year} {label} dropped a row: {row!r}")
        seen.add(name)
        names.append((name, count))
    if other is None or not 20 <= len(names) <= 25:
        raise SystemExit(f"KR {year} {label} kept {len(names)} names")
    if len(names) != 20:
        print(f"KR {year} {label} kept a boundary tie: {len(names)} names")
    return names


def build_korea() -> dict:
    """National top 20 of each sex, birth registrations, 2008–2025.

    The court also prints a mixed top 20 and a two-year bucket. Neither is
    stored as a year. The row 기타 is every other registration and is left out.
    """
    ensure_korea()
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    for year in range(2008, 2026):
        for label, target in (("girls", girls), ("boys", boys)):
            for name, count in load_korea_sex(year, label):
                target[year][name] += count
                window[year][name] += count
                folded_year[fold(name)][year] += count
        total = sum(window[year].values())
        if total != KR_TOTALS[year]:
            raise SystemExit(f"KR {year} published top {total} drifted")
        if total != sum(girls[year].values()) + sum(boys[year].values()):
            raise SystemExit(f"KR {year} sexes do not add up")
    if (
        boys[2008]["민준"] != 2619
        or girls[2008]["서연"] != 3288
        or boys[2025]["도윤"] != 2336
        or girls[2025]["서아"] != 2016
        or "도윤" in window[2008]
        or "서아" in window[2008]
    ):
        raise SystemExit("KR leaders drifted")
    bar = common_bar(sum(window[2008].values()))
    if bar != 40:
        raise SystemExit(f"KR bar drifted to {bar}")
    origin_of: dict[str, str] = {}
    cat_of = classify(folded_year, {}, 2008, bar, "KR", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "KR", window, girls, boys, cat_of, 2008, 2025,
        {
            # fold() decomposes a hangul syllable, so the pin uses that key.
            fold("민준"): "traditional",
            fold("서연"): "traditional",
            fold("도윤"): "modern",
            fold("서아"): "modern",
        },
        50_000, 90_000, origin_of,
    )
    by_period = {row["period"]: row for row in rows}
    if (
        by_period["2008"]["traditional"] != 100.0
        or by_period["2008"]["modern"] != 0.0
        or by_period["2008"]["foreign"] != 0.0
        or round(by_period["2025"]["traditional"], 1) != 16.0
        or round(by_period["2025"]["modern"], 1) != 84.0
        or by_period["2025"]["foreign"] != 0.0
        or by_period["2025"]["unclassified"] != 0.0
    ):
        raise SystemExit(f"KR bands drifted: {by_period['2008']} {by_period['2025']}")
    print("KR pins checked")
    print_snapshot("KR", rows, (2008, 2025))
    return with_sex(
        {
            "iso2": "KR",
            "name": "South Korea",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 20",
            "continent": "asia",
            "confidence_note": "Grade B. The national top 20 of each sex is the Supreme Court’s own file of birth registrations. It is not every registration. The court also publishes a mixed top 20, and that cut is not this file. The categories are a reading of the spellings, not a court classification.",
            "grain_note": "National top 20 of names registered for each sex, one calendar year at a time, 2008 to 2025. A two-year bucket is not split into two years. 2026 is not closed.",
            "vintage_note": bar_sentence(bar, 2008) + " 민준 and 서연 are already in the 2008 top, so they are traditional. 도윤 joins in 2010 and 서아 joins in 2016, so both are modern. Every published name clears the floor. The denominator is this top, not every registration.",
            "denominator": "Published counts of the national top 20 of each sex, added together, for registrations dated in that calendar year. The date is the registration, not the birth. The row 기타 is every other registration and is left out. The percentage beside a name is its share of that top 20. A name outside the top is absent, not set to zero. A province is not added. 2026 is left out because the year is not closed.",
            "sources": [
                {
                    "label": "Supreme Court of Korea, electronic family registration, top birth-registration names by sex, 2008 to 2025",
                    "url": "https://stfamily.scourt.go.kr/",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the court’s report of the most registered birth names, queried once for each closed year and once for each sex. Boys are code 1 and girls are code 2. The same report can show both sexes together. That mixed top is a different cut and is not stored. A query that covers two years is not split into two annual years.",
                "Each query asks for every sido code the court still publishes, including offices that have since been abolished, and it does not filter a lower district. That is the national file. The tops of the provinces are not added up. The 2008–2009 mixed query still places 민서 first with 7,368 registrations, which is the published national figure, and that bucket is used only to check the query.",
                "The last row of each table is 기타, the registrations outside the top 20. It is not a name and it is left out. The percentage on a name row is that name’s share of the top 20. A tie keeps both spellings inside the twenty and skips the next rank. It does not add a twenty-first name. The electronic family-registration statistics begin with registrations from 1 January 2008, so nothing earlier is in this file. 2026 is not a closed year and is left out. The count stays the hangul spelling. The page can also show the Revised Romanization of that spelling. It is not a translation of the meaning.",
                f"The bands are ruleset v1. The bar is {bar}, scaled to the 2008 published top. Every name in the file clears it. 민준 and 서연 are in the 2008 top, so they are traditional. 도윤 is absent in 2008 and clears the bar in 2010, so 도윤 is modern. 서아 joins in 2016 and is modern. Hangul has no entry in the language list, so a name under the bar would stay in the local stock. None is under the bar.",
                "Girls and boys use the same categories. The commonness test is run on both sexes together. A spelling printed for both sexes is one name, and the two counts are added.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


AR_CSV = RAW / "argentina" / "nombres_propios_provincia_anio_2012_2024.csv"
AR_URL = "https://datosabiertos.renaper.gob.ar/nombres_propios_provincia_anio_2012_2024.csv"
AR_PROVINCES = frozenset({
    "Buenos Aires",
    "Catamarca",
    "Chaco",
    "Chubut",
    "Ciudad Autónoma de Buenos Aires",
    "Corrientes",
    "Córdoba",
    "Entre Ríos",
    "Formosa",
    "Jujuy",
    "La Pampa",
    "La Rioja",
    "Mendoza",
    "Misiones",
    "Neuquén",
    "Río Negro",
    "Salta",
    "San Juan",
    "San Luis",
    "Santa Cruz",
    "Santa Fe",
    "Santiago del Estero",
    "Tierra del Fuego",
    "Tucumán",
    "Sin determinar",
})
AR_TOTALS = {
    2012: 1_384_256,
    2013: 1_388_041,
    2014: 1_421_262,
    2015: 1_364_379,
    2016: 1_290_858,
    2017: 1_249_605,
    2018: 1_214_200,
    2019: 1_094_829,
    2020: 970_978,
    2021: 894_918,
    2022: 837_541,
    2023: 772_445,
    2024: 662_466,
}


def build_argentina() -> dict:
    """Given-name frequency by province, summed once, 2012–2024.

    The file is one partition: 24 jurisdictions and the row Sin determinar.
    A province top 20 is not this file and is not added. Each given name is
    its own row. NOMBRE UNICO is every spelling registered once in that
    province. It is not a name. 2025 is not in the file.
    """
    if not AR_CSV.exists() or AR_CSV.stat().st_size < 5_000_000:
        raise SystemExit(
            "AR frequency file is missing. The official CSV is "
            + AR_URL
            + ". On 24 December 2026 that host did not complete TLS."
        )
    raw = AR_CSV.read_bytes()
    if raw.lstrip()[:1] == b"<":
        raise SystemExit("AR file is HTML, not the frequency table")
    window = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    seen = set()
    provinces = set()
    covered = set()
    with AR_CSV.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != ["provincia_id", "nombre_provincia", "nombre", "anio", "cantidad"]:
            raise SystemExit(f"AR columns drifted: {reader.fieldnames}")
        for row in reader:
            province = row["nombre_provincia"].strip()
            name = row["nombre"].strip()
            year_text = row["anio"].strip()
            if not year_text.isdigit():
                raise SystemExit(f"AR year is not a year: {year_text}")
            year = int(year_text)
            try:
                count = int(row["cantidad"])
            except (TypeError, ValueError):
                raise SystemExit(f"AR row has no count: {row!r}")
            key = (row["provincia_id"], name, year)
            if key in seen or count <= 0 or not name or not province:
                raise SystemExit(f"AR dropped a row: {row!r}")
            seen.add(key)
            if province not in AR_PROVINCES:
                raise SystemExit(f"AR unexpected province: {province}")
            if name != "NOMBRE UNICO" and count < 2:
                raise SystemExit(f"AR published a count under 2: {row!r}")
            if year < 2012 or year > 2024:
                raise SystemExit(f"AR year {year} is outside 2012–2024")
            provinces.add(province)
            covered.add((province, year))
            window[year][name] += count
            folded_year[fold(name)][year] += count
    if provinces != set(AR_PROVINCES):
        raise SystemExit(f"AR provinces drifted: {sorted(provinces)}")
    missing = [
        (province, year)
        for province in AR_PROVINCES
        for year in range(2012, 2025)
        if (province, year) not in covered
    ]
    if missing:
        raise SystemExit(f"AR is not a complete partition: {missing[:8]}")
    for year, expect in AR_TOTALS.items():
        total = sum(window[year].values())
        if total != expect:
            raise SystemExit(f"AR {year} published names {total} drifted")
    if (
        window[2012]["BENJAMIN"] != 30010
        or window[2024]["BENJAMIN"] != 8835
        or window[2024]["ISABELLA"] != 8379
        or window[2024]["MATEO"] != 7907
        or window[2024]["NOMBRE UNICO"] != 34503
        or window[2012].get("EITHAN", 0) >= 157
    ):
        raise SystemExit("AR leaders drifted")
    bar = common_bar(AR_TOTALS[2012])
    if bar != 157:
        raise SystemExit(f"AR bar drifted to {bar}")
    girls, boys, slack = split_by_name(window, "AR")
    for year, counts in window.items():
        if slack[str(year)] != counts.get("NOMBRE UNICO", 0):
            raise SystemExit(f"AR {year} sex slack is not the once-only row")
    if girls[2024].get("ISABELLA") != 8379 or boys[2024].get("BENJAMIN") != 8835:
        raise SystemExit("AR sex split drifted")
    if girls[2024].get("BENJAMIN") or boys[2024].get("ISABELLA"):
        raise SystemExit("AR put Benjamin or Isabella on the wrong sex")
    origin_of: dict[str, str] = {}
    cat_of = classify(
        folded_year,
        {fold("NOMBRE UNICO"): "unclassified"},
        2012,
        bar,
        "AR",
        origin_of,
    )
    rows, girl_rows, boy_rows = finish_register(
        "AR", window, girls, boys, cat_of, 2012, 2024,
        {
            "BENJAMIN": "traditional",
            "ISABELLA": "traditional",
            "LIAM": "traditional",
            "NOAH": "traditional",
            "GAEL": "traditional",
            "EITHAN": "modern",
            "NOMBRE UNICO": "unclassified",
        },
        650_000, 1_450_000, origin_of, slack,
    )
    by_period = {row["period"]: row for row in rows}
    if (
        round(by_period["2012"]["traditional"], 1) != 96.8
        or round(by_period["2012"]["modern"], 1) != 1.0
        or round(by_period["2012"]["foreign"], 1) != 0.2
        or round(by_period["2012"]["unclassified"], 1) != 2.0
        or round(by_period["2024"]["traditional"], 1) != 83.8
        or round(by_period["2024"]["modern"], 1) != 10.6
        or round(by_period["2024"]["foreign"], 1) != 0.4
        or round(by_period["2024"]["unclassified"], 1) != 5.2
    ):
        raise SystemExit(f"AR bands drifted: {by_period['2012']} {by_period['2024']}")
    print("AR pins checked")
    print_snapshot("AR", rows, (2012, 2024))
    payload = {
        "iso2": "AR",
        "name": "Argentina",
        "granularity": "year",
        "confidence": "B",
        "coverage": "≥2",
        "unit": "given names",
        "continent": "south-america",
        "confidence_note": "Grade B. The national file is the frequency of given names by province. A spelling registered once in a province is collapsed, so this is not every spelling. The file does not publish sex. Girls and boys on this page are read from the spelling. The categories are a reading of the spellings, not the office’s classification.",
        "grain_note": "Given names of identified live births, one calendar year at a time, 2012 to 2024. A second given name is counted on its own. 2025 is not in this file.",
        "vintage_note": bar_sentence(bar, 2012).replace(
            f"at least {bar} children in 2012",
            f"at least {bar} given names in 2012",
            1,
        ) + " Benjamin, Isabella, Liam, Noah, and Gael already clear that bar, so they stay in the local stock. Eithan does not, and later clears it, so Eithan is modern. The denominator is every published given name, including the unique-name row.",
        "denominator": "Published counts of given names, summed once across the 24 provinces and the row Sin determinar. Each given name is its own row. A multi-word spelling the file still prints stays one row. A name registered once in a province is inside NOMBRE UNICO and is not listed. The count of babies is not the denominator. A province top 20 is not added. 2025 and 2026 are not in this file.",
        "sources": [
            {
                "label": "Dirección Nacional de Población, RENAPER, given names by province and year, 2012 to 2024",
                "url": AR_URL,
            },
            {
                "label": "Methodology, given names assigned at birth",
                "url": "https://datosabiertos.renaper.gob.ar/Metodologia_nombres_propios_Argentina.pdf",
            },
            {"label": "Ruleset v1", "url": GITHUB_RULES},
        ],
        "methodology": [
            "The counts are the Dirección Nacional de Población frequency of given names of people born in Argentina who lived in Argentina at birth. The table is one row per province, spelling, and year. The 24 provinces and the row Sin determinar are a complete partition of that file, so they are added once. There is no separate national total to add again. The top 20 by province is a different file and is not used.",
            "The office counts each given name on its own. A second name is not joined to the first. A multi-word spelling that the table still prints, such as Maria de los Angeles, stays one row. Accents are already gone in the file. Benjamin and Sofia stay in the capitals the table prints.",
            "NOMBRE UNICO is every spelling registered once in that province. It is not a given name, so it stays unclassified and out of the name list. It stays in the denominator, because the published total includes it. A name under two registrations in a province is inside that row, not set to zero.",
            "The download host did not complete a TLS handshake on 24 December 2026. This reading is the official CSV published at that address, as captured on 19 April 2026. 2024 is in that file. 2025 is not. A press ranking is not used. 2026 is open and is left out.",
            f"The bands are ruleset v1. The bar is {bar}, scaled to the 2012 published total of given names. Benjamin, Isabella, Mateo, Liam, Noah, and Gael already clear it, so they are traditional. The language reading does not move them. Eithan is under the bar in 2012 and later clears it, so Eithan is modern. A spelling under the bar takes the language reading. Spanish and the shared European stock stay local.",
            "The file does not publish sex. Girls and boys are read from the spelling. Maria or Ana as the first name is a girl. Jose or Juan as the first name is a boy. A name ending in A is a girl, and one ending in O is a boy. Bautista stays a boy, and Rosario stays a girl. Cruz is read as a girl. Noah, Denis, Jael, and Michel are read as boys. NOMBRE UNICO stays out of both sexes and on All. The commonness test is run on the published given names of both sexes together.",
        ],
        "categories": CATS,
        "sex_from_name": True,
        "ruleset": "v1",
        "series": rows,
    }
    return with_sex(payload, girl_rows, boy_rows)


BE_GIRLS = RAW / "belgium" / "girls.xlsx"
BE_BOYS = RAW / "belgium" / "boys.xlsx"
BE_GIRLS_URL = (
    "https://statbel.fgov.be/sites/default/files/files/documents/bevolking/"
    "5.10%20Namen%20en%20voornamen/5.10.%203%20Voornamen%20meisjes%20en%20jongens/"
    "Pr%C3%A9noms_Filles_1995-.xlsx"
)
BE_BOYS_URL = (
    "https://statbel.fgov.be/sites/default/files/files/documents/bevolking/"
    "5.10%20Namen%20en%20voornamen/5.10.%203%20Voornamen%20meisjes%20en%20jongens/"
    "Pr%C3%A9noms_Garcons_1995-.xlsx"
)


def read_belgium(path: Path, url: str) -> dict[int, dict[str, int]]:
    """National Belgique column. Rank, spelling, count. Regions stay unread."""
    download(url, path)
    blob = path.read_bytes()
    if not blob.startswith(b"PK"):
        raise SystemExit(f"BE workbook is not a spreadsheet: {url}")
    import openpyxl

    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    window: dict[int, dict[str, int]] = {}
    for sheet in book.sheetnames:
        if sheet == "1995-2025":
            continue
        if not sheet.isdigit():
            raise SystemExit(f"BE sheet {sheet} is not a year")
        year = int(sheet)
        if year < 1995 or year > 2025:
            raise SystemExit(f"BE {year} is outside the closed file")
        rows: dict[str, int] = {}
        for index, row in enumerate(book[sheet].iter_rows(values_only=True)):
            if index == 0:
                if row[0] != "Belgique":
                    raise SystemExit(f"BE {year} does not open on the national column")
                continue
            rank, name, count = row[0], row[1], row[2]
            if name in (None, ""):
                if rank in (None, "") and count in (None, ""):
                    continue
                raise SystemExit(f"BE {year} row {index + 1} has no national name")
            if not isinstance(name, str) or not isinstance(count, int) or count < 5:
                raise SystemExit(f"BE {year} row {index + 1} is not a count from 5")
            if not isinstance(rank, int):
                raise SystemExit(f"BE {year} row {index + 1} has no rank")
            previous = rows.get(name)
            if previous is None:
                rows[name] = count
                continue
            if previous != count:
                raise SystemExit(f"BE {year} {name} is {previous} and {count}")
            if not (year == 2015 and name == "Éloïse" and count == 5 and path == BE_GIRLS):
                raise SystemExit(f"BE {year} repeats {name}")
        if not rows:
            raise SystemExit(f"BE {year} has no national names")
        window[year] = rows
    book.close()
    missing = [year for year in range(1995, 2026) if year not in window]
    if missing:
        raise SystemExit(f"BE years missing: {missing}")
    return window


def build_belgium() -> dict:
    """National first names, girls and boys, 1995–2025.

    The sheet also prints Flanders, Wallonia, and Brussels. Those columns
    are a split of the same births. They are not added. The sheet named
    1995–2025 is the whole span, not a year. 2026 is not in the file.
    """
    girls = read_belgium(BE_GIRLS, BE_GIRLS_URL)
    boys = read_belgium(BE_BOYS, BE_BOYS_URL)
    if (
        girls[1995]["Laura"] != 1484
        or boys[1995]["Thomas"] != 1046
        or girls[2025]["Olivia"] != 564
        or boys[2025]["Noah"] != 604
        or girls[2025]["Emma"] != 404
        or boys[2025]["Arthur"] != 537
        or girls[2024]["Olivia"] != 531
        or boys[2024]["Noah"] != 582
    ):
        raise SystemExit("BE leaders drifted")
    window: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    folded_year: dict[str, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    for table in (girls, boys):
        for year, rows in table.items():
            for name, count in rows.items():
                window[year][name] += count
                folded_year[fold(name)][year] += count
    if (
        sum(window[1995].values()) != 100_818
        or sum(window[2025].values()) != 85_082
        or window[1995]["Noah"] != 9
        or window[1995]["Liam"] != 27
        or window[1995]["Olivia"] != 88
        or window[1995]["Mohamed"] != 217
    ):
        raise SystemExit("BE national totals drifted")
    bar = common_bar(sum(window[1995].values()))
    if bar != 40:
        raise SystemExit(f"BE bar drifted to {bar}")
    origin_of: dict[str, str] = {}
    cat_of = classify(folded_year, {}, 1995, bar, "BE", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "BE", window, girls, boys, cat_of, 1995, 2025,
        {
            fold("Laura"): "traditional",
            fold("Thomas"): "traditional",
            fold("Emma"): "traditional",
            fold("Olivia"): "traditional",
            fold("Arthur"): "traditional",
            fold("Louise"): "traditional",
            fold("Jules"): "traditional",
            fold("Mohamed"): "traditional",
            fold("Noah"): "modern",
            fold("Liam"): "modern",
        },
        80_000, 110_000, origin_of,
    )
    by_period = {row["period"]: row for row in rows}
    if (
        round(by_period["1995"]["traditional"], 1) != 91.6
        or round(by_period["1995"]["modern"], 1) != 7.6
        or round(by_period["1995"]["foreign"], 1) != 0.8
        or round(by_period["2025"]["traditional"], 1) != 33.1
        or round(by_period["2025"]["modern"], 1) != 64.8
        or round(by_period["2025"]["foreign"], 1) != 2.1
        or round(by_period["2025"]["unclassified"], 1) != 0.0
        or girl_rows[-1]["births"] != 40_702
        or boy_rows[-1]["births"] != 44_380
    ):
        raise SystemExit(f"BE bands drifted: {by_period['1995']} {by_period['2025']}")
    print("BE pins checked")
    print_snapshot("BE", rows, (1995, 2025))
    return with_sex(
        {
            "iso2": "BE",
            "name": "Belgium",
            "granularity": "year",
            "confidence": "A",
            "coverage": "≥5",
            "confidence_note": "Grade A. Statbel’s national file of first names given to newborns. A name given fewer than five times is left out by the office. The categories are a reading of the spellings, not Statbel’s classification.",
            "grain_note": "Annual national file, girls and boys, 1995 to 2025. Names under five are omitted, not set to zero. 2026 is not in this file.",
            "vintage_note": bar_sentence(bar, 1995) + " Laura, Thomas, Emma, Olivia, Arthur, and Mohamed already clear that bar, so they stay in the local stock. Noah had 9 children in 1995 and Liam had 27, and both later clear it, so both are modern. The language reading does not move a name the bar already placed.",
            "denominator": "Published national counts, both sexes. The Belgique column only. Flanders, Wallonia, and Brussels are printed beside it and are not added. A name under five is absent, not set to zero. The sheet for the whole span 1995–2025 is not a year.",
            "sources": [
                {
                    "label": "Statbel, first names of girls born in Belgium, 1995–2025",
                    "url": BE_GIRLS_URL,
                },
                {
                    "label": "Statbel, first names of boys born in Belgium, 1995–2025",
                    "url": BE_BOYS_URL,
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are Statbel’s national file of first names given to children born in Belgium, from the National Register, one workbook for girls and one for boys, 1995 to 2025. Each year sheet opens with the Belgique column: a rank, the spelling, and the count. That column is the series.",
                "The same sheet prints Flanders, Wallonia, and Brussels. Those columns split the national births. They are not added. A province workbook is a different file and is not used. The sheet named 1995–2025 adds the whole span into one list. It is not a year.",
                "Statbel prints a name only from five children. A smaller count is absent, not set to zero. In 2015 the girls’ sheet prints Éloïse twice, both at 5. The two rows agree, so the name is kept once.",
                "The vintage bar is 1995. The scaled share of 100 children in France in 1950 is under 40, so the bar stays at 40. Laura had 1,484 girls that year and Thomas had 1,046 boys. Emma, Olivia, Arthur, Louise, Jules, and Mohamed also clear 40, so they are traditional. Mohamed stays traditional because the bar runs before the language reading. Noah had 9 children in 1995 and Liam had 27. Both later clear 40, so both are modern.",
                "Dutch, French, and German are languages of the country, and so is the shared European stock. A spelling under the bar from another language is foreign. There is no separate foreign list.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


EC_CSV = RAW / "ecuador" / "names.csv"
EC_QUERY = "https://wabi-paas-1-scus-api.analysis.windows.net/public/reports/querydata?synchronous=true"
EC_KEY = "49b6dd75-58ef-4402-b54a-db0bf403ce73"
EC_NOTE = "https://www.ecuadorencifras.gob.ec/documentos/web-inec/Registros_Administrativos/nombres/Nota_tecnica_estadistica_nombres_y_apellidos_2026.pdf"
EC_VIEW = (
    "https://app.powerbi.com/view?r=eyJrIjoiNDliNmRkNzUtNThlZi00NDAyLWI1NGEtZGIwYmY0MDNjZTcz"
    "IiwidCI6ImYxNThhMmU4LWNhZWMtNDQxYy1hZjk5LWY0ZGM0NDkxNWU0OSJ9"
)
EC_TOTALS = {
    1900: 1968, 1901: 2379, 1902: 3434, 1903: 4788, 1904: 6402, 1905: 7309, 1906: 7875, 1907: 9668,
    1908: 11293, 1909: 12453, 1910: 13389, 1911: 13173, 1912: 14010, 1913: 16654, 1914: 18375,
    1915: 19153, 1916: 20450, 1917: 21662, 1918: 22694, 1919: 21694, 1920: 24698, 1921: 26968,
    1922: 30036, 1923: 30883, 1924: 32578, 1925: 35511, 1926: 36198, 1927: 36447, 1928: 43727,
    1929: 46236, 1930: 47380, 1931: 48087, 1932: 48703, 1933: 52051, 1934: 52027, 1935: 55387,
    1936: 58460, 1937: 59250, 1938: 62492, 1939: 64497, 1940: 65187, 1941: 66362, 1942: 69620,
    1943: 73956, 1944: 78198, 1945: 83474, 1946: 84861, 1947: 95221, 1948: 93419, 1949: 97200,
    1950: 103461, 1951: 107921, 1952: 108409, 1953: 118197, 1954: 121791, 1955: 128589,
    1956: 131149, 1957: 138899, 1958: 140073, 1959: 148721, 1960: 154176, 1961: 157154,
    1962: 164006, 1963: 173013, 1964: 173236, 1965: 210781, 1966: 264242, 1967: 194443,
    1968: 196745, 1969: 196929, 1970: 210776, 1971: 212323, 1972: 215970, 1973: 221603,
    1974: 231632, 1975: 227520, 1976: 249187, 1977: 266556, 1978: 269996, 1979: 274496,
    1980: 286541, 1981: 283531, 1982: 291180, 1983: 291099, 1984: 290965, 1985: 334742,
    1986: 319070, 1987: 291553, 1988: 304002, 1989: 287497, 1990: 294256, 1991: 292153,
    1992: 307010, 1993: 313385, 1994: 347846, 1995: 437297, 1996: 304347, 1997: 293191,
    1998: 368628, 1999: 370229, 2000: 350202, 2001: 339821, 2002: 324290, 2003: 343368,
    2004: 323411, 2005: 330636, 2006: 364514, 2007: 387812, 2008: 392535, 2009: 392160,
    2010: 383556, 2011: 373049, 2012: 369293, 2013: 351101, 2014: 341979, 2015: 335144,
    2016: 310899, 2017: 322717, 2018: 315981, 2019: 304095, 2020: 246001, 2021: 271776,
    2022: 271901, 2023: 261944, 2024: 214366, 2025: 222592,
}


def ecuador_query(year: int) -> dict:
    select = [
        {"Column": {"Expression": {"SourceRef": {"Source": "_"}}, "Property": "nombre"}, "Name": "nombre"},
        {"Aggregation": {"Expression": {"Column": {"Expression": {"SourceRef": {"Source": "_"}}, "Property": "total"}}, "Function": 0}, "Name": "total"},
        {"Aggregation": {"Expression": {"Column": {"Expression": {"SourceRef": {"Source": "_"}}, "Property": "tot_h"}}, "Function": 0}, "Name": "h"},
        {"Aggregation": {"Expression": {"Column": {"Expression": {"SourceRef": {"Source": "_"}}, "Property": "tot_m"}}, "Function": 0}, "Name": "m"},
    ]
    query = {
        "version": "1.0.0",
        "queries": [{
            "Query": {"Commands": [{
                "SemanticQueryDataShapeCommand": {
                    "Query": {
                        "Version": 2,
                        "From": [{"Name": "_", "Entity": "Fact_Nombres", "Type": 0}],
                        "Select": select,
                        "Where": [{"Condition": {"Comparison": {
                            "ComparisonKind": 0,
                            "Left": {"Column": {"Expression": {"SourceRef": {"Source": "_"}}, "Property": "anio_inscripcion_nac"}},
                            "Right": {"Literal": {"Value": f"{year}L"}},
                        }}}],
                    },
                    "Binding": {
                        "Primary": {"Groupings": [{"Projections": [0, 1, 2, 3]}]},
                        "DataReduction": {"DataVolume": 4, "Primary": {"Window": {"Count": 100000}}},
                        "Version": 1,
                    },
                    "ExecutionMetricsKind": 1,
                }
            }]},
            "QueryId": "",
            "ApplicationContext": {
                "DatasetId": "a2a05034-7ee5-41f0-9129-1af82ee7b0de",
                "Sources": [{"ReportId": "77ac2d06-82bd-4bed-9cfc-78e0bd7ca844"}],
            },
        }],
        "cancelQueries": [],
        "modelId": 5011002,
    }
    body = read_https(EC_QUERY, 180, {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "ActivityId": "11111111-1111-4111-8111-111111111111",
        "RequestId": "77777777-7777-4777-8777-777777777777",
        "X-PowerBI-ResourceKey": EC_KEY,
        "User-Agent": BROWSER,
    }, json.dumps(query).encode())
    parsed = json.loads(body.decode("utf-8"))
    if not isinstance(parsed, dict) or "results" not in parsed:
        raise SystemExit(f"EC {year} download is not the names table")
    return parsed


def decode_ecuador_names(payload: dict, year: int) -> list[tuple[str, int, int, int]]:
    ds = payload["results"][0]["result"]["data"]["dsr"]["DS"][0]
    if ds.get("IC") is False:
        raise SystemExit(f"EC {year} was cut off")
    rows_in = ds["PH"][0]["DM0"]
    dicts = ds.get("ValueDicts") or {}
    schema = rows_in[0].get("S") or []
    dict_for = {i: col["DN"] for i, col in enumerate(schema) if isinstance(col, dict) and col.get("DN")}
    previous = [None, None, None, None]
    out = []
    for item in rows_in:
        cells = list(item.get("C") or [])
        repeat = item.get("R") or 0
        nulls = item.get("Ø") or 0
        values = []
        cursor = 0
        for column in range(4):
            if repeat & (1 << column):
                values.append(previous[column])
            elif nulls & (1 << column):
                values.append(0)
            else:
                if cursor >= len(cells):
                    raise SystemExit(f"EC {year} row is short")
                values.append(cells[cursor])
                cursor += 1
        if cursor != len(cells):
            raise SystemExit(f"EC {year} row has a spare cell")
        previous = values
        name, total, boys, girls = values
        if isinstance(name, int):
            name = dicts[dict_for[0]][name]
        if not isinstance(name, str) or not name.strip():
            raise SystemExit(f"EC {year} row has no name")
        for count in (total, boys, girls):
            if not isinstance(count, int) or count < 0:
                raise SystemExit(f"EC {year} row has no count")
        if boys + girls != total or total <= 0:
            raise SystemExit(f"EC {year} sexes do not add")
        out.append((name.strip(), total, boys, girls))
    return out


def ensure_ecuador() -> None:
    if EC_CSV.exists() and EC_CSV.stat().st_size > 20_000_000:
        return
    print("downloading Ecuador")
    EC_CSV.parent.mkdir(parents=True, exist_ok=True)
    tmp = EC_CSV.with_suffix(".csv.part")
    with tmp.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["year", "name", "count", "boys", "girls"])
        for year in range(1900, 2026):
            for name, total, boys, girls in decode_ecuador_names(ecuador_query(year), year):
                writer.writerow([year, name, total, boys, girls])
            print(f"EC {year}", flush=True)
    tmp.replace(EC_CSV)


def read_ecuador() -> tuple[dict, dict, dict]:
    """First given name, summed once across every place. Boys are tot_h."""
    ensure_ecuador()
    window: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    girls: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    boys: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    seen: set[tuple[int, str]] = set()
    for row in read_text_csv(EC_CSV):
        try:
            year = int(row["year"])
            count = int(row["count"])
            boy = int(row["boys"])
            girl = int(row["girls"])
        except (TypeError, ValueError):
            raise SystemExit(f"EC row has no count: {row!r}")
        name = (row.get("name") or "").strip()
        if year < 1900 or year > 2025 or count <= 0 or not name or boy < 0 or girl < 0:
            raise SystemExit(f"EC dropped a row: {row!r}")
        if boy + girl != count:
            raise SystemExit(f"EC sexes do not add: {row!r}")
        key = (year, name)
        if key in seen:
            raise SystemExit(f"EC {year} repeats {name}")
        seen.add(key)
        window[year][name] += count
        if boy:
            boys[year][name] += boy
        if girl:
            girls[year][name] += girl
    missing = [year for year in range(1900, 2026) if year not in window]
    if missing:
        raise SystemExit(f"EC years missing: {missing}")
    for year, expect in EC_TOTALS.items():
        total = sum(window[year].values())
        if total != expect:
            raise SystemExit(f"EC {year} published inscriptions {total} drifted")
        if min(window[year].values()) != 1:
            raise SystemExit(f"EC {year} no longer prints a name given once")
    return window, girls, boys


def ecuador_notes(payload: dict) -> None:
    """The shared continuity sentence says births. Ecuador counts inscriptions."""
    method = payload["methodology"]
    found = 0
    for index, sentence in enumerate(method):
        if "share of published births" in sentence:
            method[index] = sentence.replace("published births", "published inscriptions", 1)
            found += 1
    if found != 1:
        raise SystemExit(f"EC continuity sentence appeared {found} times")


def build_ecuador() -> dict:
    """First given names on birth inscriptions, 1900–2025.

    The dead stay in. The year is the year the birth was inscribed.
    1900–2024 is the legal name at the close of 2024. From 2025 the
    name stays as it was inscribed. Every place is added once.
    """
    window, girls, boys = read_ecuador()
    if (
        window[1900]["MARIA"] != 227
        or window[1900]["JOSE"] != 162
        or window[1900]["MANUEL"] != 108
        or window[1900]["LUIS"] != 83
        or window[1900]["JUAN"] != 69
        or window[1900]["SEGUNDO"] != 63
        or window[1900]["ROSA"] != 49
        or window[1900]["PEDRO"] != 38
        or window[1900]["FRANCISCO"] != 34
        or window[2024]["LIAM"] != 4928
        or window[2024]["THIAGO"] != 3273
        or window[2024]["MIA"] != 2907
        or window[2024]["EITHAN"] != 2789
        or window[2025]["AILANY"] != 5613
        or window[2025]["EITHAN"] != 5573
        or window[2025]["LIAM"] != 5013
        or window[2025]["THIAGO"] != 3294
        or window[2025]["MIA"] != 2801
        or window[2025]["NOAH"] != 1782
        or window[1900].get("LIAM", 0) != 0
        or sum(girls[2025].values()) != 109_129
        or sum(boys[2025].values()) != 113_463
        or sum(girls[1900].values()) != 754
        or sum(boys[1900].values()) != 1_214
    ):
        raise SystemExit("EC leaders drifted")
    folded_year: dict[str, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    for year, rows in window.items():
        for name, count in rows.items():
            folded_year[fold(name)][year] += count
    bar = common_bar(EC_TOTALS[1900])
    if bar != 40:
        raise SystemExit(f"EC bar drifted to {bar}")
    origin_of: dict[str, str] = {}
    cat_of = classify(folded_year, {}, 1900, bar, "EC", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "EC", window, girls, boys, cat_of, 1900, 2025,
        {
            fold("MARIA"): "traditional",
            fold("JOSE"): "traditional",
            fold("MANUEL"): "traditional",
            fold("LUIS"): "traditional",
            fold("JUAN"): "traditional",
            fold("SEGUNDO"): "traditional",
            fold("ROSA"): "traditional",
            fold("PEDRO"): "modern",
            fold("FRANCISCO"): "modern",
            fold("LIAM"): "modern",
            fold("NOAH"): "modern",
            fold("EITHAN"): "modern",
            fold("MIA"): "modern",
            fold("THIAGO"): "modern",
            fold("AILANY"): "modern",
            fold("LEVI"): "foreign",
        },
        1_500, 450_000, origin_of,
    )
    by_period = {row["period"]: row for row in rows}
    if (
        round(by_period["1900"]["traditional"], 1) != 48.0
        or round(by_period["1900"]["modern"], 1) != 51.9
        or round(by_period["1900"]["foreign"], 1) != 0.1
        or round(by_period["1900"]["unclassified"], 1) != 0.0
        or round(by_period["2025"]["traditional"], 1) != 2.2
        or round(by_period["2025"]["modern"], 1) != 97.4
        or round(by_period["2025"]["foreign"], 1) != 0.4
        or round(by_period["2025"]["unclassified"], 1) != 0.0
        or round(by_period["2024"]["traditional"], 1) != 2.4
        or round(by_period["2024"]["modern"], 1) != 97.2
        or round(by_period["2024"]["foreign"], 1) != 0.4
        or girl_rows[-1]["births"] != 109_129
        or boy_rows[-1]["births"] != 113_463
    ):
        raise SystemExit(f"EC bands drifted: {by_period['1900']} {by_period['2025']}")
    vintage = bar_sentence(bar, 1900)
    needle = f"at least {bar} children in 1900"
    if vintage.count(needle) != 1:
        raise SystemExit("EC bar sentence drifted")
    vintage = vintage.replace(needle, f"at least {bar} inscriptions in 1900", 1)
    print("EC pins checked")
    print_snapshot("EC", rows, (1900, 2025))
    return with_sex(
        {
            "iso2": "EC",
            "name": "Ecuador",
            "granularity": "year",
            "confidence": "B",
            "unit": "inscriptions",
            "continent": "south-america",
            "confidence_note": "Grade B. INEC’s national file of first given names on birth inscriptions in the civil registry, including people who have died. The year is the inscription, not the birth, and 1900–2024 shows the legal name at the close of 2024. This is not every birth. The categories are a reading of the spellings, not INEC’s classification.",
            "grain_note": "Annual national file, girls and boys, 1900 to 2025. The year is the year the birth was inscribed. 2026 is not in this file.",
            "vintage_note": vintage + " Maria, Jose, Manuel, Luis, Juan, Segundo, and Rosa already clear that bar, so they stay in the local stock. Pedro had 38 inscriptions in 1900 and later clears it, so Pedro is modern. Liam, Noah, Eithan, Mia, Thiago, and Ailany are not in that bar, and later clear it, so they are modern. The language reading does not move a name the bar already placed.",
            "denominator": "Published counts of first given names, one person once, summed once across every canton, consular office, and residual place. A second given name is not added. The count of births is not the denominator. A name given once is printed. A name and surname pair under five is masked only inside a territorial cell, and that cell is not added again. 2026 is not in this file.",
            "sources": [
                {
                    "label": "INEC, technical note, Estadística de Nombres y Apellidos, cut 31 December 2025",
                    "url": EC_NOTE,
                },
                {
                    "label": "INEC, visualiser of given names and surnames",
                    "url": EC_VIEW,
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are INEC’s Estadística de Nombres y Apellidos of people inscribed in the DIGERCIC Cedulados register, in Ecuador and at consular offices, including people who have died. The year is the year the birth was inscribed. It is not the year of birth, and it is not a count of every birth. The series is the first given name, one person once. Every canton, consular office, and residual place code is added once. There is no second national total.",
                "From 1900 to 2024 the spelling is the legal name at the close of 2024. A change of name made before that close is written onto the inscription year. From 2025 the spelling is the name as inscribed, and a later change does not rewrite that year. Both spans stay on the chart.",
                "The office leaves out a cancelled or invalid cédula, a blank name, a record of a single word that cannot be split into a surname and a given name, and a record with no canton. A multi-word first name the file still prints stays one row. The national file prints a first name from one inscription. A combination of name and surname under five is masked in a territorial cell and grouped as otros. That cell is not added on top of the national name.",
                "The vintage bar is 1900. The scaled share of 100 children in France in 1950 is under 40, so the bar stays at 40. Maria had 227 inscriptions that year, Jose 162, Manuel 108, Luis 83, Juan 69, Segundo 63, and Rosa 49, so they are traditional. Pedro had 38 and Francisco 34. Both later clear 40, so both are modern. Liam, Noah, Eithan, Mia, Thiago, and Ailany are absent from that bar and later clear it, so they are modern. Levi stays under the bar and is Hebrew, so Levi is foreign.",
                "Spanish and the shared European stock are languages of the country. A spelling under the bar from another language is foreign. There is no separate foreign list.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


# Statistics South Africa, Recorded live births (P0305). National Table of the
# top ten first forenames. A second forename and a surname are not copied.
# 2014–2016 did not split a first name from a middle name, so those years stay out.
# The 2017 release says so. 2025 was not opened. A province is not added.
ZA_BOYS = {
    2017: {"Enzokuhle": 2832, "Lethabo": 2824, "Melokuhle": 2487, "Lubanzi": 2293, "Amogelang": 2164, "Siyabonga": 2147, "Bandile": 1976, "Junior": 1969, "Bokamoso": 1877, "Mpho": 1818},
    2018: {"Enzokuhle": 4124, "Lethabo": 3137, "Melokuhle": 2823, "Lubanzi": 2801, "Junior": 2181, "Siyabonga": 2039, "Bokamoso": 1988, "Omphile": 1905, "Amogelang": 1847, "Thato": 1808},
    2019: {"Enzokuhle": 3851, "Lethabo": 3138, "Lubanzi": 3110, "Melokuhle": 2907, "Junior": 2471, "Lethokuhle": 2169, "Siyabonga": 1979, "Omphile": 1929, "Thato": 1887, "Bokamoso": 1883},
    2020: {"Melokuhle": 3187, "Lethabo": 3139, "Lubanzi": 3029, "Enzokuhle": 2871, "Banele": 2793, "Junior": 2323, "Lethokuhle": 2196, "Ayabonga": 2105, "Siyabonga": 1972, "Omphile": 1857},
    2021: {"Lethabo": 3213, "Lubanzi": 2810, "Melokuhle": 2619, "Junior": 2027, "Lethokuhle": 1993, "Siphosethu": 1953, "Omphile": 1898, "Lwandle": 1862, "Banele": 1816, "Ofentse": 1765},
    2022: {"Lethabo": 3102, "Lubanzi": 2538, "Melokuhle": 2199, "Nkazimulo": 2194, "Siphosethu": 1931, "Lwandle": 1894, "Lethokuhle": 1795, "Omphile": 1751, "Junior": 1705, "Lesedi": 1631},
    2023: {"Lethabo": 2965, "Nkazimulo": 2377, "Lubanzi": 2249, "Nkanyezi": 1890, "Langelihle": 1874, "Lethokuhle": 1656, "Junior": 1640, "Melokuhle": 1614, "Siphosethu": 1607, "Omphile": 1606},
    2024: {"Lethabo": 2791, "Lubanzi": 1907, "Nkazimulo": 1808, "Nkanyezi": 1691, "Langelihle": 1555, "Lesedi": 1519, "Lethokuhle": 1508, "Siphosethu": 1484, "Junior": 1467, "Leano": 1441},
}
ZA_GIRLS = {
    2017: {"Enzokuhle": 2587, "Melokuhle": 2456, "Amahle": 2260, "Lethabo": 2243, "Amogelang": 2089, "Omphile": 2078, "Lesedi": 2059, "Rethabile": 2045, "Luthando": 1919, "Thandolwethu": 1784},
    2018: {"Enzokuhle": 3751, "Melokuhle": 3076, "Amahle": 2856, "Okuhle": 2389, "Lethabo": 2364, "Omphile": 2205, "Lesedi": 2092, "Rethabile": 2050, "Amogelang": 1849, "Onthatile": 1810},
    2019: {"Melokuhle": 3418, "Enzokuhle": 3273, "Amahle": 2534, "Lethabo": 2420, "Omphile": 2350, "Okuhle": 2313, "Lesedi": 2154, "Lethokuhle": 2079, "Lisakhanya": 2077, "Rethabile": 1951},
    2020: {"Melokuhle": 4347, "Amahle": 2523, "Enzokuhle": 2370, "Lisakhanya": 2327, "Lethabo": 2319, "Omphile": 2300, "Lesedi": 2236, "Okuhle": 2225, "Lethokuhle": 2222, "Rethabile": 2094},
    2021: {"Melokuhle": 3784, "Omphile": 2500, "Iminathi": 2387, "Lisakhanya": 2369, "Lethabo": 2336, "Amahle": 2103, "Lesedi": 2098, "Rethabile": 2035, "Lethokuhle": 2032, "Asemahle": 1844},
    2022: {"Onalerona": 3459, "Melokuhle": 3191, "Zanokuhle": 2335, "Lisakhanya": 2302, "Omphile": 2262, "Lethabo": 2255, "Lesedi": 2002, "Amahle": 1963, "Iminathi": 1914, "Rethabile": 1906},
    2023: {"Onalerona": 2836, "Melokuhle": 2463, "Lisakhanya": 2298, "Zanokuhle": 2273, "Lethabo": 2093, "Lesedi": 2010, "Omphile": 1909, "Amahle": 1778, "Naledi": 1771, "Nkanyezi": 1694},
    2024: {"Onalerona": 2289, "Zanokuhle": 2223, "Melokuhle": 2108, "Lisakhanya": 2097, "Lethabo": 1934, "Nkanyezi": 1824, "Onthatile": 1765, "Lesedi": 1745, "Omphile": 1725, "Olwemihla": 1591},
}
ZA_NOT_FIRST = {"Precious", "Princess", "Blessing", "Gift", "Prince", "Angel", "Faith", "Hope", "Grace", "Jayden", "Dlamini", "Nkosi", "Ndlovu", "Khumalo"}


def _fill_shared(window, girls, boys, folded_year, year, girl_rows, boy_rows) -> None:
    """Add a sexed top where the same spelling can be given to girls and to boys.

    The combined year is the sum. The two sex lists stay separate.
    """
    for name, count in girl_rows.items():
        window[year][name] += count
        girls[year][name] += count
        folded_year[fold(name)][year] += count
    for name, count in boy_rows.items():
        window[year][name] += count
        boys[year][name] += count
        folded_year[fold(name)][year] += count


def build_south_africa() -> dict:
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    for year in range(2017, 2025):
        if len(ZA_GIRLS[year]) != 10 or len(ZA_BOYS[year]) != 10:
            raise SystemExit(f"ZA {year} is not a top 10 of each sex")
        _fill_shared(window, girls, boys, folded_year, year, ZA_GIRLS[year], ZA_BOYS[year])
    if boys[2017]["Enzokuhle"] != 2832 or boys[2017]["Lethabo"] != 2824 or girls[2017]["Enzokuhle"] != 2587:
        raise SystemExit("ZA 2017 leaders drifted")
    if boys[2024]["Lethabo"] != 2791 or girls[2024]["Onalerona"] != 2289 or girls[2023]["Onalerona"] != 2836:
        raise SystemExit("ZA later leaders drifted")
    if sum(window[2017].values()) != 43907 or sum(window[2024].values()) != 36472:
        raise SystemExit(f"ZA published top drifted: {sum(window[2017].values())} {sum(window[2024].values())}")
    present = {name for year_rows in window.values() for name in year_rows}
    leaked = ZA_NOT_FIRST & present
    if leaked:
        raise SystemExit(f"ZA included a second name or a surname: {sorted(leaked)}")
    bar = common_bar(sum(window[2017].values()))
    if bar != 40:
        raise SystemExit(f"ZA bar is {bar}, not the floor of 40")
    origin_of: dict[str, str] = {}
    cat_of = classify(folded_year, {}, 2017, bar, "ZA", origin_of)
    if origin_of:
        raise SystemExit(f"ZA origins {origin_of}")
    rows, girl_rows, boy_rows = finish_register(
        "ZA", window, girls, boys, cat_of, 2017, 2024,
        {
            "LETHABO": "traditional",
            "ENZOKUHLE": "traditional",
            "MELOKUHLE": "traditional",
            "JUNIOR": "traditional",
            "LESEDI": "traditional",
            "ONALERONA": "modern",
            "NKAZIMULO": "modern",
            "OKUHLE": "modern",
            "OLWEMIHLA": "modern",
            "LEANO": "modern",
        },
        30_000, 60_000, origin_of,
    )
    by_period = {row["period"]: row for row in rows}
    opening = local_share(rows[0])
    latest = local_share(rows[-1])
    shift = round(latest - opening, 1)
    if (
        by_period["2017"]["births"] != 43907
        or by_period["2017"]["traditional"] != 100.0
        or by_period["2017"]["modern"] != 0.0
        or by_period["2017"]["foreign"] != 0.0
        or by_period["2024"]["births"] != 36472
        or by_period["2024"]["foreign"] != 0.0
        or by_period["2024"]["unclassified"] != 0.0
        or opening != 100.0
        or latest != 100.0
        or shift != 0.0
    ):
        raise SystemExit(f"ZA shares drifted: 2017 {by_period['2017']} 2024 {by_period['2024']} {opening} {latest} {shift}")
    print("ZA pins checked")
    print_snapshot("ZA", rows, (2017, 2024))
    return with_sex(
        {
            "iso2": "ZA",
            "name": "South Africa",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 10",
            "continent": "africa",
            "confidence_note": "Grade B. Statistics South Africa publishes the national top 10 of first forenames for girls and for boys. It is not every birth. The categories are a reading of the spellings, not a Statistics South Africa classification.",
            "grain_note": "National top 10 of first forenames on recorded live births, girls and boys, 2017–2024. The year includes some births registered late. A second forename is not included. A surname is not included.",
            "vintage_note": bar_sentence(bar, 2017) + " Enzokuhle, Lethabo, Melokuhle, and Junior clear that bar in 2017, so they are traditional. Onalerona, Nkazimulo, and Olwemihla join the top later and are modern. The denominator is this top 10, not every birth.",
            "denominator": "Published counts in the national top 10 of first forenames, both sexes. A second forename is not added. A surname is not added. A name outside that top is absent, not set to zero. The count of all recorded births is not the denominator. A province is not added.",
            "sources": [
                {
                    "label": "Statistics South Africa, Recorded live births (P0305), 2017–2024",
                    "url": "https://www.statssa.gov.za/?page_id=1854&PPN=P0305",
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the national top 10 of first forenames in Statistics South Africa’s Recorded live births (P0305), girls and boys, for 2017–2024. The same table prints a second forename and a surname. Those columns are not used. Precious, Princess, and Dlamini stay out. Junior is in the first-name column and stays in.",
                "The 2017 release says the earlier releases counted a forename without saying whether it was the first or the middle name. 2014, 2015, and 2016 stay out. The year is the year of that recorded-live-births release. It includes some births from an earlier year that were registered late. It is not every birth. 2025 was not opened. A province table is not added to the national table.",
                f"The denominator is this published top, not every recorded birth. In 2017 the published top is {by_period['2017']['births']:,} children. In 2024 it is {by_period['2024']['births']:,}. A name outside the top 10 is absent, not set to zero. A spelling given to girls and to boys is added once for the year and kept separate on Girls and Boys.",
                f"The bands are ruleset v1. The bar is {bar}. Enzokuhle had 2,832 boys and Lethabo 2,824 in 2017, so both are traditional. Junior is in that top and is traditional. Onalerona, Nkazimulo, Okuhle, Leano, and Olwemihla are not in the 2017 top, so they are modern. English, Afrikaans, and the Nguni and Sotho languages of the country stay local. In 2017 traditional is {by_period['2017']['traditional']:.1f}. In 2024 traditional is {by_period['2024']['traditional']:.1f} and modern is {by_period['2024']['modern']:.1f}. Foreign is 0.",
                "Girls and boys use the same categories. The commonness test is run on both sexes together. Lethabo, Melokuhle, and Omphile are in both tops and stay one spelling. A province is not drawn.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


TR_DIR = RAW / "turkey"
TR_PAGE = "https://nip.tuik.gov.tr/?value=YeniDoganIsimleri"
# value1 is the sex on the newborn table. 1 is boys, 2 is girls.
# The living-name table is a different page and is not downloaded.
TR_FILES = (
    ("boys.xlsx", "https://nip.tuik.gov.tr/Export/ExportExcel?name=YeniDoganIsimleri&value1=1", "Erkek"),
    ("girls.xlsx", "https://nip.tuik.gov.tr/Export/ExportExcel?name=YeniDoganIsimleri&value1=2", "Kadın"),
)
TR_TIES = {
    (2020, "b"): (("AYAZ", 3451, 15), ("MUHAMMED", 3451, 15)),
    (2023, "b"): (("ALPEREN", 2532, 24), ("YİĞİT", 2532, 24)),
    (2021, "g"): (("ESİLA", 2324, 26), ("İKRA", 2324, 26)),
}


def ensure_turkey() -> None:
    TR_DIR.mkdir(parents=True, exist_ok=True)
    for name, url, _sex in TR_FILES:
        dest = TR_DIR / name
        if dest.exists() and dest.stat().st_size > 8000 and dest.read_bytes().startswith(b"PK"):
            continue
        body = read_https(url, 60, {"User-Agent": BROWSER})
        if not body.startswith(b"PK"):
            raise SystemExit(f"TR {name} is not the workbook")
        dest.write_bytes(body)


def parse_turkey(path: Path, sex_label: str) -> dict[int, dict[str, tuple[int, int]]]:
    import openpyxl

    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb.active
    header = [cell.value for cell in next(ws.iter_rows(min_row=2, max_row=2))]
    if header[:6] != ["Doğum Yılı", "Düzey", "İsim", "Cinsiyet", "Sayı", "Sıra"]:
        raise SystemExit(f"TR {path.name} header is {header[:6]}")
    by_year: dict[int, dict[str, tuple[int, int]]] = defaultdict(dict)
    for row in ws.iter_rows(min_row=3, values_only=True):
        if row[0] is None:
            continue
        year, level, name, sex, count, rank = row
        if level != "TÜRKİYE":
            raise SystemExit(f"TR {path.name} {year} is {level}, not the national row")
        if sex != sex_label:
            raise SystemExit(f"TR {path.name} {year} {name} is {sex}")
        year = int(year)
        count = int(count)
        rank = int(rank)
        if name in by_year[year]:
            raise SystemExit(f"TR {year} repeats {name}")
        by_year[year][name] = (count, rank)
    return by_year


def build_turkey() -> dict:
    ensure_turkey()
    window = defaultdict(lambda: defaultdict(int))
    girls = defaultdict(lambda: defaultdict(int))
    boys = defaultdict(lambda: defaultdict(int))
    folded_year = defaultdict(lambda: defaultdict(int))
    parsed = {}
    for filename, _url, sex_label in TR_FILES:
        code = "b" if sex_label == "Erkek" else "g"
        parsed[code] = parse_turkey(TR_DIR / filename, sex_label)
    years = sorted(set(parsed["b"]) | set(parsed["g"]))
    if years != list(range(2018, 2026)):
        raise SystemExit(f"TR years are {years}")
    for year in years:
        for code, store in (("b", boys), ("g", girls)):
            rows = parsed[code][year]
            ranks = sorted(rank for _count, rank in rows.values())
            if ranks[0] != 1 or ranks[-1] != 30 or len(rows) not in {30, 31}:
                raise SystemExit(f"TR {year} {code} is not the top 30: {len(rows)} rows, ranks {ranks[0]}–{ranks[-1]}")
            if len(rows) == 31:
                tied = tuple(
                    (name, count, rank)
                    for name, (count, rank) in sorted(rows.items(), key=lambda item: (item[1][1], item[0]))
                    if sum(1 for _n, pair in rows.items() if pair[1] == rank) > 1
                )
                if tied != TR_TIES[(year, code)]:
                    raise SystemExit(f"TR {year} {code} tie is {tied}")
            elif (year, code) in TR_TIES:
                raise SystemExit(f"TR {year} {code} lost its tie")
            for name, (count, _rank) in rows.items():
                if count < 40:
                    raise SystemExit(f"TR {year} {name} is under the floor: {count}")
                window[year][name] += count
                store[year][name] += count
                folded_year[fold(name)][year] += count
        shared = set(map(fold, boys[year])) & set(map(fold, girls[year]))
        if shared:
            raise SystemExit(f"TR {year} uses one spelling for both sexes: {sorted(shared)[:5]}")
    if boys[2025]["ALPARSLAN"] != 7509 or girls[2025]["ALYA"] != 8739:
        raise SystemExit("TR 2025 is not the portal top")
    if boys[2025]["GÖKTUĞ"] != 6029 or girls[2025]["DEFNE"] != 7716:
        raise SystemExit("TR 2025 ranks 2 drifted")
    if boys[2018]["YUSUF"] != 9583 or girls[2018]["ZEYNEP"] != 14183:
        raise SystemExit("TR 2018 is not the portal top")
    if boys[2018]["ALPARSLAN"] != 2645 or girls[2018]["ALYA"] != 2991:
        raise SystemExit("TR 2018 Alparslan or Alya drifted")
    if "GÖKTUĞ" in boys[2018] or "GÖKÇE" in girls[2018]:
        raise SystemExit("TR put a later name into 2018")
    if sum(window[2018].values()) != 266397 or sum(window[2025].values()) != 211258:
        raise SystemExit(f"TR sums are {sum(window[2018].values())} and {sum(window[2025].values())}")
    bar = common_bar(sum(window[2018].values()))
    if bar != 40:
        raise SystemExit(f"TR bar moved off 40: {bar}")
    origin_of: dict[str, str] = {}
    lookup = {name: "foreign" for name in origin_of}
    cat_of = classify(folded_year, lookup, 2018, bar, "TR", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "TR", window, girls, boys, cat_of, 2018, 2025,
        {
            "YUSUF": "traditional",
            "ZEYNEP": "traditional",
            "ALPARSLAN": "traditional",
            "ALYA": "traditional",
            "DEFNE": "traditional",
            "GOKTUG": "modern",
            "METEHAN": "modern",
            "MIRAN": "modern",
            "GOKCE": "modern",
            "UMAY": "modern",
            "ATLAS": "modern",
        },
        200_000, 280_000, origin_of,
    )
    by_period = {row["period"]: row for row in rows}
    if by_period["2018"]["traditional"] != 100.0 or by_period["2018"]["foreign"] != 0:
        raise SystemExit(f"TR 2018 bands drifted: {by_period['2018']}")
    if by_period["2021"]["traditional"] != 84.9 or by_period["2021"]["modern"] != 15.1:
        raise SystemExit(f"TR 2021 bands drifted: {by_period['2021']}")
    if by_period["2025"]["traditional"] != 59.5 or by_period["2025"]["modern"] != 40.5 or by_period["2025"]["foreign"] != 0:
        raise SystemExit(f"TR 2025 bands drifted: {by_period['2025']}")
    print(
        "TR pins checked",
        by_period["2025"]["births"],
        by_period["2025"]["traditional"],
        by_period["2025"]["modern"],
    )
    return with_sex(
        {
            "iso2": "TR",
            "name": "Turkey",
            "granularity": "year",
            "confidence": "B",
            "coverage": "top 30",
            "continent": "europe",
            "confidence_note": "Official population register, Turkish Statistical Institute. The file is the national top 30 of names given to babies, not every birth. The categories are a reading of the spellings, not an institute classification.",
            "grain_note": "Annual national top 30 of each sex, 2018–2025, level Türkiye. A province is not added. The stock of names in the living register is not used.",
            "vintage_note": bar_sentence(bar, 2018) + " The denominator is that top 30, not every birth. Yusuf, Zeynep, Alparslan, Alya, and Defne are already in the 2018 top, so they stay traditional. Göktuğ, Metehan, Miran, Gökçe, Umay, and Atlas join later and are modern. This top has no foreign list.",
            "denominator": "Published counts in the institute’s national top 30 of each sex. A name outside that top is absent, not set to zero. A province is not added. The table of names in use among the whole population is a living stock and is not used. The birth bulletin is not mixed in.",
            "sources": [
                {
                    "label": "Turkish Statistical Institute, most given baby names, national top 30, 2018–2025",
                    "url": TR_PAGE,
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the institute’s national top 30 of names given to babies, girls and boys, from 2018 to 2025. The level is Türkiye. A province is not added. The other table, of names most used in the whole population, is a living stock and is not used. The birth bulletin is a second reading and is not mixed in. In 2025 the portal counts Alparslan at 7,509 and Alya at 8,739. 2026 is not in the file.",
                "A tie keeps both spellings at that rank, and the list still ends at rank 30, so that year has 31 names. In 2020 Ayaz and Muhammed are both 3,451 at rank 15. In 2023 Alperen and Yiğit are both 2,532 at rank 24. In 2021 İkra and Esila are both 2,324 at rank 26. A compound such as Ömer Asaf stays one name.",
                "The denominator is the published top. A name that never reaches it is absent, not set to zero. The total of all births is not the denominator. In 2018 the published top is 266,397 children. In 2025 it is 211,258.",
                f"The bands are ruleset v1. A name given to at least {bar} children in 2018 is traditional. Yusuf, Zeynep, Alparslan, Alya, and Defne are. A name that joins the top later is modern. Göktuğ, Metehan, Miran, Gökçe, Umay, and Atlas are modern. Turkish and the shared European stock stay local. This top has no foreign list.",
                "Girls and boys are in the file. They use the same categories. The commonness test is run on both sexes together. The two sexes do not share a spelling in one year.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


US_DIR = RAW / "united-states"
US_URL = "https://www.ssa.gov/oact/babynames/names.zip"
US_TOTALS = {
    1880: 201484, 1881: 192688, 1882: 221533, 1883: 216945, 1884: 243460, 1885: 240854, 1886: 255316, 1887: 247391,
    1888: 299474, 1889: 288946, 1890: 301401, 1891: 286673, 1892: 334374, 1893: 325223, 1894: 338690, 1895: 351020,
    1896: 357483, 1897: 346957, 1898: 381454, 1899: 339233, 1900: 450258, 1901: 345812, 1902: 386733, 1903: 381200,
    1904: 403484, 1905: 423923, 1906: 428451, 1907: 465390, 1908: 488648, 1909: 511224, 1910: 590711, 1911: 644279,
    1912: 988061, 1913: 1137112, 1914: 1416343, 1915: 1832427, 1916: 1934414, 1917: 2006749, 1918: 2171111, 1919: 2110239,
    1920: 2262645, 1921: 2334507, 1922: 2289157, 1923: 2302468, 1924: 2381614, 1925: 2333303, 1926: 2295906, 1927: 2319346,
    1928: 2260931, 1929: 2192176, 1930: 2223305, 1931: 2104393, 1932: 2111305, 1933: 1999456, 1934: 2076821, 1935: 2089928,
    1936: 2077595, 1937: 2130692, 1938: 2212603, 1939: 2203464, 1940: 2302700, 1941: 2436437, 1942: 2731880, 1943: 2822590,
    1944: 2690098, 1945: 2652945, 1946: 3195328, 1947: 3602365, 1948: 3452526, 1949: 3484816, 1950: 3503316, 1951: 3683696,
    1952: 3797968, 1953: 3853600, 1954: 3980666, 1955: 4015166, 1956: 4123005, 1957: 4202087, 1958: 4134028, 1959: 4157980,
    1960: 4154261, 1961: 4142690, 1962: 4035375, 1963: 3958585, 1964: 3887553, 1965: 3625307, 1966: 3475638, 1967: 3394836,
    1968: 3378363, 1969: 3475190, 1970: 3606373, 1971: 3432270, 1972: 3142852, 1973: 3016785, 1974: 3039868, 1975: 3019218,
    1976: 3034106, 1977: 3176366, 1978: 3173696, 1979: 3326804, 1980: 3444258, 1981: 3459237, 1982: 3507772, 1983: 3463173,
    1984: 3488665, 1985: 3569038, 1986: 3557062, 1987: 3605616, 1988: 3695137, 1989: 3844480, 1990: 3952585, 1991: 3895335,
    1992: 3841340, 1993: 3770400, 1994: 3717784, 1995: 3662249, 1996: 3647307, 1997: 3625850, 1998: 3678315, 1999: 3693973,
    2000: 3780037, 2001: 3743505, 2002: 3738396, 2003: 3802494, 2004: 3821229, 2005: 3845147, 2006: 3956482, 2007: 3998031,
    2008: 3931088, 2009: 3820687, 2010: 3696271, 2011: 3658318, 2012: 3657999, 2013: 3646327, 2014: 3707226, 2015: 3701841,
    2016: 3669760, 2017: 3577417, 2018: 3517232, 2019: 3472582, 2020: 3342625, 2021: 3390343, 2022: 3386139, 2023: 3315158,
    2024: 3343078, 2025: 3315343,
}


def read_united_states() -> tuple[dict, dict, dict]:
    """National year files, one spelling, one sex, one count.

    The office zip is names.zip. A line with a state or a fourth field is
    the state file and is refused. A count under 5 is already absent.
    """
    paths = sorted(US_DIR.glob("yob*.txt"))
    got = {int(path.stem[3:]) for path in paths if path.stem[3:].isdigit()}
    if got != set(range(1880, 2026)):
        missing = sorted(set(range(1880, 2026)) - got)
        raise SystemExit(
            f"US national year files are incomplete ({missing[:8]}). "
            f"The file is {US_URL}. An HTML refusal is not saved."
        )
    window: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    girls: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    boys: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for path in paths:
        year = int(path.stem[3:])
        if year not in range(1880, 2026):
            continue
        seen: set[tuple[str, str]] = set()
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            parts = line.split(",")
            if len(parts) != 3:
                raise SystemExit(f"US {year} is not the national file: {line!r}")
            name, sex, raw = parts
            if sex not in {"F", "M"} or not name:
                raise SystemExit(f"US {year} has a row that is not a name and a sex: {line!r}")
            count = int(raw)
            if count < 5:
                raise SystemExit(f"US {year} {name} is under 5, which this file does not publish")
            key = (name, sex)
            if key in seen:
                raise SystemExit(f"US {year} repeats {name} {sex}")
            seen.add(key)
            window[year][name] += count
            (girls if sex == "F" else boys)[year][name] += count
    return window, girls, boys


def build_united_states() -> dict:
    """National Social Security card applications, 1880–2025.

    Names given fewer than five times are already absent. The state file
    and the territory file are different cuts and are not added. Counts
    before 1937 are applications, and many people born then never applied.
    """
    window, girls, boys = read_united_states()
    for year, total in US_TOTALS.items():
        if sum(window[year].values()) != total:
            raise SystemExit(f"US {year} published total drifted: {sum(window[year].values())} != {total}")
    if (
        girls[1880]["Mary"] != 7065
        or boys[1880]["John"] != 9655
        or boys[1880]["William"] != 9532
        or girls[1880]["Emma"] != 2003
        or girls[1880]["Olivia"] != 44
        or boys[1880]["Noah"] != 103
        or girls[1880].get("Liam", 0) != 0
        or boys[1880].get("Liam", 0) != 0
        or boys[2024]["Liam"] != 22252
        or girls[2024].get("Liam", 0) != 36
        or girls[2024]["Olivia"] != 14772
        or boys[2024].get("Olivia", 0) != 16
        or boys[2025]["Liam"] != 20818
        or boys[2025]["Noah"] != 20358
        or girls[2025]["Olivia"] != 13544
        or girls[2025]["Charlotte"] != 13400
        or girls[2025]["Emma"] != 12754
    ):
        raise SystemExit("US leaders drifted")
    folded_year: dict[str, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    for year, rows in window.items():
        for name, count in rows.items():
            folded_year[fold(name)][year] += count
    bar = common_bar(sum(window[1880].values()))
    if bar != 40:
        raise SystemExit(f"US bar drifted to {bar}")
    origin_of: dict[str, str] = {}
    cat_of = classify(folded_year, {}, 1880, bar, "US", origin_of)
    rows, girl_rows, boy_rows = finish_register(
        "US", window, girls, boys, cat_of, 1880, 2025,
        {
            fold("Mary"): "traditional",
            fold("John"): "traditional",
            fold("Emma"): "traditional",
            fold("Noah"): "traditional",
            fold("Olivia"): "traditional",
            fold("Liam"): "modern",
            fold("Mateo"): "modern",
            fold("Sofia"): "modern",
        },
        180_000, 4_300_000, origin_of,
    )
    by_period = {row["period"]: row for row in rows}
    if (
        by_period["1880"]["births"] != 201_484
        or by_period["1880"]["traditional"] != 92.5
        or by_period["1880"]["modern"] != 7.5
        or by_period["1880"]["foreign"] != 0
        or by_period["1950"]["births"] != 3_503_316
        or by_period["1950"]["traditional"] != 52.6
        or by_period["1950"]["modern"] != 47.4
        or by_period["2024"]["births"] != 3_343_078
        or by_period["2025"]["births"] != 3_315_343
        or by_period["2025"]["traditional"] != 23.7
        or by_period["2025"]["modern"] != 76.2
        or by_period["2025"]["foreign"] != 0.1
        or by_period["2025"]["unclassified"] != 0.0
        or girl_rows[0]["births"] != 90_994
        or boy_rows[0]["births"] != 110_490
        or girl_rows[-1]["births"] != 1_607_267
        or boy_rows[-1]["births"] != 1_708_076
    ):
        raise SystemExit(f"US bands drifted: {by_period['1880']} {by_period['2025']}")
    print("US pins checked", by_period["2025"]["births"], by_period["2025"]["traditional"], by_period["2025"]["modern"])
    print_snapshot("US", rows, (1880, 2025))
    return with_sex(
        {
            "iso2": "US",
            "name": "United States",
            "granularity": "year",
            "confidence": "B",
            "coverage": "≥5",
            "continent": "north-america",
            "confidence_note": "Grade B. Social Security card applications for people born in the United States, not the birth register. A name given fewer than five times is left out. Many people born before 1937 never applied. The categories are a reading of the spellings, not an office classification.",
            "grain_note": "Annual national file, girls and boys, 1880 to 2025. Names under five are omitted, not set to zero. A state is not added. A territory is not added.",
            "vintage_note": bar_sentence(bar, 1880) + " John, Mary, William, Emma, Noah, and Olivia already clear that bar, so they stay traditional. Liam is absent in 1880 and first clears it in 1963, so Liam is modern. Mateo and Sofia join later and are modern. English and the shared European stock stay local. The language reading does not move a name the bar already placed.",
            "denominator": "Published national counts of Social Security card applications, by year of birth. A name given fewer than five times is absent, not set to zero. The total of all births is not the denominator. The state file and the territory file are not added.",
            "sources": [
                {
                    "label": "Social Security Administration, national names from card applications, 1880–2025",
                    "url": US_URL,
                },
                {"label": "Ruleset v1", "url": GITHUB_RULES},
            ],
            "methodology": [
                "The counts are the Social Security Administration’s national file of first names on card applications, by year of birth, from 1880 to 2025. Each year file is a spelling, a sex, and a count. A name given fewer than five times is already absent. The office zip returned 403 from this machine on 26 December 2026, so the counts are the national year files of that May 2026 release. The 1880 file still opens Mary, F, 7,065, which is the national file and not a later edition of the counts.",
                "The state file is a different cut and is not added. The territory file is not added. In 2024 the national file counts Liam at 22,252 boys and 36 girls. A press pair that prints 22,288 and 22,252 is those two cuts of this file, and neither reprint is the source.",
                "These are applications, not every birth. Many people born before 1937 never applied for a card, so the early years are a smaller pool. The denominator is the published file. In 1880 it is 201,484 applications. In 2025 it is 3,315,343.",
                "The vintage bar is 1880. The scaled share of 100 children in France in 1950 is under 40, so the bar stays at 40. John had 9,655 boys that year and Mary had 7,065 girls. Emma, Noah, and Olivia also clear 40, so they are traditional. Liam does not appear in 1880. The name first reaches 40 in 1963, so Liam is modern. Mateo and Sofia are modern.",
                "Girls and boys are in the file. They use the same categories. The commonness test is run on both sexes together. English and the shared European stock stay local. A spelling under the bar from another language is foreign. There is no separate foreign list.",
            ],
            "categories": CATS,
            "ruleset": "v1",
            "series": rows,
        },
        girl_rows,
        boy_rows,
    )


def listed_on_page(payload: dict) -> bool:
    """List a register when the pool is deep enough and the file has more than one year.

    A complete register counts. A floor such as ≥10 or ≥200 counts. A top 50 or a top 100 counts.
    Europe also lists a top 30 when the file covers more than five years.
    A top 20, a top 10, a top 5, or a single year stays off Europe.
    South America and Asia also list a top 20 when the file covers more than five years.
    A top 10 stays off those maps. Africa still lists a top 10 over more than five years,
    and the index drops every African register when fewer than five would be listed.
    """
    years = {row["period"][:4] for row in payload["series"]}
    if len(years) < 2:
        return False
    coverage = payload.get("coverage") or ""
    if not coverage or coverage.startswith("≥"):
        return True
    if coverage.startswith("top "):
        try:
            depth = int(coverage.split()[1])
        except ValueError:
            return False
        if depth >= 50:
            return True
        continent = payload.get("continent")
        if depth >= 30 and len(years) > 5 and continent == "europe":
            return True
        if depth >= 20 and len(years) > 5 and continent in {"south-america", "asia"}:
            return True
        if depth >= 10 and len(years) > 5 and continent == "africa":
            return True
    return False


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
    scotland = build_scotland(rules["lookup"]["SC"], rules["origins"]["SC"])
    northern_ireland = build_northern_ireland(rules["lookup"]["NI"], rules["origins"]["NI"])
    poland = build_poland(rules["lookup"]["PL"], rules["origins"]["PL"])
    slovenia = build_slovenia(rules["lookup"]["SI"], rules["origins"]["SI"])
    latvia = build_latvia(rules["lookup"]["LV"], rules["origins"]["LV"])
    norway = build_norway({})
    germany = build_germany()
    denmark = build_denmark()
    spain = build_spain()
    italy = build_italy()
    netherlands = build_netherlands()
    slovakia = build_slovakia()
    hungary = build_hungary()
    finland = build_finland()
    czechia = build_czechia()
    croatia = build_croatia()
    turkey = build_turkey()
    portugal = build_portugal()
    luxembourg = build_luxembourg()
    iceland = build_iceland()
    bulgaria = build_bulgaria()
    romania = build_romania()
    brazil = build_brazil()
    japan = build_japan()
    chile = build_chile()
    korea = build_korea()
    argentina = build_argentina()
    belgium = build_belgium()
    ecuador = build_ecuador()
    south_africa = build_south_africa()
    united_states = build_united_states()
    payloads = (
        france, ireland, england, scotland, northern_ireland,
        austria, switzerland, poland, sweden, slovenia, latvia, norway,
        germany, denmark, spain, italy, netherlands, slovakia, hungary, finland,
        czechia, croatia, turkey, portugal, luxembourg, iceland, bulgaria, romania, brazil,
        japan, chile, korea, argentina, belgium, ecuador, south_africa,
        united_states,
    )
    for payload in payloads:
        if payload["granularity"] != "year":
            raise SystemExit(f"{payload['iso2']} is not annual. A quarter needs three published months.")
        if any("-Q" in row["period"] for row in payload["series"]):
            raise SystemExit(f"{payload['iso2']} contains a quarter that was not published as three months")
        attach_reading(payload)
        if payload["iso2"] == "EC":
            ecuador_notes(payload)
        write_country(payload)
    listed = [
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
            **({"coverage": payload["coverage"]} if payload.get("coverage") else {}),
            **({"continent": payload["continent"]} if payload.get("continent") else {}),
            "points": study_points(payload),
        }
        for payload in payloads
        if listed_on_page(payload)
    ]
    # One African file is not a continent. The button waits for five registers.
    if sum(row.get("continent") == "africa" for row in listed) < 5:
        listed = [row for row in listed if row.get("continent") != "africa"]
    index = {
        "featured": "FR",
        "ruleset": "v1",
        "updated": "2026-12-23",
        "sample": True,
        "grain_rule": "The grain is the year the register publishes.",
        "continuity_rule": CONTINUITY_NOTE,
        "origin_rule": ORIGIN_NOTE,
        "bar_rule": (
            "Common means the share of 100 children in France in 1950, scaled to that register's baseline year, "
            "and never fewer than 40 children. A name under the bar is still read. "
            "A language of the country stays local. Another language is foreign. "
            "The reading is not a religion and not a race."
        ),
        "countries": listed,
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
