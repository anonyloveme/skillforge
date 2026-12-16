# Changelog

All notable changes to SkillForge are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned
- Registry site with search and per-skill validated badges.
- Eval harness v1 with golden tasks.

## [0.1.0] - 2026-12-16

### Added
- Manifest specification v0.1 (`docs/manifest-spec.md`): name, version,
  declared permissions (filesystem/network/shell), compatible agents, license,
  provenance.
- Validator CLI (`tools/skillforge_validate.py`, console script `skillforge`):
  frontmatter and manifest checks plus safety scanning for prompt injection,
  destructive commands, embedded secrets and exfiltration patterns; text and
  JSON output; `--strict` mode. Python standard library only.
- Unit test suite (12 tests) covering structure, manifest and safety rules.
- GitHub Action workflow (`docs/ci-validate.yml`, Python 3.9 and 3.12 matrix)
  validating all seed skills on push and pull requests; activation under
  `.github/workflows/` pending maintainer token scope.
- Seed collection of 10 real skills, each with a manifest, all passing the
  validator in CI; listed in `registry/index.json`.
- Examples: one compliant skill and one deliberately unsafe test fixture.
- Docs: README (EN/VI), architecture, contributing guide, code of conduct,
  security policy, issue and PR templates.
