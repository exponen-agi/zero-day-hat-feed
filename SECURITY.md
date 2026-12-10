# Security policy

This page says what counts as a security issue in the feed and how to report one.

## The main risk is feed poisoning

This repository's output is trusted by clients. A malicious or mistaken overlay or rule
can hide a real vulnerability from a user (a false drop) or push a harmful change. Treat
the following as security issues:

- A merged overlay, rule or watchlist entry that is false, misleading or unsupported by
  its evidence.
- Any way to publish content to a release without maintainer review.
- Any weakness in how releases are built, signed or verified.
- Prompt injection in advisory text that reached a draft and could reach a merge.

## Reporting

Use GitHub private vulnerability reporting: open the repository's Security tab and choose
"Report a vulnerability". Do not open a public issue for these. The repository is
currently private, so whether private reporting is available to you depends on your
access and the repository settings. Check the repository's Security tab.

Please include the file or workflow affected, what you expected and what happened, and
evidence. Reports will be acknowledged on a best-effort basis. This is a pre-alpha,
volunteer-run project and no response time is promised yet.

## Supported versions

One signed pre-release exists, `v0.0.1-rc1`. Its overlays are all unreviewed LLM drafts
(see [docs/release-process.md](docs/release-process.md#first-release-v001-rc1)). Only the
latest release is supported.

## Not security issues

A wrong or missing overlay with no malicious intent is a normal data bug. File an issue
using the overlay request template.

## Verifying what you download

Releases are signed with cosign keyless signing from the release workflow. What is signed
is described in [docs/release-process.md](docs/release-process.md#what-is-signed). The
verification command is in the [README](README.md#verify-a-release).
