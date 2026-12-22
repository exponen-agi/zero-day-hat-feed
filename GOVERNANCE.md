# Governance

This page says who decides what goes into the feed and how.

This repository is pre-alpha and maintained by the
[exponen-agi](https://github.com/exponen-agi) organization. The model is deliberately
small.

## Roles

- **Maintainers** review and merge every overlay and rule change, tag releases, and
  respond to security reports. Maintainers are listed in [CODEOWNERS](.github/CODEOWNERS).
- **Contributors** propose changes by pull request. See [CONTRIBUTING.md](CONTRIBUTING.md).

**Today.** [CODEOWNERS](.github/CODEOWNERS) lists one maintainer. That maintainer has
reviewed all 12 LLM-drafted overlays. Two-person review is not possible yet: a second
maintainer cannot review rule changes, or review the reviewer. The policy below stands. The
engine does not let an unreviewed overlay hide a finding.

## Decisions

- Data changes (overlays, rules, watchlist) are decided in pull-request review. A change
  without evidence is rejected. See [docs/evidence-policy.md](docs/evidence-policy.md).
- A maintainer other than the author reviews rule changes. An LLM-drafted change is never
  merged on the strength of the draft alone.
- Changes to the format, tiers or release process are proposed as pull requests that
  update the relevant document in [docs/](docs/README.md), and need maintainer approval.
- The main repository's [intent](https://github.com/exponen-agi/zero-day-hat/blob/main/intent/INTENT.md)
  wins on product questions. This repository's [intent](intent/INTENT.md) wins on feed
  questions.

## Releases and keys

Releases are signed by the release workflow with keyless signing. There is no long-lived
private key to hold or lose. See [docs/release-process.md](docs/release-process.md).

## Changing this document

By pull request, with maintainer approval.
