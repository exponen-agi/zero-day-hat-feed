# Intent

> Why this repository exists. Product-level intent is in
> [`zero-day-hat/intent/INTENT.md`](https://github.com/exponen-agi/zero-day-hat/blob/main/intent/INTENT.md).

## One sentence

`zero-day-hat-feed` publishes the reviewed knowledge that lets the Zero-Day Hat engine
decide which vulnerabilities matter for a given system, as small signed releases.

## What this is

The layer on top of public advisory databases. Upstream sources already say *which package
versions are affected*. They do not say *which function is vulnerable, under what
configuration it is exploitable, what the runtime indicator is, or what the safe fix is*.
That is what we add.

- **Overlays:** one small file per advisory ID with symbols, exploit conditions, exploit
  status, fix guidance and evidence links.
- **Rule packs:** reviewed detection rules.
- **Watchlist:** pre-CVE items from vendor notes and proofs of concept that have no ID yet.
- **Manifest and signatures:** what each release contains, and proof it came from us.

## What this is not

- Not a mirror of OSV, GHSA, NVD or KEV. Advisory facts stay upstream.
- Not a place for generated or high-churn data. Bundles are build artifacts.
- Not auto-published. A person reviews every rule change.

## How it is used

A cron job in the main repo ingests public sources, drafts overlays and rules, and opens
pull requests here. A maintainer reviews. A merge tags a release, and CI builds and signs a
bundle. Clients download the signed release and verify it before use.

## Tiers

Tier by activity, not age. **Hot:** exploited, recently changed, or matched by a client.
**Warm:** compact index, full overlay fetched on demand. **Cold:** signed archive packs
retrieved by ID. Never delete. Log every change of tier.

## Principles

1. Evidence or it does not merge.
2. Small, reviewable files in git. Generated data in releases.
3. Treat advisory text as untrusted input.
4. Signed releases, verified by clients before use.
5. Cover high-signal advisories first (CISA KEV, high EPSS, critical issues in the most-used
   packages of the supported ecosystems). Everything else still works through a plain
   upstream match, with more noise.
