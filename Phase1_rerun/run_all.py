"""Run every Phase-1 and Phase-2 stage in order, with logs, resume and a result bundle at the end.

  python Phase1_rerun/run_all.py --workers 60                 # everything (check -> ... -> bundle)
  python Phase1_rerun/run_all.py --workers 60 --phase 2       # only the Phase-2 stages (+ bundle)
  python Phase1_rerun/run_all.py --workers 60 --stages main   # only some stages (comma-separated)
  python Phase1_rerun/run_all.py --dry-run                    # show the commands only

Stages (default order):
  check        unit tests of the simulation (aborts on failure)
  validate     validation against Wang et al.'s published costs (aborts on failure)
  benchmark    physician-only runs on wang_base, wang_high, wang_problem2 (30 runs)
  main         nurse+physician runs, medium and large, 7 days x 10 runs (140 runs)
  sensitivity  one-at-a-time parameter grid, medium Monday (31 settings x --sens-runs runs)
  summarize    tables, plan re-evaluations and figures; writes the Phase-2 demand files
  ssp_check    unit tests of the Phase-2 rostering model (aborts on failure)
  ssp          Phase-2 rostering, medium and large: exact model (HiGHS) + 10 HGASA runs each
  ssp_sensitivity  one-at-a-time HGASA grid on the medium roster (31 settings x --sens-runs runs)
  ssp_scaling  exact model vs HGASA on 2x, 4x and 8x the large demand (exact: --time-limit per category)
  ssp_summarize    Phase-2 tables, rosters and the scheduling sensitivity figure
  --phase enumerate: physician-only SO-HGASA (baseline and enhanced) on the seven medium days, then complete
                   enumeration of all feasible physician-only plans (exact benchmark, about 8-9 h on 48 cores)
  --phase improve: benchmark_enh, main_enh (enhanced SO-HGASA), summarize_enh (weekly plans and Phase-2
                   demand from the enhanced runs), then Phase 2 on that demand with baseline and enhanced
                   HGASA (ssp, ssp_enh, ssp_scaling, ssp_scaling_enh, ssp_sensitivity, ssp_summarize)
  --phase extend: extension experiments (EXTENSIONS.md), ordered by priority with a result bundle after each block:
                   ext_check, ext_ftonly, ext_seq_po, ext_seq_select, ext_seq_nurse, ext_ftonly_enum, ext_compare,
                   ext_rosters, ext_report, bundle | ext_load, (report), bundle | ext_weights, (report), bundle |
                   ext_load_enum, enumerate (re-ranks the older enumeration cases), ext_joint_enum, (report),
                   bundle, where (report) = ext_compare, ext_rosters, ext_report. --ext-smoke: tiny settings.
  --phase review: experiments of the pre-submission review (REVIEW_EXPERIMENTS.md), a bundle after each block:
                   rev_check, rev_msls, rev_msls_eval, rev_report, bundle | rev_seq_joint, rev_seq_nurse,
                   rev_seq_compare, rev_seq_rosters, rev_report, bundle | rev_msls_random, rev_msls_eval, rev_report,
                   bundle. --ext-smoke: tiny settings (results in results/review_smoke).
  --phase review3: experiment A3 (seed share phi of SO-HGASA-SP on the physician-only and joint-with-PT enumerated
                   cases): rev3_check, rev3_phi, rev_msls_eval, rev_report, bundle.
  --phase review2: experiment A2 (multi-start local search against SO-HGASA-SP on the large instance with part-time
                   shifts, compared on common replications): rev2_check, rev2_msls_large, rev2_compare, rev_report,
                   bundle | rev2_msls_loadpt (the four load factors), rev2_compare, rev_report, bundle.
  --phase revision: the revision of 2026-12 (fix.md, RUN_REVISION_ON_WS3.md), a bundle after each block:
                   block 1: revision_check, rev_archive (results with the old 20:00 part-time start and the non-repeating
                   rosters move to _archive folders), rev_timing (SO-HGASA and SO-HGASA-SP, medium and large, one
                   interleaved job pool), rev_summarize (weekly plans chosen on common replications), Phase 2 with
                   repeating weeks (ssp_check, ssp, ssp_enh, ssp_scaling, ssp_scaling_enh, ssp_sensitivity,
                   rev_roster_variants, ssp_summarize) | block 2: sequential planning, the hospital's staffing and
                   the load variants (ext_seq_po, ext_seq_select, ext_seq_nurse, ext_hospital, ext_load) | block 3:
                   cost weights and the joint/sequential settings (ext_weights, rev_seq_joint, rev_seq_nurse) |
                   block 4: MSLS on the large instance and seeding without polishing (rev2_msls_large,
                   rev2_msls_loadpt, rev_seedonly, rev_msls_eval) | block 5: rev_select, comparisons, rosters,
                   service levels, decomposition check, precision, tables and reports.
  --phase review4: the supervisor review of 2026-12-16 (RUN_REVIEW4_ON_WS3.md), a bundle after each block:
                   block 1: rev4_check, rev4_runs (SO-HGASA-SP runs 11-30 on the seven large days), rev4_select,
                   rev4_compare (best of 10 against best of 30 on the comparison replications), rev4_rosters,
                   rev4_report | block 2: revision_check, rev_seq_joint, rev_seq_nurse (nurse shares 0.5-0.9 on both
                   instances), rev_select, rev_seq_compare, rev_seq_rosters, rev_report.
  bundle       zip results + logs into results_bundle_<host>_<time>.zip in the repository root

Finished optimization runs are skipped, so after an interruption simply start the same command again.
Logs: Phase1_rerun/results/logs/<time>_<stage>.log and Phase1_rerun/results/logs/run_all.log.
"""
import argparse
import datetime
import os
import socket
import subprocess
import sys
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RESULTS = os.path.join(HERE, "results")
LOGS = os.path.join(RESULTS, "logs")
PY = sys.executable
PHASE1 = ["check", "validate", "benchmark", "main", "sensitivity", "summarize"]
PHASE2 = ["ssp_check", "ssp", "ssp_sensitivity", "ssp_scaling", "ssp_summarize"]
# Enhanced algorithms (load-based seeding + polishing in SO-HGASA; staff elimination in rostering HGASA).
# The weekly plans of the enhanced SO-HGASA become the Phase-2 demand, so Phase 2 is re-run on them.
IMPROVE = ["check", "benchmark_enh", "main_enh", "summarize_enh", "ssp_check", "ssp", "ssp_enh",
           "ssp_scaling", "ssp_scaling_enh", "ssp_sensitivity", "ssp_summarize"]
