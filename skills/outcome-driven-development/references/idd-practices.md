# Interface-driven practices

Purpose: treat boundaries as contracts, not as implementation details that can
be bent to make code or tests easier.

## Interface inventory

List every boundary the change touches:

- REST / GraphQL endpoints and their schemas;
- function signatures and public module exports;
- request, response and event payloads;
- database schemas and migrations;
- CLI commands, arguments, stdout and exit codes;
- MCP tools, inputs, outputs and errors;
- configuration keys and environment variables;
- user interaction flows.

For each, define inputs and validation, outputs and schema, expected errors,
compatibility rules, and any authentication or authorisation requirement.

## Contract fields

In `outcome.json`, declare interfaces with a name, type, artifact path and
compatibility rule:

```json
{
  "interfaces": [
    {
      "name": "GET /customers/{id}",
      "type": "rest",
      "path": "openapi.yaml",
      "compatibility": "additive-only",
      "consumers": ["web-app", "billing"]
    }
  ]
}
```

Paths are resolved against the specification directory, then the repository
root. JSON contracts are parsed with stdlib; YAML contracts are parsed when
PyYAML is available. Otherwise validation is delegated to project tooling.

## Drift detection

Take a hash baseline before implementation:

```bash
shasum -a 256 openapi.yaml > .odd/interface-baseline.sha
```

Convert it to a JSON map for `check_interfaces.py --baseline`:

```json
{"GET /customers/{id}": "<sha256>"}
```

During verification:

```bash
python3 scripts/check_interfaces.py outcome.json --baseline .odd/interface-baseline.json
```

A hash change without an entry in `approved_changes` is a FAIL. Any change to a
public contract artifact is reported as a warning even without a baseline.
Without a baseline, compatibility is explicitly marked unverified — never
assumed.

## Command authorization

The `interface_checks` array in `outcome.json` is inert. Commands in it run only
when the agent or user passes `--allow-commands`. Execution uses `shlex.split`
without a shell, in the repository root, and records the exit code. Never
authorise a command you have not read.

## Breaking changes

A breaking change requires: reason, affected consumers, compatibility
assessment, updated specification and contract tests, and approval before the
artefacts are changed. Record the decision in `decision-record.md`.
