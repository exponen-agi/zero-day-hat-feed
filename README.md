<div align="center">

# zero-day-hat-feed

**Reviewed knowledge for [Zero-Day Hat](https://github.com/exponen-agi/zero-day-hat): overlays, rule packs and a watchlist, published as small signed releases.**

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![validate](https://github.com/exponen-agi/zero-day-hat-feed/actions/workflows/validate.yml/badge.svg)](https://github.com/exponen-agi/zero-day-hat-feed/actions/workflows/validate.yml)

Pre-alpha: nothing is published yet.

</div>

## What this repository is

Public advisory databases say which package versions are affected. They rarely say which
function is vulnerable, under what configuration it is exploitable, what the runtime
indicator is, or what the safe fix is. This repository holds that layer:

- **Overlays**: one small file per advisory ID with affected symbols, exploit conditions,
  runtime indicators, exploit status, fix guidance and evidence links.
- **Rule packs**: reviewed detection rules (draft format).
- **Watchlist**: pre-CVE items from vendor notes and proofs of concept that have no ID yet.
- **Manifest and signatures**: what each release contains, and proof it came from this
  repository's release workflow.

## What it is not

- **Not an advisory mirror.** It does not copy OSV, GitHub Advisory Database, NVD or CISA
  KEV records. Advisory facts stay upstream, where they are maintained and where their
  license terms apply. Copying them here would add storage and drift and no value. See
  [NOTICE](NOTICE).
- **Not a store for generated or fast-changing data.** Bundles are build artifacts
  attached to releases, never committed.
- **Not auto-published.** A person reviews every overlay and rule change.

## Relationship to the main repository

[exponen-agi/zero-day-hat](https://github.com/exponen-agi/zero-day-hat) is the engine,
MCP server, CLI, schemas and the pipeline that drafts changes. This repository is the
data it consumes. Product intent lives in the main repository. This repository's intent is
in [intent/INTENT.md](intent/INTENT.md).

## Layout

| Path | Contents |
| :-- | :-- |
| `overlays/` | One YAML file per advisory, named by lowercase primary ID. See [overlay format](docs/overlay-format.md) |
| `rules/` | Rule packs. See [rule format](docs/rule-format.md) (draft v0) |
| `watchlist/` | Pre-CVE items |
| `archive/` | Signed cold-tier archive packs. See [tiers](docs/tiers.md) |
| `examples/` | Clearly labelled fake example overlay and manifest. Not real data |
| `schemas/` | JSON Schemas synced from the main repository. Never edited here. See [schemas/README.md](schemas/README.md) |
| `scripts/` | Bundle build, evidence check, schema sync, doc coherence gate |
| `docs/` | Format, tier, release and evidence documents. Index: [docs/README.md](docs/README.md) |

## How a release is produced and consumed

1. A scheduled job in the main repository ingests public sources, drafts overlays and
   rules, and opens a pull request here.
2. A maintainer reviews against the [evidence policy](docs/evidence-policy.md) and merges.
3. A maintainer tags a release. CI builds a bundle and a manifest, signs the manifest, and
   attaches them to a GitHub release.
4. Clients download the release and verify the signature before using it.

Details and a diagram: [docs/release-process.md](docs/release-process.md).

## Verify a release

The first signed release, the pre-release `v0.0.1-rc1`, was verified on 2026-12-10 with the
command below (cosign v3.1.4, output "Verified OK"). It holds unreviewed, LLM-drafted
overlays, so it is not a reviewed feed (F-08 in [intent/NEXT.md](intent/NEXT.md)).
Releases are signed with [cosign](https://docs.sigstore.dev/cosign/overview/) keyless signing
from the release workflow. What is signed is `manifest.json`. Its signature is the Sigstore
bundle `manifest.json.sigstore.json` attached to the same release. With cosign v3:

```sh
cosign verify-blob \
  --bundle manifest.json.sigstore.json \
  --certificate-identity-regexp '^https://github\.com/exponen-agi/zero-day-hat-feed/\.github/workflows/release\.yml@refs/tags/v.*$' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com \
  manifest.json
```

The identity of the `v0.0.1-rc1` signature is
`https://github.com/exponen-agi/zero-day-hat-feed/.github/workflows/release.yml@refs/tags/v0.0.1-rc1`,
with issuer `https://token.actions.githubusercontent.com`. While this repository is private,
downloading release assets needs credentials. Only the engine's `--from-dir` path was tested
against this release. Its download from GitHub was not.

After the signature checks out, compare the bundle's SHA-256 with `bundle_sha256` in the
signed `manifest.json`, then each file's SHA-256 with its entry under `files`. The engine
does the same checks in that order.

## Tiers

Content is tiered by activity, not age: **hot**, **warm** and **cold**. Nothing is ever
deleted, and every tier change is logged. Definitions and promote or demote rules are in
[docs/tiers.md](docs/tiers.md).

## Propose an overlay or rule

Read [CONTRIBUTING.md](CONTRIBUTING.md). Every change needs an evidence link you opened.
Security problems, including suspected feed poisoning, go through private reporting as
described in [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE). Upstream sources have their own terms, see [NOTICE](NOTICE).
