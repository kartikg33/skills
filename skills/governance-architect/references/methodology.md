# Governance by Architecture — methodology

Governance is the system of decision rights, accountability, controls, evidence and assurance by which an organisation directs and constrains its own work. Governance by Architecture (GbA) designs that system into the operating model, workflows, systems and architecture. It is not a separate layer added after the work exists.

The method turns a repeatable chain into artefacts:

**Business objective → governance requirement → architectural control → operational evidence → assurance → improvement.**

Every step must be traceable. A broken link is a governance gap, regardless of how many documents exist.

## 1. Five foundations

| Principle | Design rule | Failure mode | Verification question |
|---|---|---|---|
| Ownership cannot be outsourced | Consultants and agents may advise, assure and challenge. Accountability stays with named people inside the organisation. | Supplier or external advisor named as owner; no internal owner after engagement ends. | Who inside the organisation bears the consequence if this fails? |
| Governance built into the way work happens | Place controls at existing workflow steps. Add a new approval process only when no existing step can carry the control. | Parallel approval chain that people route around. | Where does the work actually happen, and what control sits at that point? |
| Enforceable, not just documented | A requirement is not governance until it constrains behaviour: permission, approval, automatic block, recorded evidence, defined failure path. | Policy states "changes must be authorised" but anyone can execute a change. | What prevents the unauthorised action, not just what says it should not happen? |
| Governance reduces operational waste | Remove duplicated checks, unnecessary handoffs, repetitive reporting and approval bottlenecks that do not reduce meaningful risk. | Governance overhead grows while risk exposure stays flat. | What risk does this step reduce, and what would happen if it were removed? |
| Continuously verified | Test whether the organisation operates within intended boundaries; re-test as it changes. | Framework produced once, filed, never tested. | When was this control last tested, against what evidence, by whom? |

## 2. Four extensions

**A. Risk-proportionate governance.** Impact and likelihood determine control strength. A low-risk operational change must not carry the same approval chain as a major security or financial decision. Assess consequence (financial, operational, security, legal, reputational) and likelihood, then assign a tier from section 3.

**B. Governance by design and by default.** Prefer preventive controls over retrospective checking. Do not check after the fact whether an individual was authorised; design the workflow so an unauthorised person cannot make the change. Detective controls are acceptable where prevention is infeasible; the reason must be recorded.

**C. Human accountability.** The agent can recommend, analyse, challenge, document and monitor. It never becomes the accountable owner of organisational decisions. It never silently approves material changes, accepts risks or certifies compliance on behalf of management. Material risk acceptance and design approval are human acts.

**D. Independent assurance remains necessary.** Helping an organisation govern itself does not make the agent the sole judge of its own governance. Independent audit, specialist challenge and human oversight remain necessary, especially where the organisation's own design is under review.

## 3. Risk-proportionate tiers

Use these tiers to choose control posture, not to replace an organisation's own risk method. Record the rationale.

| Tier | Typical characteristics | Control posture | Approval | Evidence | Review |
|---|---|---|---|---|---|
| L — Light | Low impact, reversible, local, routine | Existing workflow guidance; system defaults; self-check | No separate approval | System log where available | Annual or on change |
| S — Standard | Moderate impact, recoverable, defined owner | Preventive permission plus detective review | Single named approver | System-generated record | Quarterly or semi-annual |
| E — Elevated | High impact, cross-team, supplier or production access, regulated data | Preventive enforcement, segregation of duties, detective monitoring | Named approver plus second-line oversight | System evidence plus periodic review | Monthly or quarterly |
| C — Critical | Irreversible, material financial or security consequence, legal obligation | Hard technical block, dual authorisation, independent assurance | Two named human approvers, escalation route | Immutable system evidence, independently tested | Continuous monitoring plus formal test |

Escalate a tier when: supplier access to production, privileged access, change to a control itself, regulatory obligation, prior control failure, or concentration of authority in one person.

## 4. Control strategy order

Apply in order; justify any departure.

1. **Eliminate the need for control.** Remove the risky step or permission, or reduce the surface.
2. **Preventive control.** Make the wrong action impossible: permission model, technical block, enforced field, segregated duty.
3. **Detective control.** Detect quickly: monitoring, reconciliation, exception report, review.
4. **Corrective control.** Contain and recover: rollback, incident response, remediation path.
5. **Documented rule alone.** Weakest form; acceptable only for Tier L or as supporting material.

