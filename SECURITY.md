# Security Policy

SkillForge is a safety tool, so security reports about SkillForge itself — and
about any skill in the registry — are taken seriously.

## Reporting a vulnerability

Please do **not** open a public issue for a vulnerability in the validator or
for a malicious pattern found in a registry skill. Instead, use GitHub's
private vulnerability reporting on this repository
(**Security → Report a vulnerability**), or contact the maintainer through
their GitHub profile: https://github.com/anonyloveme

Include: what you found, a minimal reproduction (the skill or input that
triggers it), and the impact you believe it has.

## What counts

- A dangerous skill pattern the validator fails to flag (false negative).
- A way to make the validator pass a skill it should reject.
- Secrets, personal data, or customer data accidentally present in this repo.
- A registry skill whose declared permissions do not match its instructions.

## Response targets

- Acknowledge within 72 hours.
- Confirm or dispute with reproduction within 7 days.
- Ship a fix or remove the offending skill, with a public changelog entry,
  as soon as a fix is verified.

## Scope notes

The validator is a static scanner: passing it means "no known dangerous
patterns found", not a guarantee that a skill is safe. Always read a skill
before installing it, and prefer skills whose declared permissions are minimal.
