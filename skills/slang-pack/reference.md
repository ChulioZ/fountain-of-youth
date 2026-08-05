# Source playbook

Detail for [`SKILL.md`](SKILL.md). Load when actually building a pack.

## Search angles

One query returns one flavour of listicle. Run these as separate searches — they surface genuinely different vocabulary.

| Angle | Example query | What it uniquely surfaces |
| :--- | :--- | :--- |
| Current | `slang teens actually use right now <month year>` | The baseline. Heavily contaminated with dead terms. |
| **Dying** | `slang that is over / played out / cringe now <year>` | The most valuable angle by far. Directly sources `fading` and `dead`. Almost nobody writes these articles, so results are sparse but high-signal. |
| Platform | `tiktok slang <year>` · `discord slang` · `twitch chat terms` | Platform-native vocabulary that never reaches listicles. |
| School | `things students say <year>` · `teacher overheard slang` | Teacher/parent forum posts. Excellent dating, since people quote what they heard *this term*. |
| Regional | `british teen slang` · `australian gen z slang` | Prevents a US-only pack. |
| Award | `jugendwort des jahres` · `word of the year slang` | Precisely dated, and a reliable mainstreaming signal. |
| Confusion | `what does <term> mean` | Confirms adults are encountering it — direct evidence for `adult_read`. |
| Backlash | `<term> is annoying / overused` | Strong `fading` signal, well before dictionaries notice. |

## Reading sources correctly

**Listicles inflate.** A post titled "100+ Gen Z Slang Words" pads its count with dead vocabulary and never labels it. Treat presence in a listicle as evidence a term *exists*, never that it's current. Confirmed empirically: a single "trending August 2026" search returned `cheugy` (dead since ~2023) and `cottagecore` (a 2020 aesthetic) alongside genuinely current terms, with nothing distinguishing them.

**Cross-reference for currency.** A term in four *independent* recent sources is probably live. A term appearing only in articles that recycle each other's lists is not evidence of anything. Check whether sources are actually independent.

**Parent guides are death certificates.** `bark.us`, `gabb.com` and similar publish "teen slang every parent should know" articles. If a term has reached that genre, young people have moved on. Reliable, and funny.

**Mainstream press means `adult_read`, not `youth_status`.** A Guardian explainer tells you adults are learning the word. That usually means youth are done with it — this is exactly how `cringe-zone` terms are made.

## API notes

Both endpoints are free, unauthenticated, and need no key. Verified working.

### Urban Dictionary

```
https://api.urbandictionary.com/v0/define?term=<term>
```

- **Fuzzy matches.** Filter on the `word` field, case-insensitively. `probe.py` does this.
- **`thumbs_up`/`thumbs_down` are always `0`.** No popularity signal exists. Do not build heuristics on votes.
- `written_on` is the useful field — an ISO timestamp per definition.
- Returns up to 10 definitions. An empty `list` means no match.
- **Unmoderated.** It will return slurs and sexual content without warning. Never pipe its output into the pack unread, and never quote its examples directly — write your own.
- Roughly 0.4s per request. Fine to run over a few hundred terms.

### Wiktionary

```
https://en.wiktionary.org/api/rest_v1/page/definition/<term>
```

- Clean, moderated, good prose definitions. The preferred `meaning` source.
- Returns `{"status": 404}` on a miss.
- **Not an age signal.** It carries neologisms within weeks. This was tested: it has entries for 2026 coinages.
- Good for checking canonical spelling before you commit a term.

## German / Jugendsprache

The German angle is far less saturated than English and has a much better-dated source. It also needs a different method, because **the probe is close to useless here**:

- Urban Dictionary is English-only. It carries a handful of German terms by accident (`Talahon` correctly peaks at 2024, `Smombie` at 2015) but coverage is thin and absence proves nothing.
- `de.wiktionary.org` does **not** implement the definition endpoint. It answers HTTP 501, and the script reports `n/a` rather than a misleading "not found".

So for German, dated search results and the award archive are the primary sources, not the API.

### Jugendwort des Jahres

Langenscheidt has published an annual top-10 shortlist plus a winner since 2008 (no award in 2019). This is the single best-dated slang source in either language, and it gives you three things at once:

1. **Precise dating** for every listed term.
2. **A ready-made `fossil` band.** The winner list back to 2008 is a decade of precisely dated, thoroughly dead slang: Gammelfleischparty (2008), hartzen (2009), Niveaulimbo (2010), Swag (2011), YOLO (2012), Babo (2013), Läuft bei dir (2014), Smombie (2015), fly sein (2016), I bims (2017), Ehrenmann (2018).
3. **A `cringe-zone` generator.** Winning the award *is* the death certificate. Mainstream press coverage follows within days, which is exactly the moment young people abandon a word — while adults are still learning it. Recent winners (lost 2020, cringe 2021, smash 2022, goofy 2023, Aura 2024, das crazy 2025) are therefore `youth_status: dead` with `adult_read: current` almost by construction.

The award is itself widely mocked as out of touch, and brigading the vote is a running joke. That makes it a *better* source for this project, not a worse one.

Nominees deserve the same suspicion as winners: being shortlisted triggers the same press cycle. Treat a nominee as `fading` at best unless there's independent evidence of genuine current use.

### The fragmentation caveat

German commentary makes a point worth carrying over to English too: there is no single Jugendsprache any more. Gaming, TikTok and Discord vocabularies overlap only partly, and a term can be completely standard in one and unknown in another. `Schere` is a good example — ordinary in gaming, invisible outside it. Note this in `notes` rather than pretending a term is universal.

Expect a German pack to skew more `fossil` than an English one. That is the award archive doing its job, not a flaw.

## Quality bar

Before an entry goes in, it should survive these:

1. Could you point at *when* this was current? If not, dig further.
2. Is the `meaning` comprehensible to a confused 45-year-old with no slang in it?
3. Does the `example` sound like something a person would type, not like a dictionary?
4. Is there a real URL behind the status call?
5. Would putting this in a rewrite be *funny*? A technically-correct term that produces flat output is not worth an entry.
