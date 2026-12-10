# Rule pack format

This page describes the proposed format for rule packs.

> **Planned: draft v0 format.** `rules/` is empty and the engine does not read rules yet.
> The format will change.

The authoritative schema is `rule.schema.json`, also draft v0. It is owned by the main
repository and synced into [`schemas/`](../schemas/README.md). Where this document and the
schema differ, the schema wins. CI already validates any rule pack against it, and
`scripts/check_evidence.py` checks each rule's evidence.

A rule pack is a YAML file in `rules/` that holds reviewed detection rules. A rule says how
to recognise the condition an advisory describes, in a repository or a running system.
Rules add to overlays. They are not a second advisory database.

## Fields

| Field | Type | Meaning |
| :-- | :-- | :-- |
| `schema_version` | integer | `0` while this format is a draft |
| `pack` | string | Pack name, lowercase with hyphens |
| `rules` | list | The rules, below |
| `updated` | date | Last change |

Each rule:

| Field | Type | Meaning |
| :-- | :-- | :-- |
| `id` | string | Unique within the pack |
| `title` | string | One line |
| `advisories` | list of strings | Upstream advisory IDs the rule relates to |
| `applies_to` | `{ecosystem, package, versions}` | Scope. `versions` copies the upstream affected range |
| `detection` | `{kind, pattern, note}` | `kind` is one of import, call, config, file, runtime. `pattern` is the match expression for that kind |
| `evidence` | list of `{url, title, retrieved}` | At least one entry. See [evidence-policy.md](evidence-policy.md) |
| `provenance` | `{drafted_by, reviewed_by, reviewed_on}` | Same meaning as in [overlays](overlay-format.md) |

## Example (illustrative, fake)

```yaml
schema_version: 0
pack: example-pack
rules:
  - id: example-rule-0001
    title: Fictional unsafe call to parseConfig
    advisories: [EXAMPLE-0001]
    applies_to:
      ecosystem: npm
      package: example-package
      versions: "<0.0.0"
    detection:
      kind: call
      pattern: "parseConfig(..., { strict: false })"
      note: Fictional.
    evidence:
      - url: https://example.com/advisories/EXAMPLE-0001
        title: Placeholder evidence link
        retrieved: 2026-11-07
    provenance:
      drafted_by: human
      reviewed_by: [example-reviewer]
      reviewed_on: 2026-11-07
updated: 2026-11-07
```

## Review

A maintainer reviews every rule. A rule is never weakened to make CI pass. See
[evidence-policy.md](evidence-policy.md).