# Exact benchmark: physician-only SO-HGASA on the seven medium days (both variants), then complete
# enumeration of all feasible physician-only plans for the 3 Wang problems and the 7 medium days.
ENUMERATE = ["check", "po_medium", "po_medium_enh", "enumerate"]
# Extension experiments (extensions.py, enumerate_joint.py), ordered by priority. A result bundle is written after
# each block, so the results of the first blocks can be collected while the later blocks still run.
#   block 1: optimized full-time-only staffing (SO-HGASA and exact), sequential planning, comparison, rosters
#   block 2: load sensitivity at fixed rooms and part-time menu
#   block 3: cost-weight and triage-time sensitivity
#   block 4: exact full-time-only optima of the load variants, re-ranking of the older enumeration cases,
#            exact optimum of the joint problem with part-time shifts on the medium days
EXT_REPORT = ["ext_compare", "ext_rosters", "ext_report", "bundle"]
EXTEND = (["ext_check", "ext_ftonly", "ext_seq_po", "ext_seq_select", "ext_seq_nurse", "ext_ftonly_enum"] + EXT_REPORT
          + ["ext_load"] + EXT_REPORT
          + ["ext_weights"] + EXT_REPORT
          + ["ext_load_enum", "enumerate", "ext_joint_enum"] + EXT_REPORT)
