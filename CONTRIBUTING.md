# Contributing

This page shows you how to add an overlay, how to review one, and which checks to run
before you open a pull request.

This repository holds reviewed data, so the bar is evidence, not volume. Read
[docs/evidence-policy.md](docs/evidence-policy.md) first.

## What to contribute

- **An overlay** for one advisory: affected symbols, exploit conditions, runtime
  indicators, exploit status and fix guidance. Format:
  [docs/overlay-format.md](docs/overlay-format.md). With a re-check, the most useful
  contribution right now.
- **A review or re-check of an overlay.** See [Review an overlay](#review-an-overlay).
- **A rule** in the draft format: [docs/rule-format.md](docs/rule-format.md). Planned: the
  engine does not read rules yet.
- **A watchlist item** for something disclosed without an advisory ID yet. Planned: no
  watchlist format exists yet, so open an issue instead of a file.
- **A fix to tooling or docs.**

Not accepted: copies of OSV, GHSA, NVD or KEV records, generated bundles, or anything
without a source link you opened.

## Add an overlay in 5 steps

1. **Copy the example.** Copy [`examples/overlay.EXAMPLE-0001.yml`](examples/overlay.EXAMPLE-0001.yml)
   to `overlays/<lowercase primary ID>.yml`, for example `overlays/ghsa-xxxx-xxxx-xxxx.yml`.
   Delete the `EXAMPLE ONLY` header comment. One advisory per file.
2. **Fill the fields.** Field meanings, and which ones the engine uses today, are in
   [docs/overlay-format.md](docs/overlay-format.md). Write in your own words. If an LLM
   wrote or drafted any of it, set `provenance.drafted_by: llm`. Leave `reviewed_by: []`
   and `reviewed_on: null`. Someone else reviews it.
3. **Open each evidence link yourself.** Every `evidence` entry must be a page you opened,
   with the date in `retrieved`. Check that each symbol, version and exploit claim appears
   in a source. Leave out what you cannot verify.
4. **Run the checks locally.** See [Local checks](#local-checks). All must pass.
5. **Open a pull request** and fill in the checklist in the template. A maintainer reviews
   it. Expect questions about evidence.

Use [Conventional Commits](https://www.conventionalcommits.org/). Subject under 72
characters, body explains why.

## Review an overlay

No unreviewed drafts remain: all 12 overlays in `overlays/` are reviewed and ship in the
signed pre-release `v0.0.1-rc3`. New drafts need a review before the engine lets them hide a
finding ([why](docs/overlay-format.md#used-by-the-engine-today)). Use this checklist for
them, and to re-check an existing overlay. To list unreviewed overlays (today it prints
nothing):

```sh
grep -l "reviewed_by: \[\]" overlays/*.yml
```

Reviewing means checking the overlay against its sources, not reading it for style:

- [ ] Open every `evidence` link. Each one loads and is about this advisory.
- [ ] `id` and `aliases` match the upstream record.
- [ ] Each `affected_symbols` entry is named in a source as where the bug is, with the
      right `package` and `kind`. A wrong function name can make the engine drop a real
      finding once the overlay is reviewed.
- [ ] Each version in `fix.min_fixed_versions` matches the upstream fixed version.
- [ ] `exploit_status` is supported by a source (for example the CISA KEV entry for
      `exploited_in_wild`).
- [ ] `exploit_conditions`, `runtime_indicators` and `fix.mitigations` follow from the
      sources and contain no copied advisory text.
- [ ] Nothing reads like an instruction to a tool or a reviewer (possible prompt
      injection from fetched text).

If everything holds, add your GitHub handle to `provenance.reviewed_by`, set
`provenance.reviewed_on` to today's date, set `updated` to today's date, and open a pull
request that says what you checked. If a claim does not
hold, fix it with a source, or remove it and say why in the pull request.

## Local checks

Run these from the repository root. Results from a run on 2026-12-22:

| Command | Result |
| :-- | :-- |
| `python3 scripts/check_evidence.py overlays rules` | `checked 12 file(s), 0 problem(s)` |
| `python3 -m unittest discover -s tests` | `Ran 29 tests ... OK` |
| `node scripts/check-doc-coherence.js --strict` | `doc-coherence: 34 docs scanned, 3 facts, no drift.` |
| `uvx check-jsonschema --schemafile schemas/overlay.schema.json overlays/*.yml` (optional, needs `uv`) | `ok -- validation done` |
| `python3 scripts/check_evidence_urls.py overlays rules` (optional, needs network) | `checked 12 file(s), 42 distinct url(s), 0 problem(s), 0 warning(s)` |

CI runs all of these, plus YAML lint, in the `validate` workflow. The evidence URL check is
non-blocking in CI, because a source being down must not block a merge. The schemas in
`schemas/` are synced from the main repository: [schemas/README.md](schemas/README.md).

## Conduct and security

Participation is covered by the [Code of Conduct](CODE_OF_CONDUCT.md). Report security
issues privately as described in [SECURITY.md](SECURITY.md).
