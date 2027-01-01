# SkillForge Manifest Specification v0.1

Every skill in the SkillForge registry ships a `manifest.json` next to its
`SKILL.md`. The manifest declares — in machine-readable form — what the skill
is, what it needs permission to touch, which agents it works with, and where it
came from. The validator checks the manifest for structural validity; reviewers
check that the declarations match the skill's actual instructions.

## Schema

```json
{
  "name": "verification-before-completion",
  "version": "1.0.0",
  "description": "Evidence before any completion claim: run verification commands and confirm output before claiming work is done.",
  "license": "MIT",
  "permissions": {
    "filesystem": "read",
    "network": "none",
    "shell": "run"
  },
  "compatible_agents": ["codex", "qoder", "claude", "gemini", "generic"],
  "provenance": {
    "author": "Nguyen Hoang Anh",
    "source": "Curated from the maintainer's working skill library; process adapted from the Superpowers skill collection (MIT).",
    "upstream_url": "https://github.com/obra/superpowers"
  },
  "entry": "SKILL.md"
}
```

## Fields

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `name` | string | yes | Kebab-case; must match the skill folder and the `SKILL.md` frontmatter `name`. |
| `version` | string | yes | Semantic version (`MAJOR.MINOR.PATCH`). Bump on any behavior change. |
| `description` | string | yes | One or two sentences: what the skill does and when an agent should use it. |
| `license` | string | yes | SPDX identifier, e.g. `MIT`, `Apache-2.0`. Must match the skill's actual license. |
| `permissions.filesystem` | enum | yes | `none`, `read`, or `write`. Declare the maximum the skill instructs. |
| `permissions.network` | enum | yes | `none`, `read` (fetch), or `write` (send/post). |
| `permissions.shell` | enum | yes | `none` or `run` (instructs the agent to execute commands). |
| `compatible_agents` | string[] | yes | Any of `codex`, `qoder`, `claude`, `gemini`, `generic`. Use `generic` for plain-markdown skills with no agent-specific features. |
| `provenance.author` | string | yes | Who maintains this copy of the skill. |
| `provenance.source` | string | yes | Honest origin note: original work, adaptation, or curation, with upstream credit. |
| `provenance.upstream_url` | string | no | Link to the upstream project when adapted or curated. |
| `entry` | string | yes | Entry file, normally `SKILL.md`. |

## Permission principles

1. **Least privilege.** Declare the minimum. A writing skill needs
   `filesystem: none, network: none, shell: none` — and reviewers will ask why
   if it declares more.
2. **Declarations are claims.** If `SKILL.md` instructs the agent to run shell
   commands, `permissions.shell` must be `run`. A mismatch is a review blocker
   and, once merged, a security issue (see [SECURITY.md](../SECURITY.md)).
3. **No silent escalation.** A version bump that widens permissions must say so
   in the changelog.

## Validation

```bash
python3 tools/skillforge_validate.py skills/<name>
```

The validator checks: `SKILL.md` exists; frontmatter has kebab-case `name` and
a meaningful `description`; `manifest.json` (when present) parses and satisfies
the field rules above; and every text file in the folder is scanned for
prompt-injection phrases, destructive commands, embedded secrets and
exfiltration patterns. Registry submissions must include a manifest; validating
a standalone skill without one produces a warning, not an error.

## MCP server profile

Pass a JSON file directly to review an MCP configuration. Skill folders still
use the schema above. The [example](../examples/mcp/mcp.json) is a review
document. A client may require removing the extra declarations before use.

```bash
python3 tools/skillforge_validate.py validate examples/mcp/mcp.json --strict --format json
```

Use a nonempty `mcpServers` object keyed by server name. For each server declare:

- `transport` (or `type`) with `stdio` and a nonempty `command`, or `http`,
  `streamable-http` or `sse` with an HTTP(S) `url`. Optional `args` is a list
  of strings. Optional `env` and `headers` map names to strings.
- `permissions` with all three capabilities. Filesystem and network levels
  increase from `none` to `read` to `write`. Shell levels are `none` and `run`.
  These describe tool actions, separate from launching the server.
- `tools` maps each explicit tool name to its required permissions. Omitted
  capabilities default to `none`. For example, `{"lookup":{"network":"read"}}`
  needs network read access. Wildcard declarations are rejected.

Malformed documents, including duplicate keys, fail SF-MCP-001. SF-MCP-002
checks transport and tool declarations. SF-MCP-003 checks permission maps.
SF-MCP-004 rejects tools exceeding server access. SF-MCP-005 warns if the
server grants more than any tool requires (an error under `--strict`).

SF-MCP-006 flags common credential literals in environment entries, headers,
URL parameters, password-bearing URLs and named command arguments, plus known
token patterns. Use references like `${CATALOG_TOKEN}` where the client supports
them. Diagnostics use server positions in file order and omit field values.
This is a heuristic review of declared access. It cannot verify actual tool
behavior or catch every secret. The validator never starts servers, connects
to endpoints or resolves environment variables.
