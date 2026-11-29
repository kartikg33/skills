# Validation

Run from the repository root:

```sh
python3 skills/governance-architect/tests/validate_skill.py
python3 -m unittest skills/governance-architect/tests/validate_raid.py
```

Checks:

- `SKILL.md` frontmatter: `name` equals directory name, `description` under 1024 characters, `user-invocable` present.
- Required references, workflows and templates all exist, including RAID reference, workflow, register and governance report.
- Every capability workflow has Purpose, Steps, Outputs, Stop condition and Gate sections. The worked supplier example has seven numbered steps plus a design verification step.
- Every template contains a table.
- RAID reference contains the taxonomy, relationship types, three operating modes and the enterprise risk management boundary.
- RAID register contains entry IDs, relationship IDs, governance implications and closure protocol.
- Traceability matrix contains all six stages: business objective → governance requirement → architectural control → operational evidence → assurance → improvement.
- Documented versus implemented controls are distinguished in the entry point and quality gates.
- All relative Markdown links resolve.

`validate_raid.py` exercises the RAID helper: structural validation, materiality and ownership gates, closure evidence, derived relationship chains, Markdown report generation and CSV round-trip.

The validators check structure, traceability claims and helper behaviour only. Quality of governance judgements remains subject to [../references/quality-gates.md](../references/quality-gates.md).
