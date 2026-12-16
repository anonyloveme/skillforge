# SkillForge Roadmap

Targets below are goals stated openly so progress can be checked against them.
They are **not** current achievements. Dates count from the v0.1.0 release
(2026-12-16).

## Weeks 1–2 — MVP public *(v0.1.0, shipped)*

- [x] Manifest spec v0.1
- [x] Validator CLI + GitHub Action, zero dependencies
- [x] 10 seed skills with manifests, passing validation in CI
- [x] README EN/VI, contributing guide, issue templates, examples

## Weeks 3–6 — Registry site + eval harness *(v0.2.0)*

- [ ] Static registry site rendering `registry/index.json`, with search by
      category, agent compatibility and permission level
- [ ] Per-skill "validated" badge generated from CI results
- [ ] Eval harness v1: golden tasks + rubric scoring for seed skills
- [ ] Target: 30 indexed skills, first 10 external contributors

## Weeks 7–12 — Cross-agent trust *(v0.3.0)*

- [ ] Cross-agent compatibility reports (same skill evaluated for Codex /
      Qoder / Claude conventions)
- [ ] Community-contributed security rules with a public rule catalogue
- [ ] MCP tool manifests alongside Agent Skills
- [ ] Target: 100 indexed skills, 20 external contributors, validator running
      in other repositories' CI

## Ongoing

- Weekly releases with public changelogs
- Issue/PR triage within 72 hours
- Every security rule ships with a unit test; false positives treated as bugs