# Review experiments (review_experiments.py): A = multi-start local search with the budget of SO-HGASA, against the
# exact optima; B = joint versus sequential planning with costlier or busier nurses.
REVIEW = (["rev_check", "rev_msls", "rev_msls_eval", "rev_report", "bundle"]
          + ["rev_seq_joint", "rev_seq_nurse", "rev_seq_compare", "rev_seq_rosters", "rev_report", "bundle"]
          + ["rev_msls_random", "rev_msls_eval", "rev_report", "bundle"])
REVIEW2 = (["rev2_check", "rev2_msls_large", "rev2_compare", "rev_report", "bundle"]
           + ["rev2_msls_loadpt", "rev2_compare", "rev_report", "bundle"])
REVIEW3 = ["rev3_check", "rev3_phi", "rev_msls_eval", "rev_report", "bundle"]
# Revision of 2026-12 (fix.md): part-time start 17:00 instead of 20:00 on the large instance, final plans chosen on
# common replications, repeating-week rosters, and the new experiments. Five blocks, a bundle after each.
REVISION = (["revision_check", "rev_archive", "rev_timing", "rev_summarize", "ssp_check", "ssp", "ssp_enh", "ssp_scaling",
             "ssp_scaling_enh", "ssp_sensitivity", "rev_roster_variants", "ssp_summarize", "bundle"]
            + ["ext_seq_po", "ext_seq_select", "ext_seq_nurse", "ext_hospital", "ext_load", "bundle"]
            + ["ext_weights", "rev_seq_joint", "rev_seq_nurse", "bundle"]
            + ["rev2_msls_large", "rev2_msls_loadpt", "rev_seedonly", "rev_msls_eval", "bundle"]
            + ["rev_select", "ext_compare", "rev_seq_compare", "rev2_compare", "ext_rosters", "rev_seq_rosters",
               "rev_service", "rev_decomposition", "rev_precision", "rev_tables", "ext_report", "rev_report",
               "bundle"])
# Supervisor review of 2026-12-16 (review4.py, RUN_REVIEW4_ON_WS3.md). Block 1: runs 11-30 of SO-HGASA-SP on the large
# days and the best-of-30 comparison. Block 2: nurse shares 0.5-0.9 on both instances (joint and sequential plans).
REVIEW4 = (["rev4_check", "rev4_runs", "rev4_select", "rev4_compare", "rev4_rosters", "rev4_report", "bundle"]
           + ["revision_check", "rev_seq_joint", "rev_seq_nurse", "rev_select", "rev_seq_compare", "rev_seq_rosters",
              "rev_report", "bundle"])
REV4_STAGES = {"rev4_check": "check", "rev4_runs": "runs", "rev4_select": "select", "rev4_compare": "compare",
               "rev4_rosters": "rosters", "rev4_report": "report"}
REVISION_STAGES = {"revision_check": "check", "rev_archive": "archive", "rev_select": "select", "rev_timing": "timing",
                   "rev_service": "service", "rev_decomposition": "decomposition", "rev_precision": "precision",
                   "rev_tables": "tables"}
STAGES = list(dict.fromkeys(PHASE1 + PHASE2 + IMPROVE + ENUMERATE + EXTEND + REVIEW + REVIEW2 + REVIEW3
                            + REVISION + REVIEW4)) + ["bundle"]
ENH1 = ["--set", "seed_fraction=0.2", "--set", "polish=1", "--tag", "enhanced"]
ENH2 = ["--set", "eliminate=1", "--tag", "enhanced"]
GATING = {"check", "validate", "ssp_check", "ext_check", "rev_check", "rev2_check", "rev3_check", "rev_archive",
          "revision_check", "rev4_check"}
REV_STAGES = {"rev_check": "check", "rev_msls": "msls", "rev_msls_random": "msls_random", "rev_msls_eval": "msls_eval",
              "rev_seq_joint": "seq_joint", "rev_seq_nurse": "seq_nurse", "rev_seq_compare": "seq_compare",
              "rev_seq_rosters": "seq_rosters", "rev_report": "report", "rev_seedonly": "seedonly"}
REV2_STAGES = {"rev2_check": ("check", "large_pt,loadpt"), "rev2_msls_large": ("msls", "large_pt"),
               "rev2_msls_loadpt": ("msls", "loadpt"), "rev2_compare": ("msls_compare", "large_pt,loadpt"),
               "rev3_check": ("check", "po,joint"), "rev3_phi": ("phi", "po,joint")}
