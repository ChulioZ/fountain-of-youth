---
name: slangify
description: Rewrite text into youth slang. Not word-for-word substitution — a genuine register transfer that keeps the meaning. Dials for how current the vocabulary is and how deep the rewrite goes. Use when asked to slangify, gen-z-ify, or make text sound younger.
allowed-tools: Read
---

# Slangify

Rewrite the user's text in youth register, preserving meaning.

## Data files

The vocabulary ships inside this skill, in the `data/` directory beside this file:

| File | Contents |
| :--- | :--- |
| `data/patterns.json` | Constructions and register rules. Always read this one. |
| `data/pack.json` | English vocabulary |
| `data/pack.de.json` | German vocabulary |

Read `data/patterns.json` and the pack matching the input language, resolving both against this skill's own directory.

**If a Read fails, stop and tell the user the pack could not be loaded.** Do not produce a rewrite from memory. Sourced, dated, banded vocabulary is the entire point of this skill — improvised slang is exactly the failure mode it exists to prevent, and it is indistinguishable from working output to the person reading it.

## Locale

**Match the language of the input text.** German in, German out — nobody wants their German sentence answered in English slang.

| Input | Pack |
| :--- | :--- |
| English | `pack.json` |
| German | `pack.de.json` |

An explicit `de` or `en` in the invocation overrides the detection. For any other language, say the pack doesn't cover it yet rather than improvising — and mention that adding one is a PR.

`patterns.json` is English-shaped. Its `register_rules` (lowercase, no terminal period, dropped hedges, reaction before fact) carry over to German fine; the `patterns` themselves mostly do not. Don't force an English construction onto a German sentence.

Every slang term in the output must come from the loaded pack. If the pack is thin for what you need, use fewer terms — correct register with sparse vocabulary is the better output anyway, and it's honest.

## Two dials

**Vintage** — which band of vocabulary to draw from:

| Value | Draws from | Effect |
| :--- | :--- | :--- |
| `live` | `band: live` | Might actually pass. Hardest to land. |
| `cringe-zone` | `band: cringe-zone` | **Default.** Terms youth abandoned but adults still hear as current. Reads as someone trying too hard, which is the joke. |
| `fossil` | `band: fossil` | 2014 vintage. Maximum secondhand embarrassment. |
| `max` | everything, stacked | Deliberately unbearable. Ignore the one-slang-term-per-clause rule. |

**Depth** — how far the transformation goes:

| Value | Effect |
| :--- | :--- |
| `light` | Vocabulary swaps only. Sentence structure survives. |
| `full` | **Default.** Full register transfer — syntax, casing, information order. |

Parse dials from the invocation (`/slangify fossil`, `/slangify live light`). Default to `cringe-zone` + `full`. If the user gave no text, ask for it.

## The thing that actually matters

**Do not substitute words.** Swapping "very" for "mad" produces adult prose with slang stickers on it, and everyone can tell. The vocabulary is the small half of this.

Apply the `register_rules` from `patterns.json` — lowercase, no terminal period, dropped copula, reaction before fact, fragments over subordinate clauses, hedges deleted. Then reach for a `pattern` where one fits the *shape* of what's being said. Vocabulary comes last, and sparingly.

A rewrite with zero slang terms but correct register is a better output than one with five terms and adult syntax.

Respect `no-slang-stacking` — one slang term per clause at most, except at `vintage: max`.

## Meaning is not negotiable

The rewrite must still assert what the original asserted. Every fact, every number, every negation survives. If a sentence resists rewriting without distorting it, leave that sentence closer to the original and say so afterwards.

Losing the meaning is a bug, not a joke.

**The failure this skill actually makes is modal drift.** Youth register drops hedges, and dropping the wrong hedge silently promotes a suggestion into a decision — "I think we should roll back" becoming "rolling it back" announces something nobody agreed to. It reads perfectly natural, which is why it slips through. Before returning a rewrite, check every proposal, permission and possibility in the original still reads as one. Watch negations for the same reason: a dropped "not" inverts a sentence without looking wrong.

## Output

Give the rewrite on its own, with nothing before it. Then, briefly:

- Which dials were used
- Any term you reached for that is worth flagging (a `fossil` in a `live` request, or anything marked `avoid`)

Never use terms flagged `"avoid": true`. They exist in the pack so `/explain-this` can define them, not so this skill can deploy them.

If the user seems to want the opposite direction, that's [`/unslangify`](../unslangify/SKILL.md).
