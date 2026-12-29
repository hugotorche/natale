#!/usr/bin/env python3
"""Write the Japanese readings used only by Across countries.

The Names tab keeps data/readings/jp.json: the first reading printed beside a
kanji, or the kana spelling romanized from itself. This file adds further
sourced readings so a kanji writing can meet a Latin spelling.

A reading is kept only when a source prints it for that exact writing:
- the Meiji Yasuda survey, on the title page or in the reading tables that
  list the main writings of a reading;
- JMnedict, the EDRDG Japanese names dictionary, when the entry is a given
  name and the kanji form is exactly the spelling in the history file.

A kana spelling is romanized from itself. A writing with no sourced reading
is left out. Several sourced readings are all kept. Nothing here changes a
count.
"""

from __future__ import annotations

import gzip
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import build_sample as sample  # noqa: E402
import jp_readings  # noqa: E402

OUT = ROOT / "data" / "readings" / "jp-across.json"
DICT = ROOT / "pipeline" / "raw" / "jmnedict" / "JMnedict.xml.gz"
DICT_URL = "https://www.edrdg.org/pub/Nihongo/JMnedict.xml.gz"

GIVEN = {"&fem;", "&masc;", "&given;", "&unclass;"}
WRITING = re.compile(r"[\u4e00-\u9fff\u3005\u3040-\u30ffー]{1,8}")
READING_BLOCK = re.compile(
    r"([ァ-ヶー]{2,12})\s*[（(]([^）)]{0,120})[）)]"
)
GLOBAL_LINE = re.compile(
    r"([ァ-ヶー]{2,12})\s+([^\n]{1,40}?)\s+第"
)


def history_names() -> set[str]:
    history = json.loads((ROOT / "data" / "history" / "jp.json").read_text(encoding="utf-8"))
    return {row[0] for row in history.get("names") or []}


def add(table: dict[str, list[str]], name: str, romaji: str | None) -> None:
    if not name or not romaji:
        return
    bucket = table.setdefault(name, [])
    if romaji not in bucket:
        bucket.append(romaji)


def survey_readings(names: set[str]) -> dict[str, list[str]]:
    from pypdf import PdfReader

    found: dict[str, list[str]] = {}
    printed = json.loads((ROOT / "data" / "readings" / "jp.json").read_text(encoding="utf-8"))
    for sex in ("b", "g", "all"):
        for name, romaji in (printed.get(sex) or {}).items():
            if name in names:
                add(found, name, romaji)
    years = sorted(set(sample.JP_EARLY_PDFS) | set(sample.JP_PDFS))
    for year in years:
        path = sample.load_japan_pdf(year)
        reader = PdfReader(str(path))
        for page in reader.pages:
            text = jp_readings.ascii_digits(page.extract_text() or "")
            if "読み方" not in text and "表記" not in text and "ルカ" not in text:
                continue
            for match in READING_BLOCK.finditer(text):
                romaji = jp_readings.romanize(match.group(1))
                for writing in WRITING.findall(match.group(2)):
                    if writing in names and not jp_readings.is_kana(writing):
                        add(found, writing, romaji)
    return found


def ensure_dictionary() -> Path:
    if DICT.exists() and DICT.stat().st_size > 1_000_000 and DICT.read_bytes()[:2] == b"\x1f\x8b":
        return DICT
    print(f"downloading {DICT_URL}")
    body = sample.read_https(DICT_URL, 180, {"User-Agent": "natale-sample/0.1"})
    if not body.startswith(b"\x1f\x8b"):
        raise SystemExit("JMnedict download is not the gzip dictionary")
    DICT.parent.mkdir(parents=True, exist_ok=True)
    DICT.write_bytes(body)
    return DICT


def dictionary_readings(names: set[str]) -> dict[str, dict[str, list[str]]]:
    found: dict[str, dict[str, list[str]]] = {"b": {}, "g": {}}
    kebs: list[str] = []
    reads: list[str] = []
    types: list[str] = []
    in_entry = False
    with gzip.open(ensure_dictionary(), "rt", encoding="utf-8") as text:
        for line in text:
            if "<entry>" in line:
                kebs, reads, types = [], [], []
                in_entry = True
            elif not in_entry:
                continue
            elif "<keb>" in line:
                kebs.append(line.split("<keb>", 1)[1].split("</keb>", 1)[0])
            elif "<reb>" in line:
                reads.append(line.split("<reb>", 1)[1].split("</reb>", 1)[0])
            elif "<name_type>" in line:
                types.append(line.split("<name_type>", 1)[1].split("</name_type>", 1)[0])
            elif "</entry>" in line:
                in_entry = False
                if not any(kind in GIVEN for kind in types):
                    continue
                romaji = []
                for kana in reads:
                    word = jp_readings.romanize(kana)
                    if word and word not in romaji:
                        romaji.append(word)
                if not romaji:
                    continue
                female = "&fem;" in types
                male = "&masc;" in types
                sexes = []
                if male or not female:
                    sexes.append("b")
                if female or not male:
                    sexes.append("g")
                for keb in kebs:
                    if keb not in names:
                        continue
                    for sex in sexes:
                        for word in romaji:
                            add(found[sex], keb, word)
    return found


def main() -> None:
    jp_readings.check_pins()
    names = history_names()
    survey = survey_readings(names)
    dictionary = dictionary_readings(names)
    tables = {"b": {}, "g": {}}
    survey_used = 0
    dictionary_used = 0
    ambiguous = 0
    for name in sorted(names):
        if jp_readings.is_kana(name):
            for sex in tables:
                add(tables[sex], name, jp_readings.romanize(name))
            continue
        if survey.get(name):
            for sex in tables:
                for romaji in survey[name]:
                    add(tables[sex], name, romaji)
            survey_used += 1
            continue
        used = False
        too_many = False
        for sex in tables:
            readings = dictionary[sex].get(name) or []
            # One or two dictionary readings can be used. A longer list is not a
            # reading of this register, and matching every rare reading adds noise.
            if 1 <= len(readings) <= 2:
                for romaji in readings:
                    add(tables[sex], name, romaji)
                used = True
            elif len(readings) > 2:
                too_many = True
        if used:
            dictionary_used += 1
        elif too_many:
            ambiguous += 1
    combined = {}
    for name in names:
        readings = []
        for sex in ("b", "g"):
            for romaji in tables[sex].get(name, []):
                if romaji not in readings:
                    readings.append(romaji)
        if readings:
            combined[name] = readings
    # The survey prints ルカ beside 瑠夏 and 瑠花, and its English line is Luka.
    for name, romaji in (("瑠花", "Ruka"), ("瑠夏", "Ruka"), ("依茉", "Ema"), ("咲茉", "Ema")):
        if name in names and romaji not in tables["g"].get(name, []):
            raise SystemExit(f"{name} is missing the sourced reading {romaji}")
    if "Ruka" in tables["b"].get("琉翔", []):
        raise SystemExit("琉翔 keeps a girls' reading on the boys' list")
    if "Ren" in combined.get("乃愛", []):
        raise SystemExit("乃愛 was given Ren, which the survey does not print for that writing")
    payload = {
        "source": (
            "Meiji Yasuda name survey, printed readings and the main writings "
            "of a reading; JMnedict, EDRDG, https://www.edrdg.org/enamdict/enamdict_doc.html"
        ),
        "all": combined,
        "b": tables["b"],
        "g": tables["g"],
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    covered = sum(1 for name in names if combined.get(name))
    print(f"history labels {len(names)} with a sourced reading {covered}")
    print(f"survey labels {survey_used} dictionary labels used {dictionary_used} ambiguous left unread {ambiguous}")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
