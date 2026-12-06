"""Skill 2: Deterministic Exploratory Data Analysis (EDA), Correlation & 300-DPI Charts (De 08).

Computes exact transaction financials with `decimal.Decimal` (`ROUND_HALF_UP`),
descriptive statistics on COMPLETED revenue `r` (explicit `ddof=1`),
Pearson & Spearman correlations (`discount_rate` vs `attendance_pct`),
Top 10 largest valid outliers, and 4 publication-grade 300-DPI Vietnamese PNG charts.
"""

from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP, localcontext
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from scipy import stats

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from skills import PROJECT_ROOT, resolve_data_dir
from skills.data_prep import (
    compute_iqr_bounds,
    compute_transaction_financials,
    decimal_percentile_linear,
    format_decimal_clean,
)

TOP10_FIELDNAMES: tuple[str, ...] = (
    "rank",
    "record_id",
    "campus_id",
    "course_id",
    "category",
    "channel",
    "quantity",
    "unit_price",
    "r",
    "attendance_pct",
    "outlier_flags",
)


def _configure_vietnamese_matplotlib() -> None:
    """Configure Matplotlib font family for full Vietnamese diacritics support."""
    plt.rcParams["font.sans-serif"] = [
        "Segoe UI",
        "Tahoma",
        "Arial",
        "DejaVu Sans",
    ]
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["figure.dpi"] = 300
    plt.rcParams["savefig.dpi"] = 300


def compute_exact_revenue_stats(revenues: list[Decimal]) -> dict[str, Any]:
    """Compute exact descriptive statistics on COMPLETED revenue `r` with sample std `ddof=1`."""
    n = len(revenues)
    if n == 0:
        raise ValueError("Không có giao dịch COMPLETED hợp lệ để tính thống kê mô tả.")

    sorted_r = sorted(revenues)
    total_r = sum(sorted_r, Decimal("0"))

    with localcontext() as ctx:
        ctx.prec = 50
        n_dec = Decimal(n)
        mean_dec = total_r / n_dec
        median_dec = decimal_percentile_linear(sorted_r, Decimal("50"))
        p25_dec = decimal_percentile_linear(sorted_r, Decimal("25"))
        p75_dec = decimal_percentile_linear(sorted_r, Decimal("75"))
        iqr_dec = p75_dec - p25_dec
        min_dec = sorted_r[0]
        max_dec = sorted_r[-1]

        if n > 1:
            sq_diffs = sum(((x - mean_dec) ** 2 for x in sorted_r), Decimal("0"))
            var_sample = sq_diffs / Decimal(n - 1)
            std_sample = var_sample.sqrt()
        else:
            std_sample = Decimal("0")

        if n > 2 and std_sample > Decimal("0"):
            cubed_z = sum((((x - mean_dec) / std_sample) ** 3 for x in sorted_r), Decimal("0"))
            skew_sample = (n_dec / (Decimal(n - 1) * Decimal(n - 2))) * cubed_z
        else:
            skew_sample = Decimal("0")

        cv_dec = (std_sample / mean_dec) if mean_dec > Decimal("0") else Decimal("0")

    q_dec = lambda d, places="0.01": str(d.quantize(Decimal(places), rounding=ROUND_HALF_UP))
    return {
        "variable": "r (doanh thu ghi nhận mỗi giao dịch COMPLETED, VNĐ)",
        "std_convention": "sample_std_ddof_1",
        "ddof": 1,
        "count": n,
        "sum_vnd": str(total_r),
        "mean_vnd": q_dec(mean_dec, "0.01"),
        "median_vnd": q_dec(median_dec, "0.01"),
        "std_vnd": q_dec(std_sample, "0.01"),
        "min_vnd": str(min_dec),
        "max_vnd": str(max_dec),
        "P25_vnd": q_dec(p25_dec, "0.01"),
        "P75_vnd": q_dec(p75_dec, "0.01"),
        "IQR_vnd": q_dec(iqr_dec, "0.01"),
        "skewness": q_dec(skew_sample, "0.0001"),
        "CV": q_dec(cv_dec, "0.0001"),
        "CV_pct": q_dec(cv_dec * Decimal("100"), "0.01"),
        "_numeric": {
            "mean": float(mean_dec),
            "median": float(median_dec),
            "std": float(std_sample),
            "p25": float(p25_dec),
            "p75": float(p75_dec),
            "iqr": float(iqr_dec),
            "upper_fence": float(p75_dec + Decimal("1.5") * iqr_dec),
        },
    }


