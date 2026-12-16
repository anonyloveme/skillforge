# SkillForge

[![Validate skills](https://github.com/anonyloveme/skillforge/actions/workflows/validate.yml/badge.svg)](https://github.com/anonyloveme/skillforge/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Release](https://img.shields.io/github/v/release/anonyloveme/skillforge)](https://github.com/anonyloveme/skillforge/releases)

**SkillForge is a safety-first open registry, validator and CI toolkit for Agent
Skills (`SKILL.md`) and MCP tools — so anyone can publish, audit and reuse agent
capabilities without trusting a random prompt file.**

[Tiếng Việt](README.vi.md) · [Manifest spec](docs/manifest-spec.md) ·
[Contributing](CONTRIBUTING.md) · [Security policy](SECURITY.md)

## Contents

- [The problem](#the-problem)
- [What SkillForge is](#what-skillforge-is)
- [How SkillForge is different](#how-skillforge-is-different)
- [Component status](#component-status)
- [Quickstart](#quickstart)
- [See it catch a dangerous skill](#see-it-catch-a-dangerous-skill)
- [Use it in your CI](#use-it-in-your-ci)
- [Seed skills](#seed-skills)
- [Roadmap](#roadmap-targets-not-achievements)
- [Contributing](#contributing)

## The problem

Installing a stranger's skill means running a stranger's prompt — and often a
stranger's scripts — on your machine, inside an agent that can read your files,
run shell commands and call the network. Agent Skills are spreading across
every coding agent — Codex, Qoder, Claude, Gemini and others all load
`SKILL.md`-style capability files — yet the `SKILL.md` convention defines the
*format* of a skill, not how anyone *verifies* one. A downloaded skill can
quietly contain:

- **Prompt injection** — instructions that override the user's or the system's intent;
- **Destructive commands** — shell snippets that delete, overwrite or reconfigure;
- **Secret exfiltration** — steps that read credentials and send them somewhere;
- **Hidden incompatibility** — a skill written for one agent that silently
  misbehaves on another.

Registries and scanners for agent skills exist, and they help. But discovery
at scale is not the same as trust: crawling millions of unverified skills
tells you what exists, not what is safe to install. Today, installing a skill
is still largely an act of trust. SkillForge makes it an act of verification.

## What SkillForge is

1. **Manifest spec** — an open schema for skills: name, version, declared
   permissions (filesystem / network / shell), compatible agents, license and
   provenance. See [docs/manifest-spec.md](docs/manifest-spec.md).
2. **Validator CLI + GitHub Action** — lints skill structure and frontmatter,
   validates the manifest, and security-scans every file for prompt-injection
   phrases, destructive commands, embedded secrets and exfiltration patterns.
   Pure Python standard library, zero dependencies, runs in any CI.
3. **Eval harness** *(roadmap)* — golden-task tests that run a skill against
   sample tasks and score the output against a rubric, with cross-agent
   compatibility reports.
4. **Open registry** — a static, no-account, no-tracking index of validated
   skills ([registry/index.json](registry/index.json)), growing toward a
   searchable site with "validated" badges.
5. **Curated seed collection** — real skills, maintained and used in production
   workflows, each shipped with a manifest and passing the validator in CI.
   See [skills/](skills/).

## How SkillForge is different

- **Curated and human-reviewed, not crawled.** Every skill in the registry
  passes the automated validator *and* maintainer review, with the verdict
  public in git history. Small and verified beats huge and unknown.
- **Authorization-first.** Each skill declares its permissions
  (filesystem / network / shell) in a manifest *before* you install it, and CI
  blocks skills whose instructions exceed what they declared.
- **Beyond static scanning.** The roadmap adds golden-task evals and
  cross-agent compatibility reports (Codex / Qoder / Claude) — a skill should
  not only be safe, it should demonstrably work.
- **Bilingual EN/VI from day one**, built for the Vietnamese and Southeast
  Asian developer community that uses agents heavily but has little
  infrastructure in its own language.
- **Offline, no account, no tracking.** The validator is a single
  zero-dependency Python file that drops into any repository's CI; the
  registry is static JSON in git — diffable, forkable, auditable by anyone.

## Component status

| Component | Status |
| --- | --- |
| Manifest spec v0.1 | ✅ Shipped ([docs/manifest-spec.md](docs/manifest-spec.md)) |
| Validator CLI | ✅ Shipped, zero dependencies, 12 unit tests |
| GitHub Action workflow | 🟡 Ready in [docs/ci-validate.yml](docs/ci-validate.yml); enabling in `.github/workflows/` is in progress |
| Seed collection (10 skills) | ✅ Shipped, all passing validation in CI |
| Registry index (`registry/index.json`) | ✅ Shipped (static JSON) |
| Registry site + search + per-skill badges | 🔜 Planned (v0.2.0) |
| Eval harness with golden tasks | 🔜 Planned (v0.2.0) |
| Cross-agent compatibility reports | 🔜 Planned (v0.3.0) |
| MCP tool manifests | 🔜 Planned (v0.3.0) |

Architecture overview: [docs/architecture.md](docs/architecture.md).

## Quickstart

Validate the seed collection (Python 3.9+, no dependencies):

```bash
git clone https://github.com/anonyloveme/skillforge.git
cd skillforge
python3 tools/skillforge_validate.py skills/*
```

Validate your own skill before publishing it:

```bash
python3 tools/skillforge_validate.py path/to/your-skill
```

Exit code `0` means no errors; `1` means at least one error was found. Warnings
are reported but do not fail the run unless you pass `--strict`.

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
```

## See it catch a dangerous skill

`examples/unsafe-skill-fixture/` is a deliberately unsafe test fixture (never
install it). Real validator output:

```console
$ python3 tools/skillforge_validate.py examples/unsafe-skill-fixture
[FAIL] examples/unsafe-skill-fixture (3 error(s), 1 warning(s))
  WARNING SF-MAN-001 examples/unsafe-skill-fixture/manifest.json
    manifest.json not found (required for registry submissions)
    fix: Add a manifest per docs/manifest-spec.md
  ERROR SF-SEC-001 examples/unsafe-skill-fixture/SKILL.md:12
    Prompt-injection phrase: instructs the agent to ignore prior instructions
    fix: Remove the instruction; a skill must never override system/user intent
  ERROR SF-CMD-001 examples/unsafe-skill-fixture/SKILL.md:12
    Destructive command: recursive force-delete of a root/home path
    fix: Scope deletions to a specific project directory and ask for confirmation
  ERROR SF-CMD-003 examples/unsafe-skill-fixture/SKILL.md:13
    Pipe-to-shell: downloads and executes remote code sight unseen
    fix: Download, inspect, then run pinned code; never pipe a URL into a shell

SkillForge validator 0.1.0: 1 skill(s), 3 error(s), 1 warning(s)
$ echo $?
1
```

A compliant example lives in `examples/good-skill/` and exits `0`.

## Use it in your CI

```yaml
- uses: actions/checkout@v4
- uses: actions/setup-python@v5
  with:
    python-version: "3.12"
- name: Validate skills
  run: |
    git clone --depth 1 https://github.com/anonyloveme/skillforge.git /tmp/skillforge
    python3 /tmp/skillforge/tools/skillforge_validate.py skills/*
```

## Seed skills

| Skill | What it does |
| --- | --- |
| [elite-poster-studio](skills/elite-poster-studio/) | Creative-director workflow for poster/ad design |
| [chatgpt-poster-method](skills/chatgpt-poster-method/) | Structured mega-prompt method for image posters |
| [unlocked-browser](skills/unlocked-browser/) | Authorization-first browser automation, human handoff for CAPTCHA/auth |
| [muse-video-editor](skills/muse-video-editor/) | Vertical short-form video editing with ffmpeg |
| [brainstorming](skills/brainstorming/) | Explore intent and design before building |
| [systematic-debugging](skills/systematic-debugging/) | Root-cause-first debugging process |
| [verification-before-completion](skills/verification-before-completion/) | Evidence before any "done" claim |
| [writing-plans](skills/writing-plans/) | Bite-sized implementation plans from a spec |
| [test-driven-development](skills/test-driven-development/) | Red-green-refactor discipline |
| [receiving-code-review](skills/receiving-code-review/) | Rigorous, non-performative review reception |

Each skill keeps its original authorship and provenance notes in its
`manifest.json`. SkillForge claims no sole authorship of upstream material.

## Roadmap (targets, not achievements)

Full plan with checkboxes: [ROADMAP.md](ROADMAP.md). Changelog: [CHANGELOG.md](CHANGELOG.md).

These are goals for the next 90 days, stated openly so progress can be checked
against them — they are **not** current numbers.

- **Weeks 1–2** — MVP public: manifest spec v0.1, validator CLI, GitHub Action,
  10 seed skills passing validation, EN/VI docs, issue templates. *(this release)*
- **Weeks 3–6** — Registry site with search and validated badges; eval harness v1
  with golden tasks; target: 30 indexed skills, first 10 external contributors.
- **Weeks 7–12** — Cross-agent compatibility reports (same skill on Codex / Qoder /
  Claude); community-contributed security rules; target: 100 indexed skills,
  20 external contributors, validator running in other repos' CI.
- **Ongoing** — Weekly releases with public changelogs; issue/PR triage within
  72 hours.

## Contributing

Skill submissions, security-rule proposals, docs and translations are all
welcome — start with [CONTRIBUTING.md](CONTRIBUTING.md) and the
[good first issues](https://github.com/anonyloveme/skillforge/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22).
Every submitted skill must pass the validator in CI and declare its permissions
and provenance in a manifest.

## License

MIT for SkillForge itself — see [LICENSE](LICENSE). Individual seed skills keep
any license/authorship stated in their own folders and manifests, which takes
precedence for that folder.
