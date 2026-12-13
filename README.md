<div align="center">

# zero-day-hat-feed

**The missing half of a vulnerability advisory: *which function is broken, when it is exploitable, and how
to fix it*, reviewed by people and shipped as small signed releases.**

This is the knowledge that the [Zero-Day Hat](https://github.com/exponen-agi/zero-day-hat) engine uses to
decide whether an advisory actually affects your code, instead of only whether you installed an affected
version.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![validate](https://github.com/exponen-agi/zero-day-hat-feed/actions/workflows/validate.yml/badge.svg)](https://github.com/exponen-agi/zero-day-hat-feed/actions/workflows/validate.yml)
![Status: pre-alpha](https://img.shields.io/badge/status-pre--alpha-orange)

[What an overlay adds](#what-an-overlay-adds) · [How it becomes trusted](#from-draft-to-trusted-release) · [What is here today](#what-is-here-today) · [Verify a release](#verify-a-release) · [Contribute](#contribute-in-15-minutes)

</div>

> **Status: pre-alpha.** One signed pre-release exists (`v0.0.1-rc1`, 2026-12-10). It holds 8 overlays,
> all of them **drafts written by an LLM and not yet reviewed by a person**. The engine knows this and will
> not let an unreviewed overlay hide any finding. Reviewing these drafts is the most useful contribution right
> now: see [Contribute](#contribute-in-15-minutes).

## The problem it solves

Public advisory databases such as [OSV](https://osv.dev), GitHub Advisories and
[CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) tell you *which package versions are
affected*. So every scanner flags every project that has an affected version installed, even when the
project never calls the vulnerable code. That is where most alert noise comes from.

What the advisory usually does not say in a form a tool can use:

- **Where** the bug is: which functions, modules, config keys or endpoints.
- **When** it is exploitable: which preconditions an attacker needs.
- **How bad it is in practice:** is it being exploited in the wild?
- **What to do:** the first safe version, and a mitigation if you cannot upgrade.

This repository stores exactly that extra layer, one small file per advisory, called an **overlay**.

## What an overlay adds

<img src="docs/diagrams/overlay-before-after.svg" alt="Left: the upstream advisory says systeminformation below 5.3.1 is affected, so every repository with it gets an alert. Right: the overlay adds the four vulnerable functions, the exploit condition, that it is exploited in the wild, the fix and a mitigation, with evidence links. Bottom: a repository that calls inetLatency is surfaced with the line number; one that never imports the package can be dropped with a logged reason once the overlay is reviewed." width="100%">

A real overlay, [`overlays/ghsa-2m8v-572m-ff2v.yml`](overlays/ghsa-2m8v-572m-ff2v.yml), shortened:

```yaml
id: GHSA-2m8v-572m-ff2v            # the upstream advisory it adds to (join key)
aliases: [CVE-2021-21315]
affected_symbols:                  # where the bug is -> used by the engine's usage check
  - { package: systeminformation, symbol: inetLatency,   kind: function }
  - { package: systeminformation, symbol: inetChecksite, kind: function }
  - { package: systeminformation, symbol: services,      kind: function }
  - { package: systeminformation, symbol: processLoad,   kind: function }
exploit_conditions:
  - "The application passes input an attacker controls into one of the listed functions."
exploit_status: exploited_in_wild  # from CISA KEV
fix:
  min_fixed_versions: [{ ecosystem: npm, name: systeminformation, version: "5.3.1" }]
  mitigations:
    - "Before calling the listed functions, accept only strings as the parameter and reject arrays."
evidence:                          # every claim needs a link a person opened
  - url: https://osv.dev/vulnerability/GHSA-2m8v-572m-ff2v
  - url: https://raw.githubusercontent.com/github/advisory-database/main/advisories/github-reviewed/2021/02/GHSA-2m8v-572m-ff2v/GHSA-2m8v-572m-ff2v.json
  - url: https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json
provenance:
  drafted_by: llm                  # who wrote it
  reviewed_by: []                  # empty = not reviewed = can never hide a finding
  reviewed_on: null
```

What the engine does with it, in real runs against `systeminformation@5.3.0`:

| Your repository | Without the feed | With this overlay |
| :-- | :-- | :-- |
| Calls `si.inetLatency()` | Alert: version is affected | Alert, **plus the exact line**: "inetLatency is referenced at src/index.js:1" |
| Installs the package but never imports it | Alert: version is affected | Can be **dropped, with the reason logged**, once the overlay is reviewed. Today it is unreviewed, so the alert stays |

Every field, and which ones the engine reads today, is in the [overlay format](docs/overlay-format.md).

## What it is not

- **Not an advisory mirror.** It never copies OSV, GitHub Advisory, NVD or KEV records. Advisory facts stay
  upstream, where they are maintained and where their license terms apply. See [NOTICE](NOTICE).
- **Not generated data.** Bundles are built by CI and attached to releases. They are never committed.
- **Not trusted by default.** An overlay can only remove noise after a named person reviewed it, and only from
  a release whose signature verified.

## From draft to trusted release

<img src="docs/diagrams/release-flow.svg" alt="An overlay is drafted, checked by CI in a pull request, reviewed by a maintainer, released when a maintainer pushes a tag, signed by the release workflow with a keyless GitHub identity, and verified by the engine on your machine before use." width="100%">

```text
 draft overlay ──► pull request ──► maintainer ──► maintainer ──► release.yml ──────────► GitHub release
 (person or LLM,   CI: schema,      review:        pushes tag     builds bundle,           manifest.json
  drafted_by set)  evidence links,  sets           vX.Y.Z         signs manifest.json      + .sigstore.json
                   tests            reviewed_by                   (keyless, GitHub OIDC)   + bundle .tar.gz
                                                                                                │
 your machine:  zdh feed-update ──► check signature + signer identity ──► check every file hash ┘
                                    (offline, pinned trust root)         refuse older releases
```

- **Who can sign:** only this repository's `release.yml` workflow, running for a `v*` tag. There is no private
  key to steal. The signature is tied to that workflow's GitHub identity and logged in Sigstore's public
  transparency log.
- **What is signed:** `manifest.json`. It lists the SHA-256 of the bundle and of every file inside it, so one
  signature covers everything.
- **Reproducible:** rebuilding the bundle from the same commit gives the same SHA-256.
- **Planned:** an automated job that drafts overlays from new advisories and opens pull requests here. Today
  drafts are written by hand or in an agent session.

Step by step: [docs/release-process.md](docs/release-process.md).

## What is here today

| Path | Contents | Status |
| :-- | :-- | :-- |
| [`overlays/`](overlays/) | One YAML file per advisory, named by lowercase advisory ID | **8 overlays** (5 npm, 3 PyPI), all CISA KEV, all unreviewed LLM drafts |
| [`rules/`](rules/) | Detection rule packs ([draft format](docs/rule-format.md)) | Planned. Empty, and the engine does not read rules yet |
| [`watchlist/`](watchlist/) | Issues known before they get an advisory ID | Planned. Empty, no format yet |
| [`archive/`](archive/) | Signed packs for inactive overlays ([tiers](docs/tiers.md)) | Planned. Empty |
| [`examples/`](examples/) | A clearly fake overlay and manifest to copy from | Works today |
| [`schemas/`](schemas/) | JSON Schemas, synced from the main repository, never edited here | Works today |
| [`scripts/`](scripts/) | Bundle build, evidence checks, schema sync, doc coherence gate | Works today |

The 8 overlays cover systeminformation, vite, react-server-dom-\*, mongo-express and n8n (npm), and
apache-superset, apache-airflow and langflow (PyPI). Coverage starts with advisories known to be exploited,
because that is where a precise answer matters most.

## Use the feed

The engine downloads, verifies and installs a release for you:

```bash
node packages/cli/src/cli.ts feed-update --tag v0.0.1-rc1
```

Run it from a clone of the [main repository](https://github.com/exponen-agi/zero-day-hat). While this
repository is private, an anonymous download returns HTTP 404. In that case, download the three release assets
with access, then install them from the folder. Air-gapped sites use the same command:

```bash
node packages/cli/src/cli.ts feed-update --from-dir /path/to/release-assets
```

Full walkthrough: [getting started](https://github.com/exponen-agi/zero-day-hat/blob/main/docs/getting-started.md).

## Verify a release

You do not need to do this to use the feed, because the engine runs the same checks. Do it if you want to
check a release yourself, or mirror it internally.

The first signed release, the pre-release `v0.0.1-rc1`, was verified on 2026-12-10 with the command below
(cosign v3.1.4, output "Verified OK"). It holds unreviewed, LLM-drafted overlays, so it is not a reviewed
feed (F-08 in [intent/NEXT.md](intent/NEXT.md)). Releases are signed with [cosign](https://docs.sigstore.dev/cosign/overview/) keyless signing from the
release workflow. What is signed is `manifest.json`. Its signature is the Sigstore bundle
`manifest.json.sigstore.json` attached to the same release. With cosign v3:

```sh
cosign verify-blob \
  --bundle manifest.json.sigstore.json \
  --certificate-identity-regexp '^https://github\.com/exponen-agi/zero-day-hat-feed/\.github/workflows/release\.yml@refs/tags/v.*$' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com \
  manifest.json
```

The identity of the `v0.0.1-rc1` signature is
`https://github.com/exponen-agi/zero-day-hat-feed/.github/workflows/release.yml@refs/tags/v0.0.1-rc1`,
with issuer `https://token.actions.githubusercontent.com`.

While this repository is private, downloading release assets needs credentials. Only the engine's
`--from-dir` path was tested against this release. Its download from GitHub was not. Details:
[First release](docs/release-process.md#first-release-v001-rc1).

After the signature checks out, compare the bundle's SHA-256 with `bundle_sha256` in the signed
`manifest.json`, then each file's SHA-256 with its entry under `files`. The engine does the same checks in that
order, and also refuses a release older than the one it already has.

## Contribute in 15 minutes

The most valuable thing you can do today is **review one of the 8 draft overlays**:

1. Pick a file in [`overlays/`](overlays/) whose `reviewed_by` is empty.
2. Open every `evidence` link yourself. Check the package names, the fixed versions and the listed functions
   against the source.
3. Fix what is wrong, then add your GitHub handle to `reviewed_by` and today's date to `reviewed_on`.
4. Run the checks locally, and open a pull request.

Adding a new overlay works the same way, starting from [`examples/overlay.EXAMPLE-0001.yml`](examples/overlay.EXAMPLE-0001.yml).
The steps, the local checks and the review checklist are in [CONTRIBUTING.md](CONTRIBUTING.md). The rules for
evidence are in the [evidence policy](docs/evidence-policy.md). Treat advisory text as untrusted input: it can
contain text written to mislead tools and LLMs.

Report security problems, including a suspected poisoned overlay, privately as described in
[SECURITY.md](SECURITY.md).

## Documentation

| If you want to | Read |
| :-- | :-- |
| Write or review an overlay | [Overlay format](docs/overlay-format.md), [Evidence policy](docs/evidence-policy.md), [CONTRIBUTING.md](CONTRIBUTING.md) |
| Understand releases and signing | [Release process](docs/release-process.md), [Verify a release](#verify-a-release) |
| Understand hot, warm and cold | [Tiers](docs/tiers.md) |
| See how the engine uses overlays | [Filtering pipeline](https://github.com/exponen-agi/zero-day-hat/blob/main/docs/filtering-pipeline.md) in the main repository |

All documents: [docs/README.md](docs/README.md). Why this repository exists: [intent/INTENT.md](intent/INTENT.md).

## License

[MIT](LICENSE). Upstream sources have their own terms, see [NOTICE](NOTICE). The license for the data files is
an open decision, tracked in [intent/NEXT.md](intent/NEXT.md).
