# Workflow 1 — Governance discovery

**Purpose.** Understand how the organisation actually operates, not how its documents say it operates. Produce a baseline with named owners, control status, maturity ratings and gaps.

## Inputs to request

- Organisation chart, role descriptions, committee terms of reference.
- Process maps, procedures, runbooks, workflows, approval matrices.
- System and data inventory; role and access lists.
- Supplier contracts, statements of work, service arrangements, access arrangements.
- Policies, risk assessments, prior audit or assurance reports, open findings.
- Sample real work items: change tickets, access requests, approvals, incidents, supplier reviews.
- Short interviews with process owners, control operators, second-line and supplier contacts.

Absence of any input is recorded as a gap. Do not fill it with invented detail.

## Steps

1. **Fix scope and boundaries.** Record business functions, legal entities, locations, systems, suppliers, data domains and business objectives in scope. State exclusions explicitly.
2. **Inventory how work happens.** For each function, list core processes, systems of record, data flows, handoffs and outputs. Derive from observation and sample work items where possible; documents are supporting evidence only.
3. **Map teams and suppliers.** Identify internal teams, supplier relationships, contract owners, service boundaries and who manages each relationship.
4. **Identify decision-makers and accountable owners.** For each material decision and risk ask: who can authorise it, who bears the consequence, who is consulted, who resolves conflict, who is informed. Cross-check stated answers against the sample work items.
5. **Collect existing controls, policies and obligations.** Record each as a requirement or control with source and evidence label. Include undocumented practices observed in step 2.
6. **Trace real examples.** Follow two or three representative work items per material process from request to outcome. Note where approvals actually occurred, where evidence was created, where workarounds were used, and who decided.
7. **Identify gaps and undocumented practices.** Look for: no named owner; requirement with no control; documented control not implemented; implemented control with no evidence; duplicate checks; unclear supplier boundaries; conflicting decision rights; informal bypasses; reports with no decision owner.
8. **Rate maturity per area** using the scale in [../methodology.md](../methodology.md). Cite the evidence behind each rating. A documented policy alone never exceeds Level 1.
9. **Build the governance baseline** from [../templates/governance-baseline.md](../templates/governance-baseline.md). Include the gap register, evidence register, owner list and assumption list.

## Decisions to take with the user

- Which areas are material and need deeper tracing.
- Which conflicts between stated and observed practice need human resolution.
- Whether any area is out of scope due to access or confidentiality.

## Outputs

- Governance baseline (maturity per area, strengths, gaps).
- Process and system inventory.
- Owner and decision-maker map.
- Evidence register with Verified / Reported / Assumed labels.
- Gap register and assumption list.

## Stop condition

Every material area has a named owner (or explicit "missing"), a control status and an evidence status. No unlabelled material claim remains.

## Gate

Run [../quality-gates.md](../quality-gates.md). Do not proceed to architecture with an incomplete baseline; record the gap and continue only with user agreement.
