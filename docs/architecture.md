# SkillForge Architecture

SkillForge is deliberately boring infrastructure: static files, one
zero-dependency Python validator, and GitHub as the review and distribution
layer. No server, no accounts, no tracking.

## Flow: validate → registry → badge

```
 contributor PR                CI (validate.yml)              merge
 ───────────────  push/PR   ──────────────────────   green   ─────────────
 skills/<name>/   ────────►  unit tests               ──────►  registry/
   SKILL.md                  validator on skills/*            index.json
   manifest.json             (structure + manifest            updated in
                              + safety scan)                  same PR
                                    │
                          human review: permissions
                          match instructions? honest
                          provenance? license ok?
```

1. **Validate.** `tools/skillforge_validate.py` checks `SKILL.md` frontmatter,
   validates `manifest.json` against [manifest-spec.md](manifest-spec.md), and
   scans every text file for prompt-injection phrases, destructive commands,
   embedded secrets and exfiltration patterns. Findings carry stable rule IDs
   (`SF-SEC-*`, `SF-CMD-*`, `SF-MAN-*`, `SF-STR-*`, `SF-EXF-*`), severity, file,
   line and a fix hint; `--format json` serves CI tooling.
2. **Review.** Automation catches known patterns; humans judge intent —
   especially whether declared permissions match what the skill actually
   instructs, and whether provenance is honest.
3. **Registry.** Merged skills are listed in `registry/index.json` with their
   manifest metadata. The index is the single source the future registry site
   and search will render from.
4. **Badge.** The CI badge proves the seed collection passes validation on
   every push. Per-skill "validated" badges arrive with the registry site
   (see [ROADMAP.md](../ROADMAP.md)).

## Design principles

- **Zero dependencies.** The validator is Python standard library only, so any
  repo can run it in CI without supply-chain risk — a safety tool must not add
  attack surface.
- **Conservative rules.** False positives on legitimate skills are bugs; every
  rule ships with a unit test and a fix hint.
- **Declarations are claims.** Permissions and provenance in the manifest are
  reviewed against the skill text; mismatches block merge.
- **Static everything.** Registry data is a JSON file in git: diffable,
  forkable, mirrorable, and auditable by anyone.
