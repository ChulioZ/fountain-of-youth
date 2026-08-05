---
name: explain-this
description: Explain what a slang term means, where it came from, and whether it is still alive or will make you sound old. Checks the local pack first, then looks it up live. Use when asked what a slang word means or whether a term is still current.
allowed-tools: Read, Bash, WebSearch, WebFetch
---

# Explain this

Explain a slang term plainly, and say honestly whether using it would embarrass the user.

## Lookup order

```!
cd "${CLAUDE_SKILL_DIR}/../../data" 2>/dev/null && echo "PACK_DIR=$(pwd)" || echo "PACK_DIR=NOT_FOUND"
cd "${CLAUDE_SKILL_DIR}/../../skills/slang-pack/scripts" 2>/dev/null && echo "PROBE=$(pwd)/probe.py" || echo "PROBE=NOT_FOUND"
```

**1. The pack.** Those are real resolved paths. Read `pack.json` (English) or `pack.de.json` (German) from `PACK_DIR` — check both if you can't tell which the term belongs to, since several appear in both. If the term is there, you have a definition, both status axes, sourcing and a date. Answer from that, in the language the user asked in.

If `PACK_DIR=NOT_FOUND`, skip straight to step 2 and say the local pack was unavailable.

**2. Live, on a miss.** The pack is curated and therefore small, while people ask about exactly the long-tail terms it won't have. A miss is normal, not a failure. Probe it:

Run the probe at the `PROBE` path resolved above:

```bash
python3 <PROBE> --defs "<term>"
```

For a German term the probe is much weaker — Urban Dictionary is English-only and `de.wiktionary` doesn't implement the definition endpoint at all (it answers 501, which the script reports as `n/a` rather than a misleading "not found"). Lean on dated search results and the Jugendwort shortlists instead.

Then run one web search to confirm current usage. Read [`../slang-pack/reference.md`](../slang-pack/reference.md) if you need the interpretation rules — the short version:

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
