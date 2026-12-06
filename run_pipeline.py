"""Master Deterministic Pipeline Orchestrator for DA301 - De 08 (Trung tam dao tao Hoc Mo).

Executes Skill 1 -> Skill 2 -> Skill 3 -> Skill 4 sequentially and logs execution timings.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from skills import resolve_data_dir
from skills.data_prep import run_data_prep
from skills.diagnostic import run_diagnostic
from skills.eda_analysis import run_eda_analysis
from skills.kpi_engine import run_kpi_engine


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def execute_single_pipeline_run(
    run_number: int = 1,
    data_dir: str | Path | None = None,
    output_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Execute one complete deterministic pipeline pass and return timing + checksum metadata."""
    resolved_data_dir = resolve_data_dir(data_dir)
    resolved_output_dir = Path(output_dir).resolve() if output_dir else (ROOT / "outputs").resolve()

    started_utc = datetime.now(timezone.utc).isoformat()
    t0_total = time.perf_counter()
    step_timings: dict[str, float] = {}

    t0 = time.perf_counter()
    prep_res = run_data_prep(data_dir=resolved_data_dir, output_dir=resolved_output_dir)
    step_timings["skill_1_data_prep_sec"] = round(time.perf_counter() - t0, 4)

    t0 = time.perf_counter()
    eda_res = run_eda_analysis(data_dir=resolved_data_dir, output_dir=resolved_output_dir)
    step_timings["skill_2_eda_analysis_sec"] = round(time.perf_counter() - t0, 4)

    t0 = time.perf_counter()
    kpi_res = run_kpi_engine(data_dir=resolved_data_dir, output_dir=resolved_output_dir)
    step_timings["skill_3_kpi_engine_sec"] = round(time.perf_counter() - t0, 4)

    t0 = time.perf_counter()
    diag_res = run_diagnostic(data_dir=resolved_data_dir, output_dir=resolved_output_dir)
    step_timings["skill_4_diagnostic_sec"] = round(time.perf_counter() - t0, 4)

    total_sec = round(time.perf_counter() - t0_total, 4)
    finished_utc = datetime.now(timezone.utc).isoformat()

    tracked_files = (
        "clean.csv",
        "duplicates.csv",
        "quarantine.csv",
        "quality_report.json",
        "eda_summary.json",
        "top10_outliers.csv",
        "kpi_summary.json",
        "kpi_monthly_campus.csv",
        "diagnostic_report.json",
    )
    output_hashes = {
        fname: _sha256_file(resolved_output_dir / fname)
        for fname in tracked_files
        if (resolved_output_dir / fname).exists()
    }

    return {
        "run_number": run_number,
        "started_at_utc": started_utc,
        "finished_at_utc": finished_utc,
        "total_duration_sec": total_sec,
        "step_timings_sec": step_timings,
        "key_metrics_snapshot": {
            "raw_rows": prep_res["quality_report"]["reconciliation"]["raw_rows"],
            "clean_rows": prep_res["quality_report"]["reconciliation"]["clean_rows"],
            "quarantine_rows": prep_res["quality_report"]["reconciliation"]["quarantine_rows"],
            "duplicate_rows": prep_res["quality_report"]["reconciliation"]["duplicate_rows"],
            "completed_count": kpi_res["overall_kpis"]["completed_count"],
            "total_revenue_vnd": kpi_res["overall_kpis"]["total_revenue"],
            "total_gross_profit_vnd": kpi_res["overall_kpis"]["total_gross_profit"],
            "target_achievement_pct": kpi_res["overall_kpis"]["target_achievement_pct"],
            "mean_attendance_pct": kpi_res["overall_kpis"]["mean_attendance_pct"],
            "q3_to_q4_delta_revenue_vnd": diag_res["q3_vs_q4_overview"]["variance_summary"]["delta_revenue_vnd"],
            "charts_count": len(eda_res["charts_generated"]),
        },
        "deterministic_output_sha256": output_hashes,
    }


def run_pipeline_twice_and_log(
    data_dir: str | Path | None = None,
    output_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Run the full pipeline 2 consecutive times on identical input data and export `outputs/run_logs.json`."""
    resolved_output_dir = Path(output_dir).resolve() if output_dir else (ROOT / "outputs").resolve()
    run1 = execute_single_pipeline_run(run_number=1, data_dir=data_dir, output_dir=resolved_output_dir)
    run2 = execute_single_pipeline_run(run_number=2, data_dir=data_dir, output_dir=resolved_output_dir)

    identical_hashes = run1["deterministic_output_sha256"] == run2["deterministic_output_sha256"]
    identical_metrics = run1["key_metrics_snapshot"] == run2["key_metrics_snapshot"]

    payload = {
        "dataset": "De_08 - Trung tam dao tao Hoc Mo",
        "consecutive_runs_count": 2,
        "deterministic_reproducibility_verified": identical_hashes and identical_metrics,
        "all_deterministic_files_byte_identical": identical_hashes,
        "runs": [run1, run2],
    }
    (resolved_output_dir / "run_logs.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return payload


if __name__ == "__main__":
    logs = run_pipeline_twice_and_log()
    print(
        json.dumps(
            {
                "deterministic_reproducibility_verified": logs["deterministic_reproducibility_verified"],
                "run_1_sec": logs["runs"][0]["total_duration_sec"],
                "run_2_sec": logs["runs"][1]["total_duration_sec"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
