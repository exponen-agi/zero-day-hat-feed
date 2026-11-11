# Next steps

> **Resume here.** The ordered list of what to do next in this repo. Last updated 2026-11-09.
> The cross-repo order, the decisions and the reasoning are in the main repo's
> [`intent/NEXT.md`](https://github.com/exponen-agi/zero-day-hat/blob/main/intent/NEXT.md).
> This file only lists the feed repo's own steps and what each one waits on.

## Start here (first session back)

- [ ] **F-01 Confirm the maintainer handle.** `CODEOWNERS` uses `cloudbloqavi`, an inference.
- [ ] **F-02 Do the repo settings checklist** (below). Only you can do these.
- [ ] **F-03 Dry-run the release workflow,** then verify the signature as the README
  documents. The workflow only runs on a `v*` tag and has never run. Use a pre-release tag.
  After the test, decide whether to keep or delete the test release and tag.

## Steps that wait on the main repo

| ID | Task | Waits on |
| :-- | :-- | :-- |
| F-04 | Add a schema for rule packs. `rule-format.md` is draft v0 and has no schema, so validation of `rules/` is skipped | A `rule.schema.json` in the main repo, then `scripts/sync-schemas.sh` |
| F-05 | Make the signing decision final and document the verification command with the real identity | The signing answer (N-01 in the main repo) |
| F-06 | Add a CI check that `schemas/` matches a pinned tag of the main repo, so drift is caught | A first tag in the main repo |
| F-07 | Update `NOTICE` and the license decision for overlays | The attribution decision (N-06 in the main repo) |

## Content and operations

| ID | Task | Notes |
| :-- | :-- | :-- |
| F-08 | Choose and hand-check the first 5 to 10 overlays | Prefer advisories listed in CISA KEV that affect npm or PyPI packages. Open every evidence link yourself, and do not copy advisory text. Mark `drafted_by` honestly |
| F-09 | Decide how the pipeline opens pull requests here | Recommended: a GitHub App with only pull-request and contents-on-branch permission, not a personal token. Needed before the cron pipeline in the main repo can run |
| F-10 | Add a tier script with the promote and demote rules from `docs/tiers.md`, with every change logged | Thresholds are still to be tuned. Wait for real overlays |
| F-11 | Define the archive pack format for cold overlays and how a client fetches one by ID | Only after a cold tier exists |
| F-12 | Add a non-blocking check that evidence URLs are well-formed and reachable | Keep it advisory so an outage does not block a merge |

## Repo settings checklist (only you can do these)

- [ ] Branch protection on `main`: require a pull request and the `validate` check.
- [ ] Turn on private vulnerability reporting. `SECURITY.md` relies on it, and feed poisoning
  is the main risk to report.
- [ ] Turn on secret scanning with push protection and Dependabot alerts.
- [ ] Set the repository description and topics.

## Known gaps

- The signed-release workflow has never run, and the `cosign sign-blob` flags are untested.
- `min_engine_version` in the bundle builder is the placeholder `0.0.0`.
- `rules/` is empty and unvalidated until F-04.
- There are no real overlays yet. The only entry is the fake `EXAMPLE-0001`.

## How to resume

1. Open the repo in your coding agent. It reads `AGENTS.md`, which points here.
2. Work "Start here" first, then the steps whose blockers have cleared.
3. Tick items off in this file in the same pull request as the work.
4. Before pushing, run `python3 -m unittest discover -s tests`,
   `python3 scripts/check_evidence.py overlays rules` and
   `node scripts/check-doc-coherence.js`.
