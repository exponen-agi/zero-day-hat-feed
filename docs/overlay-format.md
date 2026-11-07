# Overlay format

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

## Annotated example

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
