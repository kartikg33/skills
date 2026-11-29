# Skills

| Skill | What it does | Further Reading |
|---|---|---|
| [`outcome-driven-development`](skills/outcome-driven-development/SKILL.md) | Delivers outcomes, not just code. Combines SDD, TDD and IDD into an evidence-based workflow with a self-contained guardrail toolkit: spec validation, acceptance traceability, scope and TDD heuristics, interface drift checks, evidence integrity, and a definition-of-done report. Stdlib-only scripts, usable independently in CI. | [Spec-Driven Development Won't Prevent AI Slop. You Need Outcome-Driven Development](https://kartikgohil.com/articles/outcome-driven-development/) |
| [`governance-architect`](skills/governance-architect/SKILL.md) | Designs governance into the operating model, workflows, systems and architecture. Runs health checks, designs decision rights and accountability, manages RAID as an interconnected governance mechanism, turns requirements into enforceable controls with evidence and tests, governs suppliers, plans assurance, removes governance waste and keeps arrangements current. Ships seven workflows, thirteen artefacts including a mandatory traceability matrix, and structural and RAID validators. | [Governance Needs to Be a Core Architectural Function, Not a Layer Bolted On Top](https://kartikgohil.com/articles/governance-belongs-to-architecture/) |
| [`rdk-knowledge-parser`](skills/rdk-knowledge-parser/SKILL.md) | Maps every dependency of an RDK / RDK-B component: IPC (sysevent, syscfg, PSM, CCSP bus, rbus, D-Bus, MQTT, msgpack, file IPC), external processes (v_secure_system, systemctl, iptables, ioctl, netlink), data model and cloud (TR-181, RFC, T2, logs, WebConfig, USP), and build (Yocto, autotools, cmake, libraries, feature flags). Ships a full-tree scanner, a C call extractor with direction/gate/resolution/HAL/rootfs hints, a graph-alignment reference, and coverage validators. | — |

## Install

Skills are written once in the [Agent Skills](https://agentskills.io) format and exposed to several agents:

| Agent | Project discovery (this repo) | User install (`./install.sh`) |
|---|---|---|
| OpenCode | `.opencode/skills` → `skills/` | `~/.config/opencode/skills/<name>` |
| Claude Code | `.claude/skills` → `skills/` | `~/.claude/skills/<name>` |
| OpenAI Codex | `.agents/skills` → `skills/` (+ `agents/openai.yaml`) | `~/.codex/skills/<name>` |

### Installation Scripts

```sh
./install.sh                         # installs for all agents, symlinked into user dirs
./install.sh --agent claude --copy   # installs for one agent
./install.sh --project ~/work/project   # installs into a specific project repo
```

## License

This repo is licensed under [Apache License 2.0](LICENSE). 

See [NOTICE](NOTICE) for the copyright notice.
