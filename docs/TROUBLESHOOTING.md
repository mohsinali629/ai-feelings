# Troubleshooting

| Symptom | Check |
|---|---|
| Missing executable | Activate the correct venv and inspect python -m pip show ai-feelings. For MCP install the mcp extra. |
| Offline build fails | Transfer a prebuilt trusted wheel. Source builds need setuptools. |
| Demo unauthorized | Use the current URL with its private fragment. A restart generates a new token. |
| Port busy | Set AI_FEELINGS_PORT to a free local port. Do not change binding to a public interface. |
| Frozen or repeated emotion | Confirm unique finalized event IDs, monotonic progression of epoch seconds and matching scope. Only retained IDs deduplicate. |
| Unexpected classification | Inspect appraisals. Pass a structured event for ambiguous context. |
| Database locked or invalid | Stop competing writers, verify directory permissions and schema version. Back up privately and test with a fresh path. Never point the engine at an unrelated database. |
| Silent voice or missing pauses | The engine supplies directions. Confirm renderer support and in-session timing restrictions. |
| MCP did not run | Confirm host registration, permission and tool choice. Use an application callback for guaranteed per-turn execution. |
