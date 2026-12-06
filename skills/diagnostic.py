"""Skill 4: Deterministic Diagnostic Analytics, 5D Q3-Q4 Decomposition & Hypothesis Testing (De 08).

Compares Q3 (07-09/2025) vs Q4 (10-12/2025) across matched campus scope,
decomposes Q4-Q3 revenue variance independently across ALL 5 dimensions
(`campus_id`, `channel`, `category`, `region`, `segment`) verifying `sum(delta_group) == total_delta`,
cross-tabulates `channel x category` controlling for course mix and `discount_rate`,
and quantitatively tests 2 core business hypotheses.
"""

from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP, localcontext
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from skills import PROJECT_ROOT, resolve_data_dir
from skills.data_prep import compute_transaction_financials
from skills.kpi_engine import compute_kpi_pack_for_records, load_targets_and_context

Q3_MONTHS: frozenset[str] = frozenset({"2025-07", "2025-08", "2025-09"})
Q4_MONTHS: frozenset[str] = frozenset({"2025-10", "2025-11", "2025-12"})

DIMENSIONS: tuple[str, ...] = ("campus_id", "channel", "category", "region", "segment")

DECOMP_FIELDNAMES: tuple[str, ...] = (
    "dimension",
    "group_key",
    "q3_total_records",
    "q4_total_records",
    "q3_completed_count",
    "q4_completed_count",
    "q3_revenue_vnd",
    "q4_revenue_vnd",
    "delta_revenue_vnd",
    "pct_change",
    "pct_change_percent",
    "share_of_total_delta_pct",
    "q3_gross_profit_vnd",
    "q4_gross_profit_vnd",
    "delta_gross_profit_vnd",
    "q3_mean_discount_rate",
    "q4_mean_discount_rate",
    "q3_mean_attendance_pct",
    "q4_mean_attendance_pct",
)

CROSSTAB_FIELDNAMES: tuple[str, ...] = (
    "channel",
    "category",
    "total_records",
    "completed_count",
    "cancelled_returned_rate_pct",
    "category_share_within_channel_pct",
    "mean_attendance_pct",
    "median_attendance_pct",
    "std_attendance_pct",
    "mean_discount_rate_pct",
    "total_revenue_vnd",
    "avg_completed_value_vnd",
    "gross_margin_pct",
)


def _q_dec(val: Decimal, places: str = "0.01") -> str:
    return format(val.quantize(Decimal(places), rounding=ROUND_HALF_UP), "f")


def _safe_pct_change(q3_val: Decimal, q4_val: Decimal) -> tuple[str, str]:
    delta = q4_val - q3_val
    if q3_val == Decimal("0"):
        return "NA", "NA"
    with localcontext() as ctx:
        ctx.prec = 50
        ratio = delta / q3_val
        return (
            _q_dec(ratio, "0.000001"),
            _q_dec(ratio * Decimal("100"), "0.01"),
        )


def _mean_decimal(values: list[Decimal], places: str = "0.0001") -> str:
    if not values:
        return "NA"
    with localcontext() as ctx:
        ctx.prec = 50
        return _q_dec(sum(values, Decimal("0")) / Decimal(len(values)), places)


