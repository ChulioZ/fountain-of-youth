# fountain-of-youth

claude code skills for youth slang. rewrite text into teen-speak, decode the stuff you don't understand, and dial in exactly how much you want to embarrass yourself

80% joke. the other 20% actually useful

```
/slangify The deployment failed because of a configuration error.
→ not me watching the deploy die over one config typo 💀 lowkey it's so over
```

## install

```bash
/plugin marketplace add ChulioZ/fountain-of-youth
```

then `/plugin install fountain-of-youth@fountain-of-youth`

## commands

| command | what it does |
| :--- | :--- |
| `/slangify <text>` | rewrites into youth register. not word-swapping. syntax, casing, structure, all of it |
| `/explain-this <term>` | what it means, whether it's still alive, and what happens to you if you say it |
| `/unslangify <text>` | back to boring english. also the drift test for `/slangify` |
| `/cringe-check <text>` | scores out of 10 on how hard a teenager winces, and names the exact phrases that did it |
| `/slang-pack` | maintainer thing. rebuilds the vocabulary from live sources |

## the idea

most slang translators treat "is this current" as one number, and that's cap. it depends entirely on who's reading

- **`youth_status`** — do young people still actually say it
- **`adult_read`** — does it still sound modern to someone over 30

those two split apart and the gap is the whole point. `6-7` is the cleanest case. march 2026, preply surveys 1,502 us adults: **40% of gen z name it their single most cringeworthy term**, highest of any word. meanwhile adults are hearing it as brand new. that gap is comedy you can aim

so every term sits in one of three bands:

| band | meaning | use it when |
| :--- | :--- | :--- |
| `live` | genuinely current | you want to pass |
| **`cringe-zone`** | dead to youth, still sounds current to adults | **default.** the sound of trying too hard |
| `fossil` | dead to everyone, nostalgic now | maximum secondhand embarrassment |

`/slangify` takes a vintage dial (`live`, `cringe-zone`, `fossil`, `max`) and a depth dial (`light`, `full`). max comedy is fossil at full depth. max utility is live at light

## why it doesn't go stale

dead slang is inventory, not failure. **nothing ever gets deleted from the pack for being out of date** — it just enters its fossil era. only the thin `live` band needs refreshing. the other two are append-only and never expire. a pack nobody has touched in a year still works, just weighted funnier

the data files split the same way:

- **`data/pack.json`** / **`data/pack.de.json`** — vocabulary. volatile, rebuilt by `/slang-pack`
- **`data/patterns.json`** — constructions and register rules. stable for years

yes, every pack appears twice — once in `data/`, once inside each skill that reads it. that's on purpose. a skill can only depend on files inside its own directory, because that's the one path shape every runtime resolves the same way. reach for `../../data` instead and it works in claude code and quietly dies in a normal chat, where the skill loads fine and then can't find its own vocabulary. `data/` is canonical, `scripts/sync_packs.py` writes the copies, ci fails the pr if they drift

that split does way more work than it looks like. vocabulary is the volatile half, the half a model gets wrong. sentence *shape* — lowercase, dropped copula, reaction before fact, no terminal period — is stable and thickly attested. so the pack brings the volatile half and the model brings the stable half. zero slang terms with correct register beats five terms with adult syntax. every time

## deutsch

there's a german pack too. 100 terms, same machinery. the skills pick the pack from whatever language you write in

```
/slangify Das Deployment ist wegen eines Konfigurationsfehlers fehlgeschlagen.
→ digga das deployment ist wieder tot. ein config typo, das crazy
```

german gets the better source, no cap. **jugendwort des jahres** has published a dated winner every year since 2008, 2019 excepted. cleanest fossil band in the project — gammelfleischparty (2008), swag (2011), yolo (2012), smombie (2015), i bims (2017) — every single one precisely dated

it also produces `cringe-zone` entries mechanically, because **winning the award is the death certificate**. press coverage lands within days, which is exactly when young people drop a word and adults pick it up. `lost` (2020), `cringe` (2021), `smash` (2022), `goofy` (2023), `aura` (2024), `das crazy` (2025). dead to youth, current to adults, by construction. the 2026 winner lands 10 october

the probe is near useless for german though. urban dictionary is english only, and de.wiktionary doesn't implement the definition endpoint at all. just answers 501. dated search results and the award archive carry it instead

## building the pack

`/slang-pack` does multi-source research: eight-plus search angles, then a probe against urban dictionary and wiktionary. three traps in there that will quietly wreck your data, all confirmed against the live apis:

1. **urban dictionary fuzzy-matches.** ask for `choppelganger` and it also hands you `Coppelganger` and `croppelganger` — 7 of 10 results were different words, with useless dates. everything gets filtered to exact matches
2. **vote counts are always zero** in api responses. there's no popularity signal. don't build one
3. **the diffuseness trap.** the api returns the top ten definitions by *relevance*, not date. for a coinage they cluster around when it was invented and the dates mean something. for a repurposed normal word the top ten are the *old* senses — `aura` looks dead since 2021 because its top hits are mystical auras and a girl named aura. the probe reports a concentration score and flags anything under 0.6 as unusable

probe whatever you want yourself:

```bash
python3 skills/slang-pack/scripts/probe.py --defs "on fleek" "aura farming"
```

```
on fleek       exact:10/10  conc:0.90  stale (peak 2014–2016, nothing since 2017 — likely dead)
aura farming   exact: 7/10  conc:1.00  recent activity (peak 2024–2026, still being written about)
```

one heuristic worth saying out loud, because it's both true and the joke: **if a term shows up in a "teen slang every parent should know" article, it's over**

## contributing

term submissions are the most useful thing you can send. re-banding a term that's already in there is worth as much as adding a new one — that judgment is the one thing no data source publishes

see [CONTRIBUTING.md](CONTRIBUTING.md) and [data/SCHEMA.md](data/SCHEMA.md). ci validates the schema and checks that bands match their axes

there's a [term submission issue template](.github/ISSUE_TEMPLATE/term-submission.yml) if touching json isn't your thing

## slightly serious bit

the pack's git history is a changelog of youth language. `git log -p data/pack.json` shows you what died and what emerged between rebuilds. total accident of the design, and highkey the most interesting thing here

## license

mit. see [LICENSE](LICENSE)
