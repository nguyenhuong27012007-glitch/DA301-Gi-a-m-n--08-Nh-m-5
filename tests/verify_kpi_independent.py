"""Independent KPI Verification using ONLY Python Standard Library (`csv`, `decimal`, `json`, etc.).

CRITICAL REQUIREMENT: Does NOT import anything from `skills/`.
Independently cleans raw CSVs (`source_A.csv`, `source_B.csv`) from `Du_lieu/De_08`,
computes all 6 KPIs from scratch using `decimal.Decimal(ROUND_HALF_UP)`,
and verifies exact 0.00 discrepancy against `outputs/kpi_summary.json`.
"""

from __future__ import annotations

import csv
import json
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, localcontext
from pathlib import Path
from typing import Any


def _find_data_dir(project_root: Path) -> Path:
    for rel in (Path("Du_lieu") / "De_08", Path("DA301-Giữa môn-De_08-FILE DỮ LIỆU")):
        cand = project_root / rel
        if cand.exists() and (cand / "schema_mapping.json").exists():
            return cand
    raise FileNotFoundError("Không tìm thấy thư mục dữ liệu gốc De_08.")


def _parse_date_stdlib(s: str) -> str | None:
    t = (s or "").strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", t):
        try:
            return datetime.strptime(t, "%Y-%m-%d").strftime("%Y-%m-%d")
        except ValueError:
            return None
    if re.fullmatch(r"\d{2}/\d{2}/\d{4}", t):
        try:
            return datetime.strptime(t, "%d/%m/%Y").strftime("%Y-%m-%d")
        except ValueError:
            return None
    return None


def _parse_dec_stdlib(s: str) -> Decimal | None:
    t = (s or "").strip().replace(",", "")
    if not t:
        return None
    try:
        d = Decimal(t)
        return d if d.is_finite() else None
    except InvalidOperation:
        return None


def verify_kpis_independently(
    data_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    """Independently compute 6 KPIs from raw CSVs using stdlib only and compare with kpi_summary.json."""
    project_root = Path(__file__).resolve().parent.parent
    resolved_data = data_dir.resolve() if data_dir else _find_data_dir(project_root)
    resolved_out = output_dir.resolve() if output_dir else (project_root / "outputs").resolve()

    mapping = json.loads((resolved_data / "schema_mapping.json").read_text(encoding="utf-8"))

    with (resolved_data / "units.csv").open("r", encoding="utf-8-sig", newline="") as f:
        valid_units = {r["campus_id"].strip().upper() for r in csv.DictReader(f)}
    with (resolved_data / "items.csv").open("r", encoding="utf-8-sig", newline="") as f:
        valid_items = {r["course_id"].strip().upper() for r in csv.DictReader(f)}
    with (resolved_data / "parties.csv").open("r", encoding="utf-8-sig", newline="") as f:
        valid_parties = {r["learner_id"].strip().upper() for r in csv.DictReader(f)}

    target_total = Decimal("0")
    with (resolved_data / "targets.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            target_total += Decimal(r["revenue_target"].strip().replace(",", ""))

    seen_ids: set[str] = set()
    sum_revenue = Decimal("0")
    sum_cost = Decimal("0")
    sum_gross_profit = Decimal("0")
    completed_count = 0
    clean_count = 0
    sum_attendance_completed = Decimal("0")

    for fname in ("source_A.csv", "source_B.csv"):
        col_map = mapping[fname]
        with (resolved_data / fname).open("r", encoding="utf-8-sig", newline="") as f:
            for raw in csv.DictReader(f):
                row = {col_map.get(k.strip(), k.strip()): (v or "") for k, v in raw.items() if k is not None}
                rid = row["record_id"].strip().upper()
                if not rid or rid in seen_ids:
                    if rid:
                        continue
                if rid:
                    seen_ids.add(rid)

                dt = _parse_date_stdlib(row["record_date"])
                cid = row["campus_id"].strip().upper()
                coid = row["course_id"].strip().upper()
                lid = row["learner_id"].strip().upper()
                ch = row["channel"].strip().upper()
                st = row["status"].strip().upper()
                q = _parse_dec_stdlib(row["quantity"])
                up = _parse_dec_stdlib(row["unit_price"])
                uc = _parse_dec_stdlib(row["unit_cost"])
                dr = _parse_dec_stdlib(row["discount_rate"])
                ap = _parse_dec_stdlib(row["attendance_pct"])

                if (
                    not rid
                    or dt is None
                    or cid not in valid_units
                    or coid not in valid_items
                    or lid not in valid_parties
                    or ch not in {"DIRECT", "WEBSITE", "PARTNER"}
                    or st not in {"COMPLETED", "CANCELLED", "RETURNED"}
                    or q is None
                    or q <= 0
                    or q != q.to_integral_value()
                    or up is None
                    or up < 0
                    or uc is None
                    or uc < 0
                    or dr is None
                    or not (Decimal("0") <= dr <= Decimal("1"))
                    or ap is None
                    or not (Decimal("0") <= ap <= Decimal("100"))
                ):
                    continue

                clean_count += 1
                if st == "COMPLETED":
                    r_val = (q * up * (Decimal("1") - dr)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
                    c_val = (q * uc).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
                    g_val = r_val - c_val
                    sum_revenue += r_val
                    sum_cost += c_val
                    sum_gross_profit += g_val
                    completed_count += 1
                    sum_attendance_completed += ap

    with localcontext() as ctx:
        ctx.prec = 50
        gross_margin = (sum_gross_profit / sum_revenue).quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)
        avg_completed_val = (sum_revenue / Decimal(completed_count)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        target_ach_rate = (sum_revenue / target_total).quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)
        mean_att_pct = (sum_attendance_completed / Decimal(completed_count)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

    main_summary = json.loads((resolved_out / "kpi_summary.json").read_text(encoding="utf-8"))["overall_kpis"]

    comparisons = [
        ("total_revenue", Decimal(str(sum_revenue)), Decimal(str(main_summary["total_revenue"]))),
        ("total_gross_profit", Decimal(str(sum_gross_profit)), Decimal(str(main_summary["total_gross_profit"]))),
        ("gross_margin", gross_margin, Decimal(str(main_summary["gross_margin"]))),
        ("avg_completed_value", avg_completed_val, Decimal(str(main_summary["avg_completed_value"]))),
        ("target_achievement_rate", target_ach_rate, Decimal(str(main_summary["target_achievement_rate"]))),
        ("mean_attendance_pct", mean_att_pct, Decimal(str(main_summary["mean_attendance_pct"]))),
    ]

    kpi_checks: list[dict[str, Any]] = []
    all_zero_diff = True
    for name, indep_val, main_val in comparisons:
        diff = abs(indep_val - main_val)
        is_exact = diff == Decimal("0")
        if not is_exact:
            all_zero_diff = False
        kpi_checks.append(
            {
                "kpi": name,
                "independent_value": format(indep_val, "f"),
                "pipeline_value": format(main_val, "f"),
                "abs_error": format(diff.quantize(Decimal("0.00"), rounding=ROUND_HALF_UP) if diff == 0 else diff, "f"),
                "exact_match": is_exact,
            }
        )

    return {
        "pure_stdlib_only": True,
        "skills_imported": False,
        "independent_clean_rows": clean_count,
        "independent_completed_rows": completed_count,
        "kpis_compared_count": len(kpi_checks),
        "all_errors_zero": all_zero_diff,
        "comparisons": kpi_checks,
    }


if __name__ == "__main__":
    report = verify_kpis_independently()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not report["all_errors_zero"]:
        raise SystemExit(1)
