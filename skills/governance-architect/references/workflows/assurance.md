# Workflow 4 — Governance assurance

**Purpose.** Test whether governance works in practice, produce findings, and route them to remediation and independent verification.

## Inputs

- Control catalogue, evidence register and traceability matrix.
- Decision rights and process maps, to establish criteria.
- Prior findings and incidents.
- Independence arrangements from the operating model.

## Steps

1. **Define scope and period.** State which objectives, processes, suppliers and controls are tested, over what period, and what is excluded.
2. **State assertions.** For each selected control, write a testable assertion from the requirement. Reference [../assurance.md](../assurance.md).
3. **Design tests.** Choose method — inspection, observation, reperformance, system query, sampling or interview. Tie sample size to risk tier. Set tolerance for deviations. Name the tester and independence level.
4. **Request evidence.** Ask for the evidence specified in `EVD-n`, not a narrative. Record missing or insufficient evidence as "not tested", never as pass.
5. **Test design effectiveness.** Determine whether the control, as specified, could address the requirement. Record design findings separately.
6. **Test operating effectiveness.** Execute the planned tests against real evidence. Record results: pass, fail, insufficient evidence, or not testable.
7. **Classify findings** using Critical / High / Medium / Low / Observation. State criterion, condition, evidence, consequence and cause only where established. Mark cause `Assumed` otherwise.
8. **Assign remediation.** One named human owner, action, target date and re-test date per finding. Record any material residual risk accepted instead of remediation; naming the acceptor is mandatory.
9. **Write the assurance plan and findings report** from [../templates/assurance-plan.md](../templates/assurance-plan.md).
10. **Confirm independent assurance.** Identify who provides second-line and third-line verification. If third-line assurance is absent or out of scope, state that. Do not certify compliance.
11. **Link to improvement.** Add each finding to [../templates/improvement-roadmap.md](../templates/improvement-roadmap.md) as `IMP-n` and update the traceability matrix.

## Outputs

- Governance assurance plan (`ASR-n`).
- Test results by assertion.
- Findings register with classifications.
- Remediation plan with named owners and re-test dates.
- Statement of independence and scope limitations.

## Stop condition

Every selected assertion has a result or an explicit "not tested" reason. Every finding has an owner, action, date and re-test plan.

## Gate

Run [../quality-gates.md](../quality-gates.md). No compliance claim from document review; no assurance opinion signed by the agent.
