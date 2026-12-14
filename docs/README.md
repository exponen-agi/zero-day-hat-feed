# Documentation

This page points you to the right document for what you want to do.

## New here?

This repository is data for the Zero-Day Hat engine, not a tool you run. Start with
[README: start here](../README.md#start-here), then
[how this repository works with Zero-Day Hat](../README.md#how-this-repository-works-with-zero-day-hat).

## I want to use the feed

| Read | To learn |
| :-- | :-- |
| [README](../README.md) | What the feed is, what is in it today, and how the engine uses it |
| [README: verify a release](../README.md#verify-a-release) | The command that checks a release signature before you use it |
| [release-process.md](release-process.md) | How a release is built and signed, what is signed, and how to rebuild one yourself |

## I want to add or review an overlay

| Read | To learn |
| :-- | :-- |
| [CONTRIBUTING.md](../CONTRIBUTING.md) | How to add an overlay in 5 steps, and how to review one |
| [overlay-format.md](overlay-format.md) | Every overlay field, and which ones the engine uses today |
| [evidence-policy.md](evidence-policy.md) | What counts as evidence, and how to treat fetched and LLM-written text |
| [rule-format.md](rule-format.md) | The draft rule pack format (Planned, not read by the engine) |

## I want to know how trust works

| Read | To learn |
| :-- | :-- |
| [release-process.md](release-process.md) | Who can publish, what the workflow signs, and what the first release contains |
| [SECURITY.md](../SECURITY.md) | What counts as a security issue (feed poisoning) and how to report it |
| [tiers.md](tiers.md) | Hot, warm and cold tiers. A label only today |
| [GOVERNANCE.md](../GOVERNANCE.md) | Who reviews and merges, and who tags releases |

The authoritative JSON Schemas live in the main repository. See
[../schemas/README.md](../schemas/README.md).
