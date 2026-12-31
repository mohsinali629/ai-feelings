# Release checklist

- [ ] Confirm owner, license, private reporting channel, supported versions and repository URL. Review all contributed material.
- [ ] Recheck PyPI name and ownership. The setup lookup at https://pypi.org/pypi/ai-feelings/json returned HTTP 404. This does not establish reservation, acceptance or future availability.
- [ ] Review changelog, metadata, version, security and simulation disclosure. Run CI on all target systems. Inspect test counts, skipped capabilities, benchmark and human evaluation status.
- [ ] Build sdist and universal wheel in isolation. Inspect file lists, check metadata, record checksums and install offline into a fresh venv. Smoke-test examples, demo and optional adapters.
- [ ] Verify installation from the intended immutable Git revision once hosted. Validate optional providers separately before advertising live support.
- [ ] Obtain explicit owner authorization before any push, tag, publication or public release. Publish through trusted credentials and verify package provenance.

## First PyPI release

1. Create the GitHub Actions environment `pypi` with required reviewers where supported and restrict deployment to release tags matching `v*`. Protect tag creation and updates with repository rules.
2. Sign in to [PyPI publishing settings](https://pypi.org/manage/account/publishing/) with two-factor authentication. Register a pending GitHub publisher for project `ai-feelings`, owner `mohsinali629`, repository `ai-feelings`, workflow `publish.yml`, environment `pypi`. No API token is needed. Pending registration does not reserve the name.
3. After owner approval, merge the reviewed workflow into the default branch and tag the reviewed commit `v0.1.2`. Push the tag and confirm the README links and screenshot resolve. Check that the tag matches the version in pyproject.toml.
4. In Actions select **Publish to PyPI** and **Run workflow** on the tag. This authorizes a live upload after checks pass if no environment reviewer is configured. Branch runs skip publication. The workflow runs the full CI matrix, builds fresh distributions, validates metadata and tests the wheel. Where approval is enabled, inspect the artifact and summary hashes before approving.
5. Verify both files, SHA-256 hashes and provenance on PyPI. In a fresh virtual environment install `ai-feelings==0.1.2`, run the quickstart and check the demo. Never reuse an uploaded version for changed files.
