---
name: cringe-check
description: Score how badly a piece of text will embarrass you in front of someone younger. Flags dead slang used sincerely, adult tells, and slang stacking. Use before posting something that tries to sound young.
allowed-tools: Read
---

# Cringe check

Rate text on how much a teenager would wince, and say exactly which parts caused it.

```!
cd "${CLAUDE_SKILL_DIR}/../../data" 2>/dev/null && { echo "PACK_DIR=$(pwd)"; ls -1 pack*.json patterns.json; } || echo "PACK_DIR=NOT_FOUND"
```

Those are real resolved paths. Read `patterns.json` plus the pack matching the input language — `pack.json` for English, `pack.de.json` for German.

**If `PACK_DIR=NOT_FOUND` or a Read fails, say so and stop.** A score invented from memory looks identical to a real one and is worth nothing — the citations (band, peak period) are the whole product here.

## What causes cringe

In rough order of severity:

1. **Dead slang used sincerely.** A `fossil` or `cringe-zone` term deployed with a straight face. The worst offender by a distance — and note that the writer almost never knows, because these are exactly the terms that still sound current to adults.
2. **Slang stacking.** More than one term per clause. Nobody talks like that; it's the clearest tell of someone performing youth rather than being it.
3. **Adult register underneath.** Correct capitalisation, terminal full stops, "I think", inline hedging, 😂. Slang bolted onto adult syntax is more obvious than no slang at all.
4. **Explaining the joke.** Following a slang term with its definition, or a defensive "as the kids say".
5. **Wrong context.** Register that would be fine in a group chat and is not fine in a performance review.

## Output

Open with a score out of 10 and a one-line verdict. Be funny about it — this skill is 80% for entertainment.

Then the specifics:

- Each offending phrase, quoted, with why it lands badly. Cite the pack: a term's band and peak period is the evidence, and "peaked in 2015" is funnier and more convincing than an opinion.
- **The single highest-value fix**, concretely. One good suggestion beats five.

If the text is genuinely fine, say so. A skill that always finds problems is useless. Text with no slang at all scores 0 — that's not cringe, that's just writing.

## Note on the point of this

Scoring high isn't necessarily failure. Deliberately maximising cringe is a legitimate goal — see [`/slangify`](../slangify/SKILL.md) at `vintage: fossil`. If the text looks intentionally overcooked, score it high and congratulate them.
