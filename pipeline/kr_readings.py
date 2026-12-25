#!/usr/bin/env python3
"""Write the South Korea display readings.

The count stays the hangul spelling in the country file. Hangul is phonetic,
so the reading is the Revised Romanization of that spelling, not a translation
of its meaning. A given name keeps the printed syllables. It is not rewritten
to a pronunciation the court did not print. 시 stays si. ㅓ is eo and ㅡ is eu.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "pipeline" / "raw" / "korea"
OUT = ROOT / "data" / "readings" / "kr.json"

# Choseong, then jungseong, then jongseong at the end of a word,
# then jongseong when the next syllable starts with a vowel.
INITIAL = (
    "g", "kk", "n", "d", "tt", "r", "m", "b", "pp", "s", "ss", "",
    "j", "jj", "ch", "k", "t", "p", "h",
)
MEDIAL = (
    "a", "ae", "ya", "yae", "eo", "e", "yeo", "ye", "o", "wa", "wae", "oe",
    "yo", "u", "wo", "we", "wi", "yu", "eu", "ui", "i",
)
FINAL = (
    "", "k", "k", "k", "n", "n", "n", "t", "l", "k", "m", "p", "l", "l", "p",
    "l", "m", "p", "p", "t", "t", "ng", "t", "t", "k", "t", "p", "t",
)
FINAL_VOWEL = (
    "", "g", "kk", "ks", "n", "nj", "nh", "d", "r", "lg", "lm", "lb", "ls",
    "lt", "lp", "lh", "m", "b", "ps", "s", "ss", "ng", "j", "ch", "k", "t",
    "p", "h",
)

PINS = {
    "민준": "Minjun",
    "서연": "Seoyeon",
    "서아": "Seoa",
    "도윤": "Doyun",
    "하준": "Hajun",
    "이준": "Ijun",
    "지우": "Jiu",
    "하윤": "Hayun",
    "시우": "Siu",
    "예준": "Yejun",
    "주원": "Juwon",
    "하은": "Haeun",
    "채원": "Chaewon",
    "윤서": "Yunseo",
    "민서": "Minseo",
    "지민": "Jimin",
    "도아": "Doa",
    "도하": "Doha",
    "도현": "Dohyeon",
    "서윤": "Seoyun",
    "서준": "Seojun",
    "선우": "Seonu",
    "수아": "Sua",
    "수호": "Suho",
    "시아": "Sia",
    "시윤": "Siyun",
    "아린": "Arin",
    "아윤": "Ayun",
    "예린": "Yerin",
    "우주": "Uju",
    "유나": "Yuna",
    "유준": "Yujun",
    "유하": "Yuha",
    "윤우": "Yunu",
    "은우": "Eunu",
    "은호": "Eunho",
    "이서": "Iseo",
    "이안": "Ian",
    "이현": "Ihyeon",
    "지아": "Jia",
    "지안": "Jian",
    "지유": "Jiyu",
    "지호": "Jiho",
    "채아": "Chaea",
    "채이": "Chaei",
    "태오": "Taeo",
    "하린": "Harin",
}


def _syllable(ch: str) -> tuple[int, int, int] | None:
    code = ord(ch) - 0xAC00
    if not 0 <= code <= 11171:
        return None
    final = code % 28
    medial = (code // 28) % 21
    initial = code // 588
    return initial, medial, final


def romanize(text: str) -> str | None:
    """Title-case Revised Romanization, or None when a character is not hangul."""
    syllables = []
    for ch in text:
        parts = _syllable(ch)
        if parts is None:
            return None
        syllables.append(parts)
    out = []
    for index, (initial, medial, final) in enumerate(syllables):
        initial_rom = INITIAL[initial]
        # ㄹㄹ is ll. A given name is not rewritten to any other pronunciation.
        if index and syllables[index - 1][2] == 8 and initial == 5:
            initial_rom = "l"
        piece = initial_rom + MEDIAL[medial]
        if final:
            nxt = syllables[index + 1] if index + 1 < len(syllables) else None
            if nxt and nxt[0] == 11:
                piece += FINAL_VOWEL[final]
            else:
                piece += FINAL[final]
        out.append(piece)
    reading = "".join(out)
    if not reading:
        return None
    return reading[:1].upper() + reading[1:]


def names_in_raw() -> set[str]:
    found = set()
    for path in sorted(RAW.glob("*.json")):
        if path.name.startswith("_"):
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        for row in payload.get("data") or []:
            name = str(row.get("이름") or "").strip()
            if name and name != "기타":
                found.add(name)
    if len(found) < 40:
        raise SystemExit(f"KR readings saw only {len(found)} spellings")
    return found


def main() -> None:
    table = {}
    for name in sorted(names_in_raw()):
        reading = romanize(name)
        if not reading:
            raise SystemExit(f"KR {name} is not hangul")
        table[name] = reading
    for name, expect in PINS.items():
        got = romanize(name)
        if got != expect:
            raise SystemExit(f"KR {name} is {got}, expected {expect}")
        if name in table and table[name] != expect:
            raise SystemExit(f"KR file {name} is {table[name]}")
    payload = {"all": table, "b": table, "g": table}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size} bytes, {len(table)} names)")


if __name__ == "__main__":
    main()