A control placed at the point of work beats a control placed in a later review meeting.

## 5. Accountability and decision rights

### Role meanings

| Role | Meaning |
|---|---|
| Accountable (A) | Named human who owns the outcome and bears consequence. Exactly one per material decision or risk. |
| Responsible (R) | Performs the work or operates the control. May be multiple. |
| Consulted (C) | Provides input before a decision. Must be consulted where named. |
| Informed (I) | Receives the outcome. No veto. |
| Approver | Named human with authority to authorise a specific action within thresholds. |
| Escalation authority | Named human or forum that resolves conflict, exceptions and breaches. |

### Rules

- Exactly one Accountable owner for every material decision, risk and control.
- A supplier, committee, "the business", or an agent is never Accountable. Committees advise or decide collectively only where their authority is explicitly defined; a named chair or owner remains accountable for the outcome.
- Decision rights state the decision, the decider, approver, threshold, escalation route and evidence. "Escalate to management" is not a route; name the role.
- Separate the person who requests a change from the person who approves it for Tier E and C.
- Record any override of a control: who, why, under what authority, what residual risk was accepted, and by whom.
- Suppliers operate within boundaries set by the organisation. The organisation retains approval, monitoring and assurance rights.

## 6. Architecture sequence

| Step | Action | Output |
|---|---|---|
| 1 | State the business objective in observable terms | Objective register (`OBJ-n`) |
| 2 | Derive what must be controlled or assured | Governance requirements (`REQ-n`) |
| 3 | Assign risk tier and select control strategy | Tier rationale, control design |
| 4 | Place the control at a workflow step and define enforcement | Control catalogue (`CTL-n`), process maps |
| 5 | Define evidence and how it is generated | Evidence register (`EVD-n`) |
| 6 | Define tests, thresholds, findings and improvement route | Assurance plan (`ASR-n`), roadmap (`IMP-n`) |

Maintain the links in the traceability matrix. Adding a requirement without steps 3–6 creates an orphan; record it as a gap, not as a delivered control.

## 7. Governance maturity scale

Use for the baseline. Rate per area, with evidence.

| Level | Name | Definition |
|---|---|---|
| 0 | Absent | No identifiable arrangement; decisions ad hoc; no owner. |
| 1 | Documented | Policy or process exists; implementation unknown or inconsistent. |
| 2 | Implemented | Control operates in at least one workflow; owner named; evidence inconsistent. |
| 3 | Evidenced | Evidence is generated and retained; testing occurs; exceptions handled. |
| 4 | Verified and improving | Independent or second-line testing confirms effectiveness; findings remediated; governance adapts to change. |

A documented policy alone never scores above Level 1.

## 8. Design heuristics

- Embed in the existing system of record rather than creating a parallel register.
- Prefer evidence generated automatically by the system performing the work.
- One source of truth for each fact; reuse evidence across reports.
- Define the exception path before go-live: who decides, on what basis, with what record.
- Give every control an owner, a test and a retirement condition.
- Measure governance overhead alongside risk reduction; report both.
- Re-open the design when a supplier, system, process or obligation changes.

## 9. RAID as a governance mechanism

RAID is the operational register through which governance becomes visible in day-to-day work. It is a core capability, not an optional log.

**Governance operating model** → accountability · decision rights · controls · assurance

**RAID management engine** → risk · assumption · issue · dependency

**Governance action and assurance** → ownership · escalation · decisions · controls · evidence · closure

| RAID event | Governance response |
|---|---|
| High risk identified | Review risk appetite and control adequacy |
| Assumption invalidated | Reassess decisions based on that assumption |
| Critical issue raised | Trigger escalation and corrective action |
| Dependency threatened | Review accountability and contingency arrangements |
| Risk accepted | Record authorised risk acceptance |
| Issue closed | Validate evidence and control effectiveness |

Every material RAID entry is assessed for governance implications. Entries are linked, not isolated: a dependency can contribute to an issue, an issue can increase the likelihood of a risk, and a risk can invalidate an assumption. These relationships drive escalation, decisions and control review. See [raid.md](raid.md).

RAID remains an operational register. Risk management is the wider process of identifying, assessing, treating, monitoring and accepting risk. Governance is the accountability, decision-making, control, evidence and oversight system for both. Connect them; do not conflate them.