EXT_STAGES = {"ext_check": "check", "ext_ftonly": "ftonly", "ext_seq_po": "seq_po", "ext_seq_select": "seq_select",
              "ext_seq_nurse": "seq_nurse", "ext_load": "load", "ext_weights": "weights", "ext_compare": "compare",
              "ext_rosters": "rosters", "ext_report": "report", "ext_hospital": "hospital"}
EXT_ENUM = {"ext_ftonly_enum": "ftonly", "ext_load_enum": "ftonly_load", "ext_joint_enum": "joint"}
SCALING = "large_x2,large_x4,large_x8"


def default_workers():
    n = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else (os.cpu_count() or 2)
    return max(1, n - 1)


def stage_commands(stage, a):
    r = os.path.join("Phase1_rerun", "run_phase1.py")
    w = ["--workers", str(a.workers)]
    if stage in REV4_STAGES:
        cmd = [PY, os.path.join("Phase1_rerun", "review4.py"), REV4_STAGES[stage]] + w
        return [cmd + (["--smoke"] if a.ext_smoke else [])]
    if stage in REVISION_STAGES:
        cmd = [PY, os.path.join("Phase1_rerun", "revision.py"), REVISION_STAGES[stage]] + w
        return [cmd + (["--smoke"] if a.ext_smoke else [])]
    if stage == "rev_seedonly":
        cmd = [PY, os.path.join("Phase1_rerun", "review_experiments.py"), "seedonly", "--cases", "po,joint"] + w
        return [cmd + ["--runs", str(a.runs)] + (["--smoke"] if a.ext_smoke else [])]
    if stage == "rev_summarize":
        return [[PY, os.path.join("Phase1_rerun", "summarize.py"), "--to-manuscript", "--plan-tag", "enhanced"] + w,
                [PY, os.path.join("Manuscript", "figures", "make_figures.py")]]
    if stage == "rev_roster_variants":
        return [[PY, os.path.join("Phase2", "roster_variants.py"), "--overwrite"] + w]
    if stage in REV2_STAGES:
        name, cases = REV2_STAGES[stage]
        cmd = [PY, os.path.join("Phase1_rerun", "review_experiments.py"), name, "--cases", cases] + w + ["--runs", str(a.runs)]
        return [cmd + (["--smoke"] if a.ext_smoke else [])]
    if stage in REV_STAGES:
        cmd = [PY, os.path.join("Phase1_rerun", "review_experiments.py"), REV_STAGES[stage]] + w + ["--runs", str(a.runs)]
        return [cmd + (["--smoke"] if a.ext_smoke else [])]
    if stage in EXT_STAGES:
        cmd = [PY, os.path.join("Phase1_rerun", "extensions.py"), EXT_STAGES[stage]] + w + ["--runs", str(a.runs)]
        return [cmd + (["--smoke"] if a.ext_smoke else [])]
    if stage in EXT_ENUM:
        cmd = [PY, os.path.join("Phase1_rerun", "enumerate_joint.py"), "--cases", EXT_ENUM[stage]] + w
        if a.ext_smoke:   # one small case with few replications
            cmd = cmd[:3] + ["ftonly_medium_0"] + w + ["--root", os.path.join("Phase1_rerun", "results", "extensions_smoke"),
                                                       "--reps", "5", "--final-reps", "20", "--top", "3"]
            return [cmd] if stage == "ext_ftonly_enum" else []
        return [cmd]
    if stage == "enumerate" and a.ext_smoke:
        return []
    if stage == "check":
        return [[PY, os.path.join("Phase1_rerun", "tests", "test_ed_model.py")]]
    if stage == "validate":
        return [[PY, os.path.join("Phase1_rerun", "validate_wang.py"), "--reps", "600", "--caps", "3.5",
                 "--scale-mode", "--label", "_calibrated"]]
    if stage == "benchmark":
        return [[PY, r, "--mode", "physician_only", "--instance", "wang_base,wang_high,wang_problem2",
                 "--days", "0", "--runs", str(a.runs)] + w]
    if stage == "benchmark_enh":
        return [[PY, r, "--mode", "physician_only", "--instance", "wang_base,wang_high,wang_problem2",
                 "--days", "0", "--runs", str(a.runs)] + ENH1 + w]
    if stage == "main_enh":
        return [[PY, r, "--instance", "medium,large", "--days", "0-6", "--runs", str(a.runs)] + ENH1 + w]
    if stage == "summarize_enh":
        return [[PY, os.path.join("Phase1_rerun", "summarize.py"), "--to-manuscript", "--plan-tag", "enhanced"],
                [PY, os.path.join("Phase1_rerun", "evaluate_plans.py"), "--from-results", "--all-days",
                 "--plan-tag", "enhanced", "--label", "results_alldays_enhanced"],
                [PY, os.path.join("Manuscript", "figures", "make_figures.py")]]
    if stage == "po_medium":
        return [[PY, r, "--mode", "physician_only", "--instance", "medium", "--days", "0-6", "--runs", str(a.runs)] + w]
    if stage == "po_medium_enh":
        return [[PY, r, "--mode", "physician_only", "--instance", "medium", "--days", "0-6", "--runs", str(a.runs)]
                + ENH1 + w]
    if stage == "enumerate":
        return [[PY, os.path.join("Phase1_rerun", "enumerate_plans.py"), "--cases", "all"] + w]
    if stage == "main":
        return [[PY, r, "--instance", "medium,large", "--days", "0-6", "--runs", str(a.runs)] + w]
    if stage == "sensitivity":
        return [[PY, r, "--sensitivity", "--instance", "medium", "--days", "0", "--runs", str(a.sens_runs)] + w]
    p2 = os.path.join("Phase2", "run_phase2.py")
    if stage == "ssp_check":
        return [[PY, os.path.join("Phase2", "tests", "test_ssp.py")]]
    if stage == "ssp":
        return [[PY, p2, "--instance", "medium,large", "--exact", "--hgasa", "--runs", str(a.runs),
                 "--time-limit", str(a.time_limit)] + w]
    if stage == "ssp_enh":
        return [[PY, p2, "--instance", "medium,large", "--hgasa", "--runs", str(a.runs)] + ENH2 + w]
    if stage == "ssp_scaling_enh":
        return [[PY, p2, "--instance", SCALING, "--hgasa", "--runs", str(a.runs)] + ENH2 + w]
    if stage == "ssp_sensitivity":
        return [[PY, p2, "--instance", "medium", "--sensitivity", "--runs", str(a.sens_runs)] + w]
    if stage == "ssp_scaling":
        return [[PY, p2, "--instance", SCALING, "--exact", "--hgasa", "--runs", str(a.runs),
                 "--time-limit", str(a.time_limit)] + w]
    if stage == "ssp_summarize":
        return [[PY, os.path.join("Phase2", "summarize_phase2.py"), "--to-manuscript"],
                [PY, os.path.join("Manuscript", "figures", "make_figures.py")]]
    if stage == "summarize":
        return [[PY, os.path.join("Phase1_rerun", "summarize.py"), "--to-manuscript"],
                [PY, os.path.join("Phase1_rerun", "evaluate_plans.py"), "--wang"],
                [PY, os.path.join("Phase1_rerun", "evaluate_plans.py"), "--from-results"],
                [PY, os.path.join("Manuscript", "figures", "make_figures.py")]]
    return []


