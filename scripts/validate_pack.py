#!/usr/bin/env python3
"""Validate data/pack.json and data/patterns.json.

Run locally with:  python3 scripts/validate_pack.py
Exits non-zero on any error. Warnings do not fail the build.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
PATTERNS = DATA / "patterns.json"
# pack.json (en) plus any pack.<locale>.json
PACKS = sorted(DATA.glob("pack*.json"))

POS = {"noun", "verb", "adj", "adv", "interjection", "phrase", "intensifier"}
YOUTH = {"live", "fading", "dead"}
ADULT = {"cutting-edge", "current", "dated", "unknown"}
BANDS = {"live", "cringe-zone", "fossil"}
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ISO_MONTH = re.compile(r"^\d{4}-\d{2}$")

errors: list[str] = []
warnings: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def derive_band(youth: str, adult: str) -> str:
    """The band rule from data/SCHEMA.md. Single source of truth."""
    if youth == "live":
        return "live"
    if adult in ("cutting-edge", "current"):
        return "cringe-zone"
    return "fossil"


def load(path: Path):
    if not path.exists():
        err(f"{path.relative_to(ROOT)} is missing")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        err(f"{path.relative_to(ROOT)} is not valid JSON: {e}")
        return None


def validate_pack(data, fname="pack.json") -> None:
    meta = data.get("meta")
    if not isinstance(meta, dict):
        err(f"{fname}: missing 'meta' object")
        meta = {}
    if not ISO_DATE.match(str(meta.get("checked", ""))):
        err(f"{fname}: meta.checked must be an ISO date (YYYY-MM-DD)")
    if meta.get("locale") not in ("en", "de"):
        err(f"{fname}: meta.locale must be 'en' or 'de'")

    # pack.json is the English pack; pack.<locale>.json must match its suffix.
    expected = "en" if fname == "pack.json" else fname.split(".")[1]
    if meta.get("locale") != expected:
        err(f"{fname}: meta.locale is '{meta.get('locale')}' "
            f"but the filename implies '{expected}'")

    terms = data.get("terms")
    if not isinstance(terms, list) or not terms:
        err(f"{fname}: 'terms' must be a non-empty array")
        return

    if meta.get("term_count") != len(terms):
        err(
            f"{fname}: meta.term_count is {meta.get('term_count')} "
            f"but there are {len(terms)} terms"
        )

    seen: dict[str, int] = {}
    for i, t in enumerate(terms):
        where = f"{fname} terms[{i}]"
        if not isinstance(t, dict):
            err(f"{where}: not an object")
            continue

        name = t.get("term")
        if not name or not isinstance(name, str):
            err(f"{where}: missing 'term'")
            continue
        where = f"{fname} '{name}'"

        key = name.lower()
        if key in seen:
            err(f"{where}: duplicate of terms[{seen[key]}]")
        seen[key] = i

        for field in ("meaning", "pos", "youth_status", "adult_read", "band",
                      "example", "sources", "checked"):
            if field not in t:
                err(f"{where}: missing required field '{field}'")

        if t.get("pos") not in POS:
            err(f"{where}: pos '{t.get('pos')}' not in {sorted(POS)}")

        youth, adult, band = t.get("youth_status"), t.get("adult_read"), t.get("band")
        if youth not in YOUTH:
            err(f"{where}: youth_status '{youth}' not in {sorted(YOUTH)}")
        if adult not in ADULT:
            err(f"{where}: adult_read '{adult}' not in {sorted(ADULT)}")
        if band not in BANDS:
            err(f"{where}: band '{band}' not in {sorted(BANDS)}")

        if youth in YOUTH and adult in ADULT:
            expected = derive_band(youth, adult)
            if band != expected:
                err(
                    f"{where}: band is '{band}' but youth_status='{youth}' + "
                    f"adult_read='{adult}' derives '{expected}' "
                    f"(see data/SCHEMA.md)"
                )

        src = t.get("sources")
        if not isinstance(src, list) or not src:
            err(f"{where}: 'sources' must be a non-empty array")
        elif not all(isinstance(u, str) and u.startswith("http") for u in src):
            err(f"{where}: every entry in 'sources' must be a URL")

        if not ISO_DATE.match(str(t.get("checked", ""))):
            err(f"{where}: 'checked' must be an ISO date (YYYY-MM-DD)")

        if "peaked" in t and not ISO_MONTH.match(str(t["peaked"])):
            err(f"{where}: 'peaked' must be YYYY-MM")

        meaning = t.get("meaning", "")
        if meaning and meaning[0].islower() and not meaning.startswith(name.lower()):
            warn(f"{where}: meaning should read as a sentence")

        # Terms inflect, so match loosely: any token's first four characters
        # appearing is enough. This survives English inflection ("it's giving"
        # → "is giving") and German prefixing ("goonen" → "gegoont").
        example = (t.get("example") or "").lower()
        tokens = [w for w in re.split(r"[\s\-']", name.lower()) if len(w) > 2]
        if example and tokens and not any(w[:4] in example for w in tokens):
            warn(f"{where}: example does not appear to contain the term")

        if t.get("avoid") is True and not t.get("notes"):
            err(f"{where}: entries flagged 'avoid' must explain why in 'notes'")

    ordered = [t.get("term", "").lower() for t in terms if isinstance(t, dict)]
    if ordered != sorted(ordered):
        err(f"{fname}: 'terms' must be sorted alphabetically by term")


def validate_patterns(data) -> None:
    pats = data.get("patterns")
    if not isinstance(pats, list) or not pats:
        err("patterns.json: 'patterns' must be a non-empty array")
        return

    ids = set()
    for i, p in enumerate(pats):
        where = f"patterns.json patterns[{i}]"
        if not isinstance(p, dict):
            err(f"{where}: not an object")
            continue
        pid = p.get("id")
        if not pid:
            err(f"{where}: missing 'id'")
            continue
        where = f"patterns.json '{pid}'"
        if pid in ids:
            err(f"{where}: duplicate id")
        ids.add(pid)

        for field in ("form", "use", "example_in", "example_out", "band"):
            if field not in p:
                err(f"{where}: missing required field '{field}'")

        if p.get("band") not in BANDS:
            err(f"{where}: band '{p.get('band')}' not in {sorted(BANDS)}")

        if p.get("example_in") and p.get("example_in") == p.get("example_out"):
            err(f"{where}: example_in and example_out are identical")

    rules = data.get("register_rules")
    if not isinstance(rules, list) or not rules:
        err("patterns.json: 'register_rules' must be a non-empty array")
        return
    for i, r in enumerate(rules):
        where = f"patterns.json register_rules[{i}]"
        if not isinstance(r, dict):
            err(f"{where}: not an object")
            continue
        for field in ("id", "rule", "example_in", "example_out"):
            if field not in r:
                err(f"{where}: missing required field '{field}'")


def main() -> int:
    if not PACKS:
        err("no data/pack*.json found")

    loaded = []
    for path in PACKS:
        data = load(path)
        if data is not None:
            validate_pack(data, path.name)
            loaded.append((path.name, data))

    patterns = load(PATTERNS)
    if patterns is not None:
        validate_patterns(patterns)

    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)

    if errors:
        print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)", file=sys.stderr)
        return 1

    for fname, data in loaded:
        terms = data.get("terms", [])
        bands: dict[str, int] = {}
        for t in terms:
            bands[t.get("band", "?")] = bands.get(t.get("band", "?"), 0) + 1
        spread = ", ".join(f"{k}: {v}" for k, v in sorted(bands.items()))
        print(f"OK — {fname}: {len(terms)} terms ({spread})")
    print(f"{len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
