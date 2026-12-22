# Tiers

This page explains the hot, warm and cold tiers that decide how much of an overlay ships in
each release.

> **Status.** A tier is a label only today. Every overlay ships in full in every release,
> whatever its tier, and the engine does not read `tier`. The compact index, on-demand
> fetch of warm overlays and cold archive packs are **Planned**. `archive/` is empty.

Content is tiered by activity, not age. Nothing is deleted. Every tier change is logged in
the pull request that makes it.

## Definitions

| Tier | Meaning | Where it lives |
| :-- | :-- | :-- |
| hot | Exploited, recently changed, or matched by a client | Full overlay in `overlays/`, included in every release |
| warm | Active enough to keep, not urgent | Compact index in every release. Full overlay fetched on demand |
| cold | Quiet, rarely matched | Signed archive packs in `archive/`, retrieved by ID |

## Promote and demote rules (illustrative)

These show the intent. The thresholds are TBD and will be set from real activity data.

- Promote to hot when the exploit status becomes exploited_in_wild, when upstream changes
  materially, or when a client match is reported.
- Demote hot to warm after a sustained period with no change and no match.
- Demote warm to cold after a longer quiet period.
- Promote from cold on any new trigger above. Promotion restores the full overlay.

## Archive packs

A cold pack is a signed archive of overlays that left the active set. A pack is a build
artifact like any bundle, and the overlay source files remain in git history. Demotion
never removes an overlay's content, only its place in the default download.

## Log

Each tier change appears in the pull request description with the reason, and in the
overlay's `updated` field. Format of the field: [overlay-format.md](overlay-format.md).

Changes so far, all from warm to hot, by hand:

| Pull request | Overlays | Reason |
| :-- | :-- | :-- |
| #17 | The 8 CISA KEV overlays | Exploited in the wild |
| #19 | The 4 orjson overlays (PYSEC-2026-4403 to -4406) | Disclosed 2026-12-10 with no fixed release, and matched by a client scan |

Today all 12 overlays are hot, and none is warm or cold.
