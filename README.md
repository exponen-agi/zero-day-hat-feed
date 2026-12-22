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

[Start here](#start-here) · [How it works with Zero-Day Hat](#how-this-repository-works-with-zero-day-hat) · [What an overlay adds](#what-an-overlay-adds) · [How it becomes trusted](#from-draft-to-trusted-release) · [What is here today](#what-is-here-today) · [Verify a release](#verify-a-release) · [Contribute](#contribute-in-15-minutes)

</div>

> **Status: pre-alpha.** The latest signed pre-release is `v0.0.1-rc3` (2026-12-22). It holds 12 overlays.
> Each was drafted by an LLM and **reviewed by a maintainer** against its evidence links. The feed is still
> small, and how much noise it removes on real repositories is not measured yet. Adding or re-checking an
> overlay is the most useful contribution right now: see [Contribute](#contribute-in-15-minutes).

## Start here

> [!IMPORTANT]
> **This repository is data, not a tool.** You do not install or run anything from it. The
> [Zero-Day Hat engine](https://github.com/exponen-agi/zero-day-hat) downloads and verifies its releases for you.

Two words used on this page:

- An **advisory** is a public notice that a version of a software package has a security bug, such as a CVE or
  GitHub Advisory (GHSA) entry.
- An **overlay** is a small file in this repository that adds to one advisory what it usually leaves out: which
  function is broken, when it can be exploited, and how to fix it.

Pick your path:

| I want to | Go to |
| :-- | :-- |
| Try Zero-Day Hat on my code | [Quick start](https://github.com/exponen-agi/zero-day-hat/blob/main/docs/quickstart.md) in the main repository |
| Decide whether to pilot it | [Evaluate Zero-Day Hat](https://github.com/exponen-agi/zero-day-hat/blob/main/docs/evaluate.md) in the main repository |
| Review or add an overlay | [Contribute in 15 minutes](#contribute-in-15-minutes) |
| Check a release's signature | [Verify a release](#verify-a-release) |

## How this repository works with Zero-Day Hat

```text
 zero-day-hat (main repo)                     zero-day-hat-feed (this repo)
 the engine you install and run               overlays, reviewed in pull requests
 ──────────────────────────────               ───────────────────────────────────
 1. you run a scan                            3. maintainers write and review overlays
 2. engine asks OSV which advisories          4. CI builds and signs a release (tag vX.Y.Z)
    match your packages                                         │
 5. zdh feed-update downloads the release ◄─────────────────────┘
    and checks signature + hashes locally
 6. engine uses reviewed overlays to see
    whether your code uses the broken part
```

1. You install and run the engine from the [main repository](https://github.com/exponen-agi/zero-day-hat).
   Nothing is installed from here.
2. The engine asks [OSV](https://osv.dev) which advisories exist for the packages your project uses (by name
   only), then checks your installed versions against them on your machine.
3. Maintainers here write overlays that add "which function, when exploitable, how to fix" to an advisory ID.
   Each one is reviewed in a pull request.
4. When a maintainer pushes a version tag, CI builds a release and signs it.
5. `zdh feed-update` downloads that release and checks its signature and file hashes on your machine.
6. The engine uses the reviewed overlays to tell whether your code actually uses the broken part.

**Without the feed** the engine still works, but only as a version matcher: it flags every installed affected
version, like other scanners. The feed is what lets it say more.

Today step 3 covers 12 advisories, all reviewed by one maintainer (see the status note above). Step 5 has a
caveat while this repository is private, covered in [Use the feed](#use-the-feed).

The main repository's own explanation:
[How the two repositories work together](https://github.com/exponen-agi/zero-day-hat#how-the-two-repositories-work-together).

## Use the feed

These commands run from a clone of the [main repository](https://github.com/exponen-agi/zero-day-hat), not from
this one. The engine downloads, verifies and installs a release for you:

```bash
node packages/cli/src/cli.ts feed-update --tag v0.0.1-rc3
```

Name the tag. Without `--tag`, the engine asks for the latest full release, and every release so far is a
pre-release.

While this repository is private, an anonymous download returns HTTP 404. In that case, download the three release assets
with access, then install them from the folder. Air-gapped sites use the same command:

```bash
node packages/cli/src/cli.ts feed-update --from-dir /path/to/release-assets
```

Full walkthrough: [getting started](https://github.com/exponen-agi/zero-day-hat/blob/main/docs/getting-started.md).

The sections below go deeper.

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

<img src="docs/diagrams/overlay-before-after.svg" alt="Left: the upstream advisory says systeminformation below 5.3.1 is affected, so every repository with it gets an alert. Right: the overlay adds the six vulnerable functions, the exploit condition, that it is exploited in the wild, the fix and a mitigation, with evidence links, and that a maintainer reviewed it. Bottom: a repository that calls inetLatency is surfaced with the line number; one that never imports the package is dropped with a logged reason." width="100%">

A real overlay, [`overlays/ghsa-2m8v-572m-ff2v.yml`](overlays/ghsa-2m8v-572m-ff2v.yml), shortened:

```yaml
id: GHSA-2m8v-572m-ff2v            # the upstream advisory it adds to (join key)
aliases: [CVE-2021-21315]
affected_symbols:                  # where the bug is -> used by the engine's usage check
  - { package: systeminformation, symbol: inetLatency,   kind: function }
  - { package: systeminformation, symbol: inetChecksite, kind: function }
  - { package: systeminformation, symbol: services,      kind: function }
  - { package: systeminformation, symbol: processLoad,   kind: function }
  - { package: systeminformation, symbol: getDynamicData, kind: function }
  - { package: systeminformation, symbol: getAllData,    kind: function }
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
  reviewed_by: [cloudbloqavi]      # a person checked it; empty would mean it can never hide a finding
  reviewed_on: 2026-12-17
```

What the engine does with it, in real runs against `systeminformation@5.3.0` with the signed `v0.0.1-rc2` feed:

| Your repository | Without the feed | With this overlay |
| :-- | :-- | :-- |
| Calls `si.inetLatency()` | Alert: version is affected | Alert, **plus the exact line**: "inetLatency is referenced at src/index.js:1" |
| Calls `si.getAllData()` | Alert: version is affected | Alert, **plus the exact line**: "getAllData is referenced at src/index.js:1" |
| Installs the package as a direct dependency but never imports it | Alert: version is affected | **Dropped, with the reason logged**: "systeminformation is a direct dependency that no other installed package requires, and none of the 3 files in the repository imports systeminformation ..." |

A drop like this needs a reviewed overlay, and only npm symbols of kind function, class or module can cause
one. Today that means the systeminformation and mongo-express overlays. The other overlays sharpen the
explanation and the fix, but give pass or unknown, and unknown never drops.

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
| [`overlays/`](overlays/) | One YAML file per advisory, named by lowercase advisory ID | **12 overlays** (5 npm, 7 PyPI), all drafted by an LLM, reviewed by a maintainer and in tier hot |
| [`rules/`](rules/) | Detection rule packs ([draft format](docs/rule-format.md)) | Planned. Empty, and the engine does not read rules yet |
| [`watchlist/`](watchlist/) | Issues known before they get an advisory ID | Planned. Empty, no format yet |
| [`archive/`](archive/) | Signed packs for inactive overlays ([tiers](docs/tiers.md)) | Planned. Empty |
| [`examples/`](examples/) | A clearly fake overlay and manifest to copy from | Works today |
| [`schemas/`](schemas/) | JSON Schemas, synced from the main repository, never edited here | Works today |
| [`scripts/`](scripts/) | Bundle build, evidence checks, schema sync, doc coherence gate | Works today |

Eight overlays cover advisories in CISA KEV (known to be exploited): systeminformation, vite,
react-server-dom-\*, mongo-express and n8n (npm), and apache-superset, apache-airflow and langflow (PyPI).
Four more cover orjson (PyPI), PYSEC-2026-4403 to -4406, which have no fixed release yet. Coverage starts
where a precise answer matters most.

## Verify a release

You do not need to do this to use the feed, because the engine runs the same checks. Do it if you want to
check a release yourself, or mirror it internally.

The first signed release, the pre-release `v0.0.1-rc1`, was verified on 2026-12-10 with the command below
(cosign v3.1.4, output "Verified OK"). `v0.0.1-rc2` (8 reviewed overlays) and `v0.0.1-rc3` (12 reviewed
overlays) followed. `v0.0.1-rc3` is the latest. Releases are signed with [cosign](https://docs.sigstore.dev/cosign/overview/) keyless signing from the
release workflow. What is signed is `manifest.json`. Its signature is the Sigstore bundle
`manifest.json.sigstore.json` attached to the same release. With cosign v3:

```sh
cosign verify-blob \
  --bundle manifest.json.sigstore.json \
  --certificate-identity-regexp '^https://github\.com/exponen-agi/zero-day-hat-feed/\.github/workflows/release\.yml@refs/tags/v.*$' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com \
  manifest.json
```

The identity of the `v0.0.1-rc3` signature, as the engine reported it on 2026-12-22, is
`https://github.com/exponen-agi/zero-day-hat-feed/.github/workflows/release.yml@refs/tags/v0.0.1-rc3`,
with issuer `https://token.actions.githubusercontent.com`.

While this repository is private, downloading release assets needs credentials, and an anonymous download
returns HTTP 404. Install from a folder instead, as shown in [Use the feed](#use-the-feed). All releases:
[Release history](docs/release-process.md#release-history).

After the signature checks out, compare the bundle's SHA-256 with `bundle_sha256` in the signed
`manifest.json`, then each file's SHA-256 with its entry under `files`. The engine does the same checks in that
order, and also refuses a release older than the one it already has.

## Contribute in 15 minutes

Every overlay here is reviewed, so the most valuable thing you can do today is **add a new overlay, with
evidence, or re-check an existing one**:

1. Add: start from [`examples/overlay.EXAMPLE-0001.yml`](examples/overlay.EXAMPLE-0001.yml) for an advisory
   that affects an npm or PyPI package. Open follow-ups: a separate overlay for Next.js
   (GHSA-9qr9-h5gf-34mp) and one for the `n8n-workflow` package.
2. Re-check: pick a file in [`overlays/`](overlays/), open every `evidence` link yourself, and check the
   package names, fixed versions and listed functions against the source. An open follow-up: the
   systeminformation 4.34.11 backport entry.
3. Fix what is wrong with a source, or leave it out.
4. Run the checks locally, and open a pull request.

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
