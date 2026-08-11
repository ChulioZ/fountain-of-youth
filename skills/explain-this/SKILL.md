---
name: explain-this
description: Explain what a slang term means, where it came from, and whether it is still alive or will make you sound old. Checks the local pack first, then looks it up live. Use when asked what a slang word means or whether a term is still current.
allowed-tools: Read, Bash, WebSearch, WebFetch
---

# Explain this

Explain a slang term plainly, and say honestly whether using it would embarrass the user.

## Lookup order

**1. The pack.** The vocabulary ships inside this skill, in the `data/` directory beside this file. Read `data/pack.json` (English) or `data/pack.de.json` (German), resolving the path against this skill's own directory — check both if you can't tell which the term belongs to, since several appear in both. If the term is there, you have a definition, both status axes, sourcing and a date. Answer from that, in the language the user asked in.

If the Read fails, skip straight to step 2 and say the local pack was unavailable.

**2. Live, on a miss.** The pack is curated and therefore small, while people ask about exactly the long-tail terms it won't have. A miss is normal, not a failure. Probe it:

The probe ships in this skill too, at `scripts/probe.py`:

```bash
python3 scripts/probe.py --defs "<term>"
```

It needs network access and a `python3`. If either is missing, or the script isn't there, skip it and rely on web search alone — say which sources you actually used.

For a German term the probe is much weaker — Urban Dictionary is English-only and `de.wiktionary` doesn't implement the definition endpoint at all (it answers 501, which the script reports as `n/a` rather than a misleading "not found"). Lean on dated search results and the Jugendwort shortlists instead.

Then run one web search to confirm current usage. The full interpretation rules live in the `slang-pack` skill's `reference.md`, which is only present in a repository checkout — don't go hunting for it. The short version is all you need here:

- Urban Dictionary fuzzy-matches; the script already filters to exact hits.
- If the probe says `DIFFUSE`, the dates mean nothing. Trust the search instead.
- A tight `peak_window` that stopped years ago is a real death signal.
- Urban Dictionary is unmoderated. Read it, then write your own definition and example. Never quote it directly.

## What to say

Keep it to a few lines:

1. **What it means**, in plain language with no slang in the explanation.
2. **Is it alive?** Say it straight: still current, on the way out, or long dead. Give the peak period when you know it.
3. **What happens if you use it.** This is the part people actually want. "Your teenager will physically wince" is more useful than a usage note.
4. Origin, only when it's genuinely interesting.

If the term came from a live lookup rather than the pack, say so, and mention it could be added via a PR or `/slang-pack`.

If a term is flagged `"avoid": true` in the pack, explain it — that's what the flag is for — and state plainly why it's better left alone.

Never invent a term you cannot source. "I can't find real usage for this" is a fine answer, and much better than a confident fabrication.
