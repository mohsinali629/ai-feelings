# Installation

Use CPython 3.11 or newer with the standard sqlite3 module. Create an isolated environment with `python -m venv .venv`. Activate it with `source .venv/bin/activate` in Bash or `.venv\Scripts\Activate.ps1` in PowerShell. Run these commands from a trusted checkout.

```sh
python -m pip install .
python -m pip check
python examples/quickstart.py
```

Use `python -m pip install ".[mcp]"` for stdio or `".[all]"` to include every integration. The `api` and `demo` extras require no additional packages. Building from source requires setuptools 77+ and may download build tools. No dependency download occurs at core runtime.

## PyPI

Once the [0.1.2 listing](https://pypi.org/project/ai-feelings/0.1.2/) shows provenance from this repository, use `python -m pip install ai-feelings==0.1.2`. Until then, use the trusted checkout above.

## Offline

On a connected build machine run `python -m pip install build` then `python -m build --outdir dist/audit`. Transfer the trusted wheel and its independently verified checksum. In the destination venv run the following commands from the wheel directory.

```sh
python -m pip install --no-index --no-deps ai_feelings-0.1.2-py3-none-any.whl
python -c "from ai_feelings import EmotionalEngine; print(EmotionalEngine().process('a','thanks').mood)"
```

For offline MCP, prepare a wheelhouse with the extra and all dependencies for the target Python and OS first.

## GitHub release v0.1.1

Download the wheel and SHA256SUMS from [v0.1.1](https://github.com/mohsinali629/ai-feelings/releases/tag/v0.1.1). Compare the wheel hash with the matching line in SHA256SUMS using sha256sum on Linux, shasum -a 256 on macOS or Get-FileHash on Windows. Use the offline commands above with the 0.1.1 filename. The source distribution and full repository ZIP have separate hashes. This version is distributed through GitHub. Avoid package-name-only installs.

## Historical release

The [v0.1.0 GitHub release](https://github.com/mohsinali629/ai-feelings/releases/tag/v0.1.0) was published on 2026-12-30 UTC. Its wheel, sdist, full project ZIP and SHA256SUMS describe the original revision. To reproduce it from Git, use the pinned commit.

```sh
python -m pip install "ai-feelings @ git+https://github.com/mohsinali629/ai-feelings.git@91756d42d6537257f995ea359a0cda3469bc0354"
```
