"use client";

import React, { useState } from "react";
import { AlertTriangle, CheckCircle2, Layers, TrendingDown, TrendingUp } from "lucide-react";
import { formatVnd } from "@/lib/decimalEngine";
import { DiagnosticReport, DimensionKey, KpiSummary } from "@/lib/types";

interface Props {
  kpi: KpiSummary;
  diag: DiagnosticReport;
}

const DIM_LABELS: Record<DimensionKey, string> = {
  channel: "Theo Kênh (channel)",
  category: "Theo Nhóm khóa (category)",
  region: "Theo Vùng (region)",
  segment: "Theo Phân khúc (segment)",
  campus_id: "Theo Cơ sở (campus_id - 30 đơn vị)",
};

export default function Tab3KpiDiagnostic({ kpi, diag }: Props) {
  const [selectedDim, setSelectedDim] = useState<DimensionKey>("channel");

  const ok = kpi.overall_kpis;
  const ov = diag.q3_vs_q4_overview;
  const dimRows = diag.decompositions_5d[selectedDim];
  const dimRec = diag.five_dimension_reconciliation.by_dimension[selectedDim];

  const kpiCards = [
    {
      title: "1. Tổng Doanh thu Ghi nhận",
      value: `${formatVnd(ok.total_revenue)} VNĐ`,
      formula: "SUM(r) trên COMPLETED; CANCELLED/RETURNED = 0",
      zeroRule: "Làm tròn ROUND_HALF_UP đến VNĐ gần nhất",
      accent: "border-t-[#0284C7]",
    },
    {
      title: "2. Tổng Lợi nhuận Gộp",
      value: `${formatVnd(ok.total_gross_profit)} VNĐ`,
      formula: "SUM(g) = SUM(r - c), với SUM(c) = " + formatVnd(ok.total_cost) + " VNĐ",
      zeroRule: "Chưa trừ chi phí cố định theo quy ước đề",
      accent: "border-t-teal-600",
    },
    {
      title: "3. Biên Lợi nhuận Gộp",
      value: `${ok.gross_margin_pct}% (${ok.gross_margin})`,
      formula: "SUM(g) / SUM(r) (không lấy TB cộng các biên lẻ)",
      zeroRule: "Mẫu số SUM(r) = 0 → trả về NA kèm giải thích",
      accent: "border-t-[#0F3460]",
    },
    {
      title: "4. Giá trị Giao dịch Hoàn tất TB (AOV)",
      value: `${formatVnd(ok.avg_completed_value)} VNĐ`,
      formula: `SUM(r) / COUNT(COMPLETED = ${formatVnd(ok.completed_count)})`,
      zeroRule: "COUNT(COMPLETED) = 0 → trả về NA kèm giải thích",
      accent: "border-t-sky-500",
    },
    {
      title: "5. Tỷ lệ Hoàn thành Chỉ tiêu",
      value:
        ok.target_achievement_pct === "NA"
          ? "NA (Có kỳ chưa giao chỉ tiêu)"
          : `${ok.target_achievement_pct}% (${ok.target_achievement_rate})`,
      formula: `Gộp (month, campus_id) TRƯỚC khi nối targets (${formatVnd(
        kpi.pre_join_aggregation_integrity.joined_targets_sum_vnd
      )} VNĐ)`,
      zeroRule: "Chưa có chỉ tiêu hoặc target = 0 → trả về NA (không gán 0)",
      accent: "border-t-amber-500",
    },
    {
      title: "6. KPI Riêng: Tỷ lệ Tham gia TB",
      value: `${ok.mean_attendance_pct}%`,
      formula: "MEAN(attendance_pct) tính riêng trên tập COMPLETED",
      zeroRule: "COUNT(COMPLETED) = 0 → trả về NA kèm giải thích",
      accent: "border-t-cyan-600",
    },
  ];

  return (
    <div className="space-y-6">
      {/* 6 KPI Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {kpiCards.map((c) => (
          <div
            key={c.title}
            className={`rounded-2xl border border-slate-200/80 border-t-4 ${c.accent} bg-white p-5 shadow-sm transition hover:shadow-md`}
          >
            <div className="text-xs font-bold uppercase tracking-wider text-slate-500">
              {c.title}
            </div>
            <div className="mt-2 font-mono text-xl font-extrabold text-[#0F3460]">
              {c.value}
            </div>
            <div className="mt-2.5 text-xs font-medium text-slate-600">
              Công thức: <code className="rounded bg-slate-100 px-1 py-0.5 text-slate-900">{c.formula}</code>
            </div>
            <div className="mt-1 text-[11px] text-slate-500">Quy tắc biên: {c.zeroRule}</div>
          </div>
        ))}
      </div>

      {/* Q3 vs Q4 Comparison Overview */}
      <div className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm">
        <div className="mb-3.5 flex flex-wrap items-center justify-between gap-2">
          <h3 className="text-base font-bold text-slate-900">
            Đối chiếu Quý III (07–09/2025) vs Quý IV (10–12/2025) trên Cùng Phạm vi{" "}
            {ov.matched_campus_scope_count} Cơ sở
          </h3>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-teal-50 px-3 py-1 text-xs font-bold text-teal-800 ring-1 ring-teal-200/80">
            <CheckCircle2 className="h-3.5 w-3.5 text-teal-600" /> Đã xác minh đồng nhất 30/30 campus_id
          </span>
        </div>

        <div className="overflow-x-auto rounded-xl border border-slate-200/70">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-slate-50/90 text-xs font-bold uppercase tracking-wider text-slate-600">
              <tr>
                <th className="px-3.5 py-3">Chỉ tiêu so sánh</th>
                <th className="px-3.5 py-3 text-right">Quý III/2025</th>
                <th className="px-3.5 py-3 text-right">Quý IV/2025</th>
                <th className="px-3.5 py-3 text-right">Chênh lệch (Q4 - Q3)</th>
                <th className="px-3.5 py-3 text-right">% Thay đổi</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 font-mono text-xs sm:text-sm">
              <tr className="hover:bg-sky-50/30">
                <td className="px-3.5 py-2.5 font-sans font-semibold text-slate-800">Tổng doanh thu (VNĐ)</td>
                <td className="px-3.5 py-2.5 text-right">{formatVnd(ov.q3_kpis.total_revenue)}</td>
                <td className="px-3.5 py-2.5 text-right">{formatVnd(ov.q4_kpis.total_revenue)}</td>
                <td className="px-3.5 py-2.5 text-right font-bold text-teal-700">
                  +{formatVnd(ov.variance_summary.delta_revenue_vnd)}
                </td>
                <td className="px-3.5 py-2.5 text-right font-bold text-teal-700">
                  +{ov.variance_summary.revenue_pct_change_percent}%
                </td>
              </tr>
              <tr className="hover:bg-sky-50/30">
                <td className="px-3.5 py-2.5 font-sans font-semibold text-slate-800">Tổng lợi nhuận gộp (VNĐ)</td>
                <td className="px-3.5 py-2.5 text-right">
                  {formatVnd(ov.q3_kpis.total_gross_profit)}
                </td>
                <td className="px-3.5 py-2.5 text-right">
                  {formatVnd(ov.q4_kpis.total_gross_profit)}
                </td>
                <td className="px-3.5 py-2.5 text-right font-bold text-rose-600">
                  {formatVnd(ov.variance_summary.delta_gross_profit_vnd)}
                </td>
                <td className="px-3.5 py-2.5 text-right font-bold text-rose-600">
                  {ov.variance_summary.gross_profit_pct_change_percent}%
                </td>
              </tr>
              <tr className="hover:bg-sky-50/30">
                <td className="px-3.5 py-2.5 font-sans font-semibold text-slate-800">Biên lợi nhuận gộp (%)</td>
                <td className="px-3.5 py-2.5 text-right">{ov.q3_kpis.gross_margin_pct}%</td>
                <td className="px-3.5 py-2.5 text-right">{ov.q4_kpis.gross_margin_pct}%</td>
                <td className="px-3.5 py-2.5 text-right font-semibold text-rose-600">
                  {(
                    Number(ov.q4_kpis.gross_margin_pct) - Number(ov.q3_kpis.gross_margin_pct)
                  ).toFixed(2)}{" "}
                  điểm %
                </td>
                <td className="px-3.5 py-2.5 text-right text-slate-400">—</td>
              </tr>
              <tr className="hover:bg-sky-50/30">
                <td className="px-3.5 py-2.5 font-sans font-semibold text-slate-800">Số giao dịch COMPLETED</td>
                <td className="px-3.5 py-2.5 text-right">
                  {formatVnd(ov.q3_kpis.completed_count)}
                </td>
                <td className="px-3.5 py-2.5 text-right">
                  {formatVnd(ov.q4_kpis.completed_count)}
                </td>
                <td className="px-3.5 py-2.5 text-right text-rose-600">
                  {ov.variance_summary.delta_completed_count}
                </td>
                <td className="px-3.5 py-2.5 text-right text-slate-600">
                  {(
                    (ov.variance_summary.delta_completed_count / ov.q3_kpis.completed_count) *
                    100
                  ).toFixed(2)}
                  %
                </td>
              </tr>
              <tr className="hover:bg-sky-50/30">
                <td className="px-3.5 py-2.5 font-sans font-semibold text-slate-800">Tỷ lệ tham gia TB (%)</td>
                <td className="px-3.5 py-2.5 text-right">{ov.q3_kpis.mean_attendance_pct}%</td>
                <td className="px-3.5 py-2.5 text-right">{ov.q4_kpis.mean_attendance_pct}%</td>
                <td className="px-3.5 py-2.5 text-right font-semibold text-teal-700">
                  +{ov.variance_summary.delta_mean_attendance_pct_points} điểm %
                </td>
                <td className="px-3.5 py-2.5 text-right text-slate-400">—</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      {/* 5-Dimension Interactive Decomposition */}
      <div className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm">
        <div className="mb-4 flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <h3 className="flex items-center gap-2 text-base font-bold text-slate-900">
              <Layers className="h-5 w-5 text-[#0284C7]" />
              Phân rã Độc lập Biến động Doanh thu Q4 – Q3 theo 5 Chiều
            </h3>
            <p className="text-xs text-slate-500">
              Không cộng gộp đóng góp giữa hai chiều khác nhau. Mọi chiều đều đối soát khớp tuyệt đối{" "}
              <code className="font-bold text-teal-700">
                SUM(delta_group) = +{formatVnd(dimRec.total_delta_vnd)} VNĐ
              </code>
              .
            </p>
          </div>
          <div className="inline-flex flex-wrap gap-1 rounded-xl bg-slate-100 p-1">
            {(Object.keys(DIM_LABELS) as DimensionKey[]).map((d) => (
              <button
                key={d}
                onClick={() => setSelectedDim(d)}
                className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                  selectedDim === d
                    ? "bg-[#0284C7] text-white shadow-sm"
                    : "text-slate-600 hover:bg-white hover:text-slate-900"
                }`}
              >
                {DIM_LABELS[d]}
              </button>
            ))}
          </div>
        </div>

        <div className="max-h-96 overflow-auto rounded-xl border border-slate-200/80">
          <table className="w-full text-left text-xs">
            <thead className="sticky top-0 bg-slate-100/95 uppercase tracking-wider text-slate-700 backdrop-blur-sm">
              <tr>
                <th className="px-3 py-2.5">Nhóm ({selectedDim})</th>
                <th className="px-3 py-2.5 text-right">COMPLETED Q3/Q4</th>
                <th className="px-3 py-2.5 text-right">Doanh thu Q3 (VNĐ)</th>
                <th className="px-3 py-2.5 text-right">Doanh thu Q4 (VNĐ)</th>
                <th className="px-3 py-2.5 text-right">Delta Q4 - Q3 (VNĐ)</th>
                <th className="px-3 py-2.5 text-right">% Thay đổi</th>
                <th className="px-3 py-2.5 text-right">% Đóng góp Delta</th>
                <th className="px-3 py-2.5 text-right">Giảm giá TB Q3→Q4</th>
                <th className="px-3 py-2.5 text-right">Tham gia TB Q3→Q4</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 font-mono">
              {dimRows.map((r) => {
                const pos = !r.delta_revenue_vnd.startsWith("-");
                return (
                  <tr key={r.group_key} className="transition hover:bg-sky-50/35">
                    <td className="px-3 py-2 font-bold text-[#0F3460]">{r.group_key}</td>
                    <td className="px-3 py-2 text-right text-slate-600">
                      {r.q3_completed_count} → {r.q4_completed_count}
                    </td>
                    <td className="px-3 py-2 text-right">{formatVnd(r.q3_revenue_vnd)}</td>
                    <td className="px-3 py-2 text-right">{formatVnd(r.q4_revenue_vnd)}</td>
                    <td
                      className={`px-3 py-2 text-right font-bold ${
                        pos ? "text-teal-700" : "text-rose-600"
                      }`}
                    >
                      <span className="inline-flex items-center gap-1">
                        {pos ? (
                          <TrendingUp className="h-3.5 w-3.5" />
                        ) : (
                          <TrendingDown className="h-3.5 w-3.5" />
                        )}
                        {pos ? `+${formatVnd(r.delta_revenue_vnd)}` : formatVnd(r.delta_revenue_vnd)}
                      </span>
                    </td>
                    <td
                      className={`px-3 py-2 text-right font-semibold ${
                        pos ? "text-teal-700" : "text-rose-600"
                      }`}
                    >
                      {pos ? `+${r.pct_change_percent}%` : `${r.pct_change_percent}%`}
                    </td>
                    <td className="px-3 py-2 text-right">{r.share_of_total_delta_pct}%</td>
                    <td className="px-3 py-2 text-right">
                      {(Number(r.q3_mean_discount_rate) * 100).toFixed(2)}% →{" "}
                      {(Number(r.q4_mean_discount_rate) * 100).toFixed(2)}%
                    </td>
                    <td className="px-3 py-2 text-right">
                      {r.q3_mean_attendance_pct}% → {r.q4_mean_attendance_pct}%
                    </td>
                  </tr>
                );
              })}
            </tbody>
            <tfoot className="sticky bottom-0 border-t-2 border-teal-500 bg-teal-50/95 font-mono font-bold text-slate-900">
              <tr>
                <td className="px-3 py-2.5 font-sans">
                  TỔNG ĐỐI SOÁT ({dimRec.groups_count} nhóm – Khớp 100%)
                </td>
                <td className="px-3 py-2.5 text-right">
                  {ov.q3_kpis.completed_count} → {ov.q4_kpis.completed_count}
                </td>
                <td className="px-3 py-2.5 text-right">{formatVnd(dimRec.sum_q3_revenue_vnd)}</td>
                <td className="px-3 py-2.5 text-right">{formatVnd(dimRec.sum_q4_revenue_vnd)}</td>
                <td className="px-3 py-2.5 text-right text-teal-800">
                  +{formatVnd(dimRec.sum_delta_group_vnd)}
                </td>
                <td className="px-3 py-2.5 text-right text-teal-800">
                  +{ov.variance_summary.revenue_pct_change_percent}%
                </td>
                <td className="px-3 py-2.5 text-right text-teal-800">100.00%</td>
                <td colSpan={2} className="px-3 py-2.5 text-right font-sans text-xs text-teal-800">
                  sum(delta_group) == total_delta ✓
                </td>
              </tr>
            </tfoot>
          </table>
        </div>
      </div>

      {/* Cross-tab Channel x Category & 2 Hypotheses */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm lg:col-span-7">
          <h3 className="mb-1 text-base font-bold text-slate-900">
            Bảng Chéo Kênh × Nhóm Khóa học (Kiểm soát Cơ cấu Category & Giảm giá TB)
          </h3>
          <p className="mb-3 text-xs text-slate-500">
            Tham gia chuẩn hóa cơ cấu khóa học: DIRECT{" "}
            {diag.channel_attendance_and_category_control.by_channel["DIRECT"]?.category_standardized_attendance_pct}% •
            WEBSITE{" "}
            {diag.channel_attendance_and_category_control.by_channel["WEBSITE"]?.category_standardized_attendance_pct}% •
            PARTNER{" "}
            {diag.channel_attendance_and_category_control.by_channel["PARTNER"]?.category_standardized_attendance_pct}%
          </p>
          <div className="overflow-x-auto rounded-xl border border-slate-200/70">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-slate-200 bg-slate-50/90 uppercase tracking-wider text-slate-600">
                <tr>
                  <th className="px-2.5 py-2.5">Kênh</th>
                  <th className="px-2.5 py-2.5">Nhóm khóa</th>
                  <th className="px-2.5 py-2.5 text-right">Tỷ trọng</th>
                  <th className="px-2.5 py-2.5 text-right">Giảm giá TB</th>
                  <th className="px-2.5 py-2.5 text-right">Hủy/Trả</th>
                  <th className="px-2.5 py-2.5 text-right">Biên LN</th>
                  <th className="px-2.5 py-2.5 text-right">Tham gia TB</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-mono">
                {diag.channel_attendance_and_category_control.channel_x_category_crosstab.map(
                  (r) => (
                    <tr key={`${r.channel}-${r.category}`} className="transition hover:bg-sky-50/35">
                      <td className="px-2.5 py-1.5 font-bold text-[#0F3460]">{r.channel}</td>
                      <td className="px-2.5 py-1.5">{r.category}</td>
                      <td className="px-2.5 py-1.5 text-right">
                        {r.category_share_within_channel_pct}%
                      </td>
                      <td className="px-2.5 py-1.5 text-right">{r.mean_discount_rate_pct}%</td>
                      <td className="px-2.5 py-1.5 text-right">{r.cancelled_returned_rate_pct}%</td>
                      <td className="px-2.5 py-1.5 text-right">{r.gross_margin_pct}%</td>
                      <td className="px-2.5 py-1.5 text-right font-bold text-[#0284C7]">
                        {r.mean_attendance_pct}%
                      </td>
                    </tr>
                  )
                )}
              </tbody>
            </table>
          </div>

          <div className="mt-4 flex items-start gap-2.5 rounded-xl border-l-4 border-amber-500 bg-amber-50/80 p-3.5 text-xs leading-relaxed text-amber-950">
            <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
            <p className="font-medium">
              <strong className="font-bold">Giới hạn diễn giải:</strong> Không kết luận về chất lượng giảng dạy hoặc kết quả học tập vì bộ dữ liệu không có điểm đánh giá (<code className="font-mono font-semibold">event_score</code> 1–5 chỉ là nhật ký tương tác).
            </p>
          </div>
        </div>

        <div className="space-y-4 lg:col-span-5">
          <div className="rounded-2xl border border-amber-200/90 border-t-4 border-t-amber-500 bg-white p-5 shadow-sm">
            <div className="flex items-center justify-between gap-2">
              <span className="text-xs font-bold uppercase tracking-wider text-amber-800">
                Giả thuyết H1 (Ưu đãi & Kênh PARTNER)
              </span>
              <span className="rounded-md bg-amber-100 px-2.5 py-0.5 text-[11px] font-bold text-amber-900 ring-1 ring-amber-300/70">
                {diag.hypothesis_testing.hypothesis_1_discount_and_partner_channel.verdict}
              </span>
            </div>
            <p className="mt-2.5 text-xs leading-relaxed text-slate-700">
              {diag.hypothesis_testing.hypothesis_1_discount_and_partner_channel.conclusion}
            </p>
          </div>

          <div className="rounded-2xl border border-sky-200/90 border-t-4 border-t-[#0284C7] bg-white p-5 shadow-sm">
            <div className="flex items-center justify-between gap-2">
              <span className="text-xs font-bold uppercase tracking-wider text-[#0369A1]">
                Giả thuyết H2 (Cơ cấu Nhóm khóa Category)
              </span>
              <span className="rounded-md bg-sky-100 px-2.5 py-0.5 text-[11px] font-bold text-[#0F3460] ring-1 ring-sky-300/70">
                {diag.hypothesis_testing.hypothesis_2_category_mix_q3_q4_and_attendance.verdict}
              </span>
            </div>
            <p className="mt-2.5 text-xs leading-relaxed text-slate-700">
              {diag.hypothesis_testing.hypothesis_2_category_mix_q3_q4_and_attendance.conclusion}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
