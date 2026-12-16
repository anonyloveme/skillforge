# Examples

- `good-skill/` — a minimal, least-privilege skill that passes validation:
  `python3 tools/skillforge_validate.py examples/good-skill` → exit 0.
- `unsafe-skill-fixture/` — a **deliberately unsafe test fixture** (not in the
  registry, never install it) proving the validator catches prompt injection,
  destructive commands and pipe-to-shell installers:
  `python3 tools/skillforge_validate.py examples/unsafe-skill-fixture` → exit 1.
