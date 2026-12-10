# Release process

Data changes arrive as pull requests and are reviewed by a person. A release is cut by
tagging. CI builds the bundle and manifest, signs the manifest with keyless signing, and
publishes them. Nothing is published by hand.

```mermaid
flowchart LR
  A[Cron job in main repo drafts changes] --> B[Pull request here]
  B --> C[validate workflow]
  C --> D[Maintainer review]
  D --> E[Merge]
  E --> F[Tag v*]
  F --> G[Build bundle and manifest]
  G --> H[Sign manifest with cosign keyless]
  H --> I[GitHub release]
  I --> J[Client downloads and verifies]
```

## Steps

1. **Draft.** A scheduled job in the main repository drafts overlays and rules and opens a
   pull request. People can open pull requests too. Drafts are marked `drafted_by: llm`.
2. **Validate.** The `validate` workflow runs YAML lint, schema validation (when schemas
   are present), the evidence check, the doc coherence gate and the tests.
3. **Review.** A maintainer checks evidence against [evidence-policy.md](evidence-policy.md).
4. **Merge.** Squash or merge into the main branch.
5. **Tag.** A maintainer pushes a tag starting with `v`.
6. **Build.** The `release` workflow runs `scripts/build_bundle.py`, which produces a
   deterministic `tar.gz` and a `manifest.json` with a SHA-256 per file and for the bundle.
7. **Sign.** The workflow signs `manifest.json` with cosign keyless, using the GitHub OIDC
   identity, and writes the Sigstore bundle `manifest.json.sigstore.json`. There is no
   long-lived key. The bundle is covered through the manifest, which records its SHA-256 and
   every file's SHA-256. The cosign version is pinned in the workflow.
8. **Publish.** The workflow uploads the bundle, `manifest.json` and
   `manifest.json.sigstore.json` to a GitHub release. Only this job has `id-token: write` and
   `contents: write`.
9. **Verify.** Clients verify before use. Command: [README](../README.md#verify-a-release).

Bundles and manifests are never committed. The manifest format is described by the schema
in the main repository, and an illustrative copy is
[`examples/manifest.example.json`](../examples/manifest.example.json).

Status: the workflow ran for the first time on tag `v0.0.1-rc1` (2026-12-10, run 48481417273,
success), and the release verified with the README command. That pre-release holds unreviewed
overlays (F-08 in [intent/NEXT.md](../intent/NEXT.md)).
