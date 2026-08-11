# Pack schema

Two kinds of data file drive every skill in this plugin.

- **`pack.json`** — English vocabulary. Volatile. Rebuilt by `/fountain-of-youth:slang-pack`.
- **`pack.de.json`** — German vocabulary. Same schema, `locale: "de"`.
- **`patterns.json`** — constructions and register rules. Stable. Rarely needs rebuilding.

The split is deliberate: words go stale in months, sentence shapes last years.

These three files are the canonical copies. Every skill that reads them also carries its own copy at `skills/<name>/data/`, written by `scripts/sync_packs.py` and checked by CI — see [CONTRIBUTING.md](../CONTRIBUTING.md#why-there-are-two-copies-of-every-pack) for why. Edit the files here; never edit a mirror by hand.

## Adding a locale

Create `data/pack.<locale>.json` with `meta.locale` matching the filename suffix. The validator discovers `data/pack*.json` automatically and enforces that the two agree, so no wiring is needed. `pack.json` is the English pack for historical reasons — there is no `pack.en.json`.

`patterns.json` is English-shaped and stays single-locale. Its `register_rules` transfer across languages; its `patterns` largely do not.

---

## `pack.json`

```jsonc
{
  "meta": {
    "checked": "2026-08-05",   // ISO date of the last full rebuild
    "locale": "en",            // must match the filename suffix
    "term_count": 108
  },
  "terms": [ /* term objects */ ]
}
```

### Term object

| Field          | Required | Description                                                        |
| :------------- | :------- | :----------------------------------------------------------------- |
| `term`         | yes      | The word or phrase, lowercase unless it's inherently capitalised    |
| `meaning`      | yes      | One plain-English line. No slang in the definition.                 |
| `pos`          | yes      | `noun` · `verb` · `adj` · `adv` · `interjection` · `phrase` · `intensifier` |
| `youth_status` | yes      | `live` · `fading` · `dead` — among actual young people              |
| `adult_read`   | yes      | How it lands on someone over 30 (see below)                         |
| `band`         | yes      | `live` · `cringe-zone` · `fossil` — derived, see rule below         |
| `example`      | yes      | One natural sentence using it                                       |
| `sources`      | yes      | ≥1 URL backing the status call                                      |
| `checked`      | yes      | ISO date this entry was last verified                               |
| `peaked`       | no       | `YYYY-MM` of peak usage, when known                                 |
| `notes`        | no       | Usage caveats, origin, why it died                                  |
| `avoid`        | no       | `true` if the term is slur-adjacent or has a harmful origin         |

### The two axes

Slang status is not one value. A term's standing depends entirely on who's reading it, and the gap between those two readings is where this project lives.

- **`youth_status`** — is it still in genuine use by young people?
- **`adult_read`** — `cutting-edge` · `current` · `dated` · `unknown`. How fresh it *feels* to an adult.

### Band derivation rule

`band` is mechanically derived from the two axes. CI enforces this.

| youth_status      | adult_read              | band          |
| :---------------- | :---------------------- | :------------ |
| `live`            | *any*                   | `live`        |
| `fading` · `dead` | `cutting-edge`·`current`| `cringe-zone` |
| `dead`            | `dated`·`unknown`       | `fossil`      |
| `fading`          | `dated`·`unknown`       | `fossil`      |

**`cringe-zone` is the default band for `/slangify`.** Terms young people have abandoned but adults still hear as current are the precise sound of someone trying too hard — which is the joke. `live` is for when you actually want to pass. `fossil` is retro mode.

### Why dead terms stay in the pack

They are not failures, they are inventory. A term that died is still funny — often funnier. Nothing is ever deleted from `pack.json` for being out of date; it gets re-banded. This is also why the pack does not rot: only the thin `live` band needs refreshing, and the rest is append-only.

---

## `patterns.json`

```jsonc
{
  "meta": { "checked": "2026-08-05" },
  "patterns": [
    {
      "id": "not-me-verbing",
      "form": "not me {verb}ing",
      "use": "self-deprecating admission of something mildly embarrassing",
      "example_in": "I accidentally deployed straight to production.",
      "example_out": "not me pushing to prod on a friday",
      "band": "live",
      "notes": "Works on actions, not states."
    }
  ],
  "register_rules": [
    { "id": "lowercase", "rule": "...", "example_in": "...", "example_out": "..." }
  ]
}
```

`register_rules` cover the non-vocabulary half of the transformation: casing, punctuation, syntax, information order. These are what make a rewrite read as genuinely youth-coded rather than adult prose with slang glued on top. They age far more slowly than vocabulary.
