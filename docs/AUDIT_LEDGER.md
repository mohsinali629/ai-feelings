# Local repair ledger

The clean baseline was v0.1.0, commit 91756d42d6537257f995ea359a0cda3469bc0354. The repository suite ran 21 methods successfully at 92% parent statement coverage. Running the supplied Python file separately reproduced 7 passes, 28 assertion failures and 3 errors. It contains additional design expectations as well as bug reports. All 38 now pass without editing that file. The original 263 distinct scenario inputs remain intact.

The rows below record passing local evidence. Paths for Python modules are relative to src/ai_feelings. Storage, Semantics, Contracts and Host refer to test_storage.py, test_semantics.py, test_contracts.py and test_host.py in tests. RestTests and MCPTests are in tests/test_adapters.py. Studio runs separately in tests/ui/studio.py. Audit denotes the original, separately supplied test file. Policy choices are documented in the [model](EMOTION_MODEL.md), [memory contract](MEMORY_DESIGN.md) and [API](API.md).

| ID | Result | Cause and repair | Passing checks | Boundary |
|---|---|---|---|---|
| 01 | Fixed | engine.py, memory.py, behavior.py. A duplicate formerly advanced projection and activity. Prune first, skip writes and project from the genuine event. | Storage.test_replay_ttl, Audit.test_replay_stale_cues | ID lifetime follows history. |
| 02 | Fixed | engine.py. Preflight scope, envelope and known retries before an external classifier. Recheck IDs inside the transaction. | Storage.test_callback_race, Audit.test_invalid_scope_before_classifier | Concurrent misses may both classify. |
| 03 | Fixed | memory.py. Reference cleanup now precedes every edit including profile writes. | Storage.test_disk_cleanup, Audit.test_expired_refs_after_profile_write | Expiry runs lazily. |
| 04 | Fixed | memory.py. Enforce a smaller history cap even on reads with time expiry off. Persist the smaller view. | Storage.test_disk_cleanup, Audit.test_shrunk_history | Aggregates remain independent. |
| 05 | Fixed | engine.py, memory.py. Read one clock per operation and keep per-scope activity nondecreasing. | Storage.test_shared_file, Audit.test_backward_clock | Use consistent wall clocks. |
| 06 | Fixed | memory.py. Reset deletes only the exact scope without parsing damaged JSON. | Storage.test_storage_error, test_existing_schema | A valid schema is required. |
| 07 | Fixed | appraisal.py, guidance.py. Early matches and truncation hid distress. Evaluate clauses, prioritize support and moderate follow-up humor. | Semantics.test_context, Audit.test_incoming_signal_limit | Eight signals maximum. |
| 08 | Fixed | engine.py. Settle elapsed recovery under the previous traits before updating trace rates. | Storage.test_prospective_profile, Audit.test_profile_switch_continuity | Existing custom registry settings must match. |
| 09 | Fixed | memory.py, api.py. Validate schema, v1 shape and registry. Separate routing, input and storage errors. | Storage.test_extension, test_invalid_shape, test_rollback, RestTests.test_storage_status | Registry definitions are operator supplied. |
| 10 | Fixed | appraisal.py. Iterate literal matches after normalization and respect combining marks. | Semantics.test_boundaries, Audit.test_whitespace, test_find_all | No morphological analysis. |
| 11 | Fixed | appraisal.py. Restrict sarcasm marker and require context for ambiguous loss and success phrases. | Semantics.test_boundaries, test_plain_reports_and_paraphrases | Unfamiliar people and idioms may be missed. |
| 12 | Fixed | appraisal.py. Distinguish reports, playful insults and indirect social targets from assistant-directed feedback. | Semantics.test_targeting, test_plain_reports_and_paraphrases, EngineTests.test_scenarios | Host events remain preferable for complex attribution. |
| 13 | Fixed | packs and appraisal.py. Fill seven missing categories per South Asian pack. Split local punctuation and normalize scripts. | Semantics.test_scripts, Contracts.test_reactions | Vocabulary is provisional. |
| 14 | Fixed | guidance.py. Combine emotional acknowledgment with verification when distress and correction coexist. | Semantics.test_correction_and_neutral, Audit.test_mixed_correction | Host must check facts. |
| 15 | Fixed by policy | behavior.py, guidance.py. No neutral-only mood reinforcement. Ignore zero-evidence contexts. | Semantics.test_correction_and_neutral, test_evidence_controls | History still records a genuine turn. |
| 16 | Fixed | guidance.py, voice.py. Limit one-shot cues to fresh qualifying turns. | Semantics.test_cues, Audit.test_post_pause | Host must discard superseded playback. |
| 17 | Fixed by policy | voice.py. Use displayed confusion, relief and amusement plus current context. Respect opt-outs. | Semantics.test_cues, test_evidence_controls, Audit.test_voice_sigh | Thresholds are heuristic. |
| 18 | Fixed by policy | engine.py. Distinguish explicit default Audio from an empty call. | Semantics.test_cues, Audit.test_audio_neutral_defaults | Caller decides finality. |
| 19 | Fixed | web/app.js. Capture each selection immediately and protect pending selections from refresh. | Studio.test_profiles | Single local scope. |
| 20 | Fixed | web/app.js and index.html. Keep draft revisions, bounded retry tickets and stable IDs. Distinguish a failed display refresh after commit. | Studio.test_failed_draft, test_newer_draft, test_refresh_failure, test_controls | In-memory drafts disappear on reload. |
| 21 | Fixed | adapters.py shares startup and transport parsing. memory.py shares encoding. Check demo and standalone prompt parity. | Contracts.test_prompts_and_demo, Studio.test_profiles | Standalone copies remain intentional. |
| 22 | Fixed | integrations/typescript/client.ts and consumer.ts. Type trace, appraisal, expression and export shapes, including empty export. | Strict TypeScript 5.9.3 consumer, generated JS byte comparison, RestTests.test_js | Static types cannot validate arbitrary servers. |
| 23 | Fixed | examples/voice.py and mcp_server.py. Inject host callbacks, consume generation tickets once, permit structured MCP arguments. | Host.test_playback, MCPTests.test_stdio, examples/voice.py | Simulated renderer only. |
| 24 | Fixed locally | CI, tests/check_wheel.py, constraints-dev.txt, guides and metadata. Add child coverage, branch run, UI and offline package checks. | Contracts.test_isolated_traits, test_reactions and local verification below | See [GitHub Actions](https://github.com/mohsinali629/ai-feelings/actions/workflows/ci.yml) for per-commit results. |
| 25 | Fixed | engine.py, api.py, mcp_server.py. Return the committed detached profile without a racing second read. | RestTests.test_interleaving, MCPTests.test_tool_interleaving, Audit.test_interleaved_profile_response | A later write may immediately supersede it. |
| 26 | Fixed by policy | voice.py. Use compatible regulated positive levels for energy independently of dominant hurt. | Semantics.test_cues, Audit.test_conflicting_energy | Listener validation pending. |

## Local verification

Linux x86_64, CPython 3.12.14, Node 24.22.3, Chromium 156, MCP 1.30.0, TypeScript 5.9.3. Commands are in [development](DEVELOPMENT.md). The separate supplied check ran with `python -I /path/to/test_ai_feelings_audit.py`. All data was synthetic. No credentials, user messages or external AI providers were needed.

- All 46 repository methods passed, including all nine tools over MCP stdio and Node against authenticated REST. All 38 independent checks and all five browser methods passed. UI tests covered 1440 and 375 CSS pixels, all seven scenarios, errors and reset.
- Parent statement coverage was 883/912. Combining the separately instrumented MCP child gave 899/912. Core excluding adapters.py, api.py and mcp_server.py covered 741/742 statements. The separate parent branch run covered 332/340 branches and 97% combined statements and branches. No scenario is counted as an independent method.
- Ruff lint and format checks, mypy, pip check, strict TypeScript compilation, byte comparison of generated JavaScript, quickstart and simulated voice examples passed. See [timings](../benchmarks/RESULTS.md). A v1 file created using the original wheel reopened, projected a retained retry and accepted a fresh turn. No migration was necessary.
- Built a local sdist and wheel. Metadata declares zero mandatory runtime dependencies. The installed wheel in a fresh venv passed 44 non-MCP checks offline using the sdist tests and examples, with PYTHONPATH removed. Separate optional-dependency checks exercise MCP and the UI.
- No publication, remote changes, live provider, real device or listener testing. The prior GitHub matrix applies only to the original revision. Owner review of private reporting and any package-index registration remains outstanding.