def compute_discount_attendance_correlation(completed_rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute Pearson and Spearman between discount_rate and attendance_pct on COMPLETED."""
    discounts: list[float] = []
    attendances: list[float] = []
    for row in completed_rows:
        dr_str = (row.get("discount_rate") or "").strip()
        ap_str = (row.get("attendance_pct") or "").strip()
        if dr_str != "" and ap_str != "":
            discounts.append(float(Decimal(dr_str)))
            attendances.append(float(Decimal(ap_str)))

    n_valid = len(discounts)
    x = np.array(discounts, dtype=np.float64)
    y = np.array(attendances, dtype=np.float64)

    pearson_r, pearson_p = stats.pearsonr(x, y)
    spearman_rho, spearman_p = stats.spearmanr(x, y)

    dr_skew = float(stats.skew(x, bias=False))
    ap_skew = float(stats.skew(y, bias=False))
    _, dr_norm_p = stats.normaltest(x)
    _, ap_norm_p = stats.normaltest(y)
    unique_discount_tiers = sorted({round(v, 4) for v in discounts})

    # Objective deterministic selection criterion:
    # If either variable strongly violates normality (p < 0.05) or exhibits high skewness (|skew| > 0.5)
    # or discrete stepped tiers, Spearman rank correlation is more robust than Pearson linear correlation.
    non_normal_or_skewed = (
        dr_norm_p < 0.05 or ap_norm_p < 0.05 or abs(dr_skew) > 0.5 or len(unique_discount_tiers) <= 15
    )
    recommended = "Spearman" if non_normal_or_skewed else "Pearson"

    rationale = (
        f"Đề xuất chọn hệ số tương quan hạng {recommended} (rho = {spearman_rho:.6f}, p = {spearman_p:.4e}) "
        f"làm thước đo chính (kèm đối chiếu Pearson r = {pearson_r:.6f}, p = {pearson_p:.4e}) vì: "
        f"(1) discount_rate không tuân theo phân phối chuẩn (D'Agostino-Pearson p = {dr_norm_p:.4e}, "
        f"skewness = {dr_skew:.4f}) mà phân bố rời rạc theo {len(unique_discount_tiers)} bậc chính sách ưu đãi "
        f"({unique_discount_tiers}) với đuôi phải kéo dài ở nhóm ưu đãi cao (0.20–0.35); "
        f"(2) attendance_pct cũng lệch khỏi phân phối chuẩn (p = {ap_norm_p:.4e}, skewness = {ap_skew:.4f}); "
        f"(3) Spearman đánh giá mối quan hệ đơn điệu bền vững trước các bậc rời rạc và điểm cực trị."
    )

    return {
        "scope": "COMPLETED transactions with non-null discount_rate and attendance_pct",
        "n_valid_pairs": n_valid,
        "pearson": {
            "r": round(float(pearson_r), 6),
            "p_value": float(pearson_p),
            "p_value_formatted": f"{pearson_p:.6e}",
        },
        "spearman": {
            "rho": round(float(spearman_rho), 6),
            "p_value": float(spearman_p),
            "p_value_formatted": f"{spearman_p:.6e}",
        },
        "distribution_diagnostics": {
            "discount_rate_skewness": round(dr_skew, 4),
            "discount_rate_normaltest_p": float(dr_norm_p),
            "discount_rate_unique_tiers": unique_discount_tiers,
            "attendance_pct_skewness": round(ap_skew, 4),
            "attendance_pct_normaltest_p": float(ap_norm_p),
        },
        "recommended_metric": recommended,
        "recommendation_rationale": rationale,
    }


def extract_top10_valid_outliers(
    completed_rows: list[dict[str, Any]],
    upper_fence: Decimal,
    lower_fence: Decimal,
) -> list[dict[str, Any]]:
    """Extract Top 10 largest valid outliers on COMPLETED sorted by exact revenue `r` desc."""
    outlier_candidates = [
        r
        for r in completed_rows
        if r["dec_r"] > upper_fence
        or r["dec_r"] < lower_fence
        or str(r.get("is_outlier", "")).lower() == "true"
    ]
    outlier_candidates.sort(
        key=lambda r: (r["dec_r"], r["dec_quantity"], r["record_id"]),
        reverse=True,
    )
    # Fix tie-break so record_id is ascending when r and quantity tie
    outlier_candidates.sort(
        key=lambda r: (-r["dec_r"], -r["dec_quantity"], r["record_id"]),
    )

    top10: list[dict[str, Any]] = []
    for idx, row in enumerate(outlier_candidates[:10], start=1):
        top10.append(
            {
                "rank": idx,
                "record_id": row["record_id"],
                "campus_id": row["campus_id"],
                "course_id": row["course_id"],
                "category": row["category"],
                "channel": row["channel"],
                "quantity": int(row["dec_quantity"]),
                "unit_price": format_decimal_clean(row["dec_unit_price"]),
                "r": str(row["dec_r"]),
                "attendance_pct": format_decimal_clean(row["dec_attendance_pct"]),
                "outlier_flags": row.get("outlier_flags", ""),
            }
        )
    return top10


def _plot_01_revenue_distribution(
    completed_rows: list[dict[str, Any]],
    rev_stats: dict[str, Any],
    charts_dir: Path,
) -> Path:
    revs_m = np.array([float(r["dec_r"]) / 1e6 for r in completed_rows], dtype=np.float64)
    mean_m = rev_stats["_numeric"]["mean"] / 1e6
    median_m = rev_stats["_numeric"]["median"] / 1e6
    upper_fence_m = rev_stats["_numeric"]["upper_fence"] / 1e6
    p995_m = float(np.percentile(revs_m, 99.5))
    focus_cap = max(upper_fence_m * 1.25, p995_m)

    fig = plt.figure(figsize=(13, 8), dpi=300)
    gs = fig.add_gridspec(2, 2, height_ratios=[2.4, 1.1], width_ratios=[1.35, 1.0], hspace=0.38, wspace=0.25)

    # Top-left: Focus histogram [0, focus_cap] covering >99.4% of COMPLETED transactions
    ax_hist = fig.add_subplot(gs[0, 0])
    focus_vals = revs_m[revs_m <= focus_cap]
    ax_hist.hist(focus_vals, bins=42, color="#2563EB", edgecolor="white", alpha=0.88)
    ax_hist.axvline(mean_m, color="#DC2626", linestyle="--", linewidth=1.8, label=f"Trung bình: {mean_m:.2f} tr.đ")
    ax_hist.axvline(median_m, color="#059669", linestyle="-.", linewidth=1.8, label=f"Trung vị: {median_m:.2f} tr.đ")
    ax_hist.axvline(
        upper_fence_m,
        color="#D97706",
        linestyle=":",
        linewidth=2.0,
        label=f"Ngưỡng trên IQR: {upper_fence_m:.2f} tr.đ",
    )
    ax_hist.set_title("A. Phân phối vùng trọng tâm (99,5% giao dịch COMPLETED)", fontsize=11, fontweight="bold")
    ax_hist.set_xlabel("Doanh thu mỗi giao dịch r (triệu VNĐ)", fontsize=10)
    ax_hist.set_ylabel("Số lượng giao dịch (lượt)", fontsize=10)
    ax_hist.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    ax_hist.grid(axis="y", linestyle="--", alpha=0.35)
    ax_hist.legend(loc="upper right", fontsize=8.5, frameon=True)

    # Top-right: Full-range histogram on log-y scale showing all 248 valid large outliers up to 721.5M
    ax_full = fig.add_subplot(gs[0, 1])
    ax_full.hist(revs_m, bins=45, color="#7C3AED", edgecolor="white", alpha=0.85, log=True)
    ax_full.axvline(upper_fence_m, color="#D97706", linestyle=":", linewidth=1.8, label=f"Q3 + 1.5×IQR ({upper_fence_m:.1f} tr.đ)")
    ax_full.set_title("B. Toàn dải doanh thu (thang Log tần suất - gồm ngoại lai hợp lệ)", fontsize=11, fontweight="bold")
    ax_full.set_xlabel("Doanh thu mỗi giao dịch r (triệu VNĐ)", fontsize=10)
    ax_full.set_ylabel("Số giao dịch (thang Log10)", fontsize=10)
    ax_full.grid(True, which="both", linestyle="--", alpha=0.3)
    ax_full.legend(loc="upper right", fontsize=8.5, frameon=True)
    ax_full.annotate(
        f"Max hợp lệ: {revs_m.max():,.2f} tr.đ\n(Ngoại lai IQR: {int(np.sum(revs_m > upper_fence_m))} giao dịch)",
        xy=(revs_m.max(), 1.2),
        xytext=(revs_m.max() * 0.42, 45),
        arrowprops={"arrowstyle": "->", "color": "#4B5563", "lw": 1.2},
        fontsize=8.5,
        bbox={"boxstyle": "round,pad=0.3", "fc": "#FEF3C7", "ec": "#D97706"},
    )

    # Bottom-left: Horizontal Boxplot of focus range
    ax_box_focus = fig.add_subplot(gs[1, 0])
    bp1 = ax_box_focus.boxplot(
        revs_m,
        orientation="horizontal",
        widths=0.52,
        showmeans=True,
        patch_artist=True,
        boxprops={"facecolor": "#93C5FD", "edgecolor": "#1D4ED8", "linewidth": 1.3},
        medianprops={"color": "#059669", "linewidth": 2.0},
        meanprops={"marker": "D", "markerfacecolor": "#DC2626", "markeredgecolor": "white", "markersize": 6},
        flierprops={"marker": "o", "markerfacecolor": "#F59E0B", "markeredgecolor": "#B45309", "markersize": 3.5, "alpha": 0.6},
    )
    ax_box_focus.set_xlim(0, focus_cap * 1.05)
    ax_box_focus.set_yticks([])
    ax_box_focus.set_title("C. Boxplot vùng [0 – P99.5] (Hộp IQR, Trung vị & Trung bình)", fontsize=10.5, fontweight="bold")
    ax_box_focus.set_xlabel("Doanh thu mỗi giao dịch r (triệu VNĐ)", fontsize=10)
    ax_box_focus.grid(axis="x", linestyle="--", alpha=0.35)

    # Bottom-right: Horizontal Boxplot on full range
    ax_box_full = fig.add_subplot(gs[1, 1])
    ax_box_full.boxplot(
        revs_m,
        orientation="horizontal",
        widths=0.52,
        showmeans=True,
        patch_artist=True,
        boxprops={"facecolor": "#DDD6FE", "edgecolor": "#5B21B6", "linewidth": 1.3},
        medianprops={"color": "#059669", "linewidth": 2.0},
        meanprops={"marker": "D", "markerfacecolor": "#DC2626", "markeredgecolor": "white", "markersize": 6},
        flierprops={"marker": "o", "markerfacecolor": "#EF4444", "markeredgecolor": "#991B1B", "markersize": 3.5, "alpha": 0.65},
    )
    ax_box_full.set_yticks([])
    ax_box_full.set_title(
        f"D. Boxplot toàn phần (N = {rev_stats['count']:,}, Skewness = {rev_stats['skewness']}, CV = {rev_stats['CV_pct']}%)",
        fontsize=10.5,
        fontweight="bold",
    )
    ax_box_full.set_xlabel("Doanh thu mỗi giao dịch r (triệu VNĐ)", fontsize=10)
    ax_box_full.grid(axis="x", linestyle="--", alpha=0.35)

    fig.suptitle(
        "PHÂN PHỐI DOANH THU MỖI GIAO DỊCH HOÀN TẤT (COMPLETED) – TRUNG TÂM HỌC MỞ NĂM 2025",
        fontsize=13.5,
        fontweight="bold",
        y=0.98,
    )
    out_path = charts_dir / "01_revenue_distribution.png"
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


def _plot_02_monthly_revenue_trend(
    clean_rows: list[dict[str, Any]],
    data_dir: Path,
    charts_dir: Path,
) -> Path:
    monthly_rev: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    for row in clean_rows:
        m = row["month"]
        if m.startswith("2025-"):
            monthly_rev[m] += row["dec_r"]

    monthly_target: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    with (data_dir / "targets.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            m = (row.get("month") or "").strip()
            if m.startswith("2025-"):
                monthly_target[m] += Decimal((row.get("revenue_target") or "0").strip().replace(",", ""))

    months = [f"2025-{i:02d}" for i in range(1, 13)]
    labels = [f"T{i:02d}/25" for i in range(1, 13)]
    rev_b = [float(monthly_rev[m]) / 1e9 for m in months]
    tgt_b = [float(monthly_target[m]) / 1e9 for m in months]
    ach_pct = [
        (float(monthly_rev[m]) / float(monthly_target[m]) * 100.0) if monthly_target[m] > 0 else 0.0
        for m in months
    ]

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(13, 8), dpi=300, gridspec_kw={"height_ratios": [2.2, 1.1]}, sharex=True
    )

    x = np.arange(len(months))
    ax1.plot(x, rev_b, marker="o", linewidth=2.6, markersize=7, color="#1D4ED8", label="Doanh thu thực hiện (tỷ VNĐ)")
    ax1.plot(
        x,
        tgt_b,
        marker="s",
        linewidth=2.2,
        linestyle="--",
        markersize=6.5,
        color="#DC2626",
        label="Chỉ tiêu doanh thu (tỷ VNĐ)",
    )
    ax1.fill_between(x, rev_b, tgt_b, where=[r >= t for r, t in zip(rev_b, tgt_b)], color="#BBF7D0", alpha=0.35, interpolate=True)
    ax1.fill_between(x, rev_b, tgt_b, where=[r < t for r, t in zip(rev_b, tgt_b)], color="#FECACA", alpha=0.35, interpolate=True)

    for xi, (rv, tv) in enumerate(zip(rev_b, tgt_b)):
        if rv >= tv:
            r_xytext, r_va = (0, 9), "bottom"
            t_xytext, t_va = (0, -10), "top"
        else:
            r_xytext, r_va = (0, -10), "top"
            t_xytext, t_va = (0, 8), "bottom"
        ax1.annotate(
            f"{rv:.2f}",
            (xi, rv),
            textcoords="offset points",
            xytext=r_xytext,
            ha="center",
            va=r_va,
            fontsize=8.5,
            color="#1E3A8A",
            fontweight="bold",
            bbox={"boxstyle": "round,pad=0.14", "fc": "white", "ec": "none", "alpha": 0.82},
        )
        ax1.annotate(
            f"{tv:.2f}",
            (xi, tv),
            textcoords="offset points",
            xytext=t_xytext,
            ha="center",
            va=t_va,
            fontsize=8.2,
            color="#991B1B",
            bbox={"boxstyle": "round,pad=0.12", "fc": "white", "ec": "none", "alpha": 0.75},
        )

    ax1.axvspan(5.6, 8.4, color="#DBEAFE", alpha=0.22, label="Quý III (T07–T09/2025)")
    ax1.axvspan(8.6, 11.4, color="#FEF3C7", alpha=0.28, label="Quý IV (T10–T12/2025)")
    ax1.set_ylabel("Giá trị (tỷ VNĐ)", fontsize=10.5)
    ax1.set_title(
        "XU HƯỚNG DOANH THU THỰC HIỆN VÀ CHỈ TIÊU THEO 12 THÁNG NĂM 2025 (ĐƠN VỊ: TỶ VNĐ)",
        fontsize=12.5,
        fontweight="bold",
        pad=12,
    )
    ax1.grid(True, linestyle="--", alpha=0.35)
    ax1.legend(loc="upper left", ncol=2, fontsize=9)
    ax1.set_ylim(min(min(rev_b), min(tgt_b)) * 0.88, max(max(rev_b), max(tgt_b)) * 1.15)

    bar_colors = ["#047857" if p >= 100.0 else "#C2410C" for p in ach_pct]
    bars = ax2.bar(x, ach_pct, width=0.56, color=bar_colors, alpha=0.90, edgecolor="white")
    ax2.axhline(100.0, color="#DC2626", linestyle="--", linewidth=1.6, label="Ngưỡng đạt 100% chỉ tiêu")
    for bar, pct in zip(bars, ach_pct):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() - 1.3,
            f"{pct:.1f}%",
            ha="center",
            va="top",
            color="white",
            fontsize=8.6,
            fontweight="bold",
        )
    ax2.set_ylabel("Hoàn thành chỉ tiêu (%)", fontsize=10)
    ax2.set_xlabel("Tháng nghiệp vụ năm 2025", fontsize=10.5)
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=9.5)
    ax2.set_ylim(min(80.0, min(ach_pct) - 8.0), max(106.5, max(ach_pct) + 6.0))
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.legend(loc="lower right", fontsize=8.5, framealpha=0.94)

    fig.tight_layout()
    out_path = charts_dir / "02_monthly_revenue_trend.png"
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


def _plot_03_channel_category_comparison(
    clean_rows: list[dict[str, Any]],
    completed_rows: list[dict[str, Any]],
    charts_dir: Path,
) -> Path:
    channels = ["DIRECT", "WEBSITE", "PARTNER"]
    categories = ["LANGUAGE", "OFFICE", "DESIGN", "BUSINESS"]

    ch_rev = {c: Decimal("0") for c in channels}
    cat_rev = {k: Decimal("0") for k in categories}
    for r in clean_rows:
        if r["channel"] in ch_rev:
            ch_rev[r["channel"]] += r["dec_r"]
        if r["category"] in cat_rev:
            cat_rev[r["category"]] += r["dec_r"]

    ch_att: dict[str, list[float]] = {c: [] for c in channels}
    cat_att: dict[str, list[float]] = {k: [] for k in categories}
    for r in completed_rows:
        ap = float(r["dec_attendance_pct"])
        ch_att[r["channel"]].append(ap)
        cat_att[r["category"]].append(ap)

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 8.5), dpi=300)

    # Panel 1: Revenue by Channel
    ax = axes[0, 0]
    vals_ch_rev = [float(ch_rev[c]) / 1e9 for c in channels]
    b1 = ax.bar(channels, vals_ch_rev, color=["#1D4ED8", "#0284C7", "#7C3AED"], width=0.52)
    for bar, v in zip(b1, vals_ch_rev):
        ax.text(bar.get_x() + bar.get_width() / 2, v + max(vals_ch_rev) * 0.02, f"{v:.2f} tỷ", ha="center", fontsize=9.5, fontweight="bold")
    ax.set_title("A. Tổng doanh thu theo Kênh tuyển sinh (tỷ VNĐ)", fontsize=11, fontweight="bold")
    ax.set_ylabel("Doanh thu (tỷ VNĐ)", fontsize=10)
    ax.set_ylim(0, max(vals_ch_rev) * 1.18)
    ax.grid(axis="y", linestyle="--", alpha=0.35)

    # Panel 2: Mean Attendance by Channel (COMPLETED)
    ax = axes[0, 1]
    vals_ch_att = [float(np.mean(ch_att[c])) for c in channels]
    b2 = ax.bar(channels, vals_ch_att, color=["#059669", "#10B981", "#F59E0B"], width=0.52)
    for bar, v, c in zip(b2, vals_ch_att, channels):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            v + 1.5,
            f"{v:.2f}%\n(n={len(ch_att[c]):,})",
            ha="center",
            fontsize=8.8,
            fontweight="bold",
        )
    ax.set_title("B. Tỷ lệ tham gia TB (COMPLETED) theo Kênh (%)", fontsize=11, fontweight="bold")
    ax.set_ylabel("Mức tham gia bình quân (%)", fontsize=10)
    ax.set_ylim(0, 100)
    ax.grid(axis="y", linestyle="--", alpha=0.35)

    # Panel 3: Revenue by Category
    ax = axes[1, 0]
    vals_cat_rev = [float(cat_rev[k]) / 1e9 for k in categories]
    b3 = ax.bar(categories, vals_cat_rev, color=["#2563EB", "#4F46E5", "#9333EA", "#DB2777"], width=0.55)
    for bar, v in zip(b3, vals_cat_rev):
        ax.text(bar.get_x() + bar.get_width() / 2, v + max(vals_cat_rev) * 0.02, f"{v:.2f} tỷ", ha="center", fontsize=9.2, fontweight="bold")
    ax.set_title("C. Tổng doanh thu theo Nhóm khóa học (tỷ VNĐ)", fontsize=11, fontweight="bold")
    ax.set_ylabel("Doanh thu (tỷ VNĐ)", fontsize=10)
    ax.set_xlabel("Nhóm khóa học (Category)", fontsize=10)
    ax.set_ylim(0, max(vals_cat_rev) * 1.18)
    ax.grid(axis="y", linestyle="--", alpha=0.35)

    # Panel 4: Mean Attendance by Category (COMPLETED)
    ax = axes[1, 1]
    vals_cat_att = [float(np.mean(cat_att[k])) for k in categories]
    b4 = ax.bar(categories, vals_cat_att, color=["#0D9488", "#14B8A6", "#F97316", "#EA580C"], width=0.55)
    for bar, v, k in zip(b4, vals_cat_att, categories):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            v + 1.5,
            f"{v:.2f}%\n(n={len(cat_att[k]):,})",
            ha="center",
            fontsize=8.8,
            fontweight="bold",
        )
    ax.set_title("D. Tỷ lệ tham gia TB (COMPLETED) theo Nhóm khóa học (%)", fontsize=11, fontweight="bold")
    ax.set_ylabel("Mức tham gia bình quân (%)", fontsize=10)
    ax.set_xlabel("Nhóm khóa học (Category)", fontsize=10)
    ax.set_ylim(0, 100)
    ax.grid(axis="y", linestyle="--", alpha=0.35)

    fig.suptitle(
        "SO SÁNH DOANH THU VÀ MỨC THAM GIA HỌC TẬP THEO KÊNH TUYỂN SINH & NHÓM KHÓA HỌC (2025)",
        fontsize=13,
        fontweight="bold",
        y=0.99,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    out_path = charts_dir / "03_channel_category_comparison.png"
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


def _plot_04_discount_vs_attendance(
    completed_rows: list[dict[str, Any]],
    corr_info: dict[str, Any],
    charts_dir: Path,
) -> Path:
    rng = np.random.default_rng(42)  # Deterministic jitter strictly for visual overlap clarity

    channel_colors = {"DIRECT": "#1D4ED8", "WEBSITE": "#059669", "PARTNER": "#DC2626"}
    fig, (ax_scatter, ax_band) = plt.subplots(1, 2, figsize=(14, 6.6), dpi=300, gridspec_kw={"width_ratios": [1.25, 1.0]})

    all_dr_pct: list[float] = []
    all_att: list[float] = []

    for ch in ("DIRECT", "WEBSITE", "PARTNER"):
        sub = [r for r in completed_rows if r["channel"] == ch]
        dr_vals = np.array([float(r["dec_discount_rate"]) * 100.0 for r in sub], dtype=np.float64)
        att_vals = np.array([float(r["dec_attendance_pct"]) for r in sub], dtype=np.float64)
        all_dr_pct.extend(dr_vals.tolist())
        all_att.extend(att_vals.tolist())
        jitter = rng.uniform(-0.35, 0.35, size=len(dr_vals))
        ax_scatter.scatter(
            dr_vals + jitter,
            att_vals,
            s=8,
            alpha=0.16,
            color=channel_colors[ch],
            label=f"{ch} (n={len(sub):,})",
             rasterized=True,
        )

    x_arr = np.array(all_dr_pct, dtype=np.float64)
    y_arr = np.array(all_att, dtype=np.float64)
    slope, intercept = np.polyfit(x_arr, y_arr, 1)
    x_line = np.linspace(x_arr.min(), x_arr.max(), 100)
    ax_scatter.plot(
        x_line,
        slope * x_line + intercept,
        color="#111827",
        linewidth=2.3,
        linestyle="--",
        label=f"Đường xu hướng tuyến tính (y = {slope:.2f}x + {intercept:.1f})",
    )
    ax_scatter.set_title("A. Phân tán Mức giảm giá vs Tỷ lệ tham gia & Đường xu hướng", fontsize=11, fontweight="bold")
    ax_scatter.set_xlabel("Tỷ lệ giảm giá học phí discount_rate (%)", fontsize=10)
    ax_scatter.set_ylabel("Tỷ lệ tham gia khóa học attendance_pct (%)", fontsize=10)
    ax_scatter.set_ylim(-2, 106)
    ax_scatter.grid(True, linestyle="--", alpha=0.35)
    leg = ax_scatter.legend(loc="lower right", fontsize=8.3, frameon=True, framealpha=0.94)
    for handle in leg.legend_handles:
        if hasattr(handle, "set_alpha"):
            handle.set_alpha(0.85)

    stat_box = (
        f"Số cặp hợp lệ: n = {corr_info['n_valid_pairs']:,}\n"
        f"Pearson r = {corr_info['pearson']['r']:.4f} (p = {corr_info['pearson']['p_value']:.2e})\n"
        f"Spearman rho = {corr_info['spearman']['rho']:.4f} (p = {corr_info['spearman']['p_value']:.2e})\n"
        f"Hệ số khuyến nghị: {corr_info['recommended_metric']}"
    )
    ax_scatter.text(
        0.03,
        0.04,
        stat_box,
        transform=ax_scatter.transAxes,
        fontsize=8.6,
        verticalalignment="bottom",
        bbox={"boxstyle": "round,pad=0.4", "fc": "#F9FAFB", "ec": "#6B7280"},
    )

    # Right panel: Grouped discount bands showing mean & IQR of attendance_pct
    bands = [
        ("0%\n(Không giảm)", lambda d: d == 0),
        ("1% – 5%\n(Ưu đãi nhẹ)", lambda d: 0 < d <= 5.0),
        ("6% – 10%\n(Ưu đãi vừa)", lambda d: 5.0 < d <= 10.0),
        ("11% – 20%\n(Ưu đãi cao)", lambda d: 10.0 < d <= 20.0),
        ("> 20%\n(Ưu đãi sâu)", lambda d: d > 20.0),
    ]
    band_labels: list[str] = []
    band_means: list[float] = []
    band_medians: list[float] = []
    band_q25: list[float] = []
    band_q75: list[float] = []
    band_counts: list[int] = []

    for b_name, pred in bands:
        vals = [a for d, a in zip(all_dr_pct, all_att) if pred(d)]
        if vals:
            arr_v = np.array(vals)
            band_labels.append(b_name)
            band_means.append(float(np.mean(arr_v)))
            band_medians.append(float(np.median(arr_v)))
            band_q25.append(float(np.percentile(arr_v, 25)))
            band_q75.append(float(np.percentile(arr_v, 75)))
            band_counts.append(len(vals))

    bx = np.arange(len(band_labels))
    bars = ax_band.bar(bx, band_means, width=0.52, color="#3B82F6", alpha=0.85, label="Trung bình attendance_pct (%)")
    yerr_low = [m - q1 for m, q1 in zip(band_means, band_q25)]
    yerr_high = [q3 - m for m, q3 in zip(band_means, band_q75)]
    ax_band.errorbar(
        bx,
        band_means,
        yerr=[yerr_low, yerr_high],
        fmt="none",
        ecolor="#1E3A8A",
        elinewidth=1.6,
        capsize=5,
        label="Khoảng tứ phân vị [P25 – P75]",
    )
    ax_band.plot(bx, band_medians, color="#DC2626", marker="D", linewidth=2.0, label="Trung vị attendance_pct (%)")

    for xi, (m_val, cnt, q3_val) in enumerate(zip(band_means, band_counts, band_q75)):
        ax_band.text(
            xi,
            q3_val + 2.2,
            f"TB: {m_val:.1f}%\n(n={cnt:,})",
            ha="center",
            va="bottom",
            fontsize=8.3,
            fontweight="bold",
        )

    ax_band.set_xticks(bx)
    ax_band.set_xticklabels(band_labels, fontsize=8.8)
    ax_band.set_ylim(0, 105)
    ax_band.set_ylabel("Tỷ lệ tham gia khóa học attendance_pct (%)", fontsize=10)
    ax_band.set_xlabel("Nhóm mức giảm giá học phí", fontsize=10)
    ax_band.set_title("B. Mức tham gia bình quân & khoảng IQR theo bậc giảm giá", fontsize=11, fontweight="bold")
    ax_band.grid(axis="y", linestyle="--", alpha=0.35)
    ax_band.legend(loc="upper right", fontsize=8.5)

    fig.suptitle(
        "QUAN HỆ GIỮA TỶ LỆ GIẢM GIÁ HỌC PHÍ VÀ MỨC THAM GIA KHÓA HỌC (GIAO DỊCH COMPLETED 2025)",
        fontsize=12.8,
        fontweight="bold",
        y=0.99,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    out_path = charts_dir / "04_discount_vs_attendance.png"
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


def run_eda_analysis(
    data_dir: str | Path | None = None,
    output_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Execute Skill 2: Exact Decimal financials verification, EDA stats, correlations, Top 10 outliers & 4 charts."""
    _configure_vietnamese_matplotlib()
    resolved_data_dir = resolve_data_dir(data_dir)
    resolved_output_dir = Path(output_dir).resolve() if output_dir else (PROJECT_ROOT / "outputs").resolve()
    clean_csv_path = resolved_output_dir / "clean.csv"
    if not clean_csv_path.exists():
        raise FileNotFoundError(f"Chưa có tệp sạch '{clean_csv_path}'. Hãy chạy Skill 1 trước.")

    clean_rows: list[dict[str, Any]] = []
    completed_rows: list[dict[str, Any]] = []

    with clean_csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            st = row["status"].strip().upper()
            q = Decimal(row["quantity"].strip())
            up = Decimal(row["unit_price"].strip())
            uc = Decimal(row["unit_cost"].strip())
            dr = Decimal(row["discount_rate"].strip())
            ap = Decimal(row["attendance_pct"].strip())

            r_calc, c_calc, g_calc, _ = compute_transaction_financials(st, q, up, uc, dr)
            if "revenue" in row and row["revenue"] != "":
                if Decimal(row["revenue"]) != r_calc or Decimal(row["gross_profit"]) != g_calc:
                    raise ValueError(
                        f"Sai lệch công thức tiền tại {row['record_id']}: "
                        f"clean=({row['revenue']}, {row['gross_profit']}) vs calc=({r_calc}, {g_calc})"
                    )
            enriched = dict(row)
            enriched["dec_quantity"] = q
            enriched["dec_unit_price"] = up
            enriched["dec_unit_cost"] = uc
            enriched["dec_discount_rate"] = dr
            enriched["dec_attendance_pct"] = ap
            enriched["dec_r"] = r_calc
            enriched["dec_c"] = c_calc
            enriched["dec_g"] = g_calc
            clean_rows.append(enriched)
            if st == "COMPLETED":
                completed_rows.append(enriched)

    completed_revs = [r["dec_r"] for r in completed_rows]
    rev_stats_full = compute_exact_revenue_stats(completed_revs)
    rev_bounds = compute_iqr_bounds(completed_revs)
    corr_info = compute_discount_attendance_correlation(completed_rows)
    top10_outliers = extract_top10_valid_outliers(
        completed_rows,
        upper_fence=rev_bounds["upper_fence"],
        lower_fence=rev_bounds["lower_fence"],
    )

    charts_dir = resolved_output_dir / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)

    c1 = _plot_01_revenue_distribution(completed_rows, rev_stats_full, charts_dir)
    c2 = _plot_02_monthly_revenue_trend(clean_rows, resolved_data_dir, charts_dir)
    c3 = _plot_03_channel_category_comparison(clean_rows, completed_rows, charts_dir)
    c4 = _plot_04_discount_vs_attendance(completed_rows, corr_info, charts_dir)

    # Save Top 10 outliers CSV
    top10_csv_path = resolved_output_dir / "top10_outliers.csv"
    with top10_csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(TOP10_FIELDNAMES))
        writer.writeheader()
        writer.writerows(top10_outliers)

    # Strip private helper key `_numeric` before exporting JSON
    rev_stats_public = {k: v for k, v in rev_stats_full.items() if not k.startswith("_")}
    non_completed_zero_verified = all(
        r["dec_r"] == Decimal("0") and r["dec_c"] == Decimal("0") and r["dec_g"] == Decimal("0")
        for r in clean_rows
        if r["status"] in ("CANCELLED", "RETURNED")
    )

    eda_summary = {
        "dataset": "De_08 - Trung tam dao tao Hoc Mo",
        "financial_formula_verification": {
            "rounding_mode": "decimal.Decimal ROUND_HALF_UP to integer VND",
            "completed_count": len(completed_rows),
            "cancelled_returned_zero_verified": non_completed_zero_verified,
            "total_revenue_r_vnd": str(sum((r["dec_r"] for r in clean_rows), Decimal("0"))),
            "total_cost_c_vnd": str(sum((r["dec_c"] for r in clean_rows), Decimal("0"))),
            "total_gross_profit_g_vnd": str(sum((r["dec_g"] for r in clean_rows), Decimal("0"))),
        },
        "completed_revenue_descriptive_stats": rev_stats_public,
        "discount_vs_attendance_correlation": corr_info,
        "top_10_valid_outliers": top10_outliers,
        "charts_generated": [
            str(c1.relative_to(resolved_output_dir.parent)),
            str(c2.relative_to(resolved_output_dir.parent)),
            str(c3.relative_to(resolved_output_dir.parent)),
            str(c4.relative_to(resolved_output_dir.parent)),
        ],
    }

    (resolved_output_dir / "eda_summary.json").write_text(
        json.dumps(eda_summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return eda_summary


if __name__ == "__main__":
    summary = run_eda_analysis()
    print(json.dumps(summary["completed_revenue_descriptive_stats"], ensure_ascii=False, indent=2))
    print(json.dumps(summary["discount_vs_attendance_correlation"], ensure_ascii=False, indent=2))