def bundle(stamp):
    host = socket.gethostname()
    path = os.path.join(ROOT, f"results_bundle_{host}_{stamp}.zip")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for folder in (RESULTS, os.path.join(ROOT, "Phase2", "results"), os.path.join(ROOT, "Manuscript", "figures")):
            for dirpath, _, files in os.walk(folder):
                if "legacy_model" in dirpath or "_archive" in dirpath:
                    continue
                for f in files:
                    full = os.path.join(dirpath, f)
                    z.write(full, os.path.relpath(full, ROOT))
        for f in os.listdir(ROOT):
            if f.startswith("machine_info_") and f.endswith(".txt"):
                z.write(os.path.join(ROOT, f), f)
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workers", type=int, default=default_workers())
    ap.add_argument("--stages", default=None, help="comma-separated subset of: " + ", ".join(STAGES))
    ap.add_argument("--phase", choices=["1", "2", "all", "improve", "enumerate", "extend", "review", "review2", "review3",
                                       "revision", "review4"], default="all",
                    help="run the stages of one phase (plus bundle); ignored when --stages is given")
    ap.add_argument("--ext-smoke", action="store_true",
                    help="extension and review stages with tiny settings (results in results/extensions_smoke "
                         "or results/review_smoke), for testing")
    ap.add_argument("--time-limit", type=float, default=3600.0,
                    help="seconds per exact Phase-2 model and staff category")
    ap.add_argument("--runs", type=int, default=10, help="runs per day and instance (main, benchmark)")
    ap.add_argument("--sens-runs", type=int, default=10, help="runs per sensitivity setting")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.phase == "revision" and a.ext_smoke:
        sys.exit("the revision phase has no smoke mode (its standard stages would use the real results); "
                 "use --dry-run, and the tests: python Phase1_rerun/tests/test_revision.py")
    if a.stages is None:
        seq = {"1": PHASE1, "2": PHASE2, "all": PHASE1 + PHASE2, "improve": IMPROVE, "enumerate": ENUMERATE,
               "extend": EXTEND, "review": REVIEW, "review2": REVIEW2, "review3": REVIEW3,
               "revision": REVISION, "review4": REVIEW4}[a.phase]
        a.stages = ",".join(seq + ([] if seq[-1] == "bundle" else ["bundle"]))
    stages = [s.strip() for s in a.stages.split(",") if s.strip()]
    unknown = [s for s in stages if s not in STAGES]
    if unknown:
        sys.exit(f"unknown stage(s) {unknown}; choose from {STAGES}")

    os.makedirs(LOGS, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    env = dict(os.environ, PYTHONUNBUFFERED="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", PYTHONIOENCODING="utf-8")
    master = open(os.path.join(LOGS, "run_all.log"), "a", encoding="utf-8")

    def say(msg):
        line = f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
        print(line, flush=True)
        master.write(line + "\n")
        master.flush()

    say(f"run_all start: host={socket.gethostname()} python={sys.version.split()[0]} workers={a.workers} "
        f"stages={stages} runs={a.runs} sens_runs={a.sens_runs}")
    status = {}
    for stage in stages:
        if stage == "bundle":
            if a.dry_run:
                say("bundle: would write results_bundle_<host>_<time>.zip")
                continue
            path = bundle(stamp)
            say(f"bundle written: {path} ({os.path.getsize(path) / 2 ** 20:.1f} MB)")
            status[stage] = 0
            continue
        t0 = time.time()
        codes = []
        for cmd in stage_commands(stage, a):
            say(f"{stage}: {' '.join(cmd)}")
            if a.dry_run:
                continue
            log_path = os.path.join(LOGS, f"{stamp}_{stage}.log")
            with open(log_path, "a", encoding="utf-8") as log:
                log.write(f"$ {' '.join(cmd)}\n")
                proc = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                        text=True, encoding="utf-8", errors="replace")
                for line in proc.stdout:
                    if "Warning" in line and "timestamp" not in line:
                        log.write(line)
                        continue
                    sys.stdout.write(line)
                    sys.stdout.flush()
                    log.write(line)
                    log.flush()
                codes.append(proc.wait())
        status[stage] = max(codes) if codes else 0
        say(f"{stage}: exit code {status[stage]}, {(time.time() - t0) / 3600:.2f} h")
        if status[stage] != 0 and stage in GATING and not a.dry_run:
            say(f"stopping: stage '{stage}' failed; see {LOGS}")
            break
    say("run_all end: " + ", ".join(f"{k}={'ok' if v == 0 else 'FAILED'}" for k, v in status.items()))
    master.close()
    sys.exit(0 if all(v == 0 for v in status.values()) else 1)


if __name__ == "__main__":
    main()
