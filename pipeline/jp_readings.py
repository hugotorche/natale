#!/usr/bin/env python3
"""Write the Japan display readings.

The count stays the kanji spelling in the country file. This script reads the
first reading printed beside a kanji on the best-100 title page, for each sex,
and romanizes it. A later survey year replaces an earlier one. A kana spelling
is romanized from itself. A name with no printed reading is left out, so the
page keeps the kanji. The reading best-50 tables are not used.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import build_sample as sample  # noqa: E402

OUT = ROOT / "data" / "readings" / "jp.json"

MORA = {
    "あ": "a", "い": "i", "う": "u", "え": "e", "お": "o",
    "か": "ka", "き": "ki", "く": "ku", "け": "ke", "こ": "ko",
    "さ": "sa", "し": "shi", "す": "su", "せ": "se", "そ": "so",
    "た": "ta", "ち": "chi", "つ": "tsu", "て": "te", "と": "to",
    "な": "na", "に": "ni", "ぬ": "nu", "ね": "ne", "の": "no",
    "は": "ha", "ひ": "hi", "ふ": "fu", "へ": "he", "ほ": "ho",
    "ま": "ma", "み": "mi", "む": "mu", "め": "me", "も": "mo",
    "や": "ya", "ゆ": "yu", "よ": "yo",
    "ら": "ra", "り": "ri", "る": "ru", "れ": "re", "ろ": "ro",
    "わ": "wa", "を": "o",
    "が": "ga", "ぎ": "gi", "ぐ": "gu", "げ": "ge", "ご": "go",
    "ざ": "za", "じ": "ji", "ず": "zu", "ぜ": "ze", "ぞ": "zo",
    "だ": "da", "ぢ": "ji", "づ": "zu", "で": "de", "ど": "do",
    "ば": "ba", "び": "bi", "ぶ": "bu", "べ": "be", "ぼ": "bo",
    "ぱ": "pa", "ぴ": "pi", "ぷ": "pu", "ぺ": "pe", "ぽ": "po",
}

DIGRAPH = {
    "きゃ": "kya", "きゅ": "kyu", "きょ": "kyo",
    "しゃ": "sha", "しゅ": "shu", "しょ": "sho",
    "ちゃ": "cha", "ちゅ": "chu", "ちょ": "cho",
    "にゃ": "nya", "にゅ": "nyu", "にょ": "nyo",
    "ひゃ": "hya", "ひゅ": "hyu", "ひょ": "hyo",
    "みゃ": "mya", "みゅ": "myu", "みょ": "myo",
    "りゃ": "rya", "りゅ": "ryu", "りょ": "ryo",
    "ぎゃ": "gya", "ぎゅ": "gyu", "ぎょ": "gyo",
    "じゃ": "ja", "じゅ": "ju", "じょ": "jo",
    "びゃ": "bya", "びゅ": "byu", "びょ": "byo",
    "ぴゃ": "pya", "ぴゅ": "pyu", "ぴょ": "pyo",
    "ぢゃ": "ja", "ぢゅ": "ju", "ぢょ": "jo",
}

GEMINATE = {
    "chi": "tchi", "cha": "tcha", "chu": "tchu", "cho": "tcho",
    "tsu": "ttsu",
    "shi": "sshi", "sha": "ssha", "shu": "sshu", "sho": "ssho",
}

READING = re.compile(
    r"(?:第\s*\d+\s*位|〃)\s*(?:[（(][^）)]{0,24}[）)])?\s*"
    r"([\u3040-\u30ff\u4e00-\u9fff\u3005]{1,8})\s*"
    r"[（(]\s*①\s*([ぁ-んァ-ンー]+)"
)

PINS = {
    "ミナト": "Minato",
    "イオリ": "Iori",
    "ユイト": "Yuito",
    "ルイ": "Rui",
    "リュウセイ": "Ryusei",
    "レン": "Ren",
    "ハルト": "Haruto",
    "ツムギ": "Tsumugi",
    "ヒマリ": "Himari",
    "すず": "Suzu",
    "さくら": "Sakura",
    "えま": "Ema",
    "あかり": "Akari",
    "アオイ": "Aoi",
    "ソウ": "So",
    "ユウシン": "Yushin",
    "ショウタ": "Shota",
    "メイ": "Mei",
    "マッチ": "Matchi",
    "ヒナタ": "Hinata",
    "コトハ": "Kotoha",
    "イロハ": "Iroha",
    "スイ": "Sui",
    "リン": "Rin",
}

KEPT_KANJI = ("蒼空", "乃愛", "陽斗")


def to_hiragana(text: str) -> str | None:
    out = []
    for ch in text:
        code = ord(ch)
        if 0x30A1 <= code <= 0x30F6:
            out.append(chr(code - 0x60))
        elif ch == "ー" or "ぁ" <= ch <= "ん":
            out.append(ch)
        else:
            return None
    return "".join(out)


def read_mora(text: str, index: int) -> tuple[str | None, int]:
    pair = text[index:index + 2]
    if len(pair) == 2 and pair in DIGRAPH:
        return DIGRAPH[pair], 2
    if len(pair) == 2 and pair[1] in "ゃゅょぁぃぅぇぉ":
        return None, 0
    ch = text[index]
    if ch in MORA:
        return MORA[ch], 1
    return None, 0


def geminate(mora: str) -> str | None:
    if mora in GEMINATE:
        return GEMINATE[mora]
    if not mora or mora[0] in "aeiou":
        return None
    return mora[0] + mora


def n_mark(nxt: str | None) -> str:
    if not nxt:
        return "n"
    if nxt[0] in "bpm":
        return "m"
    if nxt[0] in "aeiouy":
        return "n'"
    return "n"


def romanize(kana: str) -> str | None:
    """Hepburn, no macrons. Unknown kana returns None. A long う after o or u is dropped."""
    text = to_hiragana(kana)
    if not text:
        return None
    parts: list[str] = []
    index = 0
    while index < len(text):
        ch = text[index]
        if ch == "っ":
            mora, used = read_mora(text, index + 1)
            if not mora or not used:
                return None
            doubled = geminate(mora)
            if not doubled:
                return None
            parts.append(doubled)
            index += 1 + used
            continue
        if ch == "ん":
            mora, _used = read_mora(text, index + 1) if index + 1 < len(text) else (None, 0)
            parts.append(n_mark(mora))
            index += 1
            continue
        if ch == "ー":
            if not parts or parts[-1][-1] not in "aeiou":
                return None
            parts.append(parts[-1][-1])
            index += 1
            continue
        mora, used = read_mora(text, index)
        if not mora or not used:
            return None
        if mora == "u" and parts and parts[-1][-1] in "ou":
            index += used
            continue
        parts.append(mora)
        index += used
    if not parts:
        return None
    word = "".join(parts)
    return word[0].upper() + word[1:]


def is_kana(name: str) -> bool:
    return bool(name) and all("\u3040" <= ch <= "\u30ff" or ch == "ー" for ch in name)


def ascii_digits(text: str) -> str:
    return text.translate(str.maketrans("０１２３４５６７８９", "0123456789"))


def title_readings(path: Path, sex: str) -> dict[str, str]:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    index = sample._jp_table_start(reader, sex)
    text = ascii_digits(reader.pages[index].extract_text() or "")
    for mark in ("順位 名前", "順位　名前"):
        at = text.find(mark)
        if at > 0:
            text = text[:at]
            break
    found: dict[str, str] = {}
    for match in READING.finditer(text):
        name, kana = match.group(1), match.group(2)
        romaji = romanize(kana)
        if romaji:
            found[name] = romaji
    return found


def check_pins() -> None:
    for kana, expected in PINS.items():
        got = romanize(kana)
        if got != expected:
            raise SystemExit(f"{kana} is {got}, expected {expected}")


def spellings() -> tuple[dict[tuple[str, str], int], set[str]]:
    roster = json.loads((ROOT / "data" / "rosters" / "jp.json").read_text(encoding="utf-8"))
    tracks = json.loads((ROOT / "data" / "tracks" / "jp.json").read_text(encoding="utf-8"))
    counts: dict[tuple[str, str], int] = {}
    names: set[str] = set()
    for row in roster["names"]:
        counts[(row[0], row[2])] = row[1]
        names.add(row[0])
    for row in tracks["rows"]:
        names.add(row[0])
    history_path = ROOT / "data" / "history" / "jp.json"
    if history_path.exists():
        history = json.loads(history_path.read_text(encoding="utf-8"))
        for row in history.get("names") or []:
            names.add(row[0])
    return counts, names


def choose(name: str, girls: str, boys: str, counts: dict[tuple[str, str], int]) -> str:
    if girls and not boys:
        return girls
    if boys and not girls:
        return boys
    if girls == boys:
        return girls
    if counts.get((name, "b"), 0) > counts.get((name, "g"), 0):
        return boys
    return girls


def main() -> None:
    check_pins()
    girls: dict[str, str] = {}
    boys: dict[str, str] = {}
    for year in sorted(sample.JP_PDFS):
        path = sample.load_japan_pdf(year)
        girls.update(title_readings(path, "g"))
        boys.update(title_readings(path, "b"))
    counts, names = spellings()
    for name in sorted(names):
        if not is_kana(name):
            continue
        romaji = romanize(name)
        if not romaji:
            continue
        girls.setdefault(name, romaji)
        boys.setdefault(name, romaji)
    combined = {
        name: choose(name, girls.get(name, ""), boys.get(name, ""), counts)
        for name in set(girls) | set(boys)
    }
    tables = {"all": combined, "b": boys, "g": girls}
    expected = {
        ("b", "湊"): "Minato",
        ("b", "伊織"): "Iori",
        ("b", "結翔"): "Yuito",
        ("b", "琉生"): "Rui",
        ("b", "蓮"): "Ren",
        ("b", "陽翔"): "Haruto",
        ("b", "碧"): "Ao",
        ("b", "蒼"): "Aoi",
        ("b", "大和"): "Yamato",
        ("g", "翠"): "Sui",
        ("g", "陽葵"): "Himari",
        ("g", "紬"): "Tsumugi",
        ("g", "すず"): "Suzu",
        ("g", "さくら"): "Sakura",
        ("g", "えま"): "Ema",
        ("g", "あかり"): "Akari",
        ("all", "陽葵"): "Himari",
        ("all", "湊"): "Minato",
    }
    for (sex, name), romaji in expected.items():
        got = tables[sex].get(name)
        if got != romaji:
            raise SystemExit(f"{sex} {name} is {got}, expected {romaji}")
    for name in KEPT_KANJI:
        if any(name in tables[sex] for sex in tables):
            raise SystemExit(f"{name} has a reading and should stay in kanji")
    covered = sum(1 for name in names if name in combined)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps(tables, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    differ = sorted(
        name for name in set(girls) & set(boys) if girls[name] != boys[name]
    )
    print(f"boys {len(boys)} girls {len(girls)} roster-or-track {len(names)} with romaji {covered}")
    print("differ", " ".join(differ) if differ else "none")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
