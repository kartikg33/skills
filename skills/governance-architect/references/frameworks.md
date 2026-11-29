# Framework-aware, not framework-first

This skill designs governance around how the organisation actually works. Frameworks supply testable detail where applicable; they are not the scope, the output or the proof.

## Rules

1. Start from business objective, actual workflow and risk. Derive requirements.
2. Consult a framework only where it adds a testable requirement, control detail or evidence expectation.
3. Record framework references in the traceability matrix as references, not as controls.
4. Never copy a control from a framework without linking it to an organisational risk and an enforcement point.
5. Never claim compliance from document review or from the existence of a mapping.
6. Where legal or regulatory interpretation changes obligations, defer to qualified human judgement.

## Framework references

| Framework | What it offers | How to use it | Boundary |
|---|---|---|---|
| ISO 27001 | Information security management system; risk treatment; Annex A controls; Statement of Applicability | Use risk treatment logic and Annex A as a checklist for testable security requirements already derived from organisational risk. Align evidence expectations with the SoA. | Do not generate an SoA or claim certification. Do not copy Annex A as the control set without risk linkage. |
| ISO 31000 | Risk management principles, framework and process; impact and likelihood treatment | Use its process to structure risk identification, analysis, evaluation and treatment. Feed tiers in methodology.md. | Do not produce a generic risk register as the deliverable. Risks must link to objectives, controls and tests. |
| COBIT | Governance objectives, processes, capability levels, responsibility structures | Use to structure responsibilities, governance objectives and maturity ratings. Useful for enterprise and IT governance alignment. | Do not reproduce COBIT process lists as an operating model. Design the model around real workflows and decision rights. |
| Sector regulation | Binding obligations, reporting and assurance requirements | Extract each obligation into a requirement with owner, control, evidence and test. Flag interpretation needs. | Legal interpretation and compliance claims belong to qualified humans and independent assurance, not the agent. |

## Procedure for framework use

1. Identify the objective and the workflow that delivers it.
2. Derive the governance requirement from risk and obligation.
3. Check the applicable framework clause for detail: control intent, evidence expectation, threshold, independence requirement.
4. Add the reference to `REQ-n` as `Framework reference: <clause>`.
5. Design the control from the organisation's workflow and risk tier.
6. Verify the chain in the traceability matrix.
7. State clearly: mapping shows alignment with a clause; it does not establish compliance.

## Anti-patterns

| Anti-pattern | Why it fails |
|---|---|
| Framework as scope | Produces a document set unrelated to how work happens |
| Compliance by document | "Policy matches clause" says nothing about operation |
| Certification by agent | Certification requires accredited, independent assessment |
| Control by annex | Controls exist on paper with no enforcement point or evidence |
| Mapping without traceability | No way to show which requirement is actually controlled and tested |
| One framework for everything | Misses organisation-specific risks and obligations; creates duplicate controls |

## Output language

Use: "The design addresses the intent of ISO 27001 clause A.x through control CTL-n; operation has not been independently assured."

Do not use: "The organisation is compliant with ISO 27001" or "This satisfies COBIT" based on artefact review alone.
