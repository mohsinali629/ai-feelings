# Installation and development

Work in the provided checkout. Inspect local instructions and preserve uncommitted work. Use Python 3.11+ with SQLite. Read README.md, PRIVACY.md and docs/INTEGRATIONS.md. Check whether the host permits shell installation, callbacks, stdio MCP, loopback HTTP or only pasted instructions. Obtain authorization before changing any host settings, persisting memory or sending data externally.

1. If already checked out, create a dedicated venv and run its Python with `-m pip install .`. For MCP use `-m pip install ".[mcp]"`. Otherwise obtain the user's trusted published repository revision as described in docs/INSTALLATION.md. Avoid unrelated packages with matching names.
2. Prefer a direct process call once per final turn in an owned loop. Otherwise register the absolute venv executable for a dedicated stdio process using examples/mcp.json where allowed. For REST use a fresh private token and a separate process per scope. Never put secrets into a model prompt or tracked file.
3. Run `python examples/quickstart.py`. Verify gratitude, a warm tone and no data for a second user. For integration changes run the transport tests in docs/DEVELOPMENT.md.
4. Report the selected path, storage mode, successful checks and unsupported actions. For prompt-only hosts offer prompts/universal.md and explain the absence of durable memory or automatic hooks. Never bypass a platform restriction.
