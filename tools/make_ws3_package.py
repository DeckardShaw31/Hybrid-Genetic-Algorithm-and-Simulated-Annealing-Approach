"""Build a code-only package to copy onto the workstation (extract into the repository root there).

  python tools/make_ws3_package.py            # writes ws3_package_<date>.zip in the repository root
  python tools/make_ws3_package.py --patch Phase1_rerun/enumerate_joint.py Phase1_rerun/EXTENSIONS.md
                                              # writes ws3_patch_<date>.zip with only these files
  python tools/make_ws3_package.py --patch ... --suffix b    # ws3_patch_<date>b.zip (second patch of a day)

Contains the Python code, tests and documentation needed to run every stage (including run_all.py --phase extend),
the arrival-rate data and the Python launcher run_extensions.py. No result files: the workstation keeps its own.
A MANIFEST.txt with SHA-256 checksums is added so the copy can be verified.
"""
import argparse
import datetime
import glob
import hashlib
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATTERNS = [
    "Code/*.py", "DES_phyNnurse.py",
    "Phase1_rerun/*.py", "Phase1_rerun/tests/*.py", "Phase1_rerun/README.md", "Phase1_rerun/EXTENSIONS.md",
    "Phase1_rerun/REVIEW_EXPERIMENTS.md", "run_review.py", "RUN_REVIEW_ON_WS3.md",
    "run_revision.py", "run_nurse_share.py", "RUN_REVISION_ON_WS3.md", "fix.md",
    "run_review4.py", "RUN_REVIEW4_ON_WS3.md",
    "Phase2/*.py", "Phase2/tests/*.py", "Phase2/README.md",
    "tools/*.py", "tools/requirements-ws3.txt",
    "Data/table_A1_arrival_rates.csv",
    "Manuscript/figures/make_figures.py",
    "README.md", "requirements.txt", "run_extensions.py", "RUN_ON_WS3.md",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--patch", nargs="+", help="package only these files (paths relative to the repository root)")
    ap.add_argument("--suffix", default="", help="appended to the date in the file name, e.g. b for a second patch")
    a = ap.parse_args()
    stamp = datetime.date.today().strftime("%Y%m%d") + a.suffix
    if a.patch:
        files = sorted(os.path.join(ROOT, f) for f in a.patch)
        missing = [f for f in files if not os.path.isfile(f)]
        if missing:
            raise SystemExit(f"missing: {missing}")
        out = os.path.join(ROOT, f"ws3_patch_{stamp}.zip")
    else:
        files = sorted({f for p in PATTERNS for f in glob.glob(os.path.join(ROOT, p))})
        out = os.path.join(ROOT, f"ws3_package_{stamp}.zip")
    lines = []
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            rel = os.path.relpath(f, ROOT).replace(os.sep, "/")
            data = open(f, "rb").read()
            z.writestr(rel, data)
            lines.append(f"{hashlib.sha256(data).hexdigest()}  {rel}")
        z.writestr("MANIFEST.txt", "\n".join(lines) + "\n")
    print(f"written {out}: {len(files)} files, {os.path.getsize(out) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
