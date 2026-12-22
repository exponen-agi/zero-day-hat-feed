# Overlay format

This page lists the fields of an overlay and says which ones the Zero-Day Hat engine uses
today.

An overlay adds relevance information to one upstream advisory. It does not copy the
advisory. The JSON Schema is owned by the main repository and synced into
[`schemas/`](../schemas/README.md). If this document and the schema disagree, the schema
wins and this document has a bug.

One file per advisory, in `overlays/`. The filename is the lowercase primary ID plus
`.yml`, for example `ghsa-xxxx-xxxx-xxxx.yml`.

## Field reference

| Field | Type | Meaning |
| :-- | :-- | :-- |
| `schema_version` | integer | Currently `1` |
| `id` | string | Upstream primary advisory ID, as published |
| `aliases` | list of strings | Other IDs for the same issue |
| `packages` | list of `{ecosystem, name}` | Affected packages. Ecosystem names follow OSV ecosystem strings |
| `affected_symbols` | list of `{package, symbol, kind, note}` | Where the bug is. `kind` is one of function, class, module, config, endpoint, binary |
| `exploit_conditions` | list of strings | Plain-language conditions under which it is exploitable |
| `runtime_indicators` | list of `{kind, value, note}` | What to look for in a running system. `kind` is one of process, library, port, header, file, env |
| `exploit_status` | enum | One of unknown, none_known, poc_public, exploited_in_wild |
| `fix` | `{summary, min_fixed_versions, mitigations}` | `min_fixed_versions` is a list of `{ecosystem, name, version}` |
| `evidence` | list of `{url, title, retrieved}` | At least one entry. See [evidence-policy.md](evidence-policy.md) |
| `tier` | enum | hot, warm or cold. See [tiers.md](tiers.md) |
| `provenance` | `{drafted_by, reviewed_by, reviewed_on}` | `drafted_by` is llm or human. `reviewed_by` is a list of handles. `reviewed_on` is a date or null |
| `updated` | date | Last change to the overlay |

Rules enforced by `scripts/check_evidence.py`: at least one evidence URL, and a hot
overlay drafted by an LLM needs a non-empty `reviewed_by`.

## Used by the engine today?

The engine reads overlays only from a feed whose signature verified. It joins an overlay to
an advisory, then uses these fields. Checked against the engine source in
`packages/engine/src` of the main repository on 2026-12-10.

| Field | Used today? | How |
| :-- | :-- | :-- |
| `id`, `aliases` | **Yes**, join key | An advisory joins an overlay when its ID or one of its aliases matches `id` or an entry of `aliases`, case ignored. An overlay with no `id` is refused. If two overlays share a primary ID, or two overlays claim one advisory, none of them is used (`overlay.ts`) |
| `evidence` | **Yes**, required and shown | An overlay with no evidence, or an entry without a `url`, is refused with a logged reason (`overlay.ts`). `zdh explain` shows the links (`explain.ts`) |
| `affected_symbols` | **Yes**, usage stage | Stage 2 checks whether your code imports the package and names the symbol (`stages/usage.ts`). Only `function`, `class` and `module` symbols can lead to a drop. A `config`, `endpoint` or `binary` symbol gives unknown, which never drops. `note` is not read |
| `provenance.reviewed_by`, `provenance.reviewed_on` | **Yes**, review gate | An overlay counts as reviewed only when `reviewed_by` names someone and `reviewed_on` is a date. A drop from an unreviewed overlay is turned into unknown, so the finding stays surfaced (`disposition.ts`) |
| `exploit_status` | **Yes**, shown | `zdh explain` shows it with the overlay as its source (`explain.ts`) |
| `fix.mitigations` | **Yes**, fallback | `zdh propose-fix` offers them when no fixed version is known (`fix/propose.ts`) |
| `exploit_conditions`, `runtime_indicators` | **Partial**, presence only | If both are empty, stage 3 (exposure) is skipped. Their text is not evaluated, and exposure never drops (`stages/exposure.ts`) |
| `packages` | No | Usage matches on `affected_symbols[].package` instead |
| `fix.summary` | No | |
| `fix.min_fixed_versions` | No | The fixed version in `propose-fix` comes from the OSV record. The LLM triage library reads it, but nothing calls that library yet (`llm/prompt.ts`) |
| `tier` | No | A label only today. See [tiers.md](tiers.md) |
| `provenance.drafted_by` | No | Review status comes from `reviewed_by` and `reviewed_on` |
| `note` fields, `schema_version`, `updated` | No | `updated` is part of the LLM triage cache key, which nothing calls yet |

Rule packs and the watchlist are never read by the engine.

## A real overlay, annotated

An excerpt of [`overlays/ghsa-2m8v-572m-ff2v.yml`](../overlays/ghsa-2m8v-572m-ff2v.yml),
a command injection in the npm package `systeminformation`. Comments are added here. The
file has more symbols and evidence entries.

```yaml
id: GHSA-2m8v-572m-ff2v           # joined to the OSV advisory with this ID
aliases:
  - CVE-2021-21315                # or with this one
affected_symbols:
  - package: "systeminformation"
    symbol: "inetLatency"         # usage stage looks for this name in your code
    kind: function                # function, class or module: a drop is possible
exploit_status: exploited_in_wild # shown by zdh explain
fix:
  summary: "Upgrade systeminformation to 5.3.1 or later."
  mitigations:                    # offered by propose-fix when no fixed version is known
    - "Before calling the listed functions, accept only strings as the parameter and reject arrays."
evidence:
  - url: https://osv.dev/vulnerability/GHSA-2m8v-572m-ff2v
    title: "OSV record GHSA-2m8v-572m-ff2v"
    retrieved: 2026-11-14
provenance:
  drafted_by: llm
  reviewed_by: [cloudbloqavi]     # empty would mean unreviewed: the overlay could not hide a finding
  reviewed_on: 2026-12-17
```

With the signed feed `v0.0.1-rc2`, a repository that calls `inetLatency` or `getAllData` gets
a usage pass with the file and line. A repository where `systeminformation` is a direct
dependency that nothing else requires and nothing imports gets a usage drop, with the reason
logged. With feed `v0.0.1-rc1`, when this overlay was unreviewed, the engine reported
"overlay GHSA-2m8v-572m-ff2v is unreviewed, so its drop is not honoured" and kept the finding
surfaced.

## Full example (fictional)

The real file is [`examples/overlay.EXAMPLE-0001.yml`](../examples/overlay.EXAMPLE-0001.yml).
`EXAMPLE-0001` is a made-up ID. Nothing in it is real advisory data.

```yaml
schema_version: 1
id: EXAMPLE-0001            # upstream primary ID, as published
aliases: []                 # other IDs
packages:
  - ecosystem: npm          # OSV ecosystem string
    name: example-package
affected_symbols:
  - package: example-package
    symbol: parseConfig
    kind: function
    note: Fictional.
exploit_conditions:
  - Called with untrusted input and the strict option off.   # fictional
runtime_indicators:
  - kind: library
    value: example-package
    note: Loaded in the process.
exploit_status: unknown     # unknown until evidence says otherwise
fix:
  summary: Upgrade to the first fixed version.
  min_fixed_versions:
    - ecosystem: npm
      name: example-package
      version: 0.0.0
  mitigations:
    - Turn the strict option on.
evidence:
  - url: https://example.com/advisories/EXAMPLE-0001
    title: Placeholder evidence link
    retrieved: 2026-11-07   # the day you opened it
tier: warm
provenance:
  drafted_by: human         # llm until a person has reviewed
  reviewed_by: [example-reviewer]
  reviewed_on: 2026-11-07
updated: 2026-11-07
```
