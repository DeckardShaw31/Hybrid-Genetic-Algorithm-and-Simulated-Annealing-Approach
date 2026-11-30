"""Run the extension experiments (Phase1_rerun/EXTENSIONS.md) with plain Python, from the repository root:

    python run_extensions.py                  # tests, then every block, 90 worker processes
    python run_extensions.py --workers 60     # fewer workers if the machine is shared
    python run_extensions.py --smoke          # 20-40 minute test with tiny settings (results/extensions_smoke)

It first runs the simulation tests and the extension tests, and stops if one fails. Then it runs
    python Phase1_rerun/run_all.py --phase extend --workers N
which can also be started directly. After an interruption, run the same command again: finished work is kept.
"""
import argparse
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))


def run(args, env):
    print("\n$ python " + " ".join(args), flush=True)
    return subprocess.call([sys.executable] + args, cwd=ROOT, env=env)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workers", type=int, default=90)
    ap.add_argument("--smoke", action="store_true", help="tiny settings, for a quick test of every stage")
    ap.add_argument("--skip-tests", action="store_true")
    a = ap.parse_args()
    env = dict(os.environ, PYTHONUNBUFFERED="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", PYTHONIOENCODING="utf-8")
    print(f"Python {sys.version.split()[0]} at {sys.executable}", flush=True)
    if not a.skip_tests:
        for test in (os.path.join("Phase1_rerun", "tests", "test_ed_model.py"),
                     os.path.join("Phase1_rerun", "tests", "test_extensions.py")):
            if run([test], env) != 0:
                sys.exit(f"stopped: {test} failed")
    cmd = [os.path.join("Phase1_rerun", "run_all.py"), "--phase", "extend", "--workers", str(a.workers)]
    if a.smoke:
        cmd.append("--ext-smoke")
    code = run(cmd, env)
    print(f"\nfinished with exit code {code}; the newest results_bundle_*.zip is in {ROOT}", flush=True)
    sys.exit(code)


if __name__ == "__main__":
    main()
