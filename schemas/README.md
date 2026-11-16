# Schemas

The JSON Schemas for overlays, rules and the bundle manifest are owned by the main
repository, [exponen-agi/zero-day-hat](https://github.com/exponen-agi/zero-day-hat), in
its `schemas/` directory. They are synced here and never edited here. A fix to a schema
is a pull request to the main repository.

Sync with [`scripts/sync-schemas.sh`](../scripts/sync-schemas.sh), either from a local
checkout or from a pinned tag:

```sh
scripts/sync-schemas.sh --from ../zero-day-hat
scripts/sync-schemas.sh --tag <tag>
```

The files here were last synced from a local checkout of the main repository on 2026-11-14.
No tag exists there yet, so the copy is not pinned and nothing detects drift (F-06 in
[`intent/NEXT.md`](../intent/NEXT.md)).
