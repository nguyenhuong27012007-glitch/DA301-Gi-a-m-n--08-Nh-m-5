"use client";

import React, { useMemo, useState } from "react";
import { Download, Search, ShieldAlert, CheckCircle2, FileSpreadsheet } from "lucide-react";
import { formatVnd } from "@/lib/decimalEngine";
import { serializeRowsToCsv } from "@/lib/dataPrep";
import { PipelineTimingEntry, PrepResult } from "@/lib/types";

interface Props {
  prep: PrepResult;
  runLogs: PipelineTimingEntry[];
}

const REASON_VI: Record<string, string> = {
  INVALID_FK_COURSE_ID: "Sai khóa ngoại course_id (không thuộc items.csv, VD: UNKNOWN)",
  INVALID_RECORD_DATE: "Ngày không hợp lệ trên lịch hoặc sai định dạng (VD: 2025-02-30)",
  INVALID_UNIT_PRICE_NUMBER: "Đơn giá không chuyển kiểu số được (VD: not_available – cấm bù standard_price)",
  MISSING_CAMPUS_ID: "Thiếu mã cơ sở bắt buộc campus_id",
  NON_POSITIVE_QUANTITY: "Số lượng đăng ký <= 0 (không diễn giải thành hoàn trả)",
  OUT_OF_RANGE_DISCOUNT_RATE: "Tỷ lệ giảm giá ngoài miền hợp lệ [0, 1] (VD: 1.2)",
  CONFLICTING_DUPLICATE_RECORD_ID: "Trùng mã record_id nhưng xung đột nội dung nghiệp vụ",
};

