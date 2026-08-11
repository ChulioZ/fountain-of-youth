#!/usr/bin/env python3
"""Probe slang terms against Urban Dictionary and Wiktionary.

Usage:
    python3 probe.py rizz "6-7" delulu
    python3 probe.py --file terms.txt
    python3 probe.py --json rizz          # machine-readable

Returns a per-term recency signal. This handles the parts of pack-building
that are mechanical, so the model only has to make the judgment calls.

Two traps this script exists to avoid, both confirmed against the live API:

1. Urban Dictionary's /define endpoint FUZZY MATCHES. Querying
   "choppelganger" also returns "Coppelganger", "croppelganger" and
   "coppleganger". Their dates are meaningless for the queried term.
   Everything here is filtered to exact (case-insensitive) matches.

2. thumbs_up / thumbs_down are ALWAYS 0 in API responses. Vote counts are
   not a usable popularity signal. Do not build heuristics on them.

What the dates do and do not tell you:
  - Definitions clustered in one old window and stopping = probably dead.
  - Entries written recently = the term is at least still being encountered.
  - Absence from Urban Dictionary means very little; the corpus is uneven.

THE POLYSEMY TRAP. The API returns the top ~10 definitions by relevance, not
by date. For a COINED word (skibidi, cheugy, on fleek) those ten cluster
tightly around when it was invented, and the dates are meaningful. For a
REPURPOSED COMMON WORD (aura, bet, washed, cap, mid) the top ten are the old
established senses, and the new slang sense never appears at all. "aura" looks
dead since 2021 because its top hits are about mystical auras and a girl named
Aura -- not about aura farming.

So this script reports `concentration`: the share of definitions falling in
the densest three-year window. High concentration means a coinage and the
dates can be trusted. Low concentration means multiple senses are in play and
THE DATES SAY NOTHING ABOUT THE SLANG SENSE -- fall back to dated search
results for those.

Wiktionary presence is reported but is NOT an age signal. Wiktionary picks
up neologisms fast — it carries 2026 coinages. Treat it as a definition
source and a spelling check, nothing more.
"""

import argparse
import json
import sys
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone

UD = "https://api.urbandictionary.com/v0/define?term="
WIKT = "https://%s.wiktionary.org/api/rest_v1/page/definition/"
UA = {"User-Agent": "fountain-of-youth/0.1 (+https://github.com/ChulioZ/fountain-of-youth)"}
TIMEOUT = 15


def _get(url: str):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:
        return None


def probe(term: str, lang: str = "en") -> dict:
    out = {
        "term": term,
        "ud_exact_count": 0,
        "ud_fuzzy_count": 0,
        "ud_first": None,
        "ud_last": None,
        "ud_by_year": {},
        "ud_recent_24mo": 0,
        "concentration": None,
        "peak_window": None,
        "dates_reliable": False,
        "ud_definitions": [],
        "in_wiktionary": False,
        "signal": "no-data",
    }

    data = _get(UD + urllib.parse.quote(term))
    if data and isinstance(data.get("list"), list):
        entries = data["list"]
        out["ud_fuzzy_count"] = len(entries)
        exact = [e for e in entries
                 if str(e.get("word", "")).strip().lower() == term.strip().lower()]
        out["ud_exact_count"] = len(exact)

        dates = sorted(
            str(e.get("written_on", ""))[:10]
            for e in exact if e.get("written_on")
        )
        if dates:
            out["ud_first"], out["ud_last"] = dates[0], dates[-1]
            years = Counter(int(d[:4]) for d in dates)
            out["ud_by_year"] = {str(y): c for y, c in sorted(years.items())}
            now = datetime.now(timezone.utc)
            out["ud_recent_24mo"] = sum(
                1 for d in dates
                if (now - datetime.fromisoformat(d).replace(tzinfo=timezone.utc)).days <= 730
            )
            # Share of definitions falling in the densest 3-year window.
            # A coinage concentrates; a repurposed common word does not.
            best_start, best = max(
                ((start, sum(c for y, c in years.items() if start <= y < start + 3))
                 for start in years),
                key=lambda p: (p[1], -p[0]),
            )
            out["concentration"] = round(best / len(dates), 2)
            out["dates_reliable"] = out["concentration"] >= 0.6
            hits = sorted(y for y in years if best_start <= y < best_start + 3)
            out["peak_window"] = (f"{hits[0]}" if hits[0] == hits[-1]
                                  else f"{hits[0]}–{hits[-1]}")

        out["ud_definitions"] = [
            {
                "definition": " ".join(str(e.get("definition", "")).split())[:300],
                "example": " ".join(str(e.get("example", "")).split())[:200],
                "written_on": str(e.get("written_on", ""))[:10],
            }
            for e in exact[:3]
        ]

    # A hit is a dict keyed by language code; a miss is {"status": 404, ...}.
    # Only the English edition implements this endpoint — de.wiktionary answers
    # 501, so report None rather than a misleading False.
    wk = _get((WIKT % lang) + urllib.parse.quote(term))
    if isinstance(wk, dict) and wk.get("status") == 501:
        out["in_wiktionary"] = None
    else:
        out["in_wiktionary"] = isinstance(wk, dict) and "status" not in wk

    if out["ud_exact_count"] == 0:
        out["signal"] = "not-in-ud (means little — verify by search)"
    elif not out["dates_reliable"]:
        out["signal"] = ("DIFFUSE (conc %.2f) — either an older word repurposed as "
                         "slang, or a long-lived one. Either way the dates do not "
                         "date the slang sense. Verify by search."
                         % out["concentration"])
    elif out["ud_recent_24mo"] > 0:
        out["signal"] = ("recent activity (peak %s, still being written about)"
                         % out["peak_window"])
    elif out["ud_last"] and out["ud_last"] < "2022":
        out["signal"] = ("stale (peak %s, nothing since %s — likely dead)"
                         % (out["peak_window"], out["ud_last"][:4]))
    else:
        out["signal"] = "settled (peak %s, nothing recent)" % out["peak_window"]

    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("terms", nargs="*")
    ap.add_argument("--file", help="file with one term per line")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--defs", action="store_true", help="include UD definition text")
    ap.add_argument("--lang", default="en",
                    help="Wiktionary language edition (en, de). Urban Dictionary is "
                         "English-only regardless — for German, the Jugendwort "
                         "shortlists and dated search results are the real sources.")
    args = ap.parse_args()

    terms = list(args.terms)
    if args.file:
        with open(args.file, encoding="utf-8") as fh:
            terms += [ln.strip() for ln in fh if ln.strip() and not ln.startswith("#")]
    if not terms:
        ap.error("no terms given")

    results = [probe(t, args.lang) for t in terms]

    if args.json:
        if not args.defs:
            for r in results:
                r.pop("ud_definitions", None)
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return 0

    for r in results:
        flag = {True: "wikt", False: "    ", None: "n/a "}[r["in_wiktionary"]]
        conc = f"{r['concentration']:.2f}" if r["concentration"] is not None else " -  "
        print(f"{r['term']:<22} {flag}  exact:{r['ud_exact_count']:>2}/{r['ud_fuzzy_count']:<2} "
              f"{str(r['ud_first'] or '-'):>10} → {str(r['ud_last'] or '-'):<10} "
              f"conc:{conc} recent24mo:{r['ud_recent_24mo']}  {r['signal']}")
        if r["ud_by_year"]:
            print(f"{'':<22}       by year: {r['ud_by_year']}")
        if args.defs:
            for d in r["ud_definitions"]:
                print(f"{'':<22}       [{d['written_on']}] {d['definition'][:120]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
