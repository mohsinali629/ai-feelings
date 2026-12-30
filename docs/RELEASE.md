# Release checklist

- [ ] Confirm owner, license, private reporting channel, supported versions and repository URL. Review all contributed material.
- [ ] Recheck PyPI name and ownership. The setup lookup at https://pypi.org/pypi/ai-feelings/json returned HTTP 404. This does not establish reservation, acceptance or future availability.
- [ ] Review changelog, metadata, version, security and simulation disclosure. Run CI on all target systems. Inspect test counts, skipped capabilities, benchmark and human evaluation status.
- [ ] Build sdist and universal wheel in isolation. Inspect file lists, check metadata, record checksums and install offline into a fresh venv. Smoke-test examples, demo and optional adapters.
- [ ] Verify installation from the intended immutable Git revision once hosted. Validate optional providers separately before advertising live support.
- [ ] Obtain explicit owner authorization before any push, tag, publication or public release. Publish through trusted credentials and verify package provenance.
