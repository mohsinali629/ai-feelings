# Development and checks

Use a dedicated checkout environment with Python 3.11+, Node 18+ and npm. Run from the repository root.

```sh
python -m pip install -c constraints-dev.txt -e ".[all,dev]"
python -m pip check
ruff check src tests examples benchmarks
ruff format --check src tests examples benchmarks
mypy src
npx --yes --package=typescript@5.9.3 tsc --strict --target es2022 --module es2022 integrations/typescript/client.ts
npx --yes --package=typescript@5.9.3 tsc --strict --target es2022 --module es2022 --noEmit integrations/typescript/consumer.ts
AF_COVER_MCP=1 coverage run -p -m unittest discover -v -s tests
coverage combine
coverage report -m --fail-under=90
coverage run --branch -m unittest discover -s tests
coverage report -m
python benchmarks/run.py
python -m build --outdir dist/audit
python tests/check_wheel.py dist/audit
python -m pip install -c constraints-dev.txt playwright
python -m playwright install chromium
python tests/ui/studio.py
```

The default suite uses only unittest and skips the transport tests for missing MCP or Node. Full validation requires both. Use Bash for the environment prefix above or set AF_COVER_MCP to 1 only for the parallel-mode statement run. The harness runs the real stdio child under coverage and combines both files. The independent branch run measures the parent only. Use CHROMIUM to select an existing compatible executable instead of downloading a browser. TypeScript builds the JS file in place. Check for unintended changes. Core-only tests can run against an installed wheel with `python -m unittest discover -s tests -p test_engine.py`.

Trace a turn through [architecture](ARCHITECTURE.md), [sequence](DATA_FLOW.md) and [model](EMOTION_MODEL.md). Keep I/O in adapters and memory. Add versioned migrations under the storage transaction before changing serialized fields. Add synthetic test lines as expected comma-separated event kinds followed by pipe-separated distinct messages. Test invariants and changes over time with an injected clock.
