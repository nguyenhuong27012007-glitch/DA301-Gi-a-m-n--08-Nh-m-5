"""Skill 3: Deterministic KPI Engine with Pre-Join Aggregation & Zero-Denominator Safety (De 08).

Computes all 5 mandatory general KPIs + 1 domain-specific KPI (`MEAN(attendance_pct)` on COMPLETED)
using exact `decimal.Decimal` (`ROUND_HALF_UP`).
Aggregates transaction KPIs by `(month, campus_id)` BEFORE joining `targets.csv` and `context.csv`
to strictly prevent target multiplication.
"""

from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP, localcontext
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from skills import PROJECT_ROOT, resolve_data_dir
from skills.data_prep import compute_transaction_financials, format_decimal_clean

MONTHLY_CAMPUS_FIELDNAMES: tuple[str, ...] = (
    "month",
    "campus_id",
    "unit_name",
    "region",
    "total_records",
    "completed_count",
    "cancelled_count",
    "returned_count",
    "total_revenue",
    "total_cost",
    "total_gross_profit",
    "gross_margin",
    "gross_margin_pct",
    "avg_completed_value",
    "mean_attendance_pct",
    "revenue_target",
    "target_achievement_rate",
    "target_achievement_pct",
    "promo_index",
    "operating_days",
    "kpi_explanation",
)


def safe_decimal_ratio(
    numerator: Decimal,
    denominator: Decimal | None,
    places: str = "0.000001",
    zero_reason: str = "ZERO_DENOMINATOR",
    missing_reason: str = "MISSING_DENOMINATOR",
) -> tuple[str, str | None]:
    """Compute exact rounded Decimal ratio or return ('NA', reason) when denominator is missing or 0."""
    if denominator is None:
        return "NA", missing_reason
    if denominator == Decimal("0"):
        return "NA", zero_reason
    with localcontext() as ctx:
        ctx.prec = 50
        val = (numerator / denominator).quantize(Decimal(places), rounding=ROUND_HALF_UP)
    return format(val, "f"), None


