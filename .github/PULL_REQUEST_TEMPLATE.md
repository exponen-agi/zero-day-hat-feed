## What changed

<!-- One line: which advisory, rule or doc. -->

## Evidence checklist

- [ ] Every claim has a source link I actually opened (listed under `evidence`).
- [ ] No identifiers, versions, symbols or URLs were invented. Unverified items are marked `unverified` or left out.
- [ ] No upstream advisory text was copied in. The overlay adds symbols, conditions, indicators and fix guidance.
- [ ] `provenance.drafted_by` is accurate. If `llm`, `reviewed_by` is filled only after a person checked the evidence.
- [ ] The filename is the lowercase primary advisory ID plus `.yml`.
- [ ] Tier is set, and any tier change is explained below.
- [ ] I ran `python3 scripts/check_evidence.py overlays rules` and the tests.
- [ ] I did not weaken a rule or check to make CI pass.

## Notes for the reviewer

<!-- Anything uncertain, and any tier change with the reason. -->
