"""Write data/history from the registers already parsed.

Across countries reads these files. Rosters, tracks, country series, and
the index stay as they are. A source that cannot be rebuilt is left alone
and named. Run main() in build_sample.py only when the series themselves
should be rebuilt.
"""

from __future__ import annotations

import shutil
import sys
import traceback
from pathlib import Path

import build_sample
from build_sample import (
    HIST_XLSX,
    build_argentina,
    build_austria,
    build_belgium,
    build_brazil,
    build_bulgaria,
    build_chile,
    build_croatia,
    build_czechia,
    build_denmark,
    build_ecuador,
    build_england,
    build_finland,
    build_france,
    build_germany,
    build_hungary,
    build_iceland,
    build_ireland,
    build_italy,
    build_japan,
    build_korea,
    build_latvia,
    build_luxembourg,
    build_netherlands,
    build_northern_ireland,
    build_norway,
    build_poland,
    build_portugal,
    build_romania,
    build_scotland,
    build_slovakia,
    build_slovenia,
    build_south_africa,
    build_spain,
    build_sweden,
    build_switzerland,
    build_turkey,
    build_united_states,
    download,
    load_rules,
    read_historical,
    HIST_URL,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
KEEP = ("rosters", "tracks", "countries")


def snapshot_kept() -> Path:
    dest = Path("/tmp/natale-kept-data")
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for name in KEEP:
        shutil.copytree(DATA / name, dest / name)
    shutil.copy2(DATA / "index.json", dest / "index.json")
    return dest


def restore_kept(snap: Path) -> None:
    for name in KEEP:
        target = DATA / name
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(snap / name, target)
    shutil.copy2(snap / "index.json", DATA / "index.json")


def main() -> None:
    snap = snapshot_kept()
    rules = load_rules()
    download(HIST_URL, HIST_XLSX)
    historical = read_historical(HIST_XLSX)
    jobs = [
        ("FR", lambda: build_france(rules["lookup"]["FR"], rules["origins"]["FR"])),
        ("EW", lambda: build_england(rules["lookup"]["EW"], historical, rules["origins"]["EW"])),
        ("IE", lambda: build_ireland(rules["lookup"]["IE"], rules["origins"]["IE"])),
        ("SC", lambda: build_scotland(rules["lookup"]["SC"], rules["origins"]["SC"])),
        ("NI", lambda: build_northern_ireland(rules["lookup"]["NI"], rules["origins"]["NI"])),
        ("AT", lambda: build_austria(rules["lookup"]["AT"], rules["origins"]["AT"])),
        ("CH", lambda: build_switzerland(rules["lookup"]["CH"], rules["origins"]["CH"])),
        ("PL", lambda: build_poland(rules["lookup"]["PL"], rules["origins"]["PL"])),
        ("SE", lambda: build_sweden(rules["lookup"]["SE"], rules["origins"]["SE"])),
        ("SI", lambda: build_slovenia(rules["lookup"]["SI"], rules["origins"]["SI"])),
        ("LV", lambda: build_latvia(rules["lookup"]["LV"], rules["origins"]["LV"])),
        ("NO", lambda: build_norway({})),
        ("DE", build_germany),
        ("DK", build_denmark),
        ("ES", build_spain),
        ("IT", build_italy),
        ("NL", build_netherlands),
        ("SK", build_slovakia),
        ("HU", build_hungary),
        ("FI", build_finland),
        ("CZ", build_czechia),
        ("HR", build_croatia),
        ("PT", build_portugal),
        ("LU", build_luxembourg),
        ("IS", build_iceland),
        ("BG", build_bulgaria),
        ("RO", build_romania),
        ("BR", build_brazil),
        ("JP", build_japan),
        ("CL", build_chile),
        ("KR", build_korea),
        ("AR", build_argentina),
        ("BE", build_belgium),
        ("EC", build_ecuador),
        ("ZA", build_south_africa),
        ("TR", build_turkey),
        ("US", build_united_states),
    ]
    failed = []
    for iso, job in jobs:
        try:
            job()
        except BaseException as error:
            failed.append((iso, error))
            print(f"FAILED {iso}: {error}", file=sys.stderr)
            traceback.print_exc()
            history = DATA / "history" / f"{iso.lower()}.json"
            if history.exists():
                history.unlink()
    restore_kept(snap)
    if failed:
        print("history rebuild failed for: " + ", ".join(iso for iso, _ in failed))
        raise SystemExit(1)
    print("kept rosters, tracks, countries, and index unchanged")


if __name__ == "__main__":
    main()