def compute_kpi_pack_for_records(
    records: list[dict[str, Any]],
    target_sum: Decimal | None = None,
    target_missing: bool = False,
) -> dict[str, Any]:
    """Compute the 5 general KPIs + domain KPI (`MEAN(attendance_pct)` on COMPLETED) on any slice."""
    total_records = len(records)
    completed_count = 0
    cancelled_count = 0
    returned_count = 0

    sum_r = Decimal("0")
    sum_c = Decimal("0")
    sum_g = Decimal("0")
    sum_att_completed = Decimal("0")
    att_completed_n = 0

    for row in records:
        st = row["status"].strip().upper()
        q = Decimal(str(row["quantity"]).strip())
        up = Decimal(str(row["unit_price"]).strip())
        uc = Decimal(str(row["unit_cost"]).strip())
        dr = Decimal(str(row["discount_rate"]).strip())

        r_val, c_val, g_val, _ = compute_transaction_financials(st, q, up, uc, dr)
        sum_r += r_val
        sum_c += c_val
        sum_g += g_val

        if st == "COMPLETED":
            completed_count += 1
            ap_raw = str(row.get("attendance_pct", "")).strip()
            if ap_raw != "":
                sum_att_completed += Decimal(ap_raw)
                att_completed_n += 1
        elif st == "CANCELLED":
            cancelled_count += 1
        elif st == "RETURNED":
            returned_count += 1

    explanations: list[str] = []

    gm_ratio, gm_err = safe_decimal_ratio(
        sum_g,
        sum_r,
        places="0.000001",
        zero_reason="Biên lợi nhuận = NA vì tổng doanh thu SUM(r) = 0.",
    )
    if gm_err:
        explanations.append(gm_err)
        gm_pct = "NA"
    else:
        gm_pct = format(
            (Decimal(gm_ratio) * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
            "f",
        )

    aov_val, aov_err = safe_decimal_ratio(
        sum_r,
        Decimal(completed_count),
        places="0.01",
        zero_reason="Giá trị giao dịch hoàn tất TB = NA vì COUNT(COMPLETED) = 0.",
    )
    if aov_err:
        explanations.append(aov_err)

    mean_att, att_err = safe_decimal_ratio(
        sum_att_completed,
        Decimal(att_completed_n),
        places="0.01",
        zero_reason="Tỷ lệ tham gia bình quân = NA vì không có giao dịch COMPLETED hợp lệ.",
    )
    if att_err:
        explanations.append(att_err)

    if target_missing or target_sum is None:
        tgt_str = "NA"
        ach_ratio = "NA"
        ach_pct = "NA"
        explanations.append(
            "Tỷ lệ hoàn thành chỉ tiêu = NA vì kỳ/đơn vị chưa được giao chỉ tiêu (không tự gán 0 hay coi là không đạt)."
        )
    else:
        tgt_str = str(target_sum)
        ach_ratio, ach_err = safe_decimal_ratio(
            sum_r,
            target_sum,
            places="0.000001",
            zero_reason="Tỷ lệ hoàn thành chỉ tiêu = NA vì tổng chỉ tiêu SUM(revenue_target) = 0.",
        )
        if ach_err:
            explanations.append(ach_err)
            ach_pct = "NA"
        else:
            ach_pct = format(
                (Decimal(ach_ratio) * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
                "f",
            )

    return {
        "total_records": total_records,
        "completed_count": completed_count,
        "cancelled_count": cancelled_count,
        "returned_count": returned_count,
        "total_revenue": str(sum_r),
        "total_cost": str(sum_c),
        "total_gross_profit": str(sum_g),
        "gross_margin": gm_ratio,
        "gross_margin_pct": gm_pct,
        "avg_completed_value": aov_val,
        "mean_attendance_pct": mean_att,
        "revenue_target": tgt_str,
        "target_achievement_rate": ach_ratio,
        "target_achievement_pct": ach_pct,
        "kpi_explanation": " | ".join(explanations) if explanations else "OK",
    }


def load_targets_and_context(data_dir: Path) -> tuple[dict[tuple[str, str], Decimal], dict[tuple[str, str], dict[str, str]], dict[str, dict[str, str]]]:
    """Load targets.csv, context.csv, and units.csv verifying uniqueness of (month, campus_id)."""
    units_meta: dict[str, dict[str, str]] = {}
    with (data_dir / "units.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            cid = row["campus_id"].strip().upper()
            units_meta[cid] = {
                "unit_name": row["unit_name"].strip(),
                "region": row["region"].strip().upper(),
            }

    targets_map: dict[tuple[str, str], Decimal] = {}
    with (data_dir / "targets.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            key = (row["month"].strip(), row["campus_id"].strip().upper())
            if key in targets_map:
                raise ValueError(f"Trùng khóa ghép (month, campus_id) trong targets.csv: {key}")
            targets_map[key] = Decimal(row["revenue_target"].strip().replace(",", ""))

    context_map: dict[tuple[str, str], dict[str, str]] = {}
    with (data_dir / "context.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            key = (row["month"].strip(), row["campus_id"].strip().upper())
            if key in context_map:
                raise ValueError(f"Trùng khóa ghép (month, campus_id) trong context.csv: {key}")
            context_map[key] = {
                "promo_index": format_decimal_clean(Decimal(row["promo_index"].strip())),
                "operating_days": format_decimal_clean(Decimal(row["operating_days"].strip())),
            }

    return targets_map, context_map, units_meta


def run_kpi_engine(
    data_dir: str | Path | None = None,
    output_dir: str | Path | None = None,
    clean_csv_path: str | Path | None = None,
) -> dict[str, Any]:
    """Execute Skill 3: Pre-aggregate by (month, campus_id), join targets/context safely, export JSON & CSV."""
    resolved_data_dir = resolve_data_dir(data_dir)
    resolved_output_dir = Path(output_dir).resolve() if output_dir else (PROJECT_ROOT / "outputs").resolve()
    resolved_clean_path = (
        Path(clean_csv_path).resolve() if clean_csv_path else (resolved_output_dir / "clean.csv")
    )

    if not resolved_clean_path.exists():
        raise FileNotFoundError(f"Không tìm thấy '{resolved_clean_path}'. Hãy chạy Skill 1 trước.")

    with resolved_clean_path.open("r", encoding="utf-8-sig", newline="") as f:
        clean_rows = list(csv.DictReader(f))

    targets_map, context_map, units_meta = load_targets_and_context(resolved_data_dir)

    # Pre-join totals on transaction table
    tx_count_before = len(clean_rows)
    tx_rev_before = sum(
        (
            compute_transaction_financials(
                r["status"].strip().upper(),
                Decimal(r["quantity"].strip()),
                Decimal(r["unit_price"].strip()),
                Decimal(r["unit_cost"].strip()),
                Decimal(r["discount_rate"].strip()),
            )[0]
            for r in clean_rows
        ),
        Decimal("0"),
    )
    raw_targets_sum = sum(targets_map.values(), Decimal("0"))

    # Rule 7: Group transactions by (month, campus_id) BEFORE joining targets.csv and context.csv
    grouped_mc: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in clean_rows:
        m = (row.get("month") or row["record_date"][:7]).strip()
        cid = row["campus_id"].strip().upper()
        grouped_mc[(m, cid)].append(row)

    all_mc_keys = sorted(set(grouped_mc.keys()) | set(targets_map.keys()))

    monthly_campus_rows: list[dict[str, Any]] = []
    months_present = sorted({k[0] for k in all_mc_keys})
    months_without_targets: list[str] = []

    for m, cid in all_mc_keys:
        cell_records = grouped_mc.get((m, cid), [])
        has_target = (m, cid) in targets_map
        tgt_val = targets_map.get((m, cid))
        kpi_cell = compute_kpi_pack_for_records(
            cell_records,
            target_sum=tgt_val,
            target_missing=not has_target,
        )
        ctx = context_map.get((m, cid))
        u_meta = units_meta.get(cid, {"unit_name": "", "region": ""})

        monthly_campus_rows.append(
            {
                "month": m,
                "campus_id": cid,
                "unit_name": u_meta["unit_name"],
                "region": u_meta["region"],
                **kpi_cell,
                "promo_index": ctx["promo_index"] if ctx else "NA",
                "operating_days": ctx["operating_days"] if ctx else "NA",
            }
        )

    # Post-join integrity checks: verify NO row multiplication and NO target multiplication
    tx_count_after = sum(int(r["total_records"]) for r in monthly_campus_rows)
    tx_rev_after = sum((Decimal(r["total_revenue"]) for r in monthly_campus_rows), Decimal("0"))
    joined_targets_sum = sum(
        (Decimal(r["revenue_target"]) for r in monthly_campus_rows if r["revenue_target"] != "NA"),
        Decimal("0"),
    )

    if tx_count_before != tx_count_after or tx_rev_before != tx_rev_after:
        raise RuntimeError(
            f"Sai lệch tổng giao dịch/doanh thu sau gộp tháng-đơn vị: "
            f"rows {tx_count_before}->{tx_count_after}, rev {tx_rev_before}->{tx_rev_after}"
        )
    if joined_targets_sum != raw_targets_sum:
        raise RuntimeError(
            f"Sai lệch tổng chỉ tiêu sau nối (nhân bản chỉ tiêu!): "
            f"joined={joined_targets_sum} != raw_targets={raw_targets_sum}"
        )

    # Monthly rollup summary (useful for checking 2025-01..2025-12 and 2026-01 in replay tests)
    monthly_rollup: dict[str, Any] = {}
    for m in months_present:
        m_records = [r for r in clean_rows if (r.get("month") or r["record_date"][:7]).strip() == m]
        m_target_keys = [v for (tm, _), v in targets_map.items() if tm == m]
        if not m_target_keys:
            months_without_targets.append(m)
            monthly_rollup[m] = compute_kpi_pack_for_records(m_records, target_sum=None, target_missing=True)
        else:
            monthly_rollup[m] = compute_kpi_pack_for_records(
                m_records,
                target_sum=sum(m_target_keys, Decimal("0")),
                target_missing=False,
            )

    # Overall KPI calculation:
    # Note: If clean_rows contains un-targeted future months (e.g. 2026-01 in replay), overall target achievement
    # is reported both on full dataset (NA if partial targets) and strictly on targeted historical scope (2025).
    all_months_have_targets = len(months_without_targets) == 0 and len(targets_map) > 0
    overall_kpi = compute_kpi_pack_for_records(
        clean_rows,
        target_sum=raw_targets_sum if all_months_have_targets else None,
        target_missing=not all_months_have_targets,
    )

    # Domain reference breakdown by Category & Channel (per Section 5 line 66 DATA_DICTIONARY.md)
    by_category: dict[str, Any] = {}
    for cat in sorted({r["category"] for r in clean_rows}):
        sub = [r for r in clean_rows if r["category"] == cat]
        pack = compute_kpi_pack_for_records(sub, target_sum=None, target_missing=True)
        by_category[cat] = {
            "total_enrollments": pack["total_records"],
            "completed_enrollments": pack["completed_count"],
            "cancelled_enrollments": pack["cancelled_count"],
            "returned_enrollments": pack["returned_count"],
            "total_revenue_vnd": pack["total_revenue"],
            "total_gross_profit_vnd": pack["total_gross_profit"],
            "gross_margin_pct": pack["gross_margin_pct"],
            "avg_completed_value_vnd": pack["avg_completed_value"],
            "mean_attendance_pct": pack["mean_attendance_pct"],
        }

    by_channel: dict[str, Any] = {}
    for ch in ("DIRECT", "WEBSITE", "PARTNER"):
        sub = [r for r in clean_rows if r["channel"] == ch]
        if sub:
            pack = compute_kpi_pack_for_records(sub, target_sum=None, target_missing=True)
            by_channel[ch] = {
                "total_enrollments": pack["total_records"],
                "completed_enrollments": pack["completed_count"],
                "cancelled_enrollments": pack["cancelled_count"],
                "returned_enrollments": pack["returned_count"],
                "total_revenue_vnd": pack["total_revenue"],
                "total_gross_profit_vnd": pack["total_gross_profit"],
                "gross_margin_pct": pack["gross_margin_pct"],
                "avg_completed_value_vnd": pack["avg_completed_value"],
                "mean_attendance_pct": pack["mean_attendance_pct"],
            }

    resolved_output_dir.mkdir(parents=True, exist_ok=True)
    monthly_csv_path = resolved_output_dir / "kpi_monthly_campus.csv"
    with monthly_csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(MONTHLY_CAMPUS_FIELDNAMES))
        writer.writeheader()
        writer.writerows(monthly_campus_rows)

    kpi_summary: dict[str, Any] = {
        "dataset": "De_08 - Trung tam dao tao Hoc Mo",
        "rounding_policy": "decimal.Decimal with ROUND_HALF_UP",
        "overall_kpis": overall_kpi,
        "pre_join_aggregation_integrity": {
            "grain": "(month, campus_id)",
            "monthly_campus_rows": len(monthly_campus_rows),
            "transactions_before_join": tx_count_before,
            "transactions_after_join": tx_count_after,
            "revenue_before_join_vnd": str(tx_rev_before),
            "revenue_after_join_vnd": str(tx_rev_after),
            "raw_targets_sum_vnd": str(raw_targets_sum),
            "joined_targets_sum_vnd": str(joined_targets_sum),
            "target_not_multiplied": joined_targets_sum == raw_targets_sum,
            "months_without_targets": months_without_targets,
        },
        "zero_and_missing_denominator_rules": {
            "gross_margin": "SUM(g)/SUM(r); returns 'NA' with explanation if SUM(r) == 0",
            "avg_completed_value": "SUM(r)/COUNT(COMPLETED); returns 'NA' with explanation if COUNT(COMPLETED) == 0",
            "target_achievement_rate": "SUM(r)/SUM(revenue_target) at matched (month, campus_id) scope; returns 'NA' if target is missing or == 0",
            "mean_attendance_pct": "MEAN(attendance_pct) on COMPLETED; returns 'NA' if COUNT(COMPLETED) == 0",
        },
        "by_category_reference": by_category,
        "by_channel_reference": by_channel,
        "monthly_summary": monthly_rollup,
    }

    (resolved_output_dir / "kpi_summary.json").write_text(
        json.dumps(kpi_summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return kpi_summary


if __name__ == "__main__":
    summary = run_kpi_engine()
    print(json.dumps(summary["overall_kpis"], ensure_ascii=False, indent=2))
    print(json.dumps(summary["pre_join_aggregation_integrity"], ensure_ascii=False, indent=2))
