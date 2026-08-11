---
name: slang-pack
description: Rebuild or extend the youth-slang vocabulary pack from live sources. Maintainer tool — researches multiple sources, dates every term, and re-bands what has aged. Use when the pack is stale, when adding a batch of terms, or when asked to refresh the slang data.
context: fork
disable-model-invocation: true
allowed-tools: WebSearch, WebFetch, Bash, Read, Write, Edit, Glob
---

# Build the slang pack

You are rebuilding `data/pack.json` — the vocabulary layer every other skill in this plugin reads. Quality here determines quality everywhere else.

This is a maintainer tool: run it from a checkout of the repository, not from an installed copy. Every path below is relative to the repository root, and `data/SCHEMA.md` plus `scripts/validate_pack.py` should both be visible from there. If they aren't, stop and say so — you cannot write the pack without knowing where it lives.

Read `data/SCHEMA.md` before starting, and [`reference.md`](reference.md) for the source playbook and the search angles.

**Default scope:** refresh the English pack (`data/pack.json`) and add what's new. If the user names a locale, work on that pack instead — German lives in `data/pack.de.json` and has its own source playbook in [`reference.md`](reference.md). A new locale means a new `data/pack.<locale>.json`; the validator picks it up automatically.

## The core idea

A term's status is not one value. It has two, and they diverge:

- **`youth_status`** — do young people still actually say this?
- **`adult_read`** — does it still sound modern to someone over 30?

The gap between them is the entire product. A term young people abandoned last year but adults still hear as cutting-edge is the funniest possible output, because it's the exact sound of someone trying too hard. That's the `cringe-zone` band, and it's the default for `/slangify`.

So: **you are not filtering for freshness. You are labelling by age.** Dead terms are inventory, not failures. Never drop a term for being outdated — re-band it.

## Phase 1 — Harvest

Cast wide. Run **at least 8 searches across different angles** — a single "gen z slang 2026" query returns one flavour of listicle and misses everything else. Angles are listed in [`reference.md`](reference.md); at minimum cover: what's current, what's *dying*, platform-specific, school/uni-specific, regional, and the annual-award angle.

Collect candidate terms without judging them yet. Aim for 3–4× more candidates than you'll keep.

If the locale is `de`, the Jugendwort des Jahres shortlists are the single best-dated source. See [`reference.md`](reference.md).

## Phase 2 — Probe

Run every candidate through the probe script. It handles the mechanical checks so you only make judgment calls:

```bash
python3 skills/slang-pack/scripts/probe.py --json --defs --file candidates.txt
```

It reports, per term: exact-match Urban Dictionary count, the year-by-year distribution of when definitions were written, activity in the last 24 months, and Wiktionary presence.

**Four things the script protects you from. Do not work around them:**

1. Urban Dictionary's API fuzzy-matches. Querying `choppelganger` also returns `Coppelganger` and `croppelganger`, whose dates are meaningless. The script filters to exact matches only — a term can come back `exact: 3/10`.
2. `thumbs_up` / `thumbs_down` are always `0` in API responses. There is no popularity signal. Do not invent one.
3. Wiktionary presence is **not** an age signal. It carries 2026 coinages. Use it as a spelling check and definition source, nothing else.
4. **The diffuseness trap.** The API returns the top ten definitions by *relevance*, not by date. For a coined word those ten cluster around its invention and the dates mean something. For a repurposed common word, the top ten are the *old* senses and the slang sense never appears — `aura` looks dead since 2021 because its top hits are about mystical auras and a girl named Aura.

The script reports `concentration` (share of definitions in the densest three-year window) and flags anything under 0.6 as `DIFFUSE`. **When a term comes back `DIFFUSE`, its dates tell you nothing — fall back entirely to dated search results.** Roughly half of all common slang terms land here, so expect it.

Read the `peak_window`, not the first date. `on fleek` peaking 2014–2016 and stopping is a real death signal. `6-7` with nine entries in 2025 is a real life signal. `aura` at concentration 0.40 is no signal at all.

## Phase 3 — Judge

For each surviving candidate, set the two axes. The probe gives you evidence, not the answer.

**Evidence for `youth_status`:**
- Definition dates clustered and stopped → dead
- Recent entries + multiple independent 2026 sources → live
- People discussing it in the past tense, or complaining it's overused → fading
- **If a "parent's guide to teen slang" article lists it, it is over.** Those articles exist in volume and are a reliable death certificate. This is both a valid signal and the joke.

**Evidence for `adult_read`:**
- Heavy mainstream-press coverage in the last 18 months → adults think it's current
- Dictionary word-of-the-year attention → adults definitely think it's current
- No coverage outside youth spaces → `unknown` to adults
- Coverage that is itself years old → `dated`

Then derive `band` mechanically per the table in `SCHEMA.md`. Do not set it by feel — CI checks it.

**Aim for a spread.** A pack that is 90% `live` is wrong: it will be stale in six months and it isn't funny. A healthy pack is roughly **20% `live`, 50% `cringe-zone`, 30% `fossil`**. The middle band is where the comedy is, so weight your effort there.

## Phase 4 — Write

Merge into `data/pack.json`. Rules:

- **Never delete a term.** Re-band it and update `checked`.
- Keep `terms` sorted alphabetically. Update `meta.term_count` and `meta.checked`.
- Every entry needs ≥1 real `sources` URL. No source, no entry.
- `meaning` is plain English with no slang in it — it has to work for someone who is confused.
- `example` should be about something mundane: a deploy, homework, laundry. The comedy is register mismatch, not subject matter.
- Set `avoid: true` plus a `notes` explanation for anything slur-adjacent or with a bigoted origin. Never include actual slurs. See the content policy in [`CONTRIBUTING.md`](../../CONTRIBUTING.md).

Validate before you finish, then mirror the result into the skills that read it:

```bash
python3 scripts/validate_pack.py
python3 scripts/sync_packs.py
```

**Both commands, in that order, every time.** `data/` is the canonical copy, but each consumer skill carries its own copy under `skills/<name>/data/` — that is the only path shape every runtime resolves the same way. Skip the sync and the packaged plugin ships stale vocabulary while the repo looks correct. CI fails the PR if you forget.

Fix every error. Then report to the user:

- Counts by band, and the total delta
- **Every status change you made, with your reasoning** — these are the judgment calls they need to review, and the diff is the changelog
- Anything you were genuinely unsure about, flagged as such

Do not commit. The maintainer reviews the diff.

## Extending rather than rebuilding

If asked to add terms rather than refresh, skip the harvest breadth requirement, probe just the named terms, and merge. Still update `meta.checked` only if you re-verified existing entries — otherwise leave it, so staleness stays honest.
