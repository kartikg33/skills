# Workflow 3 — RAID management and intelligence

**Purpose.** Capture, challenge, assess and connect risks, assumptions, issues and dependencies, then convert material entries into governance action, evidence and closure. RAID is a core governance mechanism, not an optional project log.

## Inputs to request

- Existing RAID log, risk register, issue log, dependency tracker and assumption log.
- Meeting notes, status reports, decision logs, supplier reports and assurance findings.
- Objectives, requirements, control catalogue, decision rights and accountability matrix.
- Named owners, action owners and escalation authorities.
- Evidence sources and closure records.
- Structured RAID dataset in JSON if one already exists.

Absence of any input is recorded as a gap. Do not infer ownership, evidence or causality from silence. Full method: [../raid.md](../raid.md).

## Steps

1. **Fix mode and scope.** Choose RAID Analyst, RAID Manager or RAID Governance Advisor from [../raid.md](../raid.md). Record the scope: project, programme, operation or transformation. State exclusions.
2. **Normalise entries.** Extract each item from documents, meetings and conversations. Assign `RSK-n`, `ASM-n`, `ISS-n` or `DEP-n` using the classification test in [../raid.md](../raid.md). Split bundled statements that hide more than one entry.
3. **Challenge quality.** Identify vague titles, duplicates, wrong classifications, missing sources, unlabelled claims and entries with no owner. Return them to the user as challenge items; do not silently rewrite them.
4. **Assess materiality.** Score impact and likelihood, derive urgency, assign the governance tier from [../methodology.md](../methodology.md), and mark `material`. Record rationale and evidence label for each material entry.
5. **Assign ownership.** Record exactly one accountable human owner and an action owner where work is required. Reject suppliers, committees, departments, "management" and agents as accountable owners. Cross-check against the accountability matrix.
6. **Map relationships.** Use [../raid.md](../raid.md) relationship types. Record `RL-n` with a rationale and evidence label. Focus on `contributes_to`, `increases_likelihood`, `invalidates`, `requires_escalation` and `requires_decision`. Do not infer causation from `related_to`.
7. **Run RAID intelligence.** Trace connected chains such as dependency → issue → risk → invalidated assumption. Re-score affected entries, identify escalation candidates and identify decisions required from named humans.
8. **Assess governance implications.** For every material entry, record the governance response from [../raid.md](../raid.md): control review, decision reassessment, escalation, contingency, authorised risk acceptance or evidence-based closure. Link to `OBJ-n`, `REQ-n`, `CTL-n`, `ACT-n`, `DEC-n` and `EVD-n` where relevant.
9. **Validate the dataset.** Run `python3 ../../scripts/raid.py validate <raid.json>`. Fix duplicate IDs, invalid IDs, unlabelled claims, unnamed owners, unsupported relationships and unevidenced closure before proceeding.
10. **Monitor and escalate.** Use `python3 ../../scripts/raid.py analyse <raid.json> --as-of <date>` to find overdue actions, escalation candidates, decision requirements and derived risk chains. Open escalation or decision items with named humans; never decide on their behalf.
11. **Close with evidence.** For closure, verify the evidence item and confirm control effectiveness where the entry affected a control. A status change alone is not closure.
12. **Build artefacts.** Fill [../templates/raid-register.md](../templates/raid-register.md) and [../templates/raid-governance-report.md](../templates/raid-governance-report.md). Generate the report from `scripts/raid.py report` and reconcile it with the human-readable artefacts.
13. **Run the gate.** Apply [../quality-gates.md](../quality-gates.md). Present artefacts with open items and gate failures stated explicitly.

## Operating mode limits

- **RAID Analyst** reviews and challenges; it does not change the system of record without approval.
- **RAID Manager** captures, updates, tracks and reports; it does not accept material risk or close entries without evidence.
- **RAID Governance Advisor** challenges ownership, escalates and links RAID to governance; it does not make the decision or certify effectiveness.

## Outputs

- Structured RAID dataset with entries, relationships, actions and decisions.
- RAID register with ownership, links, governance implications and closure evidence.
- RAID intelligence findings: risk chains, invalidated assumptions, escalation and decision items.
- RAID governance report or dashboard.
- Challenge register and open items requiring human decision.

## Stop condition

Every material RAID entry has a named accountable human, a governance implication, current status and traceable links. Every closed entry has closure evidence. Every derived relationship has a rationale and evidence label. No escalation or decision is silently resolved by the agent.

## Gate

Run [../quality-gates.md](../quality-gates.md). Material risk acceptance, design approval and closure sign-off stay with named humans. Do not claim enterprise risk management coverage from a RAID register.
