# Quality gates

Run these checks before presenting any artefact. Fix failed gates in the same pass. Never present a governance artefact that fails a gate without stating the failure explicitly.

## Evidence labels

| Label | Meaning | Requirement |
|---|---|---|
| Verified | Observed directly, or confirmed by system record | State source and date |
| Reported | Asserted in a document or interview; not observed | State who reported it and when |
| Assumed | Used to proceed where information is missing | State the assumption and its effect; list it for confirmation |

Every material claim in an artefact carries one of these labels. Unlabelled material claims are a gate failure.

## Eight operating rules

| Rule | Meaning | Gate check |
|---|---|---|
| 1. Documents are not proof | A policy saying a control exists does not establish that it operates | Status shown as Documented until implementation is observed |
| 2. Separate documented from implemented | Track both explicitly | Control status ladder applied; no skipped levels |
| 3. Named human owner | Material decisions, risks and controls each have one accountable human | No supplier, committee, department, "management" or agent as Accountable |
| 4. Requirements have controls | Every material requirement links to an operational control | Traceability matrix has no orphan requirements |
| 5. Controls have evidence and tests | Evidence source, frequency, threshold and test method specified | No "evidence: TBD" on a delivered control |
| 6. Challenge waste | Duplicate checks, handoffs and reports are identified and tested | Efficiency check recorded where overhead or duplication is in scope or evident; otherwise marked not applicable |
| 7. Label facts, recommendations, assumptions | Reader can tell what is known from what is proposed | Evidence labels applied throughout |
| 8. No compliance claim from documents | Compliance requires independent verification | Report language checked; no certification or compliance claim |

## Design verification checks

Answer yes to each, or record the gap as a finding:

- [ ] Every material governance requirement has at least one control.
- [ ] Every control has one named human owner and an operator if different.
- [ ] Every control has an enforcement point in a real workflow.
- [ ] Every control states evidence, source, frequency, threshold and test method.
- [ ] Preventive controls are preferred; detective controls for Tier E/C have a recorded rationale.
- [ ] Decision rights state decider, approver, threshold and a named escalation route.
- [ ] Suppliers have defined boundaries; the organisation retains approval and assurance rights.
- [ ] Material risk acceptance is assigned to a named human, not to the agent.
- [ ] Documented and implemented controls are distinguished.
- [ ] Duplicated checks, handoffs and repetitive reporting have been reviewed.
- [ ] Traceability chain is complete: objective → requirement → control → evidence → test → improvement.
- [ ] Every material RAID entry has one named accountable human and a governance implication.
- [ ] RAID relationships have a rationale and evidence label; causal claims are supported.
- [ ] RAID closure is based on evidence, not a status change alone.
- [ ] RAID is described as operational, not as enterprise risk management.
- [ ] Framework references are recorded as references, not as compliance claims.
- [ ] Assumptions and scope limitations are listed.
- [ ] Independent assurance arrangements are stated or the absence is stated.

## Definition of done per capability

| Capability | Done when |
|---|---|
| Discovery | Scope, functions, systems, suppliers, owners, controls and gaps recorded with evidence labels; maturity rated per area |
| Architecture | Operating model, accountability matrix, decision rights matrix, process control points, escalation routes and supplier boundaries defined with named owners |
| RAID management | Entries classified and linked; material entries scored, owned and connected to governance actions, decisions, controls and evidence; closure validated |
| Control engineering | Requirements normalised and testable; controls specified with enforcement, evidence, owner, frequency, threshold, test; traceability matrix linked |
| Assurance | Assertions, methods, samples, tolerances, testers and independence defined; findings classified with owners and re-test dates |
| Continuous governance | Change triggers defined; impact assessment method agreed; artefact versioning and review cadence set |
| Efficiency | Waste register complete; reduction tests applied; overhead baselined; redesign decisions recorded with risk owner acceptance |

## Escalate to a human — stop and ask

Do not decide these on the user's behalf:

- accepting material residual risk;
- closing a material RAID entry or certifying control effectiveness from it;
- approving a governance design as management's own;
- interpreting a legal or regulatory obligation that changes scope;
- resolving conflicting claims over decision rights or ownership;
- changing supplier contracts, access rights or authority boundaries;
- certifying compliance or signing off an assurance opinion.

## Output hygiene

- Use the supplied templates; keep their structure and IDs.
- Write real files, not chat-only summaries, unless the user asks otherwise.
- Keep placeholder text only where information is genuinely missing; list every placeholder as an open item.
- Never fabricate an owner, a control, a date or a test result. Mark it Assumed or Missing instead.
- Present a short summary of artefacts produced, gate failures and open items after writing files.
