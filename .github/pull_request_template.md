## What does this PR do?

<!-- One or two sentences. Link the related issue. -->

## Type

- [ ] New skill submission
- [ ] Validator rule / fix
- [ ] Docs / translation
- [ ] Registry update

## Checklist

- [ ] `python3 tools/skillforge_validate.py skills/*` passes
- [ ] `python3 -m unittest discover -s tests -v` passes
- [ ] New/changed skills include an accurate `manifest.json` (permissions + provenance)
- [ ] No secrets, personal data, or customer data added
- [ ] Registry `registry/index.json` updated if a skill was added/changed
