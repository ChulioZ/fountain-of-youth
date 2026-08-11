# Contributing

The whole point of this repo is that the pack gets better when people argue about it. Term submissions are the most useful contribution you can make.

## Adding or re-banding a term

1. Read [`data/SCHEMA.md`](data/SCHEMA.md) — especially the two axes and the band derivation rule.
2. Edit `data/pack.json` (English) or `data/pack.de.json` (German). Add your entry to `terms`, keeping the array sorted by `term`. New languages are welcome — drop in a `data/pack.<locale>.json` and the validator finds it.
3. Include at least one `sources` URL that backs your status call. "I'm 17 and nobody says this" is genuinely valid evidence — link a post, a comment thread, anything datable.
4. Set `checked` to today.
5. Run both scripts and commit what the second one changes:

   ```bash
   python3 scripts/validate_pack.py
   python3 scripts/sync_packs.py
   ```

6. Open a PR. CI validates the schema, the band rule, and that the mirrors match.

### Why there are two copies of every pack

`data/` at the root is canonical — that's the file you edit. Each skill that reads the pack also carries a copy at `skills/<name>/data/`, written by `scripts/sync_packs.py`.

That duplication is deliberate. A skill can only depend on files inside its own directory: that's the one path shape every runtime resolves identically. Reaching for `../../data` works under Claude Code and fails in a plain chat session, where the skill loads fine and then can't find its vocabulary — which looks like a broken plugin to everyone who installs it. So the packs ride along with each skill, and CI makes sure the copies never drift.

**Re-banding is as welcome as adding.** If a term moved from `live` to `cringe-zone`, that's the most valuable PR there is — it's the thing no data source publishes.

Never delete a term for being outdated. Out-of-date terms are the inventory, not the failure. Re-band it to `fossil`.

## Adding a pattern

Patterns (`data/patterns.json`) are sentence shapes rather than words: `not me {verb}ing`, `the way {clause}`. They matter more than vocabulary for making a rewrite land, and they age much slower. Include an `example_in` / `example_out` pair so the transformation is unambiguous.

## Content policy

This project handles user-generated slang, and some sources for it are unmoderated. A few firm lines:

- **No slurs.** Not as entries, not in examples, not "for documentation purposes."
- Terms with harmful or bigoted origins can be documented, but must carry `"avoid": true` and a `notes` line explaining why. The skills will refuse to use them in generated output.
- Sexually explicit terms are out of scope. This is meant to be shareable at work.
- Keep examples about mundane things — deploys, homework, laundry. The comedy comes from register mismatch, not from shock.

If you're unsure, open an issue rather than a PR.

## Rebuilding the pack

Maintainers can regenerate the whole pack with `/fountain-of-youth:slang-pack`. It does the multi-source research and rewrites `pack.json`. Review the diff before committing — the builder is deliberately aggressive about proposing status changes, and the human judgment call is the point.

The diff between two rebuilds is a changelog of youth language. That's a feature. Keep the commits clean so it stays readable.
