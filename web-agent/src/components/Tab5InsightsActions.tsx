"use client";

import React from "react";
import { Download, Lightbulb, Target } from "lucide-react";
import { ActionRecommendation, FcaiInsight } from "@/lib/types";

interface Props {
  insights: FcaiInsight[];
  actions: ActionRecommendation[];
  markdownReport: string;
}

export default function Tab5InsightsActions({
  insights,
  actions,
  markdownReport,
}: Props) {
  const handleDownloadMd = () => {
    const blob = new Blob(["\ufeff" + markdownReport], {
      type: "text/markdown;charset=utf-8;",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "De_08_Insight_FCAI_Action_Report.md";
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 rounded-2xl border border-sky-200/80 bg-gradient-to-r from-sky-50/80 via-white to-cyan-50/50 p-5 shadow-sm sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h3 className="text-base font-bold text-slate-900">
            Tổng hợp 3 Insight Khung F-C-A-I & 2 Đề xuất Hành động Quản trị
          </h3>
          <p className="text-xs text-slate-600">
            Toàn bộ con số bên dưới được kết xuất động 100% từ kết quả tính toán tất định hiện hành trên trình duyệt (không văn bản tĩnh cố định).
          </p>
        </div>
        <button
          onClick={handleDownloadMd}
          className="inline-flex shrink-0 items-center gap-2 rounded-xl bg-gradient-to-r from-[#0284C7] to-[#0F3460] px-4 py-2.5 text-xs font-bold text-white shadow-sm transition hover:from-[#0369A1] hover:to-[#0B1F3A]"
        >
          <Download className="h-4 w-4" />
          Tải Báo cáo Phân tích (.md)
        </button>
      </div>

      {/* 3 F-C-A-I Insights */}
      <div className="space-y-4">
        <h4 className="flex items-center gap-2 text-sm font-bold uppercase tracking-wider text-[#0F3460]">
          <Lightbulb className="h-4 w-4 text-amber-500" />
          Ba Insight Trọng tâm theo Khung F – C – A – I
        </h4>
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
          {insights.map((ins, idx) => (
            <div
              key={ins.id}
              className="flex flex-col justify-between rounded-2xl border border-slate-200/80 border-t-4 border-t-[#0284C7] bg-white p-5 shadow-sm transition hover:shadow-md"
            >
              <div className="space-y-3.5">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="rounded-lg bg-[#0F3460] px-2.5 py-0.5 text-xs font-bold text-white">
                    Insight 0{idx + 1}
                  </span>
                  <span className="inline-flex items-center gap-1 rounded-full bg-teal-50 px-2.5 py-0.5 text-[11px] font-bold text-teal-800 ring-1 ring-teal-200">
                    ✓ High Confidence
                  </span>
                </div>
                <h5 className="text-sm font-bold leading-snug text-slate-900">{ins.title}</h5>
                <div className="space-y-2.5 text-xs leading-relaxed">
                  <div className="rounded-xl border-l-2 border-[#0284C7] bg-sky-50/60 p-3">
                    <span className="font-bold text-[#0369A1]">F – Finding (Phát hiện): </span>
                    <span className="text-slate-700">{ins.finding}</span>
                  </div>
                  <div className="rounded-xl border-l-2 border-amber-500 bg-amber-50/50 p-3">
                    <span className="font-bold text-amber-900">C – Cause (Nguyên nhân): </span>
                    <span className="text-slate-700">{ins.cause}</span>
                  </div>
                  <div className="rounded-xl border-l-2 border-[#0F3460] bg-slate-50/90 p-3">
                    <span className="font-bold text-[#0F3460]">A – Action (Hành động): </span>
                    <span className="text-slate-700">{ins.action}</span>
                  </div>
                  <div className="rounded-xl border-l-2 border-teal-600 bg-teal-50/60 p-3">
                    <span className="font-bold text-teal-900">I – Impact (Tác động): </span>
                    <span className="text-slate-700">{ins.impact}</span>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* 2 Action Recommendations */}
      <div className="space-y-4">
        <h4 className="flex items-center gap-2 text-sm font-bold uppercase tracking-wider text-[#0F3460]">
          <Target className="h-4 w-4 text-teal-600" />
          Hai Khuyến nghị Hành động Cụ thể (Đối tượng • Cách làm • KPI • Giới hạn)
        </h4>
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          {actions.map((act, idx) => (
            <div
              key={act.id}
              className="rounded-2xl border border-slate-200/80 border-t-4 border-t-teal-600 bg-white p-5 shadow-sm transition hover:shadow-md"
            >
              <div className="mb-2 inline-block rounded-lg bg-teal-50 px-2.5 py-0.5 text-xs font-bold text-teal-800 ring-1 ring-teal-200">
                Khuyến nghị Hành động 0{idx + 1}
              </div>
              <h5 className="text-base font-bold text-slate-900">{act.title}</h5>
              <dl className="mt-3.5 space-y-3 text-xs leading-relaxed">
                <div>
                  <dt className="font-bold text-[#0F3460]">1. Đối tượng & Phạm vi áp dụng:</dt>
                  <dd className="mt-0.5 text-slate-600">{act.targetScope}</dd>
                </div>
                <div>
                  <dt className="font-bold text-[#0F3460]">2. Cơ chế triển khai cụ thể:</dt>
                  <dd className="mt-0.5 text-slate-600">{act.concreteMechanism}</dd>
                </div>
                <div>
                  <dt className="font-bold text-teal-800">3. KPI theo dõi nghiệm thu:</dt>
                  <dd className="mt-0.5 font-medium text-teal-900">{act.trackingKpi}</dd>
                </div>
                <div className="rounded-xl border border-amber-200/90 bg-amber-50/60 p-3">
                  <dt className="font-bold text-amber-900">4. Giới hạn dữ liệu & Rào chắn rủi ro:</dt>
                  <dd className="mt-0.5 text-amber-950">{act.limitationAndGuardrail}</dd>
                </div>
              </dl>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
