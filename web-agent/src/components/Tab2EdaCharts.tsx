"use client";

import React from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ComposedChart,
  Legend,
  Line,
  ReferenceLine,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { formatVnd } from "@/lib/decimalEngine";
import { EdaSummary } from "@/lib/types";

interface Props {
  eda: EdaSummary;
}

// Nhãn trục gọn cho 5 bậc giảm giá (chỉ đổi cách hiển thị, giữ nguyên dữ liệu gốc trong tooltip)
const BAND_SHORT_LABELS: Record<string, string> = {
  "0% (Không giảm)": "0%",
  "1%–5% (Nhẹ)": "1–5%",
  "6%–10% (Vừa)": "6–10%",
  "11%–20% (Cao)": "11–20%",
  ">20% (Ưu đãi sâu)": ">20%",
};

export default function Tab2EdaCharts({ eda }: Props) {
  const st = eda.completed_revenue_descriptive_stats;
  const corr = eda.discount_vs_attendance_correlation;
  const ch = eda.charts_data;

  const statItems = [
    { label: "Số giao dịch COMPLETED (count)", value: formatVnd(st.count) },
    { label: "Trung bình (mean)", value: `${formatVnd(st.mean_vnd)} VNĐ` },
    { label: "Trung vị (median / P50)", value: `${formatVnd(st.median_vnd)} VNĐ` },
    { label: "Độ lệch chuẩn mẫu (std, ddof=1)", value: `${formatVnd(st.std_vnd)} VNĐ` },
    { label: "Nhỏ nhất (min)", value: `${formatVnd(st.min_vnd)} VNĐ` },
    { label: "Lớn nhất hợp lệ (max)", value: `${formatVnd(st.max_vnd)} VNĐ` },
    { label: "Tứ phân vị P25 (Q1)", value: `${formatVnd(st.P25_vnd)} VNĐ` },
    { label: "Tứ phân vị P75 (Q3)", value: `${formatVnd(st.P75_vnd)} VNĐ` },
    { label: "Khoảng tứ phân vị (IQR)", value: `${formatVnd(st.IQR_vnd)} VNĐ` },
    { label: "Hệ số bất đối xứng (Skewness)", value: st.skewness },
    { label: "Hệ số biến thiên (CV)", value: `${st.CV} (${st.CV_pct}%)` },
    { label: "Tổng doanh thu COMPLETED", value: `${formatVnd(st.sum_vnd)} VNĐ` },
  ];

  return (
    <div className="space-y-6">
      {/* Descriptive Stats on COMPLETED Revenue r */}
      <div className="min-w-0 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <h3 className="text-base font-bold text-slate-900">
            Thống kê Mô tả Biến Doanh thu Giao dịch Hoàn tất <code className="rounded bg-sky-50 px-1.5 py-0.5 text-[#0369A1]">r</code>{" "}
            (Quy ước mẫu <code className="rounded bg-slate-100 px-1.5 py-0.5 text-[#0F3460]">ddof = 1</code>)
          </h3>
          <span className="rounded-full bg-sky-50 px-3 py-1 text-xs font-bold text-[#0369A1] ring-1 ring-sky-200/80">
            Decimal(ROUND_HALF_UP)
          </span>
        </div>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
          {statItems.map((it) => (
            <div
              key={it.label}
              className="rounded-xl border border-slate-200/60 bg-gradient-to-b from-slate-50/60 to-white p-3.5 transition hover:border-sky-200"
            >
              <div className="text-xs font-medium text-slate-500">{it.label}</div>
              <div className="mt-1 font-mono text-sm font-bold text-[#0F3460]">{it.value}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Correlation Card: Pearson vs Spearman */}
      <div className="rounded-2xl border border-sky-200/80 bg-gradient-to-r from-sky-50/75 via-white to-cyan-50/60 p-5 shadow-sm">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div className="space-y-1.5">
            <div className="text-xs font-bold uppercase tracking-wider text-[#0369A1]">
              Kiểm định Tương quan: discount_rate vs attendance_pct (n ={" "}
              {formatVnd(corr.n_valid_pairs)} cặp COMPLETED hợp lệ)
            </div>
            <p className="text-sm leading-relaxed text-slate-700">
              {corr.recommendation_rationale}
            </p>
          </div>
          <div className="flex shrink-0 flex-wrap gap-3">
            <div className="rounded-xl border border-slate-200 bg-white px-4 py-3 shadow-sm">
              <div className="text-xs font-semibold text-slate-500">Pearson (Tuyến tính)</div>
              <div className="mt-1 font-mono text-lg font-bold text-slate-800">
                r = {corr.pearson.r.toFixed(6)}
              </div>
              <div className="font-mono text-xs text-slate-500">
                p = {corr.pearson.p_value.toFixed(4)}
              </div>
            </div>
            <div className="rounded-xl border-2 border-[#0284C7] bg-white px-4 py-3 shadow-sm">
              <div className="flex items-center gap-1.5 text-xs font-bold text-[#0369A1]">
                Spearman (Khuyến nghị)
              </div>
              <div className="mt-1 font-mono text-lg font-bold text-[#0F3460]">
                rho = {corr.spearman.rho.toFixed(6)}
              </div>
              <div className="font-mono text-xs text-slate-600">
                p = {corr.spearman.p_value.toFixed(4)}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 4 Interactive Recharts Grid */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Chart 1: Revenue Distribution */}
        <div className="min-w-0 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm">
          <h4 className="text-sm font-bold text-slate-900">
            1. Phân phối Doanh thu Giao dịch COMPLETED (triệu VNĐ) & Ngưỡng IQR
          </h4>
          <p className="mb-3 text-xs text-slate-500">
            Q1 = 5.57 tr • Trung vị = 10.09 tr • Trung bình = 11.72 tr • Q3 = 15.17 tr • Ngưỡng trên IQR = 29.57 tr (248 ngoại lai tới 721.51 tr)
          </p>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={ch.revenueHistogram} margin={{ top: 24, right: 16, left: 0, bottom: 8 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="binLabel" tick={{ fontSize: 10 }} interval={1} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip formatter={(v: number) => [`${formatVnd(v)} giao dịch`, "Tần suất"]} />
                <ReferenceLine x="10–12" stroke="#e11d48" strokeDasharray="4 4" label={{ value: "TB 11.7tr", position: "top", fontSize: 10, fill: "#e11d48" }} />
                <ReferenceLine x="28–30" stroke="#d97706" strokeDasharray="3 3" label={{ value: "IQR 29.6tr", position: "top", fontSize: 10, fill: "#d97706" }} />
                <Bar dataKey="count" name="Số giao dịch" fill="#0284c7" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Chart 2: 12-Month Revenue vs Target Trend */}
        <div className="min-w-0 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm">
          <h4 className="text-sm font-bold text-slate-900">
            2. Xu hướng Doanh thu & Chỉ tiêu 12 Tháng Năm 2025 (tỷ VNĐ & % Đạt)
          </h4>
          <p className="mb-3 text-xs text-slate-500">
            Theo dõi thực hiện so với chỉ tiêu tháng và biến động Quý III (T07–T09) sang Quý IV (T10–T12)
          </p>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <ComposedChart data={ch.monthlyTrend2025} margin={{ top: 10, right: 16, left: 0, bottom: 10 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="label" tick={{ fontSize: 11 }} />
                <YAxis yAxisId="left" domain={[32, 45]} tick={{ fontSize: 11 }} unit=" tỷ" />
                <YAxis yAxisId="right" orientation="right" domain={[85, 105]} tick={{ fontSize: 11 }} unit="%" />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Bar yAxisId="right" dataKey="achievementPct" name="% Hoàn thành chỉ tiêu" fill="#bae6fd" radius={[4, 4, 0, 0]} />
                <Line yAxisId="left" type="monotone" dataKey="targetBillion" name="Chỉ tiêu (tỷ VNĐ)" stroke="#e11d48" strokeWidth={2} strokeDasharray="5 5" />
                <Line yAxisId="left" type="monotone" dataKey="revenueBillion" name="Doanh thu (tỷ VNĐ)" stroke="#0f3460" strokeWidth={2.5} />
              </ComposedChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Chart 3: Channel & Category Comparison */}
        <div className="min-w-0 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm">
          <h4 className="text-sm font-bold text-slate-900">
            3. So sánh Doanh thu (tỷ VNĐ) & Mức tham gia TB (%) theo Kênh và Nhóm khóa
          </h4>
          <p className="mb-3 text-xs text-slate-500">
            Kênh DIRECT dẫn đầu doanh thu (161.11 tỷ), nhóm LANGUAGE cao nhất (122.07 tỷ); chuyên cần đồng đều ~62.5%
          </p>
          <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <ComposedChart data={ch.channelComparison} margin={{ top: 8, right: 8, left: -12, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="channel" tick={{ fontSize: 10 }} />
                  <YAxis yAxisId="rev" tick={{ fontSize: 10 }} />
                  <YAxis yAxisId="att" orientation="right" domain={[0, 100]} tick={{ fontSize: 10 }} />
                  <Tooltip />
                  <Bar yAxisId="rev" dataKey="revenueBillion" name="Doanh thu (tỷ)" fill="#0284c7" radius={[4, 4, 0, 0]} />
                  <Line yAxisId="att" type="monotone" dataKey="meanAttendancePct" name="Tham gia TB (%)" stroke="#0d9488" strokeWidth={2.5} />
                </ComposedChart>
              </ResponsiveContainer>
            </div>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <ComposedChart data={ch.categoryComparison} margin={{ top: 8, right: 8, left: -12, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="category" interval={0} tick={{ fontSize: 10 }} />
                  <YAxis yAxisId="rev" tick={{ fontSize: 10 }} />
                  <YAxis yAxisId="att" orientation="right" domain={[0, 100]} tick={{ fontSize: 10 }} />
                  <Tooltip />
                  <Bar yAxisId="rev" dataKey="revenueBillion" name="Doanh thu (tỷ)" fill="#0f3460" radius={[4, 4, 0, 0]} />
                  <Line yAxisId="att" type="monotone" dataKey="meanAttendancePct" name="Tham gia TB (%)" stroke="#d97706" strokeWidth={2.5} />
                </ComposedChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Chart 4: Discount vs Attendance */}
        <div className="min-w-0 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm">
          <h4 className="text-sm font-bold text-slate-900">
            4. Mức Giảm giá Học phí (%) vs Tỷ lệ Tham gia (%) theo Bậc Ưu đãi & Phân tán
          </h4>
          <p className="mb-3 break-words text-xs leading-relaxed text-slate-500">
            Đường trung bình & trung vị đi ngang (~62.2% – 63.1%) bất chấp mức ưu đãi tăng trên 20% (Spearman rho = 0.0068)
          </p>
          <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <ComposedChart data={ch.discountBands} margin={{ top: 8, right: 8, left: -12, bottom: 8 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis
                    dataKey="band"
                    interval={0}
                    tick={{ fontSize: 10 }}
                    tickFormatter={(v: string) => BAND_SHORT_LABELS[v] ?? v.split(" ")[0]}
                  />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 10 }} />
                  <Tooltip />
                  <Bar dataKey="meanAttendance" name="TB chuyên cần (%)" fill="#0284c7" radius={[4, 4, 0, 0]} />
                  <Line type="monotone" dataKey="medianAttendance" name="Trung vị (%)" stroke="#e11d48" strokeWidth={2} />
                </ComposedChart>
              </ResponsiveContainer>
            </div>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <ScatterChart margin={{ top: 8, right: 12, left: -12, bottom: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis type="number" dataKey="discountPct" name="Giảm giá" unit="%" domain={[0, 33]} tick={{ fontSize: 10 }} />
                  <YAxis type="number" dataKey="attendancePct" name="Tham gia" unit="%" domain={[20, 100]} tick={{ fontSize: 10 }} />
                  <Tooltip cursor={{ strokeDasharray: "3 3" }} />
                  <ReferenceLine y={62.57} stroke="#e11d48" strokeDasharray="4 4" />
                  <Scatter name="Mẫu giao dịch COMPLETED" data={ch.scatterSample} fill="#0284c7" fillOpacity={0.42} />
                </ScatterChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>

      {/* Top 10 Largest Valid Outliers Table */}
      <div className="min-w-0 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm">
        <h3 className="mb-3 text-base font-bold text-slate-900">
          Top 10 Giao dịch Ngoại lai Hợp lệ Lớn nhất trên COMPLETED (Đăng ký theo Đoàn / Doanh nghiệp – Giữ nguyên không xóa)
        </h3>
        <div className="overflow-x-auto rounded-xl border border-slate-200/70">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-200 bg-slate-50/90 uppercase tracking-wider text-slate-600">
              <tr>
                <th className="px-3 py-2.5">#</th>
                <th className="px-3 py-2.5">record_id</th>
                <th className="px-3 py-2.5">campus_id</th>
                <th className="px-3 py-2.5">course_id</th>
                <th className="px-3 py-2.5">category</th>
                <th className="px-3 py-2.5">channel</th>
                <th className="px-3 py-2.5 text-right">quantity</th>
                <th className="px-3 py-2.5 text-right">unit_price (VNĐ)</th>
                <th className="px-3 py-2.5 text-right">Doanh thu r (VNĐ)</th>
                <th className="px-3 py-2.5 text-right">attendance_pct</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 font-mono">
              {eda.top_10_valid_outliers.map((row) => (
                <tr key={row.record_id} className="transition hover:bg-sky-50/35">
                  <td className="px-3 py-2 font-bold text-slate-500">{row.rank}</td>
                  <td className="px-3 py-2 font-bold text-[#0369A1]">{row.record_id}</td>
                  <td className="px-3 py-2">{row.campus_id}</td>
                  <td className="px-3 py-2">{row.course_id}</td>
                  <td className="px-3 py-2">{row.category}</td>
                  <td className="px-3 py-2">{row.channel}</td>
                  <td className="px-3 py-2 text-right font-bold">{row.quantity}</td>
                  <td className="px-3 py-2 text-right">{formatVnd(row.unit_price)}</td>
                  <td className="px-3 py-2 text-right font-bold text-teal-700">
                    {formatVnd(row.r)}
                  </td>
                  <td className="px-3 py-2 text-right">{row.attendance_pct}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
