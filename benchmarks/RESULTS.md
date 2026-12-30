# Local measurements

One run of `python benchmarks/run.py` on the development environment. The first series uses in-memory SQLite. The second uses a disposable SQLite file with default journaling. Each turn commits a bounded summary. No network or speech rendering is timed.

```
Linux x86_64 3.12.14
3000 turns: median 1.010 ms, p95 1.829 ms, last 100 median 1.094 ms
500 extra turns peak traced 162.3 KiB
32 users, 8 workers: 1414.5 turns/s
300 turns: median 3.181 ms, p95 5.386 ms, last 100 median 3.234 ms
300 SQLite reads mean 0.725 ms, file 40960 bytes
```

The traced peak covers incremental Python allocations during a separate loop after warmup, excluding native SQLite memory and interpreter startup. Throughput uses one shared engine and serialized commits. Disk and scheduling conditions can dominate. These are observations, not service-level guarantees.

## Local repair checkout · 2026-12-30 UTC

Same script and workload, one run with schema validation, pruning and revised appraisal enabled. Timings are machine-dependent. The earlier run above was faster for in-memory turns and reads. These are separate runs without CPU isolation, so the difference cannot be assigned to any one change.

```
Linux x86_64 3.12.14
3000 turns: median 1.883 ms, p95 4.111 ms, last 100 median 1.903 ms
500 extra turns peak traced 162.4 KiB
32 users, 8 workers: 1054.7 turns/s
300 turns: median 3.504 ms, p95 5.845 ms, last 100 median 3.745 ms
300 SQLite reads mean 1.641 ms, file 40960 bytes
```
