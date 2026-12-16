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
