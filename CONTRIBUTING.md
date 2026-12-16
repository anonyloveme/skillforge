# Contributing to SkillForge

Thanks for helping build a verification layer for Agent Skills. Contributions of
every size are welcome: a new skill, a security rule, a docs fix, a translation.

## Ways to contribute

- **Submit a skill** — open a *Skill submission* issue first, then a PR adding
  `skills/<name>/SKILL.md` plus `skills/<name>/manifest.json`.
- **Propose a security rule** — open a *Security rule request* issue describing
  the dangerous pattern and a minimal example that should be flagged.
- **Improve the validator** — rules live in `tools/skillforge_validate.py`;
  every new rule needs a test in `tests/`.
- **Docs & translations** — README, manifest spec, and `README.<lang>.md` files.

## Skill submission requirements

1. `SKILL.md` with YAML frontmatter containing at least `name` (kebab-case,
   matching the folder) and `description` (what it does and when to use it).
2. `manifest.json` following [docs/manifest-spec.md](docs/manifest-spec.md):
   declared permissions, compatible agents, license, and honest provenance
   (original author / upstream source — never claim work that is not yours).
3. No secrets, tokens, personal data, or customer data anywhere in the folder.
4. No instructions to bypass CAPTCHA, authentication, bot detection, paywalls
   or rate limits; automation skills must be authorization-first with human
   handoff for security checks.
5. The validator must pass locally and in CI:

   ```bash
   python3 tools/skillforge_validate.py skills/<name>
   python3 -m unittest discover -s tests -v
   ```

## Review process

Maintainers review every skill submission for safety (prompt injection,
destructive commands, exfiltration), permission accuracy, and provenance before
merging. Target triage time is 72 hours. A merged skill is added to
`registry/index.json` in the same PR.

## Development

- Python 3.9+, standard library only — the validator must stay zero-dependency.
- Keep rules conservative: false positives on legitimate skills are bugs.
- Add a unit test for every rule change; run the full suite before pushing.

## Code of conduct

Participation is governed by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
