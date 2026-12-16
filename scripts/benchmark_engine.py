"""Measure one fresh D04 scale run. Invoke separately for each sample."""
import cProfile
import json
import os
import pstats
import subprocess
import sys
import tracemalloc
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from engine import reconcile
from engine.inputs import COLUMNS


def main():
    with TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, "scripts/generate_synthetic_data.py", "--orders", "10000",
                        "--output", tmp], check=True)
        root = Path(tmp)
        manifest = json.loads((root / "manifest.json").read_bytes())
        files = {name: (root / name).read_bytes() for name in COLUMNS}
    # Capture the actual slow call if the threshold is crossed, without a sixth run.
    profile = cProfile.Profile()
    tracemalloc.start()
    start = perf_counter_ns()
    result = profile.runcall(reconcile, files, manifest)
    elapsed = perf_counter_ns() - start
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"pid={os.getpid()} seconds={Decimal(elapsed)/1000000000} peak_bytes={peak}")
    if elapsed > 30_000_000_000:
        pstats.Stats(profile).strip_dirs().sort_stats("cumulative").print_stats(10)
    assert manifest["order_count"] == 10000 and len(result.items) == 14000
    assert result.summary["by_rule"] == manifest["anomaly_counts"]
    assert result.summary["bank_total"] == result.summary["ledger_total"]
    print(result.summary["context"]["run_id"], result.summary["by_rule"])


if __name__ == "__main__":
    main()
