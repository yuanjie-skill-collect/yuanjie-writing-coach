# Maintenance Guide

## Before Adding Material

1. Confirm the public-distribution rights for the new source.
2. Record the detailed authorization and source location outside Git.
3. Decide whether any exact prompt text may be public.
4. Keep original files, private links, and participant records outside the
   repository.

## De-Identification

Remove or replace:

- participant, instructor, maintainer, and third-party names outside the approved
  public allowlist;
- avatars, faces, account names, and screenshots;
- employers, schools, family details, and precise locations;
- private Feishu links, meeting links, passwords, questionnaires, and comments;
- details that become identifying only when combined.

Use synthetic examples and label them as synthetic.

## Adding a Method

1. Write a de-identified summary in `references/writing-methods.md`.
2. Add a stable source ID to `references/source-map.md`.
3. Update `THIRD-PARTY-NOTICES.md` if the method references a third-party work.
4. Add or update acceptance tests.

## Adding a Prompt

1. Use a unique stable ID such as `deepen-change-02`.
2. Set `Type` to `source`, `adapted`, or `new`.
3. Include the purpose and source status.
4. For `source`, verify that exact public redistribution is authorized.
5. For `adapted` or `new`, never imply that the wording is Yuanjie's original.
6. Run `python scripts/validate_skill.py`.

Do not rename or reuse an existing prompt ID. Mark removed entries as deprecated
in `CHANGELOG.md` before deleting them.

## Versioning

`VERSION` is the single source of truth.

- Patch: corrections with no new behavior.
- Minor: new methods, prompts, or compatible workflow improvements.
- Major: breaking changes to modes, prompt IDs, or installation.

Update `CHANGELOG.md`, run tests, create a matching Git tag, and let the release
workflow build the archive.

## Required Checks

Before a release:

```bash
python scripts/validate_skill.py --tag vX.Y.Z
python -m unittest discover -s tests -v
python scripts/package_release.py --output-dir dist
```

Also complete the manual tests in `docs/acceptance-tests.md`, including one
independent forward test.

## Authorization or Takedown

If authorization changes or a correction request arrives:

1. Stop publishing new releases.
2. Replace or remove the affected prompt, method, image, or attribution.
3. Record the change in `CHANGELOG.md`.
4. Increment the version and rerun all tests.
