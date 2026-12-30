# Development and checks

Use a dedicated checkout environment with Python 3.11+, Node 18+ and npm. Run from the repository root.

```sh
python -m pip install -e ".[all,dev]"
ruff check src tests examples benchmarks
ruff format --check src tests examples benchmarks
mypy src
npx --yes --package=typescript@5.9.3 tsc --strict --target es2022 --module es2022 integrations/typescript/client.ts
coverage run -m unittest discover -s tests
coverage report -m --fail-under=90
python benchmarks/run.py
python -m build
```

The default suite uses only unittest and skips the transport tests for missing MCP or Node. Full validation requires both. The stdio child is exercised via a real client and is outside parent-process coverage. TypeScript builds the JS file in place. Check for unintended changes. Core-only tests can run against an installed wheel with `python -m unittest discover -s tests -p test_engine.py`.

Trace a turn through [architecture](ARCHITECTURE.md), [sequence](DATA_FLOW.md) and [model](EMOTION_MODEL.md). Keep I/O in adapters and memory. Add versioned migrations under the storage transaction before changing serialized fields. Add synthetic test lines as expected comma-separated event kinds followed by pipe-separated distinct messages. Test invariants and changes over time with an injected clock.
