# Changelog

All notable changes to this repository are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Feed releases will follow
[Semantic Versioning](https://semver.org/spec/v2.0.0.html) once the first one is cut.

## [Unreleased]

### Added

- Four overlays for orjson (PYSEC-2026-4403 to -4406): two `loads()` bugs and two `dumps()`
  bugs with no fixed release. Drafted by an LLM, unreviewed and in the warm tier. Their
  mitigations give `zdh propose-fix` something to offer where OSV has no fixed version.
- First signed pre-release `v0.0.1-rc1` (workflow run 48481417273), verified with cosign on 2026-12-10. The README, `docs/release-process.md`, `release.yml` comments and `intent/NEXT.md` no longer say the release workflow has never run.
- Mark pre-release tags as pre-releases in the release workflow (PR #10).
- The first eight overlays, for advisories in the CISA KEV catalog that affect npm or PyPI
  packages. All are drafted by an LLM, unreviewed and in the warm tier until a person
  reviews them.
- `schemas/rule.schema.json` (draft v0), synced from the main repository, so rule packs
  are validated in CI.
- `scripts/check_evidence_urls.py`: a non-blocking check that evidence URLs are well formed
  and reachable.
- `NOTICE` now lists each upstream source with its data license and the page it was read on.

### Changed

- Docs describe the reviewed feed: 12 reviewed overlays in tier hot, releases `v0.0.1-rc2` and `v0.0.1-rc3` (latest) with the rc3 signer and a re-run rebuild check, the tier changes in PRs #17 and #19, a usage drop that the reviewed systeminformation overlay now causes, and adding or re-checking an overlay as the most useful contribution. The overlay diagram shows the reviewed state.
- The four orjson overlays (PYSEC-2026-4403 to -4406) are reviewed (`reviewed_by: [cloudbloqavi]`,
  2026-12-21) and moved from tier warm to hot: disclosed 2026-12-10 with no fixed release, and matched by a
  client scan (immich).
- All eight overlays are reviewed (`reviewed_by: [cloudbloqavi]`, 2026-12-17) and moved from tier warm to hot, because each is in CISA KEV. From the next release the engine honours their usage drops.
- Six draft overlays corrected after checking every claim against OSV, the GitHub Advisory Database, CISA KEV and the packages' own source: missing affected functions (systeminformation `getAllData` and `getDynamicData`, mongo-express `toSafeBSON`), the langflow-base endpoint, the n8n 1.122.0 fix line, and wording on preconditions and mitigations (Superset, Airflow). All eight overlays are still unreviewed: a person signs off with `reviewed_by`.
- README now opens with a plain-language on-ramp: "Start here" (this repository is data, not a tool, with a pick-your-path table) and "How this repository works with Zero-Day Hat" (a diagram and six steps from scan to signed release). The technical sections follow unchanged. `docs/README.md` gains a "New here?" section.
- README and docs rewritten: what an overlay adds (with a real before and after), how a draft becomes a trusted signed release, what is here today versus planned, and how to review a draft overlay. New diagrams in `docs/diagrams/`.
- The release workflow signs `manifest.json` into a Sigstore bundle with a pinned cosign, so
  the engine can verify it. The manifest schema allows a null tier for files that are not
  overlays, as the bundle builder writes them.

### Fixed

- `scripts/check_evidence.py` rejected every valid rule pack, because it looked for
  evidence only at the top level. It now checks the evidence of each rule.

- `intent/NEXT.md`: the ordered next steps for this repo.
- Repository scaffolding: layout, data format docs, example overlay and manifest.
- `scripts/build_bundle.py` and `scripts/check_evidence.py`, with unit tests.
- Validation and signed-release GitHub Actions workflows.
- Contribution, security, governance and conduct documents.
