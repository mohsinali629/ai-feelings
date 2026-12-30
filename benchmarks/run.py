"""Run in a disposable directory. No user data needed."""

import platform
import statistics
import tempfile
import time
import tracemalloc
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ai_feelings import EmotionalEngine


def series(engine: EmotionalEngine, n: int) -> None:
    times = []
    for i in range(n):
        start = time.perf_counter()
        engine.process(
            "test",
            ("I'm excited but nervous!", "Thanks", "You missed a step", "sorry")[i % 4],
        )
        times.append((time.perf_counter() - start) * 1000)
    print(
        f"{n} turns: median {statistics.median(times):.3f} ms, p95 {sorted(times)[int(n * 0.95) - 1]:.3f} ms, last 100 median {statistics.median(times[-100:]):.3f} ms"
    )
    assert len(engine.export_user_data("test")["history"]) == 100


if __name__ == "__main__":
    print(platform.system(), platform.machine(), platform.python_version())
    with EmotionalEngine() as e:
        series(e, 3000)
        tracemalloc.start()
        start = time.perf_counter()
        for _ in range(500):
            e.process("extra", "thanks")
        print(
            f"500 extra turns peak traced {tracemalloc.get_traced_memory()[1] / 1024:.1f} KiB"
        )
        tracemalloc.stop()
        start = time.perf_counter()
        with ThreadPoolExecutor(8) as pool:
            list(pool.map(lambda i: e.process(str(i % 32), "thanks"), range(1024)))
        print(
            f"32 users, 8 workers: {1024 / (time.perf_counter() - start):.1f} turns/s"
        )
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "bench.db"
        with EmotionalEngine(memory="sqlite", path=str(path)) as e:
            series(e, 300)
            start = time.perf_counter()
            for _ in range(300):
                e.get_state("test")
            print(
                f"300 SQLite reads mean {(time.perf_counter() - start) * 1000 / 300:.3f} ms, file {path.stat().st_size} bytes"
            )
