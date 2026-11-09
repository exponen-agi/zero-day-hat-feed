# Release process

Data changes arrive as pull requests and are reviewed by a person. A release is cut by
tagging. CI builds the bundle, signs it with keyless signing, and publishes it. Nothing is
published by hand.

```mermaid
flowchart LR
  A[Cron job in main repo drafts changes] --> B[Pull request here]
  B --> C[validate workflow]
  C --> D[Maintainer review]
  D --> E[Merge]
  E --> F[Tag v*]
  F --> G[Build bundle and manifest]
  G --> H[Sign with cosign keyless]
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
7. **Sign.** The workflow signs the bundle and the manifest with cosign using the GitHub
   OIDC identity. There is no long-lived key.
8. **Publish.** The workflow uploads the bundle, manifest, signatures and certificates to a
   GitHub release. Only this job has `id-token: write` and `contents: write`.
9. **Verify.** Clients verify before use. Command: [README](../README.md#verify-a-release).

Bundles and manifests are never committed. The manifest format is described by the schema
in the main repository, and an illustrative copy is
[`examples/manifest.example.json`](../examples/manifest.example.json).

Status: Planned. No release has been cut.
