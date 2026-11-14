# Contributing

Thanks for helping. This repository holds reviewed data, so the bar is evidence, not
volume. Read [docs/evidence-policy.md](docs/evidence-policy.md) first.

## What to contribute

- **An overlay** for one advisory: affected symbols, exploit conditions, runtime
  indicators, exploit status, fix guidance. Format: [docs/overlay-format.md](docs/overlay-format.md).
- **A rule** (draft format): [docs/rule-format.md](docs/rule-format.md).
- **A watchlist item** for something disclosed without an advisory ID yet.
- **A fix to tooling or docs.**

Not accepted: copies of OSV, GHSA, NVD or KEV records, generated bundles, or anything
without a source link you opened.

## How

1. Open an issue with the overlay or rule request template, or go straight to a pull
   request for small changes.
2. Put one advisory per file under `overlays/`. The filename is the lowercase primary ID
   plus `.yml`.
3. Add at least one evidence entry. Mark `provenance.drafted_by: llm` if an LLM wrote or
   drafted any of it, and leave `reviewed_by` empty until a person has checked it.
4. Run the checks locally (below) and fill in the pull request checklist.
5. A maintainer reviews. Expect questions about evidence.

Use [Conventional Commits](https://www.conventionalcommits.org/). Subject under 72
characters, body explains why.

## Local checks

```sh
python3 -m unittest discover -s tests -v
python3 scripts/check_evidence.py overlays rules
python3 scripts/check_evidence_urls.py overlays rules
node scripts/check-doc-coherence.js --strict
```

Schema validation runs in CI against schemas synced from the main repository. To run it
locally, sync them first with `scripts/sync-schemas.sh`, then use
`uvx check-jsonschema`. See [schemas/README.md](schemas/README.md).

## Conduct and security

Participation is covered by the [Code of Conduct](CODE_OF_CONDUCT.md). Report security
issues privately as described in [SECURITY.md](SECURITY.md).
