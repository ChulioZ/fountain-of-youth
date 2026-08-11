#!/usr/bin/env python3
"""Mirror the canonical data files into each skill that reads them.

`data/` at the repo root is the source of truth — that is what contributors
edit and what CI validates. But a skill can only rely on files that sit
*inside its own directory*: that is the one path shape every runtime resolves
the same way. A skill that reaches for `../../data` works in Claude Code and
fails everywhere else.

So each consumer skill carries its own copy under `skills/<name>/data/`, and
this script keeps those copies honest.

    python3 scripts/sync_packs.py            # write the mirrors
    python3 scripts/sync_packs.py --check    # verify only, non-zero if stale

Run it after editing anything in `data/`. CI runs `--check` on every PR.
"""

import filecmp
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SKILLS = ROOT / "skills"

# Files every consumer skill needs. SCHEMA.md is documentation, not runtime
# data, so it stays at the root only.
FILES = ["pack.json", "pack.de.json", "patterns.json"]

# Skills that read the pack at runtime. slang-pack is the writer: it edits the
# canonical files at the root and then runs this script, so it needs no mirror.
CONSUMERS = ["slangify", "unslangify", "cringe-check", "explain-this"]

# Same rule, applied to the probe: explain-this falls back to it on a pack miss,
# so it needs its own copy rather than reaching into slang-pack's directory.
EXTRAS = [
    (SKILLS / "slang-pack" / "scripts" / "probe.py",
     SKILLS / "explain-this" / "scripts" / "probe.py"),
]


def main() -> int:
    check = "--check" in sys.argv[1:]

    missing = [f for f in FILES if not (DATA / f).exists()]
    if missing:
        print(f"ERROR: missing canonical file(s): {', '.join(missing)}", file=sys.stderr)
        return 1

    pairs: list[tuple[Path, Path]] = []
    for skill in CONSUMERS:
        if not (SKILLS / skill).is_dir():
            print(f"ERROR: no such skill: skills/{skill}", file=sys.stderr)
            return 1
        pairs += [(DATA / name, SKILLS / skill / "data" / name) for name in FILES]

    for src, dst in EXTRAS:
        if not src.exists():
            print(f"ERROR: missing source: {src.relative_to(ROOT)}", file=sys.stderr)
            return 1
        pairs.append((src, dst))

    stale: list[str] = []
    copied = 0

    for src, dst in pairs:
        if dst.exists() and filecmp.cmp(src, dst, shallow=False):
            continue
        rel = dst.relative_to(ROOT)
        if check:
            stale.append(str(rel))
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            print(f"synced {rel}")
            copied += 1

    if check:
        if stale:
            print(
                "ERROR: skill data mirrors are out of date:\n  "
                + "\n  ".join(stale)
                + "\n\nRun: python3 scripts/sync_packs.py",
                file=sys.stderr,
            )
            return 1
        print(f"OK — {len(pairs)} mirrored file(s) match their source")
        return 0

    print(f"OK — {copied} file(s) written, {len(pairs)} mirrored file(s) in sync")
    return 0


if __name__ == "__main__":
    sys.exit(main())