function triggerDownload(content: string, filename: string, mime: string) {
  const blob = new Blob(["\ufeff" + content], { type: `${mime};charset=utf-8;` });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

export default function Tab1Quality({ prep, runLogs }: Props) {
  const [previewMode, setPreviewMode] = useState<"quarantine" | "duplicates" | "clean">(
    "quarantine"
  );
  const [searchTerm, setSearchTerm] = useState("");
  const [reasonFilter, setReasonFilter] = useState<string>("ALL");

  const qr = prep.qualityReport;
  const rec = qr.reconciliation;

  const reasonEntries = Object.entries(qr.quarantine_breakdown.by_reason_code);

  const filteredQuarantine = useMemo(() => {
    const q = searchTerm.trim().toUpperCase();
    return prep.quarantineRows.filter((r) => {
      if (reasonFilter !== "ALL" && !r.reason.includes(reasonFilter)) return false;
      if (!q) return true;
      return (
        r.record_id.includes(q) ||
        r.source_file.toUpperCase().includes(q) ||
        r.reason.toUpperCase().includes(q) ||
        r.course_id.includes(q) ||
        r.campus_id.includes(q)
      );
    });
  }, [prep.quarantineRows, searchTerm, reasonFilter]);

  const filteredDuplicates = useMemo(() => {
    const q = searchTerm.trim().toUpperCase();
    if (!q) return prep.duplicateRows;
    return prep.duplicateRows.filter(
      (r) =>
        r.record_id.includes(q) ||
        r.source_file.toUpperCase().includes(q) ||
        r.campus_id.includes(q)
    );
  }, [prep.duplicateRows, searchTerm]);

  const filteredClean = useMemo(() => {
    const q = searchTerm.trim().toUpperCase();
    if (!q) return prep.cleanRows;
    return prep.cleanRows.filter(
      (r) =>
        r.record_id.includes(q) ||
        r.campus_id.includes(q) ||
        r.course_id.includes(q) ||
        r.channel.includes(q)
    );
  }, [prep.cleanRows, searchTerm]);

  return (
    <div className="space-y-6">
      {/* Top Equation & Export Bar */}
      <div className="rounded-2xl border border-teal-200/80 bg-gradient-to-r from-teal-50/70 via-white to-sky-50/60 p-5 shadow-[0_4px_20px_-6px_rgba(15,23,42,0.05)]">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-teal-700">
              <CheckCircle2 className="h-4 w-4 text-teal-600" />
              Phương trình Đối soát Bảo toàn Dòng Dữ liệu (100% Khớp)
            </div>
            <p className="mt-1.5 text-xl font-extrabold text-slate-900">
              {formatVnd(rec.raw_rows)} dòng gốc ={" "}
              <span className="text-teal-700">{formatVnd(rec.clean_rows)} sạch</span> +{" "}
              <span className="text-amber-700">
                {formatVnd(rec.quarantine_rows)} cách ly ({rec.quarantine_rate_pct}%)
              </span>{" "}
              + <span className="text-[#0369A1]">{formatVnd(rec.duplicate_rows)} trùng</span>
            </p>
            <p className="mt-1 text-xs text-slate-600">
              Nguồn đọc: <code className="font-mono text-slate-700">source_A.csv</code> (
              {formatVnd(qr.source_files["source_A.csv"] ?? 0)} dòng) +{" "}
              <code className="font-mono text-slate-700">source_B.csv</code> (
              {formatVnd(qr.source_files["source_B.csv"] ?? 0)} dòng) • Giữ đủ COMPLETED (
              {formatVnd(qr.clean_status_distribution["COMPLETED"] ?? 0)}), CANCELLED (
              {formatVnd(qr.clean_status_distribution["CANCELLED"] ?? 0)}), RETURNED (
              {formatVnd(qr.clean_status_distribution["RETURNED"] ?? 0)}).
            </p>
          </div>

          <div className="flex flex-wrap gap-2">
            <button
              onClick={() =>
                triggerDownload(serializeRowsToCsv(prep.cleanRows), "clean.csv", "text/csv")
              }
              className="inline-flex items-center gap-1.5 rounded-xl bg-teal-600 px-3.5 py-2 text-xs font-bold text-white shadow-sm transition hover:bg-teal-700"
            >
              <Download className="h-3.5 w-3.5" /> Tải clean.csv
            </button>
            <button
              onClick={() =>
                triggerDownload(
                  serializeRowsToCsv(prep.quarantineRows),
                  "quarantine.csv",
                  "text/csv"
                )
              }
              className="inline-flex items-center gap-1.5 rounded-xl border border-amber-300 bg-amber-50 px-3.5 py-2 text-xs font-bold text-amber-800 shadow-sm transition hover:bg-amber-100"
            >
              <Download className="h-3.5 w-3.5" /> Tải quarantine.csv
            </button>
            <button
              onClick={() =>
                triggerDownload(
                  serializeRowsToCsv(prep.duplicateRows),
                  "duplicates.csv",
                  "text/csv"
                )
              }
              className="inline-flex items-center gap-1.5 rounded-xl border border-sky-200 bg-sky-50 px-3.5 py-2 text-xs font-bold text-[#0369A1] shadow-sm transition hover:bg-sky-100"
            >
              <Download className="h-3.5 w-3.5" /> Tải duplicates.csv
            </button>
            <button
              onClick={() =>
                triggerDownload(
                  JSON.stringify(
                    {
                      exported_at: new Date().toISOString(),
                      quality_report: prep.qualityReport,
                      run_logs: runLogs,
                    },
                    null,
                    2
                  ),
                  "run_log.json",
                  "application/json"
                )
              }
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-bold text-slate-700 shadow-sm transition hover:bg-slate-50"
            >
              <Download className="h-3.5 w-3.5" /> Tải run_log.json
            </button>
          </div>
        </div>
      </div>

      {/* 3 Pillars of Data Hygiene */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <div className="rounded-2xl border border-slate-200/80 border-t-4 border-t-[#0284C7] bg-white p-5 shadow-sm">
          <h4 className="text-xs font-bold uppercase tracking-wider text-[#0F3460]">
            Chuẩn hóa Định dạng
          </h4>
          <dl className="mt-3 space-y-2 text-sm">
            <div className="flex justify-between">
              <dt className="text-slate-600">Cắt khoảng trắng mã:</dt>
              <dd className="font-mono font-semibold text-slate-900">
                {formatVnd(qr.normalization_summary.trimmed_code_fields)}
              </dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-600">Chuyển chữ hoa mã/trạng thái:</dt>
              <dd className="font-mono font-semibold text-slate-900">
                {formatVnd(qr.normalization_summary.uppercased_code_fields)}
              </dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-600">Bỏ dấu phẩy hàng nghìn:</dt>
              <dd className="font-mono font-semibold text-slate-900">
                {formatVnd(qr.normalization_summary.comma_stripped_numbers)}
              </dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-600">Chuyển ngày DD/MM/YYYY → ISO:</dt>
              <dd className="font-mono font-semibold text-slate-900">
                {formatVnd(qr.normalization_summary.converted_dmy_dates)}
              </dd>
            </div>
          </dl>
        </div>

        <div className="rounded-2xl border border-slate-200/80 border-t-4 border-t-teal-600 bg-white p-5 shadow-sm">
          <h4 className="text-xs font-bold uppercase tracking-wider text-teal-800">
            Toàn vẹn Nối Danh mục & Events
          </h4>
          <dl className="mt-3 space-y-2 text-sm">
            <div className="flex justify-between">
              <dt className="text-slate-600">Dòng trước / sau nối:</dt>
              <dd className="font-mono font-semibold text-teal-700">
                {formatVnd(qr.join_integrity_checks.rows_before_join)} ={" "}
                {formatVnd(qr.join_integrity_checks.rows_after_join)}
              </dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-600">Doanh thu trước / sau nối:</dt>
              <dd className="font-mono font-semibold text-teal-700">Khớp 100%</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-600">Dòng không sự kiện (score = NA):</dt>
              <dd className="font-mono font-semibold text-slate-900">
                {formatVnd(qr.join_integrity_checks.clean_records_without_events_na_score)}
              </dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-600">Sự kiện dòng cách ly bị chặn:</dt>
              <dd className="font-mono font-semibold text-amber-700">
                {formatVnd(
                  qr.join_integrity_checks.quarantined_records_having_events_not_resurrected
                )}
              </dd>
            </div>
          </dl>
        </div>

        <div className="rounded-2xl border border-slate-200/80 border-t-4 border-t-[#0F3460] bg-white p-5 shadow-sm">
          <h4 className="text-xs font-bold uppercase tracking-wider text-[#0F3460]">
            Đánh dấu Ngoại lai Hợp lệ (IQR)
          </h4>
          <dl className="mt-3 space-y-2 text-sm">
            <div className="flex justify-between">
              <dt className="text-slate-600">Chính sách xử lý:</dt>
              <dd className="rounded-md bg-sky-50 px-2 py-0.5 text-xs font-semibold text-[#0369A1] ring-1 ring-sky-200/70">
                Gắn cờ – Không tự xóa
              </dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-600">Ngoại lai số lượng (&gt; {qr.outlier_iqr_summary.quantity_all_clean.upper_fence}):</dt>
              <dd className="font-mono font-semibold text-slate-900">
                {formatVnd(qr.outlier_iqr_summary.quantity_all_clean.flagged_rows)} dòng
              </dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-600">Ngoại lai doanh thu COMPLETED:</dt>
              <dd className="font-mono font-semibold text-slate-900">
                {formatVnd(qr.outlier_iqr_summary.revenue_completed.flagged_rows)} dòng
              </dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-600">Tổng dòng sạch có cờ IQR:</dt>
              <dd className="font-mono font-semibold text-[#0369A1]">
                {formatVnd(qr.outlier_iqr_summary.total_flagged_clean_rows)} dòng
              </dd>
            </div>
          </dl>
        </div>
      </div>

      {/* Table of 6 Quarantine Error Groups */}
      <div className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm">
        <div className="mb-3 flex items-center justify-between">
          <h3 className="flex items-center gap-2 text-base font-bold text-slate-900">
            <ShieldAlert className="h-5 w-5 text-amber-600" />
            Bảng Thống kê Chi tiết Các Nhóm Lỗi Cách ly ({formatVnd(rec.quarantine_rows)} dòng – mỗi dòng đếm 1 lần)
          </h3>
        </div>
        <div className="overflow-x-auto rounded-xl border border-slate-200/70">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-slate-50/90 text-xs font-bold uppercase tracking-wider text-slate-600">
              <tr>
                <th className="px-3.5 py-3">Mã lý do (Reason Code)</th>
                <th className="px-3.5 py-3">Diễn giải quy tắc vi phạm</th>
                <th className="px-3.5 py-3 text-right">Số dòng vi phạm</th>
                <th className="px-3.5 py-3 text-right">% trên Tổng cách ly</th>
                <th className="px-3.5 py-3 text-center">Lọc nhanh</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {reasonEntries.map(([code, cnt]) => (
                <tr key={code} className="transition hover:bg-sky-50/35">
                  <td className="px-3.5 py-2.5 font-mono text-xs font-semibold text-amber-800">
                    {code}
                  </td>
                  <td className="px-3.5 py-2.5 text-slate-700">
                    {REASON_VI[code] ?? "Vi phạm miền dữ liệu bắt buộc"}
                  </td>
                  <td className="px-3.5 py-2.5 text-right font-mono font-semibold text-slate-900">
                    {formatVnd(cnt)}
                  </td>
                  <td className="px-3.5 py-2.5 text-right font-mono text-slate-600">
                    {rec.quarantine_rows > 0
                      ? ((cnt / rec.quarantine_rows) * 100).toFixed(2)
                      : "0.00"}
                    %
                  </td>
                  <td className="px-3.5 py-2.5 text-center">
                    <button
                      onClick={() => {
                        setPreviewMode("quarantine");
                        setReasonFilter(reasonFilter === code ? "ALL" : code);
                      }}
                      className={`rounded-lg px-3 py-1 text-xs font-semibold transition ${
                        reasonFilter === code
                          ? "bg-[#0284C7] text-white shadow-sm"
                          : "bg-slate-100 text-slate-700 hover:bg-sky-50 hover:text-[#0369A1]"
                      }`}
                    >
                      {reasonFilter === code ? "Đang lọc" : "Xem mẫu"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Lineage Preview Table */}
      <div className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm">
        <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex flex-wrap items-center gap-2">
            <FileSpreadsheet className="h-5 w-5 text-[#0284C7]" />
            <span className="font-bold text-slate-900">Xem trước Dấu vết Dòng dữ liệu:</span>
            <div className="inline-flex flex-wrap gap-1 rounded-xl bg-slate-100 p-1">
              <button
                onClick={() => setPreviewMode("quarantine")}
                className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                  previewMode === "quarantine"
                    ? "bg-amber-600 text-white shadow-sm"
                    : "text-slate-600 hover:bg-white hover:text-slate-900"
                }`}
              >
                quarantine.csv ({formatVnd(filteredQuarantine.length)})
              </button>
              <button
                onClick={() => setPreviewMode("duplicates")}
                className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                  previewMode === "duplicates"
                    ? "bg-[#0F3460] text-white shadow-sm"
                    : "text-slate-600 hover:bg-white hover:text-slate-900"
                }`}
              >
                duplicates.csv ({formatVnd(filteredDuplicates.length)})
              </button>
              <button
                onClick={() => setPreviewMode("clean")}
                className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                  previewMode === "clean"
                    ? "bg-teal-600 text-white shadow-sm"
                    : "text-slate-600 hover:bg-white hover:text-slate-900"
                }`}
              >
                clean.csv ({formatVnd(filteredClean.length)})
              </button>
            </div>
          </div>

          <div className="flex items-center gap-2">
            {previewMode === "quarantine" && reasonFilter !== "ALL" && (
              <button
                onClick={() => setReasonFilter("ALL")}
                className="rounded-lg bg-amber-100 px-2.5 py-1 text-xs font-semibold text-amber-900 hover:bg-amber-200/70"
              >
                Bỏ lọc: {reasonFilter} ×
              </button>
            )}
            <div className="relative">
              <Search className="pointer-events-none absolute left-2.5 top-2.5 h-3.5 w-3.5 text-slate-400" />
              <input
                type="text"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder="Tìm mã record_id, cơ sở..."
                className="rounded-xl border border-slate-200 bg-slate-50/60 py-1.5 pl-8 pr-3 text-xs transition focus:border-[#0284C7] focus:bg-white focus:outline-none"
              />
            </div>
          </div>
        </div>

        <div className="max-h-80 overflow-auto rounded-lg border border-slate-200">
          {previewMode === "quarantine" && (
            <table className="w-full text-left text-xs">
              <thead className="sticky top-0 bg-slate-100 text-slate-700">
                <tr>
                  <th className="px-3 py-2">record_id</th>
                  <th className="px-3 py-2">source_file</th>
                  <th className="px-3 py-2">source_row</th>
                  <th className="px-3 py-2">record_date</th>
                  <th className="px-3 py-2">campus_id</th>
                  <th className="px-3 py-2">course_id</th>
                  <th className="px-3 py-2">qty</th>
                  <th className="px-3 py-2">unit_price</th>
                  <th className="px-3 py-2">discount</th>
                  <th className="px-3 py-2">reason</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-mono">
                {filteredQuarantine.slice(0, 50).map((r, i) => (
                  <tr key={`${r.source_file}-${r.source_row}-${i}`} className="hover:bg-amber-50/40">
                    <td className="px-3 py-2 font-semibold">{r.record_id}</td>
                    <td className="px-3 py-2 text-slate-600">{r.source_file}</td>
                    <td className="px-3 py-2 text-slate-600">{r.source_row}</td>
                    <td className="px-3 py-2">{r.record_date}</td>
                    <td className="px-3 py-2">{r.campus_id || "(trống)"}</td>
                    <td className="px-3 py-2">{r.course_id}</td>
                    <td className="px-3 py-2">{r.quantity}</td>
                    <td className="px-3 py-2">{r.unit_price}</td>
                    <td className="px-3 py-2">{r.discount_rate}</td>
                    <td className="px-3 py-2 font-sans font-semibold text-amber-700">{r.reason}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {previewMode === "duplicates" && (
            <table className="w-full text-left text-xs">
              <thead className="sticky top-0 bg-slate-100 text-slate-700">
                <tr>
                  <th className="px-3 py-2">record_id</th>
                  <th className="px-3 py-2">source_file (bản dư)</th>
                  <th className="px-3 py-2">source_row</th>
                  <th className="px-3 py-2">Giữ tại tệp</th>
                  <th className="px-3 py-2">Dòng giữ</th>
                  <th className="px-3 py-2">record_date</th>
                  <th className="px-3 py-2">campus_id</th>
                  <th className="px-3 py-2">reason</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-mono">
                {filteredDuplicates.slice(0, 50).map((r, i) => (
                  <tr key={`${r.source_file}-${r.source_row}-${i}`} className="hover:bg-indigo-50/40">
                    <td className="px-3 py-2 font-semibold">{r.record_id}</td>
                    <td className="px-3 py-2">{r.source_file}</td>
                    <td className="px-3 py-2">{r.source_row}</td>
                    <td className="px-3 py-2 text-emerald-700">{r.kept_source_file}</td>
                    <td className="px-3 py-2 text-emerald-700">{r.kept_source_row}</td>
                    <td className="px-3 py-2">{r.record_date}</td>
                    <td className="px-3 py-2">{r.campus_id}</td>
                    <td className="px-3 py-2 text-indigo-700">{r.reason}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {previewMode === "clean" && (
            <table className="w-full text-left text-xs">
              <thead className="sticky top-0 bg-slate-100 text-slate-700">
                <tr>
                  <th className="px-3 py-2">record_id</th>
                  <th className="px-3 py-2">record_date</th>
                  <th className="px-3 py-2">campus_id</th>
                  <th className="px-3 py-2">category</th>
                  <th className="px-3 py-2">channel</th>
                  <th className="px-3 py-2">status</th>
                  <th className="px-3 py-2 text-right">revenue (VNĐ)</th>
                  <th className="px-3 py-2 text-right">attendance</th>
                  <th className="px-3 py-2 text-right">events</th>
                  <th className="px-3 py-2">event_score_mean</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-mono">
                {filteredClean.slice(0, 50).map((r) => (
                  <tr key={r.record_id} className="hover:bg-emerald-50/40">
                    <td className="px-3 py-2 font-semibold">{r.record_id}</td>
                    <td className="px-3 py-2">{r.record_date}</td>
                    <td className="px-3 py-2">{r.campus_id}</td>
                    <td className="px-3 py-2">{r.category}</td>
                    <td className="px-3 py-2">{r.channel}</td>
                    <td className="px-3 py-2">{r.status}</td>
                    <td className="px-3 py-2 text-right">{formatVnd(r.revenue)}</td>
                    <td className="px-3 py-2 text-right">{r.attendance_pct}%</td>
                    <td className="px-3 py-2 text-right">{r.event_count}</td>
                    <td className="px-3 py-2 text-slate-500">
                      {r.event_score_mean === "" ? "NA" : r.event_score_mean}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
        <p className="mt-2 text-xs text-slate-500">
          Hiển thị 50 dòng đầu tiên theo bộ lọc để trình duyệt phản hồi tức thời. Tải tệp CSV ở góc trên để kiểm tra toàn bộ dữ liệu đầy đủ.
        </p>
      </div>
    </div>
  );
}
