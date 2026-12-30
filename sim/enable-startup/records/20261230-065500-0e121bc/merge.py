"""usage: merge.py BENCH_DIR ROOT. Runs BENCH_DIR/merge.py on ROOT.

The script that produced this record validated its inputs with `assert`, which
PYTHONOPTIMIZE removes (see commit a4da41a for it). The checks now live in
integrated/merge.py as unconditional errors.
"""
import runpy
import sys
from pathlib import Path

bench = Path(sys.argv[1])
sys.argv = [str(bench / "merge.py"), sys.argv[2]]
# run_path does not add the script's directory, where its imports live.
sys.path.insert(0, str(bench.resolve()))
runpy.run_path(sys.argv[0], run_name="__main__")
