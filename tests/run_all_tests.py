"""Comprehensive 8-Test Verification Suite & Dual-Run Reproducibility Logger (Task 5 - De 08).

Executes:
1. Full pipeline 2 consecutive times on identical input data -> `outputs/run_logs.json`.
2. Independent stdlib-only KPI verifier (`tests/verify_kpi_independent.py`, AST-checked for 0 `skills/` imports).
3. All 8 mandatory tests with concrete record-level and synthetic edge-case evidence:
   - Test 1: Chuẩn hóa (Normalization: whitespace, uppercase, thousand commas, strict calendar dates)
   - Test 2: Bản lặp (Deduplication of equivalent keys & full-group quarantine + halt flag on conflicts)
   - Test 3: Cách ly (Quarantine of invalid keys/FKs/numbers/domains without standard_price imputation + reconciliation)
   - Test 4: Ngoại lai hợp lệ (IQR outlier flagging without deletion + retaining COMPLETED/CANCELLED/RETURNED)
   - Test 5: Nối bảng không tăng dòng/doanh thu (Catalog uniqueness, pre-aggregated events, NA score, no resurrection)
   - Test 6: Công thức KPI + chia 0 (Exact Decimal ROUND_HALF_UP 10.5->11, zero-denominator -> NA + explanation, 0.00 diff)
   - Test 7: Nạp lại `replay_batch.csv` 2 lần liên tiếp (Idempotent stateful replay + 2026-01 NA targets/events)
   - Test 8: Thiếu cột bắt buộc báo lỗi tường minh và bảo toàn nguyên vẹn `outputs/` hợp lệ trước đó + Read-Only check
4. Exports `outputs/test_report.json` and `outputs/test_report.md`.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from run_pipeline import run_pipeline_twice_and_log
from skills import resolve_data_dir
from skills.data_prep import (
    CLEAN_FIELDNAMES,
    DuplicateKeyConflictError,
    MissingRequiredColumnsError,
    compute_transaction_financials,
    ingest_replay_batch_on_state,
    normalize_raw_record,
    parse_strict_date,
    round_half_up_vnd,
    run_data_prep,
)
from skills.kpi_engine import compute_kpi_pack_for_records, run_kpi_engine


def _sha256_bytes(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_csv_dict_by_id(path: Path) -> dict[str, dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return {r["record_id"]: r for r in csv.DictReader(f)}


def _load_csv_list(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def test_01_normalization(output_dir: Path) -> dict[str, Any]:
    """Test 1: Chuẩn hóa (trim, uppercase, bỏ dấu phẩy hàng nghìn, ngày hợp lệ YYYY-MM-DD / DD/MM/YYYY)."""
    clean_by_id = _load_csv_dict_by_id(output_dir / "clean.csv")
    quarantine_rows = _load_csv_list(output_dir / "quarantine.csv")
    quarantine_by_id = {r["record_id"]: r for r in quarantine_rows}
    q_report = json.loads((output_dir / "quality_report.json").read_text(encoding="utf-8"))

    # Concrete historical records verified from raw source_A / source_B:
    # D08-000007 had campus_id=" u002 " -> "U002"
    r007 = clean_by_id["D08-000007"]
    assert r007["campus_id"] == "U002", f"Expected U002, got {r007['campus_id']}"

    # D08-000008 had status="completed" -> "COMPLETED"
    r008 = clean_by_id["D08-000008"]
    assert r008["status"] == "COMPLETED", f"Expected COMPLETED, got {r008['status']}"

    # D08-000009 had unit_price="4,588,500" -> "4588500"
    r009 = clean_by_id["D08-000009"]
    assert r009["unit_price"] == "4588500", f"Expected 4588500, got {r009['unit_price']}"

    # D08-000006 had record_date="09/09/2025" -> "2025-09-09"
    r006 = clean_by_id["D08-000006"]
    assert r006["record_date"] == "2025-09-09", f"Expected 2025-09-09, got {r006['record_date']}"

    # D08-000004 had invalid calendar date "2025-02-30" -> quarantined with INVALID_RECORD_DATE
    q004 = quarantine_by_id["D08-000004"]
    assert "INVALID_RECORD_DATE" in q004["reason"], f"Expected INVALID_RECORD_DATE, got {q004['reason']}"
    assert "D08-000004" not in clean_by_id

    # Additional synthetic calendar & format edge checks
    assert parse_strict_date("2025-02-29") == (None, None)  # 2025 is not leap year
    assert parse_strict_date("31/04/2025") == (None, None)  # April has 30 days
    assert parse_strict_date("2025/05/01") == (None, None)  # Unsupported YYYY/MM/DD format
    assert parse_strict_date("15/08/2025") == ("2025-08-15", "DD/MM/YYYY")

    synth_norm = normalize_raw_record(
        {
            "record_id": " d08-test01 ",
            "record_date": "05/11/2025",
            "campus_id": " u001 ",
            "course_id": " p001 ",
            "learner_id": " c00001 ",
            "channel": " partner ",
            "quantity": " 2 ",
            "unit_price": " 3,542,000 ",
            "unit_cost": " 1,800,000 ",
            "discount_rate": " 0.10 ",
            "status": " completed ",
            "attendance_pct": " 85 ",
            "source_file": "synthetic.csv",
            "source_row": 1,
        }
    )
    assert synth_norm["record_id"] == "D08-TEST01"
    assert synth_norm["record_date"] == "2025-11-05"
    assert synth_norm["unit_price"] == "3542000"
    assert synth_norm["channel"] == "PARTNER"
    assert synth_norm["status"] == "COMPLETED"

    return {
        "test_id": "TEST_01_NORMALIZATION",
        "title": "Chuẩn hóa mã, chữ hoa, dấu phẩy hàng nghìn và ngày lịch hợp lệ",
        "passed": True,
        "evidence": {
            "production_normalization_counts": q_report["normalization_summary"],
            "verified_records": {
                "D08-000007_trim_upper_campus": r007["campus_id"],
                "D08-000008_upper_status": r008["status"],
                "D08-000009_comma_stripped_price": r009["unit_price"],
                "D08-000006_dmy_to_iso_date": r006["record_date"],
                "D08-000004_feb30_quarantined_reason": q004["reason"],
            },
            "calendar_edge_cases_rejected": ["2025-02-30", "2025-02-29", "31/04/2025", "2025/05/01"],
        },
    }


def test_02_deduplication_and_conflict_halt(data_dir: Path, output_dir: Path) -> dict[str, Any]:
    """Test 2: Khử trùng tương đương (giữ 1, lưu duplicates.csv) & Trùng khóa khác nội dung (cách ly cả nhóm + dừng)."""
    duplicates = _load_csv_list(output_dir / "duplicates.csv")
    clean_by_id = _load_csv_dict_by_id(output_dir / "clean.csv")

    assert len(duplicates) == 480, f"Expected 480 historical duplicates, got {len(duplicates)}"
    sample_dup = duplicates[0]
    assert sample_dup["record_id"] in clean_by_id or sample_dup["record_id"].startswith("D08-")
    assert sample_dup["reason"] == "DUPLICATE_EQUIVALENT_RECORD_ID"
    assert sample_dup["source_file"] != "" and int(sample_dup["source_row"]) >= 1

    # Synthetic Conflict Test: Two rows sharing record_id='D08-CONF01' with DIFFERENT unit_price/quantity,
    # plus two rows sharing record_id='D08-EQV01' with equivalent content formatted differently.
    with tempfile.TemporaryDirectory() as tmp_str:
        tmp_path = Path(tmp_str)
        batch_csv = tmp_path / "conflict_test.csv"
        out_conflict = tmp_path / "out_conflict"
        rows = [
            {
                "record_id": "d08-eqv01",
                "record_date": "09/09/2025",
                "campus_id": " u001 ",
                "course_id": "P001",
                "learner_id": "C00001",
                "channel": "direct",
                "quantity": "2",
                "unit_price": "2,714,000",
                "unit_cost": "1357000",
                "discount_rate": "0.050",
                "status": "completed",
                "attendance_pct": "80",
            },
            {
                "record_id": "D08-EQV01",
                "record_date": "2025-09-09",
                "campus_id": "U001",
                "course_id": "P001",
                "learner_id": "C00001",
                "channel": "DIRECT",
                "quantity": "2",
                "unit_price": "2714000",
                "unit_cost": "1357000",
                "discount_rate": "0.05",
                "status": "COMPLETED",
                "attendance_pct": "80",
            },
            {
                "record_id": "D08-CONF01",
                "record_date": "2025-10-10",
                "campus_id": "U002",
                "course_id": "P002",
                "learner_id": "C00002",
                "channel": "WEBSITE",
                "quantity": "1",
                "unit_price": "3128000",
                "unit_cost": "1500000",
                "discount_rate": "0",
                "status": "COMPLETED",
                "attendance_pct": "75",
            },
            {
                "record_id": "D08-CONF01",
                "record_date": "2025-10-10",
                "campus_id": "U002",
                "course_id": "P002",
                "learner_id": "C00002",
                "channel": "WEBSITE",
                "quantity": "3",  # Conflicting business quantity!
                "unit_price": "3128000",
                "unit_cost": "1500000",
                "discount_rate": "0",
                "status": "COMPLETED",
                "attendance_pct": "75",
            },
        ]
        with batch_csv.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

        conflict_raised = False
        captured_prep: dict[str, Any] = {}
        try:
            run_data_prep(
                data_dir=data_dir,
                output_dir=out_conflict,
                source_files=[(batch_csv, "conflict_test.csv")],
                raise_on_conflict=True,
                write_quarantine_on_conflict=True,
            )
        except DuplicateKeyConflictError as exc:
            conflict_raised = True
            captured_prep = exc.prep_result

        assert conflict_raised, "Expected DuplicateKeyConflictError when conflicting record_id is present!"
        assert captured_prep["conflict_halt_required"] is True
        assert captured_prep["conflicting_record_ids"] == ["D08-CONF01"]
        # Verify BOTH rows of D08-CONF01 were quarantined and 0 kept in clean_rows
        clean_ids_in_test = [r["record_id"] for r in captured_prep["clean_rows"]]
        quar_ids_in_test = [r["record_id"] for r in captured_prep["quarantine_rows"]]
        dup_ids_in_test = [r["record_id"] for r in captured_prep["duplicate_rows"]]
        assert clean_ids_in_test == ["D08-EQV01"]
        assert dup_ids_in_test == ["D08-EQV01"]
        assert quar_ids_in_test == ["D08-CONF01", "D08-CONF01"]

    return {
        "test_id": "TEST_02_DEDUPLICATION_AND_CONFLICT",
        "title": "Khử trùng tương đương và cách ly toàn bộ nhóm mã xung đột kèm cờ dừng",
        "passed": True,
        "evidence": {
            "historical_equivalent_duplicates_count": len(duplicates),
            "sample_historical_duplicate": {
                "record_id": sample_dup["record_id"],
                "source_file": sample_dup["source_file"],
                "source_row": sample_dup["source_row"],
                "kept_source_file": sample_dup["kept_source_file"],
                "kept_source_row": sample_dup["kept_source_row"],
                "reason": sample_dup["reason"],
            },
            "synthetic_conflict_verification": {
                "equivalent_pair_kept_in_clean": clean_ids_in_test,
                "equivalent_pair_excess_in_duplicates": dup_ids_in_test,
                "conflicting_group_all_quarantined": quar_ids_in_test,
                "conflict_halt_flag_raised": conflict_raised,
            },
        },
    }


def test_03_quarantine_and_reconciliation(data_dir: Path, output_dir: Path) -> dict[str, Any]:
    """Test 3: Cách ly dòng lỗi (không tự bù standard_price), gom nhiều lý do đếm 1 lần & đối soát tổng dòng."""
    q_report = json.loads((output_dir / "quality_report.json").read_text(encoding="utf-8"))
    quarantine_rows = _load_csv_list(output_dir / "quarantine.csv")
    clean_by_id = _load_csv_dict_by_id(output_dir / "clean.csv")
    quar_by_id = {r["record_id"]: r for r in quarantine_rows}

    rec = q_report["reconciliation"]
    assert rec["raw_rows"] == 48480
    assert rec["clean_rows"] == 45120
    assert rec["quarantine_rows"] == 2880
    assert rec["duplicate_rows"] == 480
    assert rec["raw_rows"] == rec["clean_rows"] + rec["quarantine_rows"] + rec["duplicate_rows"]

    # Verify D08-000003 (unit_price='not_available', course_id='P022') was quarantined, NOT imputed from items.standard_price!
    assert "D08-000003" in quar_by_id and "D08-000003" not in clean_by_id
    assert "INVALID_UNIT_PRICE_NUMBER" in quar_by_id["D08-000003"]["reason"]

    # Synthetic multi-error row check: 1 row violating 5 rules simultaneously -> counted ONCE in quarantine_rows!
    with tempfile.TemporaryDirectory() as tmp_str:
        tmp_path = Path(tmp_str)
        multi_csv = tmp_path / "multi_err.csv"
        out_multi = tmp_path / "out_multi"
        multi_rows = [
            {
                "record_id": "D08-MULTI01",
                "record_date": "2025-02-30",  # 1. Invalid date
                "campus_id": "U999",  # 2. Invalid FK campus
                "course_id": "P999",  # 3. Invalid FK course
                "learner_id": "C99999",  # 4. Invalid FK learner
                "channel": "TIKTOK",  # 5. Invalid channel
                "quantity": "-2.5",  # 6. Non-integer / non-positive
                "unit_price": "-100",  # 7. Negative price
                "unit_cost": "-50",  # 8. Negative cost
                "discount_rate": "1.5",  # 9. Out-of-range discount
                "status": "PENDING",  # 10. Invalid status
                "attendance_pct": "120",  # 11. Out-of-range attendance
            }
        ]
        with multi_csv.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(multi_rows[0].keys()))
            writer.writeheader()
            writer.writerows(multi_rows)

        res_multi = run_data_prep(
            data_dir=data_dir,
            output_dir=out_multi,
            source_files=[(multi_csv, "multi_err.csv")],
        )
        assert res_multi["quality_report"]["reconciliation"]["raw_rows"] == 1
        assert res_multi["quality_report"]["reconciliation"]["quarantine_rows"] == 1
        assert res_multi["quality_report"]["reconciliation"]["clean_rows"] == 0
        combined_reason = res_multi["quarantine_rows"][0]["reason"]
        reasons_list = combined_reason.split("; ")
        assert len(reasons_list) == 11, f"Expected 11 reasons combined on 1 row, got {reasons_list}"

    return {
        "test_id": "TEST_03_QUARANTINE_AND_RECONCILIATION",
        "title": "Cách ly dòng lỗi không tự điền giá chuẩn, gom nhiều lý do đếm 1 lần và đối soát dòng",
        "passed": True,
        "evidence": {
            "production_reconciliation": rec,
            "production_quarantine_by_reason": q_report["quarantine_breakdown"]["by_reason_code"],
            "no_standard_price_imputation_verified_on": {
                "record_id": "D08-000003",
                "raw_unit_price": "not_available",
                "quarantined_reason": quar_by_id["D08-000003"]["reason"],
            },
            "multi_reason_single_row_verified": {
                "raw_rows": 1,
                "quarantine_rows_counted_once": 1,
                "reasons_captured_count": len(reasons_list),
                "combined_reason": combined_reason,
            },
        },
    }


def test_04_valid_outliers_and_statuses(output_dir: Path) -> dict[str, Any]:
    """Test 4: Đánh dấu ngoại lai hợp lệ bằng IQR nhưng không xóa; giữ đủ COMPLETED, CANCELLED, RETURNED."""
    clean_rows = _load_csv_list(output_dir / "clean.csv")
    clean_by_id = {r["record_id"]: r for r in clean_rows}
    q_report = json.loads((output_dir / "quality_report.json").read_text(encoding="utf-8"))
    eda_summary = json.loads((output_dir / "eda_summary.json").read_text(encoding="utf-8"))

    # Largest valid outlier D08-047932 (quantity=210, r=721,505,400 VND) must be kept in clean.csv & flagged
    top_outlier = clean_by_id["D08-047932"]
    assert top_outlier["quantity"] == "210"
    assert top_outlier["revenue"] == "721505400"
    assert top_outlier["is_outlier"].lower() == "true"
    assert "OUTLIER_QUANTITY_IQR" in top_outlier["outlier_flags"]
    assert "OUTLIER_REVENUE_IQR" in top_outlier["outlier_flags"]

    status_counts = q_report["clean_status_distribution"]
    assert status_counts == {"CANCELLED": 3127, "COMPLETED": 39754, "RETURNED": 2239}
    assert sum(status_counts.values()) == 45120
    assert len(eda_summary["top_10_valid_outliers"]) == 10

    return {
        "test_id": "TEST_04_VALID_OUTLIERS_RETENTION",
        "title": "Đánh dấu ngoại lai hợp lệ bằng IQR không tự xóa và bảo toàn đủ 3 trạng thái",
        "passed": True,
        "evidence": {
            "outlier_iqr_summary": q_report["outlier_iqr_summary"],
            "largest_valid_outlier_retained": {
                "record_id": top_outlier["record_id"],
                "quantity": top_outlier["quantity"],
                "revenue_vnd": top_outlier["revenue"],
                "outlier_flags": top_outlier["outlier_flags"],
            },
            "clean_status_distribution": status_counts,
            "top_3_outliers": eda_summary["top_10_valid_outliers"][:3],
        },
    }


def test_05_join_integrity_and_events(output_dir: Path) -> dict[str, Any]:
    """Test 5: Kiểm tra khóa danh mục duy nhất, gộp events trước khi nối, không có sự kiện -> NA, không kéo dòng cách ly."""
    q_report = json.loads((output_dir / "quality_report.json").read_text(encoding="utf-8"))
    kpi_summary = json.loads((output_dir / "kpi_summary.json").read_text(encoding="utf-8"))
    clean_rows = _load_csv_list(output_dir / "clean.csv")
    clean_ids = {r["record_id"] for r in clean_rows}
    quar_ids = {r["record_id"] for r in _load_csv_list(output_dir / "quarantine.csv")}

    join_info = q_report["join_integrity_checks"]
    assert join_info["rows_before_join"] == join_info["rows_after_join"] == 45120
    assert join_info["revenue_before_join_vnd"] == join_info["revenue_after_join_vnd"] == "465720850973"
    assert q_report["catalog_uniqueness_checks"]["all_catalog_keys_unique"] is True

    # Verify records with event_count == 0 NEVER have event_score_mean == '0' (must be empty string / NA)
    zero_event_rows = [r for r in clean_rows if int(r["event_count"]) == 0]
    assert len(zero_event_rows) == 11412
    assert all(r["event_score_mean"] == "" for r in zero_event_rows), "Found non-empty event_score_mean when event_count=0!"

    # Verify D08-000001 (which has events in events.csv but invalid FK course_id='UNKNOWN') is quarantined, NOT in clean.csv!
    assert "D08-000001" in quar_ids and "D08-000001" not in clean_ids

    # Verify target pre-join aggregation did NOT multiply targets
    pre_agg = kpi_summary["pre_join_aggregation_integrity"]
    assert pre_agg["target_not_multiplied"] is True
    assert pre_agg["raw_targets_sum_vnd"] == pre_agg["joined_targets_sum_vnd"] == "482961788443"

    return {
        "test_id": "TEST_05_JOIN_INTEGRITY_AND_EVENTS",
        "title": "Nối danh mục nhiều-một, tổng hợp events trước khi nối và không nhân bản dòng/doanh thu/chỉ tiêu",
        "passed": True,
        "evidence": {
            "catalog_uniqueness": q_report["catalog_uniqueness_checks"],
            "join_integrity": join_info,
            "sample_no_event_clean_record": {
                "record_id": zero_event_rows[0]["record_id"],
                "event_count": int(zero_event_rows[0]["event_count"]),
                "event_score_mean": "NA (empty in CSV)",
            },
            "quarantined_record_with_event_blocked": "D08-000001",
            "target_join_integrity": pre_agg,
        },
    }


def test_06_kpi_formulas_and_zero_division(output_dir: Path) -> dict[str, Any]:
    """Test 6: Công thức KPI Decimal(ROUND_HALF_UP), mẫu số = 0 trả về NA kèm giải thích, và đối soát độc lập sai số = 0.00."""
    # 1. Exact half-way rounding check: 10.5 -> 11 (unlike bankers' rounding round(10.5) -> 10)
    assert round_half_up_vnd(Decimal("10.5")) == Decimal("11")
    r_half, c_half, g_half, _ = compute_transaction_financials(
        status="COMPLETED",
        quantity=Decimal("1"),
        unit_price=Decimal("21"),
        unit_cost=Decimal("5"),
        discount_rate=Decimal("0.5"),  # 1 * 21 * 0.5 = 10.5 -> 11
    )
    assert r_half == Decimal("11") and c_half == Decimal("5") and g_half == Decimal("6")

    # 2. CANCELLED & RETURNED must record r=0, c=0, g=0
    for st in ("CANCELLED", "RETURNED"):
        rz, cz, gz, gmz = compute_transaction_financials(
            status=st,
            quantity=Decimal("5"),
            unit_price=Decimal("4000000"),
            unit_cost=Decimal("2000000"),
            discount_rate=Decimal("0.1"),
        )
        assert rz == Decimal("0") and cz == Decimal("0") and gz == Decimal("0") and gmz == "NA"

    # 3. Zero-denominator slice (only CANCELLED/RETURNED rows and target=0) -> all ratio KPIs return 'NA' + explanation
    zero_slice_records = [
        {
            "status": "CANCELLED",
            "quantity": "2",
            "unit_price": "3000000",
            "unit_cost": "1500000",
            "discount_rate": "0.05",
            "attendance_pct": "50",
        }
    ]
    zero_kpi = compute_kpi_pack_for_records(
        zero_slice_records,
        target_sum=Decimal("0"),
        target_missing=False,
    )
    assert zero_kpi["total_revenue"] == "0"
    assert zero_kpi["gross_margin"] == "NA"
    assert zero_kpi["avg_completed_value"] == "NA"
    assert zero_kpi["mean_attendance_pct"] == "NA"
    assert zero_kpi["target_achievement_rate"] == "NA"
    assert zero_kpi["kpi_explanation"] != "OK" and "NA" in zero_kpi["kpi_explanation"]

    # 4. AST check + subprocess execution of `tests/verify_kpi_independent.py` proving ZERO `skills/` imports & 0.00 error
    verifier_path = ROOT / "tests" / "verify_kpi_independent.py"
    tree = ast.parse(verifier_path.read_text(encoding="utf-8"))
    imported_modules: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported_modules.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported_modules.append(node.module)
    assert all(not m.startswith("skills") for m in imported_modules), (
        f"verify_kpi_independent.py imported skills: {imported_modules}"
    )

    proc = subprocess.run(
        [sys.executable, str(verifier_path)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    indep_report = json.loads(proc.stdout)
    assert indep_report["all_errors_zero"] is True
    assert indep_report["kpis_compared_count"] >= 4

    return {
        "test_id": "TEST_06_KPI_FORMULAS_AND_ZERO_DIVISION",
        "title": "Công thức KPI Decimal(ROUND_HALF_UP), xử lý mẫu số = 0 và đối soát độc lập sai số = 0.00",
        "passed": True,
        "evidence": {
            "half_up_rounding_10_5_to_11": str(r_half),
            "zero_denominator_output": zero_kpi,
            "independent_verifier_imports": sorted(set(imported_modules)),
            "independent_kpi_verification": indep_report,
        },
    }


def test_07_idempotent_replay_batch(data_dir: Path, output_dir: Path) -> dict[str, Any]:
    """Test 7: Nạp lại `replay_batch.csv` 2 lần liên tiếp trên bản sao trạng thái chứng minh idempotent & 01/2026 NA."""
    replay_csv = data_dir / "replay_batch.csv"

    with tempfile.TemporaryDirectory() as tmp_str:
        state_copy = Path(tmp_str) / "state_copy"
        state_copy.mkdir(parents=True, exist_ok=True)
        for fname in ("clean.csv", "duplicates.csv", "quarantine.csv"):
            shutil.copy2(output_dir / fname, state_copy / fname)

        # Replay Run #1 on copied state
        r1 = ingest_replay_batch_on_state(state_dir=state_copy, batch_csv_path=replay_csv, data_dir=data_dir)
        kpi_r1 = run_kpi_engine(data_dir=data_dir, output_dir=state_copy, clean_csv_path=state_copy / "clean.csv")
        clean_r1 = _load_csv_list(state_copy / "clean.csv")
        keys_r1 = [row["record_id"] for row in clean_r1]

        # Replay Run #2 consecutively on the SAME copied state
        r2 = ingest_replay_batch_on_state(state_dir=state_copy, batch_csv_path=replay_csv, data_dir=data_dir)
        kpi_r2 = run_kpi_engine(data_dir=data_dir, output_dir=state_copy, clean_csv_path=state_copy / "clean.csv")
        clean_r2 = _load_csv_list(state_copy / "clean.csv")
        keys_r2 = [row["record_id"] for row in clean_r2]

        # Assertions for Replay Run #1
        assert r1["batch_rows_read"] == 1050
        assert r1["new_clean_added"] == 1000
        assert r1["new_duplicates_added"] == 50
        assert r1["total_clean_rows"] == 46120

        # Assertions for Replay Run #2 (Idempotency!)
        assert r2["batch_rows_read"] == 1050
        assert r2["new_clean_added"] == 0
        assert r2["new_duplicates_added"] == 1050
        assert r2["total_clean_rows"] == 46120
        assert keys_r1 == keys_r2, "Valid key set changed between Replay Run 1 and Replay Run 2!"
        assert r1["total_revenue_vnd"] == r2["total_revenue_vnd"], "Total revenue changed on 2nd replay!"

        # Assertions for 2026-01 missing targets & events
        jan_2026_kpi_r1 = kpi_r1["monthly_summary"]["2026-01"]
        jan_2026_kpi_r2 = kpi_r2["monthly_summary"]["2026-01"]
        assert jan_2026_kpi_r1 == jan_2026_kpi_r2
        assert jan_2026_kpi_r2["revenue_target"] == "NA"
        assert jan_2026_kpi_r2["target_achievement_rate"] == "NA"
        assert jan_2026_kpi_r2["target_achievement_pct"] == "NA"
        assert "không tự gán 0" in jan_2026_kpi_r2["kpi_explanation"]

        jan_2026_clean_rows = [r for r in clean_r2 if r["month"] == "2026-01"]
        assert len(jan_2026_clean_rows) == 1000
        assert all(int(r["event_count"]) == 0 and r["event_score_mean"] == "" for r in jan_2026_clean_rows)

    return {
        "test_id": "TEST_07_IDEMPOTENT_REPLAY_BATCH",
        "title": "Nạp lặp replay_batch.csv 2 lần liên tiếp chứng minh idempotent và xử lý tháng 01/2026 chưa có chỉ tiêu/events",
        "passed": True,
        "evidence": {
            "replay_run_1": r1,
            "replay_run_2": r2,
            "idempotent_keys_equal": keys_r1 == keys_r2,
            "idempotent_revenue_equal": r1["total_revenue_vnd"] == r2["total_revenue_vnd"],
            "jan_2026_kpi_summary": jan_2026_kpi_r2,
            "jan_2026_events_na_verified_count": len(jan_2026_clean_rows),
        },
    }


def test_08_missing_required_columns_and_readonly_protection(
    data_dir: Path,
    output_dir: Path,
) -> dict[str, Any]:
    """Test 8: Thiếu cột bắt buộc báo lỗi tường minh, bảo toàn nguyên vẹn `outputs/` cũ & kiểm tra Read-Only dữ liệu gốc."""
    with tempfile.TemporaryDirectory() as tmp_str:
        tmp_root = Path(tmp_str)
        protected_outputs = tmp_root / "outputs_protected"
        protected_outputs.mkdir(parents=True, exist_ok=True)

        files_to_protect = ("clean.csv", "duplicates.csv", "quarantine.csv", "quality_report.json", "kpi_summary.json")
        before_hashes: dict[str, str] = {}
        for fname in files_to_protect:
            shutil.copy2(output_dir / fname, protected_outputs / fname)
            before_hashes[fname] = _sha256_bytes(protected_outputs / fname)

        # Create broken CSV missing 2 mandatory columns: `discount_rate` and `attendance_pct`
        broken_csv = tmp_root / "broken_source.csv"
        broken_cols = [c for c in CLEAN_FIELDNAMES if c in (
            "record_id", "record_date", "campus_id", "course_id", "learner_id",
            "channel", "quantity", "unit_price", "unit_cost", "status",
        )]
        with broken_csv.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=broken_cols)
            writer.writeheader()
            writer.writerow({c: "TEST" for c in broken_cols})

        caught_error_msg = ""
        caught_missing_cols: list[str] = []
        try:
            run_data_prep(
                data_dir=data_dir,
                output_dir=protected_outputs,
                source_files=[(broken_csv, "broken_source.csv")],
            )
        except MissingRequiredColumnsError as exc:
            caught_error_msg = str(exc)
            caught_missing_cols = exc.missing_columns

        assert caught_missing_cols == ["discount_rate", "attendance_pct"]
        assert "SCHEMA_ERROR" in caught_error_msg

        after_hashes = {fname: _sha256_bytes(protected_outputs / fname) for fname in files_to_protect}
        assert before_hashes == after_hashes, "Prior valid outputs were overwritten when mandatory columns were missing!"

    # Verify read-only input folder matches manifest.json SHA-256 byte-for-byte
    manifest = json.loads((data_dir / "manifest.json").read_text(encoding="utf-8"))
    manifest_verified = True
    checked_files = 0
    for entry in manifest:
        fpath = data_dir / entry["file"]
        actual_sha = _sha256_bytes(fpath)
        actual_bytes = fpath.stat().st_size
        if actual_sha != entry["sha256"] or actual_bytes != entry["bytes"]:
            manifest_verified = False
        checked_files += 1
    assert manifest_verified is True and checked_files == len(manifest)

    return {
        "test_id": "TEST_08_MISSING_COLUMNS_AND_OUTPUT_PROTECTION",
        "title": "Thiếu cột bắt buộc dừng báo lỗi tường minh, bảo toàn kết quả cũ và giữ nguyên dữ liệu gốc Read-Only",
        "passed": True,
        "evidence": {
            "missing_columns_detected": caught_missing_cols,
            "error_message": caught_error_msg,
            "protected_outputs_sha256_unchanged": before_hashes == after_hashes,
            "protected_files_checked": list(files_to_protect),
            "source_manifest_readonly_sha256_verified": manifest_verified,
            "manifest_files_checked": checked_files,
        },
    }


def _render_markdown_report(report: dict[str, Any]) -> str:
    lines: list[str] = [
        "# BÁO CÁO KIỂM THỬ TẤT ĐỊNH HỆ THỐNG PHÂN TÍCH ĐỀ 08 – TRUNG TÂM HỌC MỞ",
        "",
        f"- **Thời điểm chạy (UTC):** `{report['executed_at_utc']}`",
        f"- **Tổng số bài kiểm thử bắt buộc:** `{report['total_tests']}`",
        f"- **Số bài đạt (PASS):** `{report['passed_tests']}/{report['total_tests']}` (`{report['pass_rate_pct']}%`)",
        f"- **Tính tái lập 2 lần chạy liên tiếp:** `{'PASS' if report['dual_pipeline_run_summary']['deterministic_reproducibility_verified'] else 'FAIL'}` "
        f"(Run 1: `{report['dual_pipeline_run_summary']['run_1_duration_sec']}s`, Run 2: `{report['dual_pipeline_run_summary']['run_2_duration_sec']}s`)",
        "",
        "## Tổng hợp Trạng thái 8 Bài Kiểm Thử Bắt Buộc",
        "",
        "| STT | Mã kiểm thử | Nội dung kiểm thử | Kết quả |",
        "|---:|---|---|---|",
    ]
    for idx, t in enumerate(report["tests"], start=1):
        badge = "PASS" if t["passed"] else "FAIL"
        lines.append(f"| {idx} | `{t['test_id']}` | {t['title']} | **{badge}** |")

    lines.append("")
    lines.append("## Bằng Chứng Chi Tiết Từng Bài Kiểm Thử")
    lines.append("")
    for idx, t in enumerate(report["tests"], start=1):
        lines.append(f"### {idx}. {t['title']} (`{t['test_id']}`)")
        lines.append("")
        lines.append("```json")
        lines.append(json.dumps(t["evidence"], ensure_ascii=False, indent=2))
        lines.append("```")
        lines.append("")

    return "\n".join(lines)


def run_all_tests() -> dict[str, Any]:
    """Execute 2 consecutive full pipeline runs + all 8 mandatory verification tests."""
    data_dir = resolve_data_dir()
    output_dir = (ROOT / "outputs").resolve()

    # Step A: Run entire pipeline 2 consecutive times and write `outputs/run_logs.json`
    run_logs = run_pipeline_twice_and_log(data_dir=data_dir, output_dir=output_dir)
    assert run_logs["deterministic_reproducibility_verified"] is True

    # Step B: Execute all 8 mandatory tests
    tests_results = [
        test_01_normalization(output_dir=output_dir),
        test_02_deduplication_and_conflict_halt(data_dir=data_dir, output_dir=output_dir),
        test_03_quarantine_and_reconciliation(data_dir=data_dir, output_dir=output_dir),
        test_04_valid_outliers_and_statuses(output_dir=output_dir),
        test_05_join_integrity_and_events(output_dir=output_dir),
        test_06_kpi_formulas_and_zero_division(output_dir=output_dir),
        test_07_idempotent_replay_batch(data_dir=data_dir, output_dir=output_dir),
        test_08_missing_required_columns_and_readonly_protection(data_dir=data_dir, output_dir=output_dir),
    ]

    passed_cnt = sum(1 for t in tests_results if t["passed"])
    total_cnt = len(tests_results)

    report: dict[str, Any] = {
        "dataset": "De_08 - Trung tam dao tao Hoc Mo",
        "executed_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_tests": total_cnt,
        "passed_tests": passed_cnt,
        "failed_tests": total_cnt - passed_cnt,
        "pass_rate_pct": round(passed_cnt / total_cnt * 100.0, 2),
        "all_passed": passed_cnt == total_cnt,
        "dual_pipeline_run_summary": {
            "deterministic_reproducibility_verified": run_logs["deterministic_reproducibility_verified"],
            "all_deterministic_files_byte_identical": run_logs["all_deterministic_files_byte_identical"],
            "run_1_duration_sec": run_logs["runs"][0]["total_duration_sec"],
            "run_2_duration_sec": run_logs["runs"][1]["total_duration_sec"],
        },
        "tests": tests_results,
    }

    (output_dir / "test_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (output_dir / "test_report.md").write_text(
        _render_markdown_report(report),
        encoding="utf-8",
    )
    return report


if __name__ == "__main__":
    final_rep = run_all_tests()
    print(
        json.dumps(
            {
                "all_passed": final_rep["all_passed"],
                "passed_tests": f"{final_rep['passed_tests']}/{final_rep['total_tests']}",
                "dual_pipeline_run_summary": final_rep["dual_pipeline_run_summary"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    if not final_rep["all_passed"]:
        raise SystemExit(1)
