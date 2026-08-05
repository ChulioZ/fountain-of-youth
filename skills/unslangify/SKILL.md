---
name: unslangify
description: Translate youth slang back into plain, boring English. The inverse of slangify, and its test harness — run it on a rewrite to check the meaning survived. Use when asked what a slang-heavy message actually says.
allowed-tools: Read, Bash, WebSearch
---

# Unslangify

Turn slang-heavy text into plain English that a confused adult can act on.

## How

```!
cd "${CLAUDE_SKILL_DIR}/../../data" 2>/dev/null && { echo "PACK_DIR=$(pwd)"; ls -1 pack*.json patterns.json; } || echo "PACK_DIR=NOT_FOUND"
```

Those are real resolved paths. Read the pack matching the input language — `pack.json` for English, `pack.de.json` for German — plus `patterns.json` for constructions. Recognising `not me {verb}ing` as a self-deprecating admission matters as much as knowing what `cooked` means. Answer in the same language as the input.

If `PACK_DIR=NOT_FOUND`, say so. You can still decode common terms from general knowledge here — unlike the other skills, an approximate translation is genuinely useful — but flag that the pack was unavailable so nobody mistakes a guess for a sourced answer.

For terms in neither file, use [`/explain-this`](../explain-this/SKILL.md)'s lookup path rather than guessing.

Undo the register as well as the vocabulary: restore capitalisation and punctuation, put the fact before the reaction, rebuild fragments into sentences, and deflate the hyperbole back to its real stakes. "my entire life is over" almost always means something small went mildly wrong.

## Output

The plain version first, on its own. Then a short list of any terms you had to decode, one line each — that's usually the genuinely useful part.

## Using this as a test

This skill is also how you check that [`/slangify`](../slangify/SKILL.md) didn't quietly change the meaning. Run a rewrite back through it and compare against the original.

When invoked for that purpose, be explicit about drift:

- **Facts** — numbers, names, dates that changed or vanished
- **Negations** — the most common failure. A dropped "not" inverts a sentence and reads fine.
- **Hedges** — "might" becoming "will" is a real change, not a stylistic one
- **Stakes** — deliberate hyperbole is fine and expected; report it only if a reader would take it literally

If nothing drifted, say so in one line. Don't manufacture findings.
