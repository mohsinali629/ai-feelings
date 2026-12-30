# Installation

Use CPython 3.11 or newer with the standard sqlite3 module. Create an isolated environment with `python -m venv .venv`. Activate it with `source .venv/bin/activate` in Bash or `.venv\Scripts\Activate.ps1` in PowerShell. Run these commands from a trusted checkout.

```sh
python -m pip install .
python -m pip check
python examples/quickstart.py
```

Use `python -m pip install ".[mcp]"` for stdio or `".[all]"` to include every integration. The `api` and `demo` extras require no additional packages. Building from source requires setuptools 77+ and may download build tools. No dependency download occurs at core runtime.

## Offline

On a connected build machine run `python -m pip install build` then `python -m build`. Transfer the trusted wheel and its independently verified checksum. In the destination venv run the following commands from the wheel directory.

```sh
python -m pip install --no-index --no-deps ai_feelings-0.1.0-py3-none-any.whl
python -c "from ai_feelings import EmotionalEngine; print(EmotionalEngine().process('a','thanks').mood)"
```

For offline MCP, prepare a wheelhouse with the extra and all dependencies for the target Python and OS first.

## After publication only

Once the owner pushes the project, install from a reviewed Git commit with Git and pip. Replace REVISION with the full commit ID.

```sh
python -m pip install "ai-feelings @ git+https://github.com/mohsinali629/ai-feelings.git@REVISION"
```

PyPI installation targets are `pip install ai-feelings`, `pip install "ai-feelings[mcp]"`, `pip install "ai-feelings[api]"`, `pip install "ai-feelings[demo]"` and `pip install "ai-feelings[all]"`. No release has been published here. Confirm publisher identity and version before using index installs.
