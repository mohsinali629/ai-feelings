# Installation

Use CPython 3.11 or newer with the standard sqlite3 module. Create an isolated environment with `python -m venv .venv`. Activate it with `source .venv/bin/activate` in Bash or `.venv\Scripts\Activate.ps1` in PowerShell. Run these commands from a trusted checkout.

```sh
python -m pip install .
python -m pip check
python examples/quickstart.py
```

Use `python -m pip install ".[mcp]"` for stdio or `".[all]"` to include every integration. The `api` and `demo` extras require no additional packages. Building from source requires setuptools 77+ and may download build tools. No dependency download occurs at core runtime.

## Offline

On a connected build machine run `python -m pip install build` then `python -m build --outdir dist/audit`. Transfer the trusted wheel and its independently verified checksum. In the destination venv run the following commands from the wheel directory.

```sh
python -m pip install --no-index --no-deps ai_feelings-0.1.0-py3-none-any.whl
python -c "from ai_feelings import EmotionalEngine; print(EmotionalEngine().process('a','thanks').mood)"
```

For offline MCP, prepare a wheelhouse with the extra and all dependencies for the target Python and OS first.

## Historical release and local changes

The [v0.1.0 GitHub release](https://github.com/mohsinali629/ai-feelings/releases/tag/v0.1.0) was published on 2026-12-30 UTC. Its wheel, sdist, full project ZIP and SHA256SUMS describe the original revision. To reproduce it from Git, use the pinned commit.

```sh
python -m pip install "ai-feelings @ git+https://github.com/mohsinali629/ai-feelings.git@91756d42d6537257f995ea359a0cda3469bc0354"
```

The audit fixes are available from source and are outside the v0.1.0 release. Use a fresh environment and install from this checkout to test them. Version metadata remains 0.1.0 during local validation, so keep the new build directory separate from historical assets. Never use the old checksum manifest for a new build. PyPI publication and namespace ownership remain unverified. Avoid package-name-only installs.