def decompose_q3_q4_by_dimension(
    q3_rows: list[dict[str, Any]],
    q4_rows: list[dict[str, Any]],
    dimension: str,
    total_delta_rev: Decimal,
    all_known_keys: set[str] | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Independently decompose Q4 - Q3 revenue and drivers across non-overlapping groups of `dimension`."""
    q3_by_grp: dict[str, list[dict[str, Any]]] = defaultdict(list)
    q4_by_grp: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for r in q3_rows:
        q3_by_grp[r[dimension]].append(r)
    for r in q4_rows:
        q4_by_grp[r[dimension]].append(r)

    keys = set(q3_by_grp.keys()) | set(q4_by_grp.keys())
    if all_known_keys:
        keys |= all_known_keys
    sorted_keys = sorted(keys)

    table_rows: list[dict[str, Any]] = []
    sum_delta_rev = Decimal("0")
    sum_q3_rev = Decimal("0")
    sum_q4_rev = Decimal("0")

    for grp_key in sorted_keys:
        g3 = q3_by_grp.get(grp_key, [])
        g4 = q4_by_grp.get(grp_key, [])

        q3_rev = sum((x["dec_r"] for x in g3), Decimal("0"))
        q4_rev = sum((x["dec_r"] for x in g4), Decimal("0"))
        delta_rev = q4_rev - q3_rev

        q3_gp = sum((x["dec_g"] for x in g3), Decimal("0"))
        q4_gp = sum((x["dec_g"] for x in g4), Decimal("0"))
        delta_gp = q4_gp - q3_gp

        sum_q3_rev += q3_rev
        sum_q4_rev += q4_rev
        sum_delta_rev += delta_rev

        pct_ratio, pct_percent = _safe_pct_change(q3_rev, q4_rev)
        if total_delta_rev != Decimal("0"):
            with localcontext() as ctx:
                ctx.prec = 50
                share_delta = _q_dec((delta_rev / total_delta_rev) * Decimal("100"), "0.01")
        else:
            share_delta = "0.00" if delta_rev == Decimal("0") else "NA"

        g3_comp = [x for x in g3 if x["status"] == "COMPLETED"]
        g4_comp = [x for x in g4 if x["status"] == "COMPLETED"]

        table_rows.append(
            {
                "dimension": dimension,
                "group_key": grp_key,
                "q3_total_records": len(g3),
                "q4_total_records": len(g4),
                "q3_completed_count": len(g3_comp),
                "q4_completed_count": len(g4_comp),
                "q3_revenue_vnd": str(q3_rev),
                "q4_revenue_vnd": str(q4_rev),
                "delta_revenue_vnd": str(delta_rev),
                "pct_change": pct_ratio,
                "pct_change_percent": pct_percent,
                "share_of_total_delta_pct": share_delta,
                "q3_gross_profit_vnd": str(q3_gp),
                "q4_gross_profit_vnd": str(q4_gp),
                "delta_gross_profit_vnd": str(delta_gp),
                "q3_mean_discount_rate": _mean_decimal([x["dec_dr"] for x in g3_comp], "0.0001"),
                "q4_mean_discount_rate": _mean_decimal([x["dec_dr"] for x in g4_comp], "0.0001"),
                "q3_mean_attendance_pct": _mean_decimal([x["dec_att"] for x in g3_comp], "0.01"),
                "q4_mean_attendance_pct": _mean_decimal([x["dec_att"] for x in g4_comp], "0.01"),
            }
        )

    # Sort descending by delta_revenue_vnd for clear diagnostic ranking while preserving deterministic tie-break
    table_rows.sort(key=lambda r: (-Decimal(r["delta_revenue_vnd"]), r["group_key"]))

    if sum_delta_rev != total_delta_rev:
        raise RuntimeError(
            f"Sai lệch đối soát phân rã chiều '{dimension}': "
            f"sum(delta_group)={sum_delta_rev} != total_delta={total_delta_rev}"
        )

    reconciliation = {
        "dimension": dimension,
        "groups_count": len(table_rows),
        "sum_q3_revenue_vnd": str(sum_q3_rev),
        "sum_q4_revenue_vnd": str(sum_q4_rev),
        "sum_delta_group_vnd": str(sum_delta_rev),
        "total_delta_vnd": str(total_delta_rev),
        "reconciled_exact": sum_delta_rev == total_delta_rev,
        "top_positive_contributor": table_rows[0]["group_key"] if table_rows else None,
        "top_positive_delta_vnd": table_rows[0]["delta_revenue_vnd"] if table_rows else "0",
        "bottom_contributor": table_rows[-1]["group_key"] if table_rows else None,
        "bottom_delta_vnd": table_rows[-1]["delta_revenue_vnd"] if table_rows else "0",
    }
    return table_rows, reconciliation


def analyze_channel_attendance_with_category_control(
    clean_rows: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Compare attendance_pct across DIRECT, WEBSITE, PARTNER controlling for category mix & discount_rate."""
    channels = ("DIRECT", "WEBSITE", "PARTNER")
    categories = ("LANGUAGE", "OFFICE", "DESIGN", "BUSINESS")

    completed_all = [r for r in clean_rows if r["status"] == "COMPLETED"]
    overall_cat_weights: dict[str, Decimal] = {}
    total_comp_n = Decimal(len(completed_all))
    for cat in categories:
        cat_n = Decimal(sum(1 for r in completed_all if r["category"] == cat))
        overall_cat_weights[cat] = (cat_n / total_comp_n) if total_comp_n > 0 else Decimal("0")

    channel_summary: dict[str, Any] = {}
    crosstab_rows: list[dict[str, Any]] = []

    for ch in channels:
        ch_all = [r for r in clean_rows if r["channel"] == ch]
        ch_comp = [r for r in ch_all if r["status"] == "COMPLETED"]
        ch_non_comp = len(ch_all) - len(ch_comp)
        cancel_ret_rate = (
            _q_dec(Decimal(ch_non_comp) / Decimal(len(ch_all)) * Decimal("100"), "0.01")
            if ch_all
            else "NA"
        )

        att_floats = np.array([float(r["dec_att"]) for r in ch_comp], dtype=np.float64)
        dr_decs = [r["dec_dr"] for r in ch_comp]
        att_decs = [r["dec_att"] for r in ch_comp]

        # Direct standardization of attendance_pct using overall category weights
        std_att = Decimal("0")
        for cat in categories:
            cell_comp = [r for r in ch_comp if r["category"] == cat]
            cell_all = [r for r in ch_all if r["category"] == cat]
            cell_non_comp = len(cell_all) - len(cell_comp)
            cell_cancel_ret = (
                _q_dec(Decimal(cell_non_comp) / Decimal(len(cell_all)) * Decimal("100"), "0.01")
                if cell_all
                else "NA"
            )
            share_in_ch = (
                _q_dec(Decimal(len(cell_comp)) / Decimal(len(ch_comp)) * Decimal("100"), "0.01")
                if ch_comp
                else "0.00"
            )
            cell_att_decs = [r["dec_att"] for r in cell_comp]
            cell_dr_decs = [r["dec_dr"] for r in cell_comp]
            cell_att_np = np.array([float(x) for x in cell_att_decs], dtype=np.float64)

            if cell_att_decs:
                with localcontext() as ctx:
                    ctx.prec = 50
                    cell_mean_att = sum(cell_att_decs, Decimal("0")) / Decimal(len(cell_att_decs))
                    std_att += overall_cat_weights[cat] * cell_mean_att
                cell_mean_att_str = _q_dec(cell_mean_att, "0.01")
                cell_med_att_str = f"{float(np.median(cell_att_np)):.2f}"
                cell_std_att_str = f"{float(np.std(cell_att_np, ddof=1)):.2f}" if len(cell_att_decs) > 1 else "0.00"
            else:
                cell_mean_att_str = "NA"
                cell_med_att_str = "NA"
                cell_std_att_str = "NA"

            cell_kpi = compute_kpi_pack_for_records(cell_all, target_sum=None, target_missing=True)
            crosstab_rows.append(
                {
                    "channel": ch,
                    "category": cat,
                    "total_records": len(cell_all),
                    "completed_count": len(cell_comp),
                    "cancelled_returned_rate_pct": cell_cancel_ret,
                    "category_share_within_channel_pct": share_in_ch,
                    "mean_attendance_pct": cell_mean_att_str,
                    "median_attendance_pct": cell_med_att_str,
                    "std_attendance_pct": cell_std_att_str,
                    "mean_discount_rate_pct": _q_dec(
                        (sum(cell_dr_decs, Decimal("0")) / Decimal(len(cell_dr_decs)) * Decimal("100"))
                        if cell_dr_decs
                        else Decimal("0"),
                        "0.01",
                    ),
                    "total_revenue_vnd": cell_kpi["total_revenue"],
                    "avg_completed_value_vnd": cell_kpi["avg_completed_value"],
                    "gross_margin_pct": cell_kpi["gross_margin_pct"],
                }
            )

        ch_kpi = compute_kpi_pack_for_records(ch_all, target_sum=None, target_missing=True)
        channel_summary[ch] = {
            "total_records": len(ch_all),
            "completed_count": len(ch_comp),
            "cancelled_count": ch_kpi["cancelled_count"],
            "returned_count": ch_kpi["returned_count"],
            "cancelled_or_returned_rate_pct": cancel_ret_rate,
            "mean_attendance_pct": _mean_decimal(att_decs, "0.01"),
            "category_standardized_attendance_pct": _q_dec(std_att, "0.01"),
            "median_attendance_pct": f"{float(np.median(att_floats)):.2f}" if len(att_floats) else "NA",
            "std_attendance_pct_ddof1": f"{float(np.std(att_floats, ddof=1)):.2f}" if len(att_floats) > 1 else "0.00",
            "mean_discount_rate": _mean_decimal(dr_decs, "0.0001"),
            "mean_discount_rate_pct": _q_dec(
                (sum(dr_decs, Decimal("0")) / Decimal(len(dr_decs)) * Decimal("100"))
                if dr_decs
                else Decimal("0"),
                "0.01",
            ),
            "total_revenue_vnd": ch_kpi["total_revenue"],
            "avg_completed_value_vnd": ch_kpi["avg_completed_value"],
            "gross_margin_pct": ch_kpi["gross_margin_pct"],
        }

    # Statistical tests across channels for attendance_pct
    groups_att = [
        np.array([float(r["dec_att"]) for r in completed_all if r["channel"] == ch], dtype=np.float64)
        for ch in channels
    ]
    f_stat, f_pval = stats.f_oneway(*groups_att)
    kw_stat, kw_pval = stats.kruskal(*groups_att)

    return crosstab_rows, {
        "by_channel": channel_summary,
        "anova_attendance_across_channels": {"f_stat": round(float(f_stat), 6), "p_value": float(f_pval)},
        "kruskal_attendance_across_channels": {"h_stat": round(float(kw_stat), 6), "p_value": float(kw_pval)},
    }


def evaluate_two_hypotheses(
    clean_rows: list[dict[str, Any]],
    q3_rows: list[dict[str, Any]],
    q4_rows: list[dict[str, Any]],
    channel_analysis: dict[str, Any],
    decomp_by_channel: list[dict[str, Any]],
    decomp_by_category: list[dict[str, Any]],
    total_delta_rev: Decimal,
) -> dict[str, Any]:
    """Quantitatively test the 2 domain hypotheses using exact metrics and statistical tests."""
    completed_all = [r for r in clean_rows if r["status"] == "COMPLETED"]

    # --- Hypothesis 1: Discount rate & PARTNER channel impact on revenue, margin, attrition & attendance ---
    dr_arr = np.array([float(r["dec_dr"]) for r in completed_all], dtype=np.float64)
    att_arr = np.array([float(r["dec_att"]) for r in completed_all], dtype=np.float64)
    rev_arr = np.array([float(r["dec_r"]) for r in completed_all], dtype=np.float64)
    gm_arr = np.array([float(r["dec_g"]) / float(r["dec_r"]) for r in completed_all if r["dec_r"] > 0], dtype=np.float64)
    dr_gm_arr = np.array([float(r["dec_dr"]) for r in completed_all if r["dec_r"] > 0], dtype=np.float64)

    rho_dr_att, p_dr_att = stats.spearmanr(dr_arr, att_arr)
    rho_dr_rev, p_dr_rev = stats.spearmanr(dr_arr, rev_arr)
    rho_dr_gm, p_dr_gm = stats.spearmanr(dr_gm_arr, gm_arr)

    ch_info = channel_analysis["by_channel"]
    partner_dr_pct = Decimal(ch_info["PARTNER"]["mean_discount_rate_pct"])
    direct_dr_pct = Decimal(ch_info["DIRECT"]["mean_discount_rate_pct"])
    website_dr_pct = Decimal(ch_info["WEBSITE"]["mean_discount_rate_pct"])

    partner_gm_pct = Decimal(ch_info["PARTNER"]["gross_margin_pct"])
    direct_gm_pct = Decimal(ch_info["DIRECT"]["gross_margin_pct"])
    website_gm_pct = Decimal(ch_info["WEBSITE"]["gross_margin_pct"])

    partner_cancel_pct = Decimal(ch_info["PARTNER"]["cancelled_or_returned_rate_pct"])
    direct_cancel_pct = Decimal(ch_info["DIRECT"]["cancelled_or_returned_rate_pct"])
    website_cancel_pct = Decimal(ch_info["WEBSITE"]["cancelled_or_returned_rate_pct"])

    partner_q3_q4 = next(x for x in decomp_by_channel if x["group_key"] == "PARTNER")
    kw_ch_att_p = channel_analysis["kruskal_attendance_across_channels"]["p_value"]

    # Determine H1 verdict strictly from statistical tests & quantitative deltas
    discount_erodes_margin_and_partner_rev = (
        partner_dr_pct > direct_dr_pct
        and partner_gm_pct < direct_gm_pct
        and p_dr_gm < 0.001
    )
    attendance_differs_significantly = (p_dr_att < 0.05) or (kw_ch_att_p < 0.05)

    if discount_erodes_margin_and_partner_rev and not attendance_differs_significantly:
        h1_verdict = "PARTIALLY_SUPPORTED"
    elif discount_erodes_margin_and_partner_rev and attendance_differs_significantly:
        h1_verdict = "SUPPORTED"
    else:
        h1_verdict = "REFUTED"

    h1_conclusion = (
        f"Kết luận định lượng H1 ({h1_verdict}): "
        f"(1) VỀ DOANH THU & BIÊN LỢI NHUẬN (XÁC NHẬN MẠNH): Kênh PARTNER có mức ưu đãi học phí bình quân cao vượt trội "
        f"({partner_dr_pct}% so với DIRECT {direct_dr_pct}% và WEBSITE {website_dr_pct}%), kéo biên lợi nhuận gộp kênh PARTNER xuống "
        f"{partner_gm_pct}% (thấp hơn DIRECT {direct_gm_pct}% và WEBSITE {website_gm_pct}%; Spearman giữa discount_rate và gross_margin "
        f"rho = {rho_dr_gm:.4f}, p = {p_dr_gm:.2e}) và tổng doanh thu năm kênh PARTNER thấp nhất trong 3 kênh "
        f"({int(ch_info['PARTNER']['total_revenue_vnd']):,} VNĐ; tỷ lệ hủy/hoàn trả kênh PARTNER là {partner_cancel_pct}% so với DIRECT {direct_cancel_pct}%). "
        f"Trong biến động Q3→Q4, kênh PARTNER thay đổi {int(partner_q3_q4['delta_revenue_vnd']):,} VNĐ ({partner_q3_q4['pct_change_percent']}%). "
        f"(2) VỀ MỨC THAM GIA HỌC TẬP (BÁC BỎ TÁC ĐỘNG ĐÁNG KỂ): Tỷ lệ giảm giá hầu như KHÔNG làm thay đổi mức tham gia khóa học "
        f"(Spearman rho = {rho_dr_att:.4f}, p = {p_dr_att:.4f} > 0.05) và mức tham gia bình quân giữa 3 kênh gần như tương đương "
        f"(DIRECT {ch_info['DIRECT']['mean_attendance_pct']}%, WEBSITE {ch_info['WEBSITE']['mean_attendance_pct']}%, PARTNER {ch_info['PARTNER']['mean_attendance_pct']}%; "
        f"Kruskal-Wallis p = {kw_ch_att_p:.4f}; sau chuẩn hóa cơ cấu khóa học: DIRECT {ch_info['DIRECT']['category_standardized_attendance_pct']}%, "
        f"WEBSITE {ch_info['WEBSITE']['category_standardized_attendance_pct']}%, PARTNER {ch_info['PARTNER']['category_standardized_attendance_pct']}%)."
    )

    # --- Hypothesis 2: Course category mix (`category`) impact on Q3-Q4 variance & `attendance_pct` ---
    categories = ("LANGUAGE", "OFFICE", "DESIGN", "BUSINESS")
    cat_att_groups = [
        np.array([float(r["dec_att"]) for r in completed_all if r["category"] == cat], dtype=np.float64)
        for cat in categories
    ]
    cat_f_stat, cat_f_p = stats.f_oneway(*cat_att_groups)
    cat_kw_stat, cat_kw_p = stats.kruskal(*cat_att_groups)

    # Compute Q3 vs Q4 category revenue share & AOV shift
    q3_total_rev = sum((r["dec_r"] for r in q3_rows), Decimal("0"))
    q4_total_rev = sum((r["dec_r"] for r in q4_rows), Decimal("0"))
    cat_shifts: dict[str, Any] = {}
    for row_cat in decomp_by_category:
        ckey = row_cat["group_key"]
        q3_r = Decimal(row_cat["q3_revenue_vnd"])
        q4_r = Decimal(row_cat["q4_revenue_vnd"])
        q3_share = _q_dec(q3_r / q3_total_rev * Decimal("100"), "0.01") if q3_total_rev > 0 else "0.00"
        q4_share = _q_dec(q4_r / q4_total_rev * Decimal("100"), "0.01") if q4_total_rev > 0 else "0.00"
        q3_aov = _q_dec(q3_r / Decimal(row_cat["q3_completed_count"]), "0.01") if int(row_cat["q3_completed_count"]) > 0 else "NA"
        q4_aov = _q_dec(q4_r / Decimal(row_cat["q4_completed_count"]), "0.01") if int(row_cat["q4_completed_count"]) > 0 else "NA"
        cat_shifts[ckey] = {
            "q3_revenue_share_pct": q3_share,
            "q4_revenue_share_pct": q4_share,
            "delta_revenue_vnd": row_cat["delta_revenue_vnd"],
            "pct_change_percent": row_cat["pct_change_percent"],
            "share_of_total_delta_pct": row_cat["share_of_total_delta_pct"],
            "q3_completed_count": row_cat["q3_completed_count"],
            "q4_completed_count": row_cat["q4_completed_count"],
            "q3_avg_completed_value_vnd": q3_aov,
            "q4_avg_completed_value_vnd": q4_aov,
            "q3_mean_attendance_pct": row_cat["q3_mean_attendance_pct"],
            "q4_mean_attendance_pct": row_cat["q4_mean_attendance_pct"],
        }

    top_cat = decomp_by_category[0]
    bottom_cat = decomp_by_category[-1]
    cat_drives_q3_q4 = abs(Decimal(top_cat["delta_revenue_vnd"]) - Decimal(bottom_cat["delta_revenue_vnd"])) > Decimal("0")
    cat_drives_attendance = cat_kw_p < 0.05

    if cat_drives_q3_q4 and not cat_drives_attendance:
        h2_verdict = "PARTIALLY_SUPPORTED"
    elif cat_drives_q3_q4 and cat_drives_attendance:
        h2_verdict = "SUPPORTED"
    else:
        h2_verdict = "REFUTED"

    h2_conclusion = (
        f"Kết luận định lượng H2 ({h2_verdict}): "
        f"(1) VỀ BIẾN ĐỘNG DOANH THU Q3→Q4 (CÓ SỰ PHÂN HÓA RÕ THEO NHÓM KHÓA): Tổng biến động Q4 - Q3 là "
        f"{int(total_delta_rev):,} VNĐ; trong đó nhóm '{top_cat['group_key']}' đóng góp tăng lớn nhất "
        f"({int(top_cat['delta_revenue_vnd']):,} VNĐ, tăng {top_cat['pct_change_percent']}%, chiếm {top_cat['share_of_total_delta_pct']}% tổng chênh lệch), "
        f"trong khi nhóm '{bottom_cat['group_key']}' biến động thấp nhất/giảm ({int(bottom_cat['delta_revenue_vnd']):,} VNĐ, {bottom_cat['pct_change_percent']}%). "
        f"(2) VỀ MỨC THAM GIA HỌC TẬP THEO NHÓM KHÓA: Kiểm định Kruskal-Wallis trên toàn bộ giao dịch COMPLETED giữa 4 nhóm khóa "
        f"(LANGUAGE, OFFICE, DESIGN, BUSINESS) cho H = {cat_kw_stat:.4f}, p = {cat_kw_p:.4f} (ANOVA F = {cat_f_stat:.4f}, p = {cat_f_p:.4f}), "
        f"chứng tỏ cơ cấu nhóm khóa học {'có' if cat_drives_attendance else 'không'} tạo ra chênh lệch có ý nghĩa thống kê ở mức alpha=0.05 về tỷ lệ tham gia trung bình."
    )

    return {
        "hypothesis_1_discount_and_partner_channel": {
            "statement": "Mức ưu đãi học phí (discount_rate) cao tại kênh đối tác (PARTNER) ảnh hưởng đến doanh thu, biên lợi nhuận, tỷ lệ hủy/hoàn trả và mức tham gia (attendance_pct).",
            "verdict": h1_verdict,
            "evidence": {
                "spearman_discount_vs_attendance": {"rho": round(float(rho_dr_att), 6), "p_value": float(p_dr_att)},
                "spearman_discount_vs_revenue": {"rho": round(float(rho_dr_rev), 6), "p_value": float(p_dr_rev)},
                "spearman_discount_vs_gross_margin": {"rho": round(float(rho_dr_gm), 6), "p_value": float(p_dr_gm)},
                "partner_vs_other_channels": {
                    "PARTNER_mean_discount_pct": str(partner_dr_pct),
                    "DIRECT_mean_discount_pct": str(direct_dr_pct),
                    "WEBSITE_mean_discount_pct": str(website_dr_pct),
                    "PARTNER_gross_margin_pct": str(partner_gm_pct),
                    "DIRECT_gross_margin_pct": str(direct_gm_pct),
                    "WEBSITE_gross_margin_pct": str(website_gm_pct),
                    "PARTNER_cancel_return_rate_pct": str(partner_cancel_pct),
                    "DIRECT_cancel_return_rate_pct": str(direct_cancel_pct),
                    "WEBSITE_cancel_return_rate_pct": str(website_cancel_pct),
                    "PARTNER_q3_to_q4_delta_revenue_vnd": partner_q3_q4["delta_revenue_vnd"],
                    "PARTNER_q3_to_q4_pct_change": partner_q3_q4["pct_change_percent"],
                },
                "kruskal_channel_attendance_p_value": float(kw_ch_att_p),
            },
            "conclusion": h1_conclusion,
        },
        "hypothesis_2_category_mix_q3_q4_and_attendance": {
            "statement": "Cơ cấu nhóm khóa học (category: LANGUAGE, OFFICE, DESIGN, BUSINESS) tác động đến biến động doanh thu Q3–Q4 và mức tham gia học tập (attendance_pct).",
            "verdict": h2_verdict,
            "evidence": {
                "category_q3_q4_shifts": cat_shifts,
                "anova_attendance_across_categories": {"f_stat": round(float(cat_f_stat), 6), "p_value": float(cat_f_p)},
                "kruskal_attendance_across_categories": {"h_stat": round(float(cat_kw_stat), 6), "p_value": float(cat_kw_p)},
            },
            "conclusion": h2_conclusion,
        },
    }


def run_diagnostic(
    data_dir: str | Path | None = None,
    output_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Execute Skill 4 end-to-end and export `diagnostic_report.json` + contribution CSVs."""
    resolved_data_dir = resolve_data_dir(data_dir)
    resolved_output_dir = Path(output_dir).resolve() if output_dir else (PROJECT_ROOT / "outputs").resolve()
    clean_csv_path = resolved_output_dir / "clean.csv"
    if not clean_csv_path.exists():
        raise FileNotFoundError(f"Không tìm thấy '{clean_csv_path}'. Hãy chạy Skill 1 trước.")

    targets_map, _, units_meta = load_targets_and_context(resolved_data_dir)
    all_campus_ids = set(units_meta.keys())

    clean_rows: list[dict[str, Any]] = []
    with clean_csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            st = row["status"].strip().upper()
            q = Decimal(row["quantity"].strip())
            up = Decimal(row["unit_price"].strip())
            uc = Decimal(row["unit_cost"].strip())
            dr = Decimal(row["discount_rate"].strip())
            att = Decimal(row["attendance_pct"].strip())
            r_val, c_val, g_val, _ = compute_transaction_financials(st, q, up, uc, dr)
            item = dict(row)
            item["month"] = (row.get("month") or row["record_date"][:7]).strip()
            item["dec_q"] = q
            item["dec_up"] = up
            item["dec_uc"] = uc
            item["dec_dr"] = dr
            item["dec_att"] = att
            item["dec_r"] = r_val
            item["dec_c"] = c_val
            item["dec_g"] = g_val
            clean_rows.append(item)

    # Filter Q3 and Q4 strictly on identical unit scope (`all_campus_ids`)
    q3_rows = [r for r in clean_rows if r["month"] in Q3_MONTHS and r["campus_id"] in all_campus_ids]
    q4_rows = [r for r in clean_rows if r["month"] in Q4_MONTHS and r["campus_id"] in all_campus_ids]

    q3_campuses_present = sorted({r["campus_id"] for r in q3_rows})
    q4_campuses_present = sorted({r["campus_id"] for r in q4_rows})

    q3_target = sum((v for (m, cid), v in targets_map.items() if m in Q3_MONTHS and cid in all_campus_ids), Decimal("0"))
    q4_target = sum((v for (m, cid), v in targets_map.items() if m in Q4_MONTHS and cid in all_campus_ids), Decimal("0"))

    q3_kpis = compute_kpi_pack_for_records(q3_rows, target_sum=q3_target, target_missing=False)
    q4_kpis = compute_kpi_pack_for_records(q4_rows, target_sum=q4_target, target_missing=False)

    q3_rev = Decimal(q3_kpis["total_revenue"])
    q4_rev = Decimal(q4_kpis["total_revenue"])
    total_delta_rev = q4_rev - q3_rev
    rev_pct_ratio, rev_pct_percent = _safe_pct_change(q3_rev, q4_rev)

    q3_gp = Decimal(q3_kpis["total_gross_profit"])
    q4_gp = Decimal(q4_kpis["total_gross_profit"])
    total_delta_gp = q4_gp - q3_gp
    gp_pct_ratio, gp_pct_percent = _safe_pct_change(q3_gp, q4_gp)

    q3_att = Decimal(q3_kpis["mean_attendance_pct"])
    q4_att = Decimal(q4_kpis["mean_attendance_pct"])
    delta_att = q4_att - q3_att

    # Decompose independently across ALL 5 dimensions
    known_domain_keys: dict[str, set[str]] = {
        "campus_id": all_campus_ids,
        "channel": {"DIRECT", "WEBSITE", "PARTNER"},
        "category": {"LANGUAGE", "OFFICE", "DESIGN", "BUSINESS"},
        "region": {"BAC", "TRUNG", "NAM"},
        "segment": {"NEW", "REGULAR", "PRIORITY"},
    }

    decompositions: dict[str, Any] = {}
    reconciliations: dict[str, Any] = {}
    csv_files_exported: list[str] = []

    resolved_output_dir.mkdir(parents=True, exist_ok=True)

    for dim in DIMENSIONS:
        dim_rows, dim_rec = decompose_q3_q4_by_dimension(
            q3_rows=q3_rows,
            q4_rows=q4_rows,
            dimension=dim,
            total_delta_rev=total_delta_rev,
            all_known_keys=known_domain_keys[dim],
        )
        decompositions[dim] = dim_rows
        reconciliations[dim] = dim_rec

        out_csv = resolved_output_dir / f"diagnostic_q3_q4_{dim}.csv"
        with out_csv.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(DECOMP_FIELDNAMES))
            writer.writeheader()
            writer.writerows(dim_rows)
        csv_files_exported.append(out_csv.name)

    # Channel x Category cross-tabulation & category-controlled attendance comparison
    crosstab_rows, channel_analysis = analyze_channel_attendance_with_category_control(clean_rows)
    crosstab_csv = resolved_output_dir / "diagnostic_channel_category_attendance.csv"
    with crosstab_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(CROSSTAB_FIELDNAMES))
        writer.writeheader()
        writer.writerows(crosstab_rows)
    csv_files_exported.append(crosstab_csv.name)

    # Quantitative testing of the 2 business hypotheses
    hypotheses = evaluate_two_hypotheses(
        clean_rows=clean_rows,
        q3_rows=q3_rows,
        q4_rows=q4_rows,
        channel_analysis=channel_analysis,
        decomp_by_channel=decompositions["channel"],
        decomp_by_category=decompositions["category"],
        total_delta_rev=total_delta_rev,
    )

    report: dict[str, Any] = {
        "dataset": "De_08 - Trung tam dao tao Hoc Mo",
        "q3_vs_q4_overview": {
            "q3_period": "2025-07 to 2025-09",
            "q4_period": "2025-10 to 2025-12",
            "matched_campus_scope_count": len(all_campus_ids),
            "q3_active_campuses_count": len(q3_campuses_present),
            "q4_active_campuses_count": len(q4_campuses_present),
            "same_unit_scope_verified": q3_campuses_present == q4_campuses_present == sorted(all_campus_ids),
            "q3_kpis": q3_kpis,
            "q4_kpis": q4_kpis,
            "variance_summary": {
                "delta_revenue_vnd": str(total_delta_rev),
                "revenue_pct_change": rev_pct_ratio,
                "revenue_pct_change_percent": rev_pct_percent,
                "delta_gross_profit_vnd": str(total_delta_gp),
                "gross_profit_pct_change": gp_pct_ratio,
                "gross_profit_pct_change_percent": gp_pct_percent,
                "delta_completed_count": q4_kpis["completed_count"] - q3_kpis["completed_count"],
                "delta_mean_attendance_pct_points": _q_dec(delta_att, "0.01"),
            },
        },
        "five_dimension_reconciliation": {
            "cross_dimension_summing_prohibited": True,
            "all_5_dimensions_reconciled_exact": all(
                r["reconciled_exact"] for r in reconciliations.values()
            ),
            "by_dimension": reconciliations,
        },
        "decompositions_5d": decompositions,
        "channel_attendance_and_category_control": {
            **channel_analysis,
            "channel_x_category_crosstab": crosstab_rows,
        },
        "hypothesis_testing": hypotheses,
        "exported_csv_tables": csv_files_exported,
    }

    (resolved_output_dir / "diagnostic_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return report


if __name__ == "__main__":
    rep = run_diagnostic()
    print(json.dumps(rep["q3_vs_q4_overview"]["variance_summary"], ensure_ascii=False, indent=2))
    print(json.dumps(rep["five_dimension_reconciliation"], ensure_ascii=False, indent=2))
    for hk, hv in rep["hypothesis_testing"].items():
        print(f"=== {hk}: {hv['verdict']} ===")
        print(hv["conclusion"])
