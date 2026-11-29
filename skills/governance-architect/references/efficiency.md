# Governance efficiency reference

Governance should reduce meaningful risk, not create work. This reference identifies waste and removes it without removing accountability or assurance independence.

## Waste patterns

| Pattern | Symptom | Typical fix |
|---|---|---|
| Duplicated checks | Same fact checked by two functions with no different criterion | Keep one control; name the other function as evidence consumer |
| Approval bottlenecks | Gate sits before work with no risk reduction; queues form | Move control to point of work or automate permission |
| Unnecessary handoffs | Work passed between roles only to obtain a signature | Give the acting role bounded authority within thresholds |
| Repetitive reporting | Same data re-entered into several reports | One system of record; reuse evidence |
| Manual evidence collection | Spreadsheet assembled for each review | Generate evidence from the system performing the work |
| Review of reviews | A second review re-checks a completed review | Test a sample instead; keep independent assurance separate |
| Orphan control | No linked requirement or risk | Retire with owner acceptance, or link it |
| Shadow register | Local spreadsheet contradicts the official record | Migrate to system of record; retire local copy |
| Waiting time | Elapsed time dominated by approvals, not work | Set service levels and auto-escalation; remove low-value gates |
| Blanket thresholds | Low-risk and high-risk items follow identical path | Apply tiered approval from methodology.md |
| Control over a removed risk | Original exposure no longer exists | Retire; record decision |
| Evidence without decision | Report produced, no one acts on it | Define decision owner and trigger, or stop producing it |

## Reduction tests

Apply in order. Record the outcome for each candidate control or activity.

1. **Risk-link test.** Name the specific risk reduced. No risk → retire candidate.
2. **Deletion test.** Ask what happens if it is removed. No change in behaviour or detection → retire candidate.
3. **Single-source test.** Is the same fact collected more than once? Keep one source.
4. **Point-of-work test.** Does the control act where the work happens? Move it earlier if possible.
5. **Automation test.** Can a deterministic rule be enforced by the system with generated evidence? Automate where feasible.
6. **Threshold test.** Is the same approval used for all tiers? Introduce proportionate thresholds.
7. **Consolidation test.** Can related reviews or reports be merged without losing independence or decision rights?
8. **Owner test.** Is there one accountable human? Shared or absent ownership is a defect, not efficiency.

## Overhead metrics

Establish a baseline before redesign; re-measure after. Use the metrics available; record missing ones as gaps.

| Metric | How to read it |
|---|---|
| Number of controls per area | Growth without risk change indicates accumulation |
| Approval steps per process | Count steps that add no decision or constraint |
| Person-hours spent on governance activity | Direct overhead cost |
| Process cycle time, with wait time separated | Wait time is usually approval overhead |
| Evidence requests per review | High count suggests manual collection or duplication |
| Percentage of controls with system-generated evidence | Low count indicates manual effort and weaker evidence |
| Exception and incident rate | Falling exceptions with stable overhead suggests effective controls; rising exceptions with rising overhead suggests waste |
| Controls retired per period | Zero may indicate no challenge, not good hygiene |

Report overhead alongside risk reduction. A control that costs more than the exposure it addresses is a candidate for redesign.

## Guardrails

- Never remove or weaken a control without a named risk owner accepting the residual risk. Record the decision in the traceability matrix.
- Do not remove accountability to save steps. Consolidate approvals, but keep one accountable human.
- Do not merge first-line activity with third-line assurance to save cost; that destroys independence.
- Do not use efficiency as a reason to avoid a required control. Use it to find a cheaper, earlier, more enforceable way to meet the requirement.
- After redesign, re-run the traceability checks and re-test affected controls. Efficiency changes are governance changes.
