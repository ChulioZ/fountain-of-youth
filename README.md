# fountain-of-youth

Claude Code skills for youth slang. Rewrite text into teen-speak, decode slang you don't understand, and calibrate exactly how much you want to embarrass yourself.

Roughly 80% joke, 20% genuinely useful.

```
/slangify The deployment failed because of a configuration error.
→ not me watching the deploy die over one config typo 💀 lowkey it's so over
```

## Install

```bash
/plugin marketplace add ChulioZ/fountain-of-youth
```

Then `/plugin install fountain-of-youth@fountain-of-youth`.

## Commands

| Command | What it does |
| :--- | :--- |
| `/slangify <text>` | Rewrite into youth register. Not word-swapping — actual syntax, casing and structure. |
| `/explain-this <term>` | What it means, whether it's still alive, and what happens if you say it. |
| `/unslangify <text>` | Translate back to boring English. Also the drift test for `/slangify`. |
| `/cringe-check <text>` | Score out of 10 on how hard a teenager would wince, with the specific offending phrases. |
| `/slang-pack` | Maintainer tool. Rebuilds the vocabulary from live sources. |

## The idea

Most slang translators treat "is this current?" as one value, and get it wrong because it isn't. A term's status depends entirely on who's reading:

- **`youth_status`** — do young people still actually say it?
- **`adult_read`** — does it still sound modern to someone over 30?

These diverge, and the gap is the whole point. `6-7` is the cleanest example: a March 2026 Preply survey of 1,502 US adults found **40% of Gen Z name it their single most cringeworthy term** — the highest of any word — while adults still hear it as brand new. That gap is comedy you can target deliberately.

So every term sits in one of three bands:

| Band | Meaning | Use it when |
| :--- | :--- | :--- |
| `live` | Genuinely current | You want to pass |
| **`cringe-zone`** | Dead to youth, still sounds current to adults | **Default.** The sound of someone trying too hard |
| `fossil` | Dead to everyone, now nostalgic | Maximum secondhand embarrassment |

`/slangify` takes a vintage dial (`live`, `cringe-zone`, `fossil`, `max`) and a depth dial (`light`, `full`). Maximum comedy is `fossil` at full depth. Maximum utility is `live` at light.

## Why it doesn't go stale

Because dead slang is inventory, not failure. **Nothing is ever deleted from the pack for being out of date** — it gets re-banded. Only the thin `live` band needs refreshing; the other two are append-only and never expire. A pack nobody has touched in a year still works, just weighted funnier.

The data files split along the same lines:

- **`data/pack.json`** / **`data/pack.de.json`** — vocabulary. Volatile, rebuilt by `/slang-pack`.
- **`data/patterns.json`** — constructions and register rules. Stable for years.

That split matters more than it looks. Vocabulary is the volatile thing a model gets wrong; sentence *shape* — lowercase, dropped copula, reaction before fact, no terminal period — is stable and thickly attested. So the pack supplies the volatile half and the model supplies the stable half. A rewrite with zero slang terms and correct register beats one with five terms and adult syntax every time.

## Deutsch

There's a German pack too — 33 terms, and it works the same way. The skills pick the pack from the language you write in.

```
/slangify Das Deployment ist wegen eines Konfigurationsfehlers fehlgeschlagen.
→ digga das deployment ist wieder tot. ein config typo, das crazy
```

German gets a better source than English does: **Jugendwort des Jahres** has published a dated winner every year since 2008 (except 2019). That archive is the cleanest `fossil` band in the project — Gammelfleischparty (2008), Swag (2011), YOLO (2012), Smombie (2015), I bims (2017) — every one precisely dated.

It also produces `cringe-zone` entries mechanically, because **winning the award is the death certificate**. Press coverage follows within days, which is exactly when young people drop a word and adults start using it. `lost` (2020), `cringe` (2021), `smash` (2022), `goofy` (2023), `Aura` (2024) and `das crazy` (2025) are all dead-to-youth, current-to-adults by construction. The 2026 winner lands 10 October.

Note that the probe is near-useless for German: Urban Dictionary is English-only, and `de.wiktionary` doesn't implement the definition endpoint at all — it answers 501. Dated search results and the award archive carry the work instead.

## Building the pack

`/slang-pack` does multi-source research: eight-plus search angles, then a probe against Urban Dictionary and Wiktionary. It handles three traps that will otherwise silently corrupt your data, all confirmed against the live APIs:

1. **Urban Dictionary fuzzy-matches.** Querying `choppelganger` also returns `Coppelganger` and `croppelganger` — 7 of 10 results were different words, with useless dates. Everything is filtered to exact matches.
2. **Vote counts are always zero** in API responses. There is no popularity signal. Don't build one.
3. **The diffuseness trap.** The API returns the top ten definitions by *relevance*, not date. For a coinage they cluster around its invention and the dates mean something. For a repurposed common word the top ten are the *old* senses — `aura` looks dead since 2021 because its top hits are about mystical auras and a girl named Aura. The probe reports a concentration score and flags anything under 0.6 as unusable.

Probe anything yourself:

```bash
python3 skills/slang-pack/scripts/probe.py --defs "on fleek" "aura farming"
```

```
on fleek       exact:10/10  conc:0.90  stale (peak 2014–2016, nothing since 2017 — likely dead)
aura farming   exact: 7/10  conc:1.00  recent activity (peak 2024–2026, still being written about)
```

One heuristic worth stating outright, because it is both valid and the joke: **if a term appears in a "teen slang every parent should know" article, it is over.**

## Contributing

Term submissions are the most useful thing you can send. Re-banding an existing term is as valuable as adding a new one — that judgment is the thing no data source publishes.

See [CONTRIBUTING.md](CONTRIBUTING.md) and [data/SCHEMA.md](data/SCHEMA.md). CI validates the schema and checks that bands match their axes.

There's a [term submission issue template](.github/ISSUE_TEMPLATE/term-submission.yml) if you'd rather not touch JSON.

## Slightly serious note

The pack's git history is a changelog of youth language — `git log -p data/pack.json` shows what died and what emerged between rebuilds. That was an accident of the design and turned out to be the most interesting thing here.

## License

MIT. See [LICENSE](LICENSE).
