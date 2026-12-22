# Release process

This page explains how an overlay becomes a signed release and how you can check that a
release was built from this repository.

<img src="diagrams/release-flow.svg" alt="How an overlay becomes trusted knowledge: draft, pull request with checks, maintainer review, tag, signed release, verified by the engine before use." width="100%">

## Status

| Part | Status |
| :-- | :-- |
| Pull request checks (`validate` workflow) | **Works today** |
| Signed release on a pushed tag (`release` workflow) | **Works today.** First run on 2026-12-10 |
| Engine verifies the release before use | **Works today** |
| Reviewed overlays in a release | **Works today.** Since `v0.0.1-rc2`. The latest, `v0.0.1-rc3`, holds 12 reviewed overlays (see below) |
| Automated drafting job that opens pull requests | **Planned.** No such pipeline exists in the main repository yet. The first overlays were drafted in an agent session and merged by pull request |

## Steps

1. **Draft.** A person, or an LLM in a session a person runs, writes an overlay and opens a
   pull request. LLM drafts are marked `drafted_by: llm`. How to write one:
   [CONTRIBUTING.md](../CONTRIBUTING.md).
2. **Check.** The `validate` workflow (`.github/workflows/validate.yml`) runs on every pull
   request: YAML lint, schema validation, the evidence check, a non-blocking evidence URL
   check, the doc coherence gate and the tests.
3. **Review.** A maintainer checks the evidence against [evidence-policy.md](evidence-policy.md),
   then merges.
4. **Tag.** A maintainer pushes a tag that starts with `v` by hand. A merge does not create
   a release.
5. **Release.** The tag starts the `release` workflow (`.github/workflows/release.yml`). It is
   the only job with `id-token: write` and `contents: write`. In order, it:
   1. checks out the tagged commit and sets up Python 3.12;
   2. runs `python3 scripts/check_evidence.py overlays rules` and
      `python3 -m unittest discover -s tests` again on that commit;
   3. runs `scripts/build_bundle.py --feed-version <tag without the v> --out dist`, which
      writes the bundle `zero-day-hat-feed-<version>.tar.gz` and `manifest.json`;
   4. installs cosign v3.1.4 (pinned) and signs `manifest.json` with keyless signing, using
      the workflow's GitHub OIDC identity. The output is the Sigstore bundle
      `manifest.json.sigstore.json` (signature, certificate and transparency log proof in
      one file). There is no long-lived key;
   5. creates a GitHub release with the three files. A tag with a hyphen (`v0.0.1-rc1`) is
      marked as a pre-release and not as "Latest".
6. **Verify.** Clients verify before use. The command is in the
   [README](../README.md#verify-a-release). The Zero-Day Hat engine does the same checks
   itself and refuses a feed that fails them.

Bundles and manifests are never committed. The manifest format is defined by the schema in
the main repository. An illustrative copy is
[`examples/manifest.example.json`](../examples/manifest.example.json).

## What is signed

Only `manifest.json` is signed. The manifest records the SHA-256 of the bundle
(`bundle_sha256`) and the SHA-256 of every file in it (`files`). So the signature covers the
bundle and each overlay through those hashes. The tarball itself has no separate signature.

| Release asset | What it is |
| :-- | :-- |
| `manifest.json` | Feed version, build time, minimum engine version, tier counts, per-file and bundle SHA-256 |
| `manifest.json.sigstore.json` | Sigstore bundle over `manifest.json` |
| `zero-day-hat-feed-<version>.tar.gz` | The files from `overlays/`, `rules/` and `watchlist/` |

## Release history

All releases so far are pre-releases. A maintainer pushed each tag by hand, and `release.yml`
signed it. The engine verified each one.

| Tag | Date | Overlays |
| :-- | :-- | :-- |
| `v0.0.1-rc3` (latest) | 2026-12-22 | 12, all reviewed, all tier hot. Built from `9be6ae6` |
| `v0.0.1-rc2` | 2026-12-21 | 8, all reviewed (PR #16 corrections, #17 sign-off), all tier hot. Built from `f2c5dfd` |
| `v0.0.1-rc1` | 2026-12-10 | 8, all unreviewed LLM drafts, tier warm |

`min_engine_version` is the placeholder `0.0.0` in every manifest so far.

### First release: v0.0.1-rc1

- The tag `v0.0.1-rc1` was pushed on 2026-12-10. The `release` workflow (run 48481417273)
  succeeded at every step and published a pre-release with the three assets above.
- The signature was checked with the README's cosign command, with sigstore-python
  (`sigstore verify github`), and by the engine (`zdh feed-update --from-dir`, then
  `zdh feed-status` printed `signature verified: yes`).
- The repository was private then, so downloading release assets needed GitHub credentials,
  and only the engine's `--from-dir` path was tested. Both repositories are public now, and
  on 2026-12-22 `zdh feed-update --tag v0.0.1-rc3` downloaded and verified rc3 with no token.
- **It was not a reviewed feed.** Its 8 overlays were LLM drafts that no person had reviewed.
  The engine does not let an unreviewed overlay hide a finding: a drop such an overlay would
  cause is reported as unknown and the finding stays surfaced. See the main repository's
  [filtering pipeline](https://github.com/exponen-agi/zero-day-hat/blob/main/docs/filtering-pipeline.md).
  `v0.0.1-rc2` replaced it with the reviewed versions.

## Rebuild a release yourself

The bundle is deterministic. Paths are sorted, tar metadata is fixed and the gzip time is 0.
The same commit gives the same tarball bytes, and with the same `--generated-at` the same
`manifest.json`. You can check a release against the source. From a clone of this
repository, with `OUT` set to an empty scratch directory:

```sh
git fetch origin tag v0.0.1-rc3
mkdir -p "$OUT/src"
git archive v0.0.1-rc3 | tar -x -C "$OUT/src"
python3 scripts/build_bundle.py --root "$OUT/src" --feed-version 0.0.1-rc3 \
  --generated-at 2026-12-22T05:44:49Z --out "$OUT/dist"
(cd "$OUT/dist" && sha256sum *)
```

Run on 2026-12-22 with Python 3.13 (the workflow uses 3.12), the last two commands printed:

```text
wrote .../dist/zero-day-hat-feed-0.0.1-rc3.tar.gz
wrote .../dist/manifest.json
4e6f6dbdf42636dc7460d3a9da2d22bb04219a7d3a786f3320f101f5eab24430  manifest.json
567463f8d596e016d6fa9fcde590fe2f58f399d9c3f9b764752736bea82d7c4f  zero-day-hat-feed-0.0.1-rc3.tar.gz
```

Both hashes match the published release assets. The `--generated-at` value is the
`generated_at` field of the published `manifest.json`. Without it the manifest records the
current time, so only the tarball hash matches.
