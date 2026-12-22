# Next steps

> **Resume here.** The ordered list of what to do next in this repo. Last updated 2026-12-22.
> The cross-repo order, the decisions and the reasoning are in the main repo's
> [`intent/NEXT.md`](https://github.com/exponen-agi/zero-day-hat/blob/main/intent/NEXT.md).
> This file only lists the feed repo's own steps and what each one waits on.

## Start here (first session back)

- [x] **F-01 Confirm the maintainer handle.** `cloudbloqavi` is the GitHub login of the account
  the 2026-11-14 session ran under, so the inference holds.
- [ ] **F-02 Do the repo settings checklist** (below). Only you can do these.
- [x] **F-03 Dry-run the release workflow,** then verify the signature as the README
  documents. **Done 2026-12-10.** The workflow ran on tag `v0.0.1-rc1` (run 48481417273,
  success, every step green). The release is a published pre-release, not "Latest", with
  `manifest.json`, `manifest.json.sigstore.json` and `zero-day-hat-feed-0.0.1-rc1.tar.gz`.
  `manifest.json` passes `schemas/bundle-manifest.schema.json`, and the tarball's SHA-256
  equals `bundle_sha256`. The README's `cosign verify-blob` command printed "Verified OK"
  (cosign v3.1.4). The engine's `zdh feed-update --from-dir` and `feed-status` also returned
  `signature_verified: true`. `zdh feed-update` downloading from GitHub was not tested then, while the repo was private.
  Both repos are public now, and on 2026-12-22 `zdh feed-update --tag v0.0.1-rc3` downloaded
  and verified rc3 with no token. Still open: whether to keep or delete
  the test release and tag.
- **Releases since F-03.** `v0.0.1-rc2` (2026-12-21) holds the eight reviewed overlays.
  `v0.0.1-rc3` (2026-12-22, built from `9be6ae6`) holds all 12 reviewed overlays and is the
  latest. Both are pre-releases with tags pushed by hand. The engine verified rc3 on 2026-12-22:
  signature verified, signer `release.yml@refs/tags/v0.0.1-rc3`, tiers hot 12, warm 0, cold 0.
  `zdh feed-update` without `--tag` skips pre-releases, so name the tag or use `--from-dir`.
  `v0.0.1-rc1` holds the unreviewed drafts and must not be treated as a reviewed feed.

## Steps that wait on the main repo

| ID | Task | Waits on |
| :-- | :-- | :-- |
| F-04 | **Done 2026-11-14.** `schemas/rule.schema.json` (draft v0) is synced from the main repo, and the evidence check now reads rule packs. The format itself is still a draft | Nothing |
| F-05 | ~~`release.yml` signs `manifest.json` into a Sigstore bundle (cosign v3.1.4, pinned), the format the engine verifies, and the README has the matching `verify-blob` command.~~ Done 2026-11-18, ran 2026-12-10 (F-03). The real signing identity is confirmed: `https://github.com/exponen-agi/zero-day-hat-feed/.github/workflows/release.yml@refs/tags/v0.0.1-rc1`, issuer `https://token.actions.githubusercontent.com`. Open: decide whether to sign the tarball too (today it is covered by its hash in the signed manifest) | Nothing |
| F-06 | Add a CI check that `schemas/` matches a pinned tag of the main repo, so drift is caught | A first tag in the main repo |
| F-07 | **Half done.** `NOTICE` lists each source's terms, read on 2026-11-14. Still open: the license of the overlays themselves, then `GOVERNANCE.md`, `LICENSE` and the README | Your decision (N-06 in the main repo, which holds the recommendation) |

## Content and operations

| ID | Task | Notes |
| :-- | :-- | :-- |
| F-08 | ~~Review the eight drafted overlays.~~ **Done 2026-12-17.** Six drafts corrected in PR #16, all eight signed off in PR #17 (`reviewed_by: [cloudbloqavi]`, tier warm to hot, all in KEV), shipped in `v0.0.1-rc2`. Four orjson overlays (PYSEC-2026-4403 to -4406) drafted in PR #18 and signed off in PR #19 on 2026-12-21 (tier hot), shipped in `v0.0.1-rc3`. Open follow-ups: a systeminformation 4.34.11 backport entry, and separate overlays for Next.js GHSA-9qr9-h5gf-34mp and the `n8n-workflow` package | Nothing |
| F-09 | Decide how the pipeline opens pull requests here | Recommended: a GitHub App with only pull-request and contents-on-branch permission, not a personal token. Needed before the cron pipeline in the main repo can run |
| F-10 | Add a tier script with the promote and demote rules from `docs/tiers.md`, with every change logged | Thresholds are still to be tuned. Wait for real overlays |
| F-11 | Define the archive pack format for cold overlays and how a client fetches one by ID | Only after a cold tier exists |
| F-12 | **Done 2026-11-14.** `scripts/check_evidence_urls.py`, run in CI with `continue-on-error` | Its first run on GitHub has not been seen yet |

### What to check when reviewing the first overlays (F-08)

Settled in PR #16 (2026-12-17); kept as a record. n8n publishes 1.120.4, 1.121.1 and 1.122.0,
each of which carries the fix. Airflow publishes 1.10.11, the release Apache recommends, not
the release candidate. The points as they were raised:

- `ghsa-v98v-ff95-f3cp` (n8n): OSV gives fixed versions 1.120.4 and 1.121.1, and the overlay
  uses those. The advisory prose names 1.122.0. Decide which to publish.
- `ghsa-rvmq-4x66-q7j3` (Airflow): the fixed version is `1.10.11rc1`, as OSV has it. The
  module named under `affected_symbols` comes from comparing the 1.10.10 and 1.10.11 example
  DAG, not from an advisory that names the file.
- `ghsa-rvqx-wpfh-mfx7` (Langflow): the KEV entry links GHSA-c995-4fw3-j39m, which OSV marks as
  a withdrawn duplicate. It is not in `aliases`.
- Several overlays list a config setting under `affected_symbols` with `kind: config`
  (Vite, Superset, Airflow). These are preconditions, not the faulty code. Confirm that use.
- `ghsa-fv66-9v8q-g76r` (React Server Components) lists only the three `react-server-dom-*`
  packages, as OSV does. Frameworks that bundle them, such as Next.js, have their own advisories.
- No `github.com` advisory page, NVD page or fix commit could be opened from the session that
  drafted these. Evidence links are the OSV page, the GitHub Advisory Database raw record and
  the KEV JSON feed.

## Repo settings checklist (only you can do these)

- [ ] Branch protection on `main`: require a pull request and the `validate` check.
- [ ] Turn on private vulnerability reporting. `SECURITY.md` relies on it, and feed poisoning
  is the main risk to report.
- [ ] Turn on secret scanning with push protection and Dependabot alerts.
- [ ] Set the repository description and topics.

## Known gaps

- `min_engine_version` in the bundle builder is the placeholder `0.0.0`. Every manifest
  so far, `v0.0.1-rc1` to `v0.0.1-rc3`, carries it.
- `rules/` is empty.
- All 12 overlays were reviewed by the same single maintainer. Two-person review needs a second
  maintainer.
- How much noise the feed removes on real repositories is not measured yet (pilot N-07 in the
  main repo).

## How to resume

1. Open the repo in your coding agent. It reads `AGENTS.md`, which points here.
2. Work "Start here" first, then the steps whose blockers have cleared.
3. Tick items off in this file in the same pull request as the work.
4. Before pushing, run `python3 -m unittest discover -s tests`,
   `python3 scripts/check_evidence.py overlays rules` and
   `node scripts/check-doc-coherence.js`.
