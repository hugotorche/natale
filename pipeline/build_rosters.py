"""Write data/rosters and data/tracks from the registers already parsed.

Does not rewrite data/countries or data/index.json. Run main() in
build_sample.py only when the series themselves should be rebuilt.
"""

import build_sample
from build_sample import (
    build_austria,
    build_brazil,
    build_bulgaria,
    build_croatia,
    build_czechia,
    build_denmark,
    build_england,
    build_finland,
    build_france,
    build_germany,
    build_hungary,
    build_ireland,
    build_iceland,
    build_italy,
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
    build_spain,
    build_sweden,
    build_switzerland,
    load_rules,
    read_historical,
    HIST_XLSX,
)


def _italy_from_disk() -> None:
    missing = [
        year for year in range(1999, 2026)
        if not (build_sample.IT_DIR / f"{year}.json").exists()
    ]
    if missing:
        raise SystemExit(f"Italy files are missing: {missing}")


def main() -> None:
    # The year probe is a live call. The saved files are already 1999–2025.
    build_sample.ensure_italy = _italy_from_disk
    rules = load_rules()
    historical = read_historical(HIST_XLSX)
    build_france(rules["lookup"]["FR"], rules["origins"]["FR"])
    build_england(rules["lookup"]["EW"], historical, rules["origins"]["EW"])
    build_ireland(rules["lookup"]["IE"], rules["origins"]["IE"])
    build_scotland(rules["lookup"]["SC"], rules["origins"]["SC"])
    build_northern_ireland(rules["lookup"]["NI"], rules["origins"]["NI"])
    build_austria(rules["lookup"]["AT"], rules["origins"]["AT"])
    build_switzerland(rules["lookup"]["CH"], rules["origins"]["CH"])
    build_poland(rules["lookup"]["PL"], rules["origins"]["PL"])
    build_sweden(rules["lookup"]["SE"], rules["origins"]["SE"])
    build_slovenia(rules["lookup"]["SI"], rules["origins"]["SI"])
    build_latvia(rules["lookup"]["LV"], rules["origins"]["LV"])
    build_norway({})
    build_germany()
    build_denmark()
    build_spain()
    build_italy()
    build_netherlands()
    build_slovakia()
    build_hungary()
    build_finland()
    build_czechia()
    build_croatia()
    build_portugal()
    build_luxembourg()
    build_iceland()
    build_bulgaria()
    build_romania()
    build_brazil()


if __name__ == "__main__":
    main()
