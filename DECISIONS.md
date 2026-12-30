# Decision record

- R. Use public research artifacts and published references with explicit provenance. Keep private text out of evaluation materials. Separate acoustic evidence, perceived emotion and expression controls.
- A. Flat typed modules, one JSON snapshot per SQLite scope, transport packages separate. One owner per service.
- C–G. Strongest evidence is a structured event. The host decides when a turn is final. Presets are explicit user choices. No automatic personality inference.
- I–S. Ship loopback HTTP and demo with the standard library. Separate CLI entry points prevent automatic network access. Reserve a third-party extra for the official MCP SDK. Version 1 uses a single local owner and session per adapter.
- T–Release. Keep typed source and generated JavaScript together, check drift in CI. Use a prebuilt wheel for offline installs. No external release during development.

## Local audit repairs

- Keep v1 persistence. Read genuine event time from the last retained history item. Apply decay at the old profile before switching rates. No additional episode archive.
- Compute one effective timestamp per call and clamp persisted activity. Separate callback preflight from commit-time duplicate checks. Favor at-most-once transitions over serializing arbitrary callbacks.
- Neutral turns can occupy history without amplifying mood. An explicit neutral audio envelope is valid. Only fresh, supported signals initiate sound cues. Positive displayed energy guides excitement independently of the primary trace.
- Share local adapter configuration and validation. Keep standalone templates and the demo preset list usable without code generation and check parity. Keep GitHub release artifacts immutable and build local checks in separate directories.
