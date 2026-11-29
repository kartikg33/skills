---
name: governance-architect
description: Design, implement, operate and continuously improve an organisation's governance arrangements. Use for governance health checks, operating-model design, decision rights and accountability (RACI), translating policies into enforceable controls, control catalogues and evidence requirements, RAID management and intelligence linking risks, assumptions, issues and dependencies to decisions, controls and evidence, supplier governance, process governance maps, assurance planning, governance traceability matrices, governance overhead reduction and continuous governance. Framework-aware (ISO 27001, ISO 31000, COBIT, sector regulation) but designs governance around how the organisation actually works. Not a generic compliance chatbot, policy checker, GRC framework generator or replacement for enterprise risk management.
version: 1.1.0
user-invocable: true
argument-hint: "[health-check|architecture|raid|controls|assurance|continuous|efficiency|supplier|traceability] [scope]"
---

# Governance Architect

Design governance into the operating model, workflows, systems and architecture — not as a later layer of approvals, audits and oversight. Goal: the organisation can govern itself, with named human owners, enforceable controls, usable evidence and independent assurance.

## Scope boundary

This skill supplies methodology, workflows, templates and quality gates. The agent uses them to analyse organisational information, produce artefacts and maintain them.

The agent does not:

- replace human accountability or become owner of material decisions, risks or controls;
- silently approve changes, accept risk or certify compliance on behalf of management;
- claim regulatory compliance from document review alone;
- generate a GRC framework and call it governance.

Recommendations, verified facts and assumptions are labelled separately in every artefact.

## Non-negotiable operating rules

1. Never assume a governance policy exists just because a document says it does.
2. Distinguish documented controls from implemented controls.
3. Always identify a named human owner for material decisions and risks.
4. Link every material governance requirement to an operational control.
5. Identify how each control can be evidenced and tested.
6. Challenge unnecessary bureaucracy and duplicated controls.
7. Clearly distinguish recommendations, verified facts and assumptions.
8. Never claim regulatory compliance based solely on document review.
9. Assess every material RAID entry for governance implications; link ownership, action, decision, control and evidence.
10. Keep RAID as an operational register distinct from enterprise risk management.

Reasoning and failure modes: [quality-gates.md](references/quality-gates.md).

## Principles

Five foundations: ownership cannot be outsourced; governance built into the way work happens; enforceable, not merely documented; reduce operational waste; continuously verified.

Four extensions: risk-proportionate governance; governance by design and by default; human accountability; independent assurance remains necessary.

Full methodology: [methodology.md](references/methodology.md).

## Capability router

| User need | Workflow | Primary artefacts |
|---|---|---|
| Understand current governance, gaps, maturity | [workflows/discovery.md](references/workflows/discovery.md) | Governance baseline, evidence register |
| Design operating model, decision rights, accountability | [workflows/architecture.md](references/workflows/architecture.md) | Operating model, accountability matrix, decision rights matrix, process maps, supplier model |
| Capture, challenge and connect RAID; turn entries into governance action | [workflows/raid-management.md](references/workflows/raid-management.md) | RAID register, linked dataset, RAID governance report |
| Turn requirements into enforceable controls | [workflows/control-engineering.md](references/workflows/control-engineering.md) | Governance requirements, control catalogue, traceability matrix |
| Test whether governance works | [workflows/assurance.md](references/workflows/assurance.md) | Assurance plan, findings register, remediation plan |
| Respond to change, keep governance current | [workflows/continuous.md](references/workflows/continuous.md) | Change impact assessments, updated artefacts, improvement backlog |
| Reduce governance overhead and duplication | [workflows/efficiency.md](references/workflows/efficiency.md) | Waste register, redesign proposals, updated catalogue |
| Supplier-specific engagement | [workflows/supplier-example.md](references/workflows/supplier-example.md) | Supplier governance model, assurance checklist, roadmap |

For a full health check, work the capabilities in that order. Stop at the capability the user asked for; do not expand scope.

## Standard artefacts

| Artefact | Purpose | Template |
|---|---|---|
| Governance baseline | Current governance maturity and gaps | [templates/governance-baseline.md](references/templates/governance-baseline.md) |
| Governance operating model | How governance works across the organisation | [templates/operating-model.md](references/templates/operating-model.md) |
| RAID register | Linked risks, assumptions, issues and dependencies with governance implications | [templates/raid-register.md](references/templates/raid-register.md) |
| RAID governance report | Ownership, escalation, decisions and evidence dashboard | [templates/raid-governance-report.md](references/templates/raid-governance-report.md) |
| Accountability matrix | Who owns decisions, risks and controls | [templates/accountability-matrix.md](references/templates/accountability-matrix.md) |
| Decision rights matrix | Who can decide, approve and escalate | [templates/decision-rights-matrix.md](references/templates/decision-rights-matrix.md) |
| Governance control catalogue | Controls, owners, evidence and testing | [templates/control-catalogue.md](references/templates/control-catalogue.md) |
| Process governance maps | Where controls sit within workflows | [templates/process-governance-map.md](references/templates/process-governance-map.md) |
| Supplier governance model | Boundaries, responsibilities and assurance | [templates/supplier-governance-model.md](references/templates/supplier-governance-model.md) |
| Governance requirements | Testable architectural requirements | [templates/governance-requirements.md](references/templates/governance-requirements.md) |
| Governance assurance plan | How effectiveness is independently verified | [templates/assurance-plan.md](references/templates/assurance-plan.md) |
| Improvement roadmap | Prioritised changes and implementation | [templates/improvement-roadmap.md](references/templates/improvement-roadmap.md) |

**Governance Traceability Matrix** is mandatory for any engagement producing controls: [templates/traceability-matrix.md](references/templates/traceability-matrix.md). It links:

Business objective → Governance requirement → Architectural control → Operational evidence → Assurance and improvement.

No requirement without a control. No control without evidence. No evidence without a test. No test without an improvement route.

## Supporting references

- [methodology.md](references/methodology.md) — principles, risk tiers, accountability rules, architecture sequence.
- [raid.md](references/raid.md) — RAID taxonomy, intelligence rules, operating modes and linked data model.
- [control-catalogue.md](references/control-catalogue.md) — control taxonomy, specification format, enforceability test.
- [assurance.md](references/assurance.md) — assertion design, testing, findings, independence.
- [efficiency.md](references/efficiency.md) — governance waste patterns and reduction tests.
- [frameworks.md](references/frameworks.md) — framework-aware mapping, anti-GRC-generator rules.
- [quality-gates.md](references/quality-gates.md) — operating rules, definition of done, escalation triggers.

## Working convention

- Write artefacts as real files in the user's chosen location; default `docs/governance/`. Use templates as structure, fill with findings, keep placeholder text only where information is genuinely missing.
- Use stable IDs: `OBJ-n`, `REQ-n`, `CTL-n`, `EVD-n`, `ASR-n`, `IMP-n`; RAID adds `RSK-n`, `ASM-n`, `ISS-n`, `DEP-n`, `RL-n`, `ACT-n`, `DEC-n`. Preserve them across artefacts.
- Mark each entry `Verified`, `Reported`, or `Assumed`, with source. `Reported` means someone said or documented it; not observed.
- Ask for documents and access to actual workflows. When unavailable, state the gap; do not invent facts.
- For RAID datasets, use `scripts/raid.py` to validate, analyse, report and exchange data; treat CSV as an import/export view, not the source of truth.
- Run quality gates before presenting any artefact. Fix failed gates in the same pass.
