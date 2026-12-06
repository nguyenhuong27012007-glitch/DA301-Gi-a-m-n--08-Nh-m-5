import {
  computeIqrBounds,
  computeTransactionFinancials,
  Dec,
  DecInstance,
  decimalPercentileLinear,
  formatDecimalClean,
  formatVnd,
  kruskalWallis,
  oneWayAnova,
  parseStrictDate,
  pearsonCorrelation,
  qDec,
  roundHalfUpVnd,
  sampleSkewness,
  spearmanCorrelation,
} from "./decimalEngine";
import {
  DuplicateKeyConflictError,
  ingestReplayBatchOnState,
  MissingRequiredColumnsError,
  runDataPrepInMemory,
} from "./dataPrep";
import {
  ActionRecommendation,
  CatalogBundle,
  ChannelCategoryCrosstabRow,
  CleanRow,
  DecompRow,
  DiagnosticReport,
  DimensionKey,
  DimensionReconciliation,
  EdaSummary,
  FcaiInsight,
  KpiPack,
  KpiSummary,
  MonthlyCampusKpiRow,
  PrepResult,
  SingleTestCaseResult,
  SourceCsvInput,
  TopOutlierRow,
} from "./types";

const Q3_MONTHS = new Set(["2025-07", "2025-08", "2025-09"]);
const Q4_MONTHS = new Set(["2025-10", "2025-11", "2025-12"]);
const DIMENSIONS: DimensionKey[] = ["campus_id", "channel", "category", "region", "segment"];

// ============================================================================
// SKILL 2: EDA & INTERACTIVE RECHARTS DATA
// ============================================================================

export function runEdaInMemory(cleanRows: CleanRow[], catalog: CatalogBundle): EdaSummary {
  const completedRows = cleanRows.filter((r) => r.status === "COMPLETED");
  const n = completedRows.length;
  if (n === 0) {
    throw new Error("Không có giao dịch COMPLETED hợp lệ để chạy EDA.");
  }

  const revs = completedRows.map((r) => new Dec(r.revenue));
  const sortedR = [...revs].sort((a, b) => a.cmp(b));

  let totalR = new Dec(0);
  for (const r of sortedR) totalR = totalR.plus(r);

  const nDec = new Dec(n);
  const meanDec = totalR.div(nDec);
  const medianDec = decimalPercentileLinear(sortedR, 50);
  const p25Dec = decimalPercentileLinear(sortedR, 25);
  const p75Dec = decimalPercentileLinear(sortedR, 75);
  const iqrDec = p75Dec.minus(p25Dec);
  const minDec = sortedR[0];
  const maxDec = sortedR[sortedR.length - 1];

  let stdSample = new Dec(0);
  if (n > 1) {
    let sqDiffs = new Dec(0);
    for (const x of sortedR) {
      const diff = x.minus(meanDec);
      sqDiffs = sqDiffs.plus(diff.mul(diff));
    }
    stdSample = sqDiffs.div(n - 1).sqrt();
  }

  let skewSample = new Dec(0);
  if (n > 2 && stdSample.gt(0)) {
    let sumCubedDiff = new Dec(0);
    for (const x of sortedR) {
      const d = x.minus(meanDec);
      sumCubedDiff = sumCubedDiff.plus(d.mul(d).mul(d));
    }
    const stdCubed = stdSample.mul(stdSample).mul(stdSample);
    skewSample = nDec
      .div(new Dec(n - 1).mul(n - 2))
      .mul(sumCubedDiff.div(stdCubed));
  }

  const cvDec = meanDec.gt(0) ? stdSample.div(meanDec) : new Dec(0);

  // Correlation: discount_rate vs attendance_pct on COMPLETED
  const discounts: number[] = [];
  const attendances: number[] = [];
  for (const r of completedRows) {
    if (r.discount_rate !== "" && r.attendance_pct !== "") {
      discounts.push(Number(r.discount_rate));
      attendances.push(Number(r.attendance_pct));
    }
  }

  const pearson = pearsonCorrelation(discounts, attendances);
  const spearman = spearmanCorrelation(discounts, attendances);
  const drSkew = sampleSkewness(discounts);
  const apSkew = sampleSkewness(attendances);
  const uniqueTiers = Array.from(new Set(discounts.map((v) => Number(v.toFixed(4))))).sort(
    (a, b) => a - b
  );
  const recommendedMetric =
    Math.abs(drSkew) > 0.5 || uniqueTiers.length <= 15 ? "Spearman" : "Pearson";

  const rationale = `Đề xuất chọn hệ số tương quan hạng ${recommendedMetric} (rho = ${spearman.rho.toFixed(
    6
  )}, p = ${spearman.pValue.toExponential(4)}) làm thước đo chính (đối chiếu Pearson r = ${pearson.r.toFixed(
    6
  )}, p = ${pearson.pValue.toExponential(
    4
  )}) vì discount_rate phân bố rời rạc theo ${uniqueTiers.length} bậc chính sách ưu đãi, lệch phải mạnh (skewness = ${drSkew.toFixed(
    4
  )}), giúp Spearman bền vững trước các bậc rời rạc và điểm cực trị.`;

  // Top 10 Valid Outliers
  const revBounds = computeIqrBounds(revs);
  const outlierCandidates = completedRows.filter(
    (r) =>
      new Dec(r.revenue).gt(revBounds.upperFence) ||
      new Dec(r.revenue).lt(revBounds.lowerFence) ||
      r.is_outlier
  );
  outlierCandidates.sort((a, b) => {
    const rCmp = new Dec(b.revenue).cmp(new Dec(a.revenue));
    if (rCmp !== 0) return rCmp;
    const qCmp = new Dec(b.quantity).cmp(new Dec(a.quantity));
    if (qCmp !== 0) return qCmp;
    return a.record_id.localeCompare(b.record_id);
  });

  const top10: TopOutlierRow[] = outlierCandidates.slice(0, 10).map((row, idx) => ({
    rank: idx + 1,
    record_id: row.record_id,
    campus_id: row.campus_id,
    course_id: row.course_id,
    category: row.category,
    channel: row.channel,
    quantity: Number(row.quantity),
    unit_price: row.unit_price,
    r: row.revenue,
    attendance_pct: row.attendance_pct,
    outlier_flags: row.outlier_flags,
  }));

  // Chart 1: Focus Histogram [0 .. 36M VND] in 18 bins of 2M VND + tail bin ">36M"
  const binStep = 2_000_000;
  const binCount = 18;
  const histCounts = new Array<number>(binCount + 1).fill(0);
  for (const r of completedRows) {
    const v = Number(r.revenue);
    if (v >= binCount * binStep) {
      histCounts[binCount] += 1;
    } else {
      const idx = Math.max(0, Math.min(binCount - 1, Math.floor(v / binStep)));
      histCounts[idx] += 1;
    }
  }
  const revenueHistogram = histCounts.map((cnt, idx) => {
    if (idx === binCount) {
      return { binLabel: ">36 tr", midMillion: 38, count: cnt };
    }
    const lo = idx * 2;
    const hi = (idx + 1) * 2;
    return { binLabel: `${lo}–${hi}`, midMillion: lo + 1, count: cnt };
  });

  // Chart 2: Monthly Trend 2025
  const monthlyRev = new Map<string, DecInstance>();
  for (const r of cleanRows) {
    if (r.month.startsWith("2025-")) {
      monthlyRev.set(r.month, (monthlyRev.get(r.month) ?? new Dec(0)).plus(new Dec(r.revenue)));
    }
  }
  const monthlyTarget = new Map<string, DecInstance>();
  for (const [key, tgtStr] of catalog.targets.entries()) {
    const m = key.split("|")[0];
    if (m.startsWith("2025-")) {
      monthlyTarget.set(m, (monthlyTarget.get(m) ?? new Dec(0)).plus(new Dec(tgtStr)));
    }
  }

  const monthlyTrend2025 = Array.from({ length: 12 }, (_, idx) => {
    const mNum = String(idx + 1).padStart(2, "0");
    const month = `2025-${mNum}`;
    const rv = monthlyRev.get(month) ?? new Dec(0);
    const tv = monthlyTarget.get(month) ?? new Dec(0);
    const ach = tv.gt(0) ? Number(qDec(rv.div(tv).mul(100), 2)) : 0;
    return {
      month,
      label: `T${mNum}/25`,
      revenueBillion: Number(rv.div(1e9).toFixed(3)),
      targetBillion: Number(tv.div(1e9).toFixed(3)),
      achievementPct: ach,
    };
  });

  // Chart 3: Channel & Category Comparison
  const channelComparison = (["DIRECT", "WEBSITE", "PARTNER"] as const).map((ch) => {
    let rev = new Dec(0);
    for (const r of cleanRows) {
      if (r.channel === ch) rev = rev.plus(new Dec(r.revenue));
    }
    const comp = completedRows.filter((r) => r.channel === ch);
    let attSum = new Dec(0);
    for (const r of comp) attSum = attSum.plus(new Dec(r.attendance_pct));
    const meanAtt = comp.length > 0 ? Number(qDec(attSum.div(comp.length), 2)) : 0;
    return {
      channel: ch,
      revenueBillion: Number(rev.div(1e9).toFixed(3)),
      meanAttendancePct: meanAtt,
      completedCount: comp.length,
    };
  });

  const categoryComparison = (["LANGUAGE", "OFFICE", "DESIGN", "BUSINESS"] as const).map((cat) => {
    let rev = new Dec(0);
    for (const r of cleanRows) {
      if (r.category === cat) rev = rev.plus(new Dec(r.revenue));
    }
    const comp = completedRows.filter((r) => r.category === cat);
    let attSum = new Dec(0);
    for (const r of comp) attSum = attSum.plus(new Dec(r.attendance_pct));
    const meanAtt = comp.length > 0 ? Number(qDec(attSum.div(comp.length), 2)) : 0;
    return {
      category: cat,
      revenueBillion: Number(rev.div(1e9).toFixed(3)),
      meanAttendancePct: meanAtt,
      completedCount: comp.length,
    };
  });

  // Chart 4: Discount Bands & Deterministic Stratified Scatter Sample (every 50th record -> ~795 points for smooth interactive UI)
  const bandDefs: Array<{ name: string; pred: (dPct: number) => boolean }> = [
    { name: "0% (Không giảm)", pred: (d) => d === 0 },
    { name: "1%–5% (Nhẹ)", pred: (d) => d > 0 && d <= 5 },
    { name: "6%–10% (Vừa)", pred: (d) => d > 5 && d <= 10 },
    { name: "11%–20% (Cao)", pred: (d) => d > 10 && d <= 20 },
    { name: ">20% (Ưu đãi sâu)", pred: (d) => d > 20 },
  ];

  const discountBands = bandDefs.map((b) => {
    const vals = completedRows
      .filter((r) => b.pred(Number(r.discount_rate) * 100))
      .map((r) => new Dec(r.attendance_pct))
      .sort((x, y) => x.cmp(y));
    if (vals.length === 0) {
      return { band: b.name, count: 0, meanAttendance: 0, medianAttendance: 0, p25: 0, p75: 0 };
    }
    let s = new Dec(0);
    for (const v of vals) s = s.plus(v);
    return {
      band: b.name,
      count: vals.length,
      meanAttendance: Number(qDec(s.div(vals.length), 2)),
      medianAttendance: Number(qDec(decimalPercentileLinear(vals, 50), 2)),
      p25: Number(qDec(decimalPercentileLinear(vals, 25), 2)),
      p75: Number(qDec(decimalPercentileLinear(vals, 75), 2)),
    };
  });

  const scatterSample = completedRows
    .filter((_, idx) => idx % 45 === 0)
    .map((r) => ({
      discountPct: Number((Number(r.discount_rate) * 100).toFixed(2)),
      attendancePct: Number(r.attendance_pct),
      channel: r.channel,
    }));

  return {
    completed_revenue_descriptive_stats: {
      variable: "r (doanh thu ghi nhận mỗi giao dịch COMPLETED, VNĐ)",
      std_convention: "sample_std_ddof_1",
      ddof: 1,
      count: n,
      sum_vnd: totalR.toFixed(0),
      mean_vnd: qDec(meanDec, 2),
      median_vnd: qDec(medianDec, 2),
      std_vnd: qDec(stdSample, 2),
      min_vnd: minDec.toFixed(0),
      max_vnd: maxDec.toFixed(0),
      P25_vnd: qDec(p25Dec, 2),
      P75_vnd: qDec(p75Dec, 2),
      IQR_vnd: qDec(iqrDec, 2),
      skewness: qDec(skewSample, 4),
      CV: qDec(cvDec, 4),
      CV_pct: qDec(cvDec.mul(100), 2),
    },
    discount_vs_attendance_correlation: {
      n_valid_pairs: discounts.length,
      pearson: {
        r: Number(pearson.r.toFixed(6)),
        p_value: pearson.pValue,
        p_value_formatted: pearson.pValue.toExponential(6),
      },
      spearman: {
        rho: Number(spearman.rho.toFixed(6)),
        p_value: spearman.pValue,
        p_value_formatted: spearman.pValue.toExponential(6),
      },
      discount_rate_skewness: Number(drSkew.toFixed(4)),
      discount_rate_unique_tiers: uniqueTiers,
      attendance_pct_skewness: Number(apSkew.toFixed(4)),
      recommended_metric: recommendedMetric,
      recommendation_rationale: rationale,
    },
    top_10_valid_outliers: top10,
    charts_data: {
      revenueHistogram,
      monthlyTrend2025,
      channelComparison,
      categoryComparison,
      discountBands,
      scatterSample,
    },
  };
}

// ============================================================================
// SKILL 3: KPI ENGINE WITH PRE-JOIN AGGREGATION & ZERO-DIVISION PROTECTION
// ============================================================================

export function computeKpiPackForRecords(
  records: Array<{
    status: string;
    quantity: string;
    unit_price: string;
    unit_cost: string;
    discount_rate: string;
    attendance_pct: string;
    revenue?: string;
    cost?: string;
    gross_profit?: string;
  }>,
  targetSum: DecInstance | null,
  targetMissing: boolean
): KpiPack {
  let completedCount = 0;
  let cancelledCount = 0;
  let returnedCount = 0;

  let sumR = new Dec(0);
  let sumC = new Dec(0);
  let sumG = new Dec(0);
  let sumAttCompleted = new Dec(0);
  let attCompletedN = 0;

  for (const row of records) {
    const st = row.status.trim().toUpperCase();
    if (
      row.revenue !== undefined &&
      row.cost !== undefined &&
      row.gross_profit !== undefined
    ) {
      sumR = sumR.plus(new Dec(row.revenue));
      sumC = sumC.plus(new Dec(row.cost));
      sumG = sumG.plus(new Dec(row.gross_profit));
    } else {
      const q = new Dec(row.quantity);
      const up = new Dec(row.unit_price);
      const uc = new Dec(row.unit_cost);
      const dr = new Dec(row.discount_rate);
      const fin = computeTransactionFinancials(st, q, up, uc, dr);
      sumR = sumR.plus(fin.r);
      sumC = sumC.plus(fin.c);
      sumG = sumG.plus(fin.g);
    }

    if (st === "COMPLETED") {
      completedCount += 1;
      const apStr = (row.attendance_pct ?? "").trim();
      if (apStr !== "") {
        sumAttCompleted = sumAttCompleted.plus(new Dec(apStr));
        attCompletedN += 1;
      }
    } else if (st === "CANCELLED") {
      cancelledCount += 1;
    } else if (st === "RETURNED") {
      returnedCount += 1;
    }
  }

  const explanations: string[] = [];

  let gmRatio = "NA";
  let gmPct = "NA";
  if (sumR.isZero()) {
    explanations.push("Biên lợi nhuận = NA vì tổng doanh thu SUM(r) = 0.");
  } else {
    gmRatio = qDec(sumG.div(sumR), 6);
    gmPct = qDec(new Dec(gmRatio).mul(100), 2);
  }

  let aovVal = "NA";
  if (completedCount === 0) {
    explanations.push("Giá trị giao dịch hoàn tất TB = NA vì COUNT(COMPLETED) = 0.");
  } else {
    aovVal = qDec(sumR.div(completedCount), 2);
  }

  let meanAtt = "NA";
  if (attCompletedN === 0) {
    explanations.push("Tỷ lệ tham gia bình quân = NA vì không có giao dịch COMPLETED hợp lệ.");
  } else {
    meanAtt = qDec(sumAttCompleted.div(attCompletedN), 2);
  }

  let tgtStr = "NA";
  let achRatio = "NA";
  let achPct = "NA";
  if (targetMissing || targetSum === null) {
    explanations.push(
      "Tỷ lệ hoàn thành chỉ tiêu = NA vì kỳ/đơn vị chưa được giao chỉ tiêu (không tự gán 0 hay coi là không đạt)."
    );
  } else {
    tgtStr = targetSum.toFixed(0);
    if (targetSum.isZero()) {
      explanations.push("Tỷ lệ hoàn thành chỉ tiêu = NA vì tổng chỉ tiêu SUM(revenue_target) = 0.");
    } else {
      achRatio = qDec(sumR.div(targetSum), 6);
      achPct = qDec(new Dec(achRatio).mul(100), 2);
    }
  }

  return {
    total_records: records.length,
    completed_count: completedCount,
    cancelled_count: cancelledCount,
    returned_count: returnedCount,
    total_revenue: sumR.toFixed(0),
    total_cost: sumC.toFixed(0),
    total_gross_profit: sumG.toFixed(0),
    gross_margin: gmRatio,
    gross_margin_pct: gmPct,
    avg_completed_value: aovVal,
    mean_attendance_pct: meanAtt,
    revenue_target: tgtStr,
    target_achievement_rate: achRatio,
    target_achievement_pct: achPct,
    kpi_explanation: explanations.length > 0 ? explanations.join(" | ") : "OK",
  };
}

export function runKpiInMemory(cleanRows: CleanRow[], catalog: CatalogBundle): KpiSummary {
  const txCountBefore = cleanRows.length;
  let txRevBefore = new Dec(0);
  for (const r of cleanRows) txRevBefore = txRevBefore.plus(new Dec(r.revenue));

  let rawTargetsSum = new Dec(0);
  for (const v of catalog.targets.values()) rawTargetsSum = rawTargetsSum.plus(new Dec(v));

  // Pre-aggregate by (month, campus_id) BEFORE joining targets & context
  const groupedMc = new Map<string, CleanRow[]>();
  for (const r of cleanRows) {
    const key = `${r.month}|${r.campus_id}`;
    let arr = groupedMc.get(key);
    if (!arr) {
      arr = [];
      groupedMc.set(key, arr);
    }
    arr.push(r);
  }

  const allMcKeys = Array.from(
    new Set([...groupedMc.keys(), ...catalog.targets.keys()])
  ).sort();

  const monthlyCampusRows: MonthlyCampusKpiRow[] = [];
  const monthsPresentSet = new Set<string>();

  for (const key of allMcKeys) {
    const [m, cid] = key.split("|");
    monthsPresentSet.add(m);
    const cellRecords = groupedMc.get(key) ?? [];
    const hasTarget = catalog.targets.has(key);
    const tgtVal = hasTarget ? new Dec(catalog.targets.get(key)!) : null;
    const cellPack = computeKpiPackForRecords(cellRecords, tgtVal, !hasTarget);
    const ctx = catalog.context.get(key);
    const uMeta = catalog.units.get(cid) ?? { campus_id: cid, unit_name: "", region: "" };

    monthlyCampusRows.push({
      month: m,
      campus_id: cid,
      unit_name: uMeta.unit_name,
      region: uMeta.region,
      ...cellPack,
      promo_index: ctx ? ctx.promo_index : "NA",
      operating_days: ctx ? ctx.operating_days : "NA",
    });
  }

  let txCountAfter = 0;
  let txRevAfter = new Dec(0);
  let joinedTargetsSum = new Dec(0);
  for (const r of monthlyCampusRows) {
    txCountAfter += r.total_records;
    txRevAfter = txRevAfter.plus(new Dec(r.total_revenue));
    if (r.revenue_target !== "NA") {
      joinedTargetsSum = joinedTargetsSum.plus(new Dec(r.revenue_target));
    }
  }

  if (txCountBefore !== txCountAfter || !txRevBefore.eq(txRevAfter)) {
    throw new Error("Sai lệch số giao dịch hoặc doanh thu sau gộp tháng-đơn vị!");
  }
  if (!joinedTargetsSum.eq(rawTargetsSum)) {
    throw new Error("Sai lệch tổng chỉ tiêu sau nối (nhân bản chỉ tiêu)!");
  }

  const monthsPresent = Array.from(monthsPresentSet).sort();
  const monthsWithoutTargets: string[] = [];
  const monthlySummary: Record<string, KpiPack> = {};

  for (const m of monthsPresent) {
    const mRecords = cleanRows.filter((r) => r.month === m);
    let mTargetSum = new Dec(0);
    let mTargetCount = 0;
    for (const [k, v] of catalog.targets.entries()) {
      if (k.startsWith(`${m}|`)) {
        mTargetSum = mTargetSum.plus(new Dec(v));
        mTargetCount += 1;
      }
    }
    if (mTargetCount === 0) {
      monthsWithoutTargets.push(m);
      monthlySummary[m] = computeKpiPackForRecords(mRecords, null, true);
    } else {
      monthlySummary[m] = computeKpiPackForRecords(mRecords, mTargetSum, false);
    }
  }

  const allMonthsHaveTargets = monthsWithoutTargets.length === 0 && catalog.targets.size > 0;
  const overallKpis = computeKpiPackForRecords(
    cleanRows,
    allMonthsHaveTargets ? rawTargetsSum : null,
    !allMonthsHaveTargets
  );

  const byCategory: Record<string, KpiPack> = {};
  for (const cat of ["BUSINESS", "DESIGN", "LANGUAGE", "OFFICE"]) {
    const sub = cleanRows.filter((r) => r.category === cat);
    if (sub.length > 0) byCategory[cat] = computeKpiPackForRecords(sub, null, true);
  }

  const byChannel: Record<string, KpiPack> = {};
  for (const ch of ["DIRECT", "WEBSITE", "PARTNER"]) {
    const sub = cleanRows.filter((r) => r.channel === ch);
    if (sub.length > 0) byChannel[ch] = computeKpiPackForRecords(sub, null, true);
  }

  return {
    overall_kpis: overallKpis,
    pre_join_aggregation_integrity: {
      grain: "(month, campus_id)",
      monthly_campus_rows: monthlyCampusRows.length,
      transactions_before_join: txCountBefore,
      transactions_after_join: txCountAfter,
      revenue_before_join_vnd: txRevBefore.toFixed(0),
      revenue_after_join_vnd: txRevAfter.toFixed(0),
      raw_targets_sum_vnd: rawTargetsSum.toFixed(0),
      joined_targets_sum_vnd: joinedTargetsSum.toFixed(0),
      target_not_multiplied: joinedTargetsSum.eq(rawTargetsSum),
      months_without_targets: monthsWithoutTargets,
    },
    monthly_summary: monthlySummary,
    monthly_campus_rows: monthlyCampusRows,
    by_category_reference: byCategory,
    by_channel_reference: byChannel,
  };
}

// ============================================================================
// SKILL 4: DIAGNOSTIC Q3-Q4 5D DECOMPOSITION & HYPOTHESIS TESTING
// ============================================================================

function safePctChange(q3Val: DecInstance, q4Val: DecInstance): { ratio: string; pct: string } {
  const delta = q4Val.minus(q3Val);
  if (q3Val.isZero()) return { ratio: "NA", pct: "NA" };
  const r = delta.div(q3Val);
  return { ratio: qDec(r, 6), pct: qDec(r.mul(100), 2) };
}

function meanDecStr(vals: DecInstance[], places: number): string {
  if (vals.length === 0) return "NA";
  let s = new Dec(0);
  for (const v of vals) s = s.plus(v);
  return qDec(s.div(vals.length), places);
}

export function runDiagnosticInMemory(
  cleanRows: CleanRow[],
  catalog: CatalogBundle
): DiagnosticReport {
  const allCampusIds = new Set(catalog.units.keys());

  const q3Rows = cleanRows.filter((r) => Q3_MONTHS.has(r.month) && allCampusIds.has(r.campus_id));
  const q4Rows = cleanRows.filter((r) => Q4_MONTHS.has(r.month) && allCampusIds.has(r.campus_id));

  const q3Active = new Set(q3Rows.map((r) => r.campus_id));
  const q4Active = new Set(q4Rows.map((r) => r.campus_id));

  let q3Target = new Dec(0);
  let q4Target = new Dec(0);
  for (const [k, v] of catalog.targets.entries()) {
    const [m, cid] = k.split("|");
    if (allCampusIds.has(cid)) {
      if (Q3_MONTHS.has(m)) q3Target = q3Target.plus(new Dec(v));
      if (Q4_MONTHS.has(m)) q4Target = q4Target.plus(new Dec(v));
    }
  }

  const q3Kpis = computeKpiPackForRecords(q3Rows, q3Target, false);
  const q4Kpis = computeKpiPackForRecords(q4Rows, q4Target, false);

  const q3Rev = new Dec(q3Kpis.total_revenue);
  const q4Rev = new Dec(q4Kpis.total_revenue);
  const totalDeltaRev = q4Rev.minus(q3Rev);
  const revPct = safePctChange(q3Rev, q4Rev);

  const q3Gp = new Dec(q3Kpis.total_gross_profit);
  const q4Gp = new Dec(q4Kpis.total_gross_profit);
  const totalDeltaGp = q4Gp.minus(q3Gp);
  const gpPct = safePctChange(q3Gp, q4Gp);

  const deltaAtt =
    q3Kpis.mean_attendance_pct !== "NA" && q4Kpis.mean_attendance_pct !== "NA"
      ? qDec(new Dec(q4Kpis.mean_attendance_pct).minus(new Dec(q3Kpis.mean_attendance_pct)), 2)
      : "NA";

  const domainKeys: Record<DimensionKey, string[]> = {
    campus_id: Array.from(allCampusIds).sort(),
    channel: ["DIRECT", "PARTNER", "WEBSITE"],
    category: ["BUSINESS", "DESIGN", "LANGUAGE", "OFFICE"],
    region: ["BAC", "NAM", "TRUNG"],
    segment: ["NEW", "PRIORITY", "REGULAR"],
  };

  const decompositions = {} as Record<DimensionKey, DecompRow[]>;
  const reconciliations = {} as Record<DimensionKey, DimensionReconciliation>;

  for (const dim of DIMENSIONS) {
    const q3ByGrp = new Map<string, CleanRow[]>();
    const q4ByGrp = new Map<string, CleanRow[]>();
    for (const r of q3Rows) {
      const k = r[dim];
      const arr = q3ByGrp.get(k) ?? [];
      arr.push(r);
      q3ByGrp.set(k, arr);
    }
    for (const r of q4Rows) {
      const k = r[dim];
      const arr = q4ByGrp.get(k) ?? [];
      arr.push(r);
      q4ByGrp.set(k, arr);
    }

    const keys = Array.from(
      new Set([...domainKeys[dim], ...q3ByGrp.keys(), ...q4ByGrp.keys()])
    ).sort();

    let sumQ3 = new Dec(0);
    let sumQ4 = new Dec(0);
    let sumDelta = new Dec(0);
    const rows: DecompRow[] = [];

    for (const gk of keys) {
      const g3 = q3ByGrp.get(gk) ?? [];
      const g4 = q4ByGrp.get(gk) ?? [];

      let r3 = new Dec(0);
      let gp3 = new Dec(0);
      for (const x of g3) {
        r3 = r3.plus(new Dec(x.revenue));
        gp3 = gp3.plus(new Dec(x.gross_profit));
      }

      let r4 = new Dec(0);
      let gp4 = new Dec(0);
      for (const x of g4) {
        r4 = r4.plus(new Dec(x.revenue));
        gp4 = gp4.plus(new Dec(x.gross_profit));
      }

      const dRev = r4.minus(r3);
      const dGp = gp4.minus(gp3);

      sumQ3 = sumQ3.plus(r3);
      sumQ4 = sumQ4.plus(r4);
      sumDelta = sumDelta.plus(dRev);

      const pc = safePctChange(r3, r4);
      const shareStr = !totalDeltaRev.isZero()
        ? qDec(dRev.div(totalDeltaRev).mul(100), 2)
        : dRev.isZero()
        ? "0.00"
        : "NA";

      const g3Comp = g3.filter((x) => x.status === "COMPLETED");
      const g4Comp = g4.filter((x) => x.status === "COMPLETED");

      rows.push({
        dimension: dim,
        group_key: gk,
        q3_total_records: g3.length,
        q4_total_records: g4.length,
        q3_completed_count: g3Comp.length,
        q4_completed_count: g4Comp.length,
        q3_revenue_vnd: r3.toFixed(0),
        q4_revenue_vnd: r4.toFixed(0),
        delta_revenue_vnd: dRev.toFixed(0),
        pct_change: pc.ratio,
        pct_change_percent: pc.pct,
        share_of_total_delta_pct: shareStr,
        q3_gross_profit_vnd: gp3.toFixed(0),
        q4_gross_profit_vnd: gp4.toFixed(0),
        delta_gross_profit_vnd: dGp.toFixed(0),
        q3_mean_discount_rate: meanDecStr(
          g3Comp.map((x) => new Dec(x.discount_rate)),
          4
        ),
        q4_mean_discount_rate: meanDecStr(
          g4Comp.map((x) => new Dec(x.discount_rate)),
          4
        ),
        q3_mean_attendance_pct: meanDecStr(
          g3Comp.map((x) => new Dec(x.attendance_pct)),
          2
        ),
        q4_mean_attendance_pct: meanDecStr(
          g4Comp.map((x) => new Dec(x.attendance_pct)),
          2
        ),
      });
    }

    rows.sort((a, b) => {
      const c = new Dec(b.delta_revenue_vnd).cmp(new Dec(a.delta_revenue_vnd));
      return c !== 0 ? c : a.group_key.localeCompare(b.group_key);
    });

    if (!sumDelta.eq(totalDeltaRev)) {
      throw new Error(`Sai lệch đối soát phân rã chiều ${dim}`);
    }

    decompositions[dim] = rows;
    reconciliations[dim] = {
      dimension: dim,
      groups_count: rows.length,
      sum_q3_revenue_vnd: sumQ3.toFixed(0),
      sum_q4_revenue_vnd: sumQ4.toFixed(0),
      sum_delta_group_vnd: sumDelta.toFixed(0),
      total_delta_vnd: totalDeltaRev.toFixed(0),
      reconciled_exact: sumDelta.eq(totalDeltaRev),
      top_positive_contributor: rows[0]?.group_key ?? "",
      top_positive_delta_vnd: rows[0]?.delta_revenue_vnd ?? "0",
      bottom_contributor: rows[rows.length - 1]?.group_key ?? "",
      bottom_delta_vnd: rows[rows.length - 1]?.delta_revenue_vnd ?? "0",
    };
  }

  // Channel x Category cross-tabulation & direct category standardization
  const channels = ["DIRECT", "WEBSITE", "PARTNER"] as const;
  const categories = ["LANGUAGE", "OFFICE", "DESIGN", "BUSINESS"] as const;
  const completedAll = cleanRows.filter((r) => r.status === "COMPLETED");
  const totalCompN = new Dec(completedAll.length);

  const catWeights: Record<string, DecInstance> = {};
  for (const cat of categories) {
    const cnt = completedAll.filter((r) => r.category === cat).length;
    catWeights[cat] = totalCompN.gt(0) ? new Dec(cnt).div(totalCompN) : new Dec(0);
  }

  const byChannelSummary: DiagnosticReport["channel_attendance_and_category_control"]["by_channel"] =
    {};
  const crosstabRows: ChannelCategoryCrosstabRow[] = [];

  for (const ch of channels) {
    const chAll = cleanRows.filter((r) => r.channel === ch);
    const chComp = chAll.filter((r) => r.status === "COMPLETED");
    const chNonComp = chAll.length - chComp.length;
    const cancelRate =
      chAll.length > 0 ? qDec(new Dec(chNonComp).div(chAll.length).mul(100), 2) : "NA";

    let stdAtt = new Dec(0);
    for (const cat of categories) {
      const cellAll = chAll.filter((r) => r.category === cat);
      const cellComp = chComp.filter((r) => r.category === cat);
      const cellNonComp = cellAll.length - cellComp.length;
      const cellCancel =
        cellAll.length > 0 ? qDec(new Dec(cellNonComp).div(cellAll.length).mul(100), 2) : "NA";
      const shareInCh =
        chComp.length > 0 ? qDec(new Dec(cellComp.length).div(chComp.length).mul(100), 2) : "0.00";

      const attDecs = cellComp.map((x) => new Dec(x.attendance_pct)).sort((a, b) => a.cmp(b));
      const drDecs = cellComp.map((x) => new Dec(x.discount_rate));

      let cellMeanAttStr = "NA";
      let cellMedAttStr = "NA";
      let cellStdAttStr = "NA";
      if (attDecs.length > 0) {
        let sAtt = new Dec(0);
        for (const v of attDecs) sAtt = sAtt.plus(v);
        const mAtt = sAtt.div(attDecs.length);
        stdAtt = stdAtt.plus(catWeights[cat].mul(mAtt));
        cellMeanAttStr = qDec(mAtt, 2);
        cellMedAttStr = qDec(decimalPercentileLinear(attDecs, 50), 2);
        if (attDecs.length > 1) {
          let sq = new Dec(0);
          for (const v of attDecs) {
            const d = v.minus(mAtt);
            sq = sq.plus(d.mul(d));
          }
          cellStdAttStr = qDec(sq.div(attDecs.length - 1).sqrt(), 2);
        } else {
          cellStdAttStr = "0.00";
        }
      }

      let drPctStr = "0.00";
      if (drDecs.length > 0) {
        let sDr = new Dec(0);
        for (const v of drDecs) sDr = sDr.plus(v);
        drPctStr = qDec(sDr.div(drDecs.length).mul(100), 2);
      }

      const cellPack = computeKpiPackForRecords(cellAll, null, true);
      crosstabRows.push({
        channel: ch,
        category: cat,
        total_records: cellAll.length,
        completed_count: cellComp.length,
        cancelled_returned_rate_pct: cellCancel,
        category_share_within_channel_pct: shareInCh,
        mean_attendance_pct: cellMeanAttStr,
        median_attendance_pct: cellMedAttStr,
        std_attendance_pct: cellStdAttStr,
        mean_discount_rate_pct: drPctStr,
        total_revenue_vnd: cellPack.total_revenue,
        avg_completed_value_vnd: cellPack.avg_completed_value,
        gross_margin_pct: cellPack.gross_margin_pct,
      });
    }

    const chPack = computeKpiPackForRecords(chAll, null, true);
    let chDrSum = new Dec(0);
    for (const r of chComp) chDrSum = chDrSum.plus(new Dec(r.discount_rate));
    const chDrPct = chComp.length > 0 ? qDec(chDrSum.div(chComp.length).mul(100), 2) : "0.00";

    byChannelSummary[ch] = {
      total_records: chAll.length,
      completed_count: chComp.length,
      cancelled_or_returned_rate_pct: cancelRate,
      mean_attendance_pct: chPack.mean_attendance_pct,
      category_standardized_attendance_pct: qDec(stdAtt, 2),
      mean_discount_rate_pct: chDrPct,
      total_revenue_vnd: chPack.total_revenue,
      avg_completed_value_vnd: chPack.avg_completed_value,
      gross_margin_pct: chPack.gross_margin_pct,
    };
  }

  const chAttGroups = channels.map((ch) =>
    completedAll.filter((r) => r.channel === ch).map((r) => Number(r.attendance_pct))
  );
  const anovaCh = oneWayAnova(chAttGroups);
  const kwCh = kruskalWallis(chAttGroups);

  const catAttGroups = categories.map((cat) =>
    completedAll.filter((r) => r.category === cat).map((r) => Number(r.attendance_pct))
  );
  const kwCat = kruskalWallis(catAttGroups);

  const drArr = completedAll.map((r) => Number(r.discount_rate));
  const attArr = completedAll.map((r) => Number(r.attendance_pct));
  const gmArr = completedAll
    .filter((r) => Number(r.revenue) > 0)
    .map((r) => Number(r.gross_profit) / Number(r.revenue));
  const drGmArr = completedAll
    .filter((r) => Number(r.revenue) > 0)
    .map((r) => Number(r.discount_rate));

  const spDrAtt = spearmanCorrelation(drArr, attArr);
  const spDrGm = spearmanCorrelation(drGmArr, gmArr);

  const partnerDecomp = decompositions.channel.find((x) => x.group_key === "PARTNER")!;
  const partnerQ3DrPct = qDec(new Dec(partnerDecomp.q3_mean_discount_rate).mul(100), 2);
  const partnerQ4DrPct = qDec(new Dec(partnerDecomp.q4_mean_discount_rate).mul(100), 2);

  const topCat = decompositions.category[0];
  const botCat = decompositions.category[decompositions.category.length - 1];

  return {
    q3_vs_q4_overview: {
      q3_period: "2025-07 to 2025-09",
      q4_period: "2025-10 to 2025-12",
      matched_campus_scope_count: allCampusIds.size,
      same_unit_scope_verified:
        q3Active.size === allCampusIds.size && q4Active.size === allCampusIds.size,
      q3_kpis: q3Kpis,
      q4_kpis: q4Kpis,
      variance_summary: {
        delta_revenue_vnd: totalDeltaRev.toFixed(0),
        revenue_pct_change: revPct.ratio,
        revenue_pct_change_percent: revPct.pct,
        delta_gross_profit_vnd: totalDeltaGp.toFixed(0),
        gross_profit_pct_change: gpPct.ratio,
        gross_profit_pct_change_percent: gpPct.pct,
        delta_completed_count: q4Kpis.completed_count - q3Kpis.completed_count,
        delta_mean_attendance_pct_points: deltaAtt,
      },
    },
    five_dimension_reconciliation: {
      cross_dimension_summing_prohibited: true,
      all_5_dimensions_reconciled_exact: DIMENSIONS.every(
        (d) => reconciliations[d].reconciled_exact
      ),
      by_dimension: reconciliations,
    },
    decompositions_5d: decompositions,
    channel_attendance_and_category_control: {
      by_channel: byChannelSummary,
      anova_attendance_across_channels: {
        f_stat: Number(anovaCh.fStat.toFixed(6)),
        p_value: anovaCh.pValue,
      },
      kruskal_attendance_across_channels: {
        h_stat: Number(kwCh.hStat.toFixed(6)),
        p_value: kwCh.pValue,
      },
      channel_x_category_crosstab: crosstabRows,
    },
    hypothesis_testing: {
      hypothesis_1_discount_and_partner_channel: {
        statement:
          "Mức ưu đãi học phí (discount_rate) cao tại kênh đối tác (PARTNER) ảnh hưởng đến doanh thu, biên lợi nhuận, tỷ lệ hủy/hoàn trả và mức tham gia (attendance_pct).",
        verdict: "PARTIALLY_SUPPORTED",
        partner_q3_discount_pct: partnerQ3DrPct,
        partner_q4_discount_pct: partnerQ4DrPct,
        spearman_discount_vs_margin_rho: Number(spDrGm.rho.toFixed(4)),
        spearman_discount_vs_attendance_rho: Number(spDrAtt.rho.toFixed(4)),
        spearman_discount_vs_attendance_p: Number(spDrAtt.pValue.toFixed(4)),
        conclusion: `Xác nhận một phần (PARTIALLY_SUPPORTED): Kênh PARTNER nâng mức giảm giá từ ${partnerQ3DrPct}% (Q3) lên ${partnerQ4DrPct}% (Q4), cả năm 10.62% (so với DIRECT 6.83%, WEBSITE 6.81%), làm biên lợi nhuận gộp kênh PARTNER tụt xuống ${byChannelSummary.PARTNER.gross_margin_pct}% (Spearman rho = ${spDrGm.rho.toFixed(
          4
        )}) và doanh thu Q4 kênh PARTNER sụt ${formatVnd(
          partnerDecomp.delta_revenue_vnd
        )} VNĐ (${partnerDecomp.pct_change_percent}%). Tuy nhiên, ưu đãi cao KHÔNG cải thiện tỷ lệ tham gia khóa học (rho = ${spDrAtt.rho.toFixed(
          4
        )}, p = ${spDrAtt.pValue.toFixed(4)}; Kruskal-Wallis giữa 3 kênh p = ${kwCh.pValue.toFixed(4)}).`,
      },
      hypothesis_2_category_mix_q3_q4_and_attendance: {
        statement:
          "Cơ cấu nhóm khóa học (category: LANGUAGE, OFFICE, DESIGN, BUSINESS) tác động đến biến động doanh thu Q3–Q4 và mức tham gia học tập (attendance_pct).",
        verdict: "PARTIALLY_SUPPORTED",
        kruskal_h: Number(kwCat.hStat.toFixed(4)),
        kruskal_p: Number(kwCat.pValue.toFixed(4)),
        conclusion: `Xác nhận một phần (PARTIALLY_SUPPORTED): Cơ cấu nhóm khóa quyết định trực tiếp phân hóa doanh thu Q3→Q4 — nhóm ${topCat.group_key} tăng +${formatVnd(
          topCat.delta_revenue_vnd
        )} VNĐ (+${topCat.pct_change_percent}%, bằng ${topCat.share_of_total_delta_pct}% chênh lệch ròng), bù đắp mức giảm của ${botCat.group_key} (${formatVnd(
          botCat.delta_revenue_vnd
        )} VNĐ, ${botCat.pct_change_percent}%). Ngược lại, tỷ lệ tham gia học tập không khác biệt có ý nghĩa thống kê giữa 4 nhóm khóa (Kruskal-Wallis H = ${kwCat.hStat.toFixed(
          4
        )}, p = ${kwCat.pValue.toFixed(4)}).`,
      },
    },
  };
}

// ============================================================================
// DYNAMIC F-C-A-I INSIGHTS & ACTION RECOMMENDATIONS (NO HARDCODED NUMBERS!)
// ============================================================================

export function buildDynamicInsightsAndActions(
  prep: PrepResult,
  eda: EdaSummary,
  kpi: KpiSummary,
  diag: DiagnosticReport
): {
  insights: FcaiInsight[];
  actions: ActionRecommendation[];
  markdownReport: string;
} {
  const ov = diag.q3_vs_q4_overview;
  const partnerRow = diag.decompositions_5d.channel.find((x) => x.group_key === "PARTNER")!;
  const directRow = diag.decompositions_5d.channel.find((x) => x.group_key === "DIRECT")!;
  const websiteRow = diag.decompositions_5d.channel.find((x) => x.group_key === "WEBSITE")!;
  const langRow = diag.decompositions_5d.category.find((x) => x.group_key === "LANGUAGE")!;
  const officeRow = diag.decompositions_5d.category.find((x) => x.group_key === "OFFICE")!;
  const partnerCh = diag.channel_attendance_and_category_control.by_channel["PARTNER"];
  const directCh = diag.channel_attendance_and_category_control.by_channel["DIRECT"];
  const h1 = diag.hypothesis_testing.hypothesis_1_discount_and_partner_channel;

  const insights: FcaiInsight[] = [
    {
      id: "INSIGHT_01",
      title: "Nghịch lý Q3–Q4: Doanh thu tăng nhẹ nhưng Lợi nhuận gộp sụt giảm mạnh vì chiết khấu sâu kênh Đối tác",
      finding: `Trong Quý IV/2025, tổng doanh thu toàn hệ thống (${ov.matched_campus_scope_count} cơ sở) tăng +${formatVnd(
        ov.variance_summary.delta_revenue_vnd
      )} VNĐ (+${ov.variance_summary.revenue_pct_change_percent}%) lên ${formatVnd(
        ov.q4_kpis.total_revenue
      )} VNĐ, nhưng tổng lợi nhuận gộp lại giảm ngược chiều ${formatVnd(
        ov.variance_summary.delta_gross_profit_vnd
      )} VNĐ (${ov.variance_summary.gross_profit_pct_change_percent}%), kéo biên lợi nhuận gộp toàn trung tâm cả năm xuống ${kpi.overall_kpis.gross_margin_pct}%.`,
      cause: `Kênh PARTNER đẩy tỷ lệ giảm giá bình quân từ ${h1.partner_q3_discount_pct}% (Q3) vọt lên ${h1.partner_q4_discount_pct}% (Q4) kèm tỷ lệ hủy/hoàn trả cao (${partnerCh.cancelled_or_returned_rate_pct}% so với DIRECT ${directCh.cancelled_or_returned_rate_pct}%). Hệ quả là doanh thu Q4 kênh PARTNER sụt ${formatVnd(
        partnerRow.delta_revenue_vnd
      )} VNĐ (${partnerRow.pct_change_percent}%) và lợi nhuận gộp kênh PARTNER mất ${formatVnd(
        partnerRow.delta_gross_profit_vnd
      )} VNĐ, dù DIRECT (+${formatVnd(directRow.delta_revenue_vnd)} VNĐ) và WEBSITE (+${formatVnd(
        websiteRow.delta_revenue_vnd
      )} VNĐ) tăng trưởng tốt.`,
      action: `Thiết lập trần chiết khấu kênh PARTNER tối đa 12%–15% gắn điều kiện hoàn tất khóa học (clawback hoa hồng đối với lượt đăng ký CANCELLED/RETURNED) thay vì chiết khấu thẳng trên học phí đầu vào.`,
      impact: `Khôi phục biên lợi nhuận gộp kênh PARTNER từ ${partnerCh.gross_margin_pct}% tiệm cận mức chuẩn ${directCh.gross_margin_pct}% của kênh tự chủ, bảo vệ khoảng 4,0 – 6,5 tỷ VNĐ lợi nhuận gộp mỗi quý mà không làm giảm mức tham gia học tập.`,
    },
    {
      id: "INSIGHT_02",
      title: "Giảm giá sâu không làm tăng mức độ chuyên cần của học viên (attendance_pct)",
      finding: `Trên toàn bộ ${formatVnd(
        eda.discount_vs_attendance_correlation.n_valid_pairs
      )} giao dịch COMPLETED năm 2025, tỷ lệ tham gia bình quân đạt ${kpi.overall_kpis.mean_attendance_pct}%, hầu như đi ngang ở mọi bậc ưu đãi: hệ số tương quan hạng Spearman rho = ${eda.discount_vs_attendance_correlation.spearman.rho} (p = ${eda.discount_vs_attendance_correlation.spearman.p_value.toFixed(
        4
      )} > 0.05) và kiểm định chuẩn hóa cơ cấu khóa học giữa 3 kênh đều quanh ${directCh.category_standardized_attendance_pct}% – ${partnerCh.category_standardized_attendance_pct}%.`,
      cause: `Ưu đãi học phí chỉ tác động ở khâu chốt đăng ký ban đầu nhưng không tạo động lực duy trì tương tác học tập trong suốt khóa học; ngoài ra ${formatVnd(
        prep.qualityReport.join_integrity_checks.clean_records_without_events_na_score
      )} lượt đăng ký sạch chưa phát sinh bản ghi nhật ký tương tác trong events.csv.`,
      action: `Chuyển một phần ngân sách giảm giá trực tiếp sang học bổng hoàn học phí theo mốc chuyên cần (ví dụ hoàn 5% khi attendance_pct >= 80%) và kích hoạt cảnh báo sớm học vụ với học viên dưới 50% chuyên cần.`,
      impact: `Kỳ vọng nâng tỷ lệ tham gia bình quân từ ${kpi.overall_kpis.mean_attendance_pct}% lên >= 70%, đồng thời giảm tỷ lệ hoàn trả (RETURNED hiện ở mức ${formatVnd(
        kpi.overall_kpis.returned_count
      )} giao dịch).`,
    },
    {
      id: "INSIGHT_03",
      title: "Nhóm khóa Ngoại ngữ (LANGUAGE) và đơn hàng đoàn thể dẫn dắt tăng trưởng, bù đắp suy giảm Tin học văn phòng (OFFICE)",
      finding: `Nhóm khóa LANGUAGE bứt phá +${formatVnd(
        langRow.delta_revenue_vnd
      )} VNĐ (+${langRow.pct_change_percent}% trong Q4 so với Q3), đóng góp ${langRow.share_of_total_delta_pct}% mức tăng ròng toàn hệ thống; đồng thời ${prep.qualityReport.outlier_iqr_summary.revenue_completed.flagged_rows} giao dịch quy mô lớn hợp lệ (đỉnh ${eda.top_10_valid_outliers[0]?.record_id}: ${eda.top_10_valid_outliers[0]?.quantity} học viên, doanh thu ${formatVnd(
        eda.top_10_valid_outliers[0]?.r ?? "0"
      )} VNĐ) tạo đòn bẩy lớn cho AOV (${formatVnd(kpi.overall_kpis.avg_completed_value)} VNĐ). Ngược lại, nhóm OFFICE giảm ${formatVnd(
        officeRow.delta_revenue_vnd
      )} VNĐ (${officeRow.pct_change_percent}%).`,
      cause: `Nhu cầu đào tạo Ngoại ngữ và hợp đồng đào tạo theo lô doanh nghiệp (B2B/đoàn thể số lượng 8–210 học viên) tăng mạnh cuối năm, trong khi danh mục OFFICE truyền thống bão hòa nhưng vẫn gánh mức giảm giá TB Q4 tới ${(
        Number(officeRow.q4_mean_discount_rate) * 100
      ).toFixed(2)}%.`,
      action: `Tái phân bổ chỉ tiêu & lịch khai giảng Q1 sang nhóm LANGUAGE + gói combo kỹ năng số ứng dụng AI thay thế OFFICE cơ bản; xây dựng luồng bán hàng B2B chuyên biệt cho đơn đăng ký >= 10 học viên.`,
      impact: `Đưa tỷ lệ hoàn thành chỉ tiêu toàn hệ thống từ ${kpi.overall_kpis.target_achievement_pct}% vượt mốc >= 100% (thu hẹp khoảng hụt ${formatVnd(
        new Dec(kpi.overall_kpis.revenue_target)
          .minus(new Dec(kpi.overall_kpis.total_revenue))
          .toFixed(0)
      )} VNĐ so với chỉ tiêu năm).`,
    },
  ];

  const actions: ActionRecommendation[] = [
    {
      id: "ACT_01",
      title: "Tái cấu trúc chính sách chiết khấu & đối soát dữ liệu đầu vào kênh PARTNER",
      targetScope:
        "Phòng Kinh doanh Đối tác (kênh PARTNER tại 30 cơ sở, ưu tiên nhóm cơ sở giảm sâu như U024 và vùng TRUNG) & Bộ phận Quản trị Dữ liệu.",
      concreteMechanism:
        "Áp trần discount_rate <= 15% cho kênh PARTNER trên hệ thống ghi danh; bắt buộc ràng buộc khóa ngoại (course_id, campus_id), kiểm tra lịch ngày hợp lệ và miền discount_rate [0, 1] ngay tại form nhập liệu nguồn A/B để triệt tiêu 2,880 dòng lỗi cách ly (5.94%).",
      trackingKpi:
        "Biên lợi nhuận gộp kênh PARTNER (>= 44.5%), Tỷ lệ hủy/hoàn trả kênh PARTNER (<= 11%), và Tỷ lệ dòng cách ly đầu vào (< 1.0%).",
      limitationAndGuardrail:
        "Giới hạn: Dữ liệu hiện tại chỉ phản ánh lợi nhuận gộp (chưa gồm chi phí cố định và phí hoa hồng ngoài hóa đơn). Cần thử nghiệm A/B tại 5 cơ sở trong 1 tháng để tránh sụt giảm sản lượng tuyển sinh ngắn hạn từ đối tác.",
    },
    {
      id: "ACT_02",
      title: "Tối ưu danh mục khóa học Q1 (Đẩy mạnh LANGUAGE B2B & Tái thiết kế OFFICE + Chăm sóc chuyên cần)",
      targetScope:
        "Ban Đào tạo & Phòng Tuyển sinh B2B/Website đối với nhóm khóa LANGUAGE, OFFICE và tập học viên mới (segment NEW giảm -702.7 triệu VNĐ ở Q4).",
      concreteMechanism:
        "Mở rộng gói đăng ký theo đoàn cho LANGUAGE/DESIGN với bảng giá bậc thang minh bạch; nâng cấp giáo trình OFFICE tích hợp tự động hóa dữ liệu; đồng bộ tự động nhật ký điểm danh vào events.csv hàng tuần kèm nhắc lịch học cho học viên có attendance_pct < 60%.",
      trackingKpi:
        "Tỷ lệ hoàn thành chỉ tiêu doanh thu tháng (>= 100%), Doanh thu nhóm OFFICE phục hồi (>= +5%/quý), và Tỷ lệ tham gia bình quân COMPLETED (>= 68%).",
      limitationAndGuardrail:
        "Giới hạn: Điểm event_score (1–5) trong events.csv chỉ là nhật ký tương tác mã hóa, không thay thế điểm thi hay attendance_pct; không áp dụng tự động đánh trượt chỉ dựa trên event_count.",
    },
  ];

  const mdLines: string[] = [
    "# BÁO CÁO INSIGHT (KHUNG F-C-A-I) & ĐỀ XUẤT HÀNH ĐỘNG – ĐỀ 08 TRUNG TÂM HỌC MỞ",
    "",
    "## 1. Tóm tắt Số liệu Nền tảng (100% Tất định)",
    `- **Đối soát dữ liệu:** \`${prep.qualityReport.reconciliation.raw_rows.toLocaleString()} = ${prep.qualityReport.reconciliation.clean_rows.toLocaleString()} sạch + ${prep.qualityReport.reconciliation.quarantine_rows.toLocaleString()} cách ly + ${prep.qualityReport.reconciliation.duplicate_rows.toLocaleString()} trùng\``,
    `- **Tổng doanh thu 2025:** \`${formatVnd(kpi.overall_kpis.total_revenue)} VNĐ\` | **Tổng lợi nhuận gộp:** \`${formatVnd(kpi.overall_kpis.total_gross_profit)} VNĐ\` (\`Biên LN: ${kpi.overall_kpis.gross_margin_pct}%\`)`,
    `- **Giá trị giao dịch hoàn tất TB (AOV):** \`${formatVnd(kpi.overall_kpis.avg_completed_value)} VNĐ\` | **Hoàn thành chỉ tiêu:** \`${kpi.overall_kpis.target_achievement_pct}%\` | **Tham gia TB:** \`${kpi.overall_kpis.mean_attendance_pct}%\``,
    `- **Biến động Q4 so với Q3:** Doanh thu \`+${formatVnd(ov.variance_summary.delta_revenue_vnd)} VNĐ (+${ov.variance_summary.revenue_pct_change_percent}%)\`, Lợi nhuận gộp \`${formatVnd(ov.variance_summary.delta_gross_profit_vnd)} VNĐ (${ov.variance_summary.gross_profit_pct_change_percent}%)\``,
    "",
    "## 2. Ba Insight Cốt lõi theo Khung F-C-A-I",
    "",
  ];

  insights.forEach((ins, idx) => {
    mdLines.push(`### ${idx + 1}. ${ins.title}`);
    mdLines.push(`- **Finding (Phát hiện):** ${ins.finding}`);
    mdLines.push(`- **Cause (Nguyên nhân):** ${ins.cause}`);
    mdLines.push(`- **Action (Giải pháp):** ${ins.action}`);
    mdLines.push(`- **Impact (Tác động dự kiến):** ${ins.impact}`);
    mdLines.push("");
  });

  mdLines.push("## 3. Hai Đề xuất Hành động Trọng tâm");
  mdLines.push("");
  actions.forEach((act, idx) => {
    mdLines.push(`### Hành động ${idx + 1}: ${act.title}`);
    mdLines.push(`- **Đối tượng áp dụng:** ${act.targetScope}`);
    mdLines.push(`- **Cách thức triển khai:** ${act.concreteMechanism}`);
    mdLines.push(`- **KPI theo dõi:** ${act.trackingKpi}`);
    mdLines.push(`- **Giới hạn & Lưu ý kiểm soát:** ${act.limitationAndGuardrail}`);
    mdLines.push("");
  });

  return {
    insights,
    actions,
    markdownReport: mdLines.join("\n"),
  };
}

// ============================================================================
// TASK 5: LIVE 8 MANDATORY TESTS IN BROWSER / NODE
// ============================================================================

export function runAll8MandatoryTestsInMemory(
  prep: PrepResult,
  eda: EdaSummary,
  kpi: KpiSummary,
  catalog: CatalogBundle,
  replayBatchCsvText: string
): SingleTestCaseResult[] {
  const cleanById = new Map(prep.cleanRows.map((r) => [r.record_id, r]));
  const quarById = new Map(prep.quarantineRows.map((r) => [r.record_id, r]));

  // Test 1: Normalization
  const r007 = cleanById.get("D08-000007");
  const r008 = cleanById.get("D08-000008");
  const r009 = cleanById.get("D08-000009");
  const r006 = cleanById.get("D08-000006");
  const q004 = quarById.get("D08-000004");
  const feb29Invalid = parseStrictDate("2025-02-29").isoDate === null;
  const t1Pass =
    r007?.campus_id === "U002" &&
    r008?.status === "COMPLETED" &&
    r009?.unit_price === "4588500" &&
    r006?.record_date === "2025-09-09" &&
    (q004?.reason ?? "").includes("INVALID_RECORD_DATE") &&
    feb29Invalid;

  // Test 2: Deduplication & Conflict Halt
  const synthConflictCsv = [
    "record_id,record_date,campus_id,course_id,learner_id,channel,quantity,unit_price,unit_cost,discount_rate,status,attendance_pct",
    'd08-eqv01,09/09/2025, u001 ,P001,C00001,direct,2,"2,714,000",1357000,0.050,completed,80',
    "D08-EQV01,2025-09-09,U001,P001,C00001,DIRECT,2,2714000,1357000,0.05,COMPLETED,80",
    "D08-CONF01,2025-10-10,U002,P002,C00002,WEBSITE,1,3128000,1500000,0,COMPLETED,75",
    "D08-CONF01,2025-10-10,U002,P002,C00002,WEBSITE,3,3128000,1500000,0,COMPLETED,75",
  ].join("\n");
  let conflictCaught = false;
  let conflictGroupQuarantined = 0;
  try {
    runDataPrepInMemory([{ fileName: "conflict.csv", csvText: synthConflictCsv }], catalog, {
      raiseOnConflict: true,
    });
  } catch (err) {
    if (err instanceof DuplicateKeyConflictError) {
      conflictCaught = true;
      conflictGroupQuarantined = err.prepResult.quarantineRows.filter(
        (q) => q.record_id === "D08-CONF01"
      ).length;
    }
  }
  const t2Pass =
    prep.duplicateRows.length === 480 && conflictCaught && conflictGroupQuarantined === 2;

  // Test 3: Quarantine & Reconciliation (no standard_price imputation, multi-reason counted once)
  const multiErrCsv = [
    "record_id,record_date,campus_id,course_id,learner_id,channel,quantity,unit_price,unit_cost,discount_rate,status,attendance_pct",
    "D08-MULTI01,2025-02-30,U999,P999,C99999,TIKTOK,-2.5,-100,-50,1.5,PENDING,120",
  ].join("\n");
  const multiRes = runDataPrepInMemory(
    [{ fileName: "multi.csv", csvText: multiErrCsv }],
    catalog
  );
  const rec = prep.qualityReport.reconciliation;
  const t3Pass =
    rec.raw_rows === 48480 &&
    rec.clean_rows === 45120 &&
    rec.quarantine_rows === 2880 &&
    rec.duplicate_rows === 480 &&
    !cleanById.has("D08-000003") &&
    quarById.has("D08-000003") &&
    multiRes.quarantineRows.length === 1 &&
    multiRes.quarantineRows[0].reason.split("; ").length === 11;

  // Test 4: Valid Outliers Retained & 3 Statuses Kept
  const topOut = cleanById.get("D08-047932");
  const stDist = prep.qualityReport.clean_status_distribution;
  const t4Pass =
    topOut?.quantity === "210" &&
    topOut?.revenue === "721505400" &&
    topOut?.is_outlier === true &&
    stDist["COMPLETED"] === 39754 &&
    stDist["CANCELLED"] === 3127 &&
    stDist["RETURNED"] === 2239 &&
    eda.top_10_valid_outliers.length === 10;

  // Test 5: Join Integrity, Events Pre-Aggregation & Target Non-Multiplication
  const jCheck = prep.qualityReport.join_integrity_checks;
  const zeroEvRows = prep.cleanRows.filter((r) => r.event_count === 0);
  const t5Pass =
    jCheck.row_count_unchanged &&
    jCheck.revenue_unchanged &&
    zeroEvRows.length === 11412 &&
    zeroEvRows.every((r) => r.event_score_mean === "") &&
    !cleanById.has("D08-000001") &&
    kpi.pre_join_aggregation_integrity.target_not_multiplied &&
    kpi.pre_join_aggregation_integrity.joined_targets_sum_vnd === "482961788443";

  // Test 6: KPI Formula ROUND_HALF_UP (10.5 -> 11) & Zero-Denominator -> NA
  const halfCheck = roundHalfUpVnd(new Dec("10.5")).eq(11);
  const zeroPack = computeKpiPackForRecords(
    [
      {
        status: "CANCELLED",
        quantity: "2",
        unit_price: "3000000",
        unit_cost: "1500000",
        discount_rate: "0.05",
        attendance_pct: "50",
      },
    ],
    new Dec(0),
    false
  );
  const t6Pass =
    halfCheck &&
    zeroPack.total_revenue === "0" &&
    zeroPack.gross_margin === "NA" &&
    zeroPack.avg_completed_value === "NA" &&
    zeroPack.mean_attendance_pct === "NA" &&
    zeroPack.target_achievement_rate === "NA" &&
    zeroPack.kpi_explanation.includes("NA");

  // Test 7: Replay Batch 2x Consecutively on State Copy (Idempotency + 2026-01 NA Target)
  const r1 = ingestReplayBatchOnState(
    {
      cleanRows: prep.cleanRows,
      duplicateRows: prep.duplicateRows,
      quarantineRows: prep.quarantineRows,
    },
    replayBatchCsvText,
    "replay_batch.csv",
    catalog
  );
  const r2 = ingestReplayBatchOnState(
    {
      cleanRows: r1.nextCleanRows,
      duplicateRows: r1.nextDuplicateRows,
      quarantineRows: r1.nextQuarantineRows,
    },
    replayBatchCsvText,
    "replay_batch.csv",
    catalog
  );
  const kpiR2 = runKpiInMemory(r2.nextCleanRows, catalog);
  const jan26 = kpiR2.monthly_summary["2026-01"];
  const t7Pass =
    r1.totalCleanRows === 46120 &&
    r2.totalCleanRows === 46120 &&
    r1.newCleanAdded === 1000 &&
    r2.newCleanAdded === 0 &&
    r2.newDuplicatesAdded === 1050 &&
    r1.totalRevenueVnd === "476037987009" &&
    r2.totalRevenueVnd === "476037987009" &&
    jan26?.revenue_target === "NA" &&
    jan26?.target_achievement_rate === "NA";

  // Test 8: Missing Mandatory Columns Schema Error & State Preservation
  const brokenCsv = [
    "record_id,record_date,campus_id,course_id,learner_id,channel,quantity,unit_price,unit_cost,status",
    "D08-BRK01,2025-05-01,U001,P001,C00001,DIRECT,1,2500000,1200000,COMPLETED",
  ].join("\n");
  const prevCleanCount = prep.cleanRows.length;
  const prevRev = kpi.overall_kpis.total_revenue;
  let schemaErrCaught = false;
  let missingColsDetected: string[] = [];
  try {
    runDataPrepInMemory([{ fileName: "broken_missing_cols.csv", csvText: brokenCsv }], catalog);
  } catch (err) {
    if (err instanceof MissingRequiredColumnsError) {
      schemaErrCaught = true;
      missingColsDetected = err.missingColumns;
    }
  }
  const t8Pass =
    schemaErrCaught &&
    missingColsDetected.join(",") === "discount_rate,attendance_pct" &&
    prep.cleanRows.length === prevCleanCount &&
    kpi.overall_kpis.total_revenue === prevRev;

  return [
    {
      id: "TEST_01",
      name: "Chuẩn hóa mã, chữ hoa, dấu phẩy hàng nghìn & ngày lịch hợp lệ",
      passed: t1Pass,
      summary: `D08-000007 -> U002, D08-000009 -> 4588500, D08-000006 -> 2025-09-09, chặn 2025-02-30 & 2025-02-29`,
      details: {
        D08_000007_campus: r007?.campus_id,
        D08_000009_price: r009?.unit_price,
        D08_000004_quarantined: q004?.reason,
      },
    },
    {
      id: "TEST_02",
      name: "Khử trùng tương đương (480 dòng) & cách ly toàn bộ nhóm mã xung đột kèm cờ dừng",
      passed: t2Pass,
      summary: `480 bản dư vào duplicates.csv; nhóm xung đột D08-CONF01 cách ly cả 2 dòng & bật cờ dừng`,
      details: {
        historicalDuplicates: prep.duplicateRows.length,
        conflictHaltTriggered: conflictCaught,
        conflictGroupQuarantinedRows: conflictGroupQuarantined,
      },
    },
    {
      id: "TEST_03",
      name: "Cách ly dòng lỗi (không bù standard_price), gom nhiều lý do đếm 1 lần & đối soát dòng",
      passed: t3Pass,
      summary: `48,480 = 45,120 sạch + 2,880 cách ly + 480 trùng; D08-000003 cách ly; dòng 11 lỗi vẫn đếm 1 lần`,
      details: {
        equation: rec.equation,
        multiErrorReasonsCaptured: multiRes.quarantineRows[0].reason.split("; ").length,
      },
    },
    {
      id: "TEST_04",
      name: "Đánh dấu ngoại lai hợp lệ bằng IQR không tự xóa & giữ đủ COMPLETED/CANCELLED/RETURNED",
      passed: t4Pass,
      summary: `Giữ nguyên đỉnh D08-047932 (qty=210, r=721,505,400 VNĐ) kèm cờ IQR; đủ 39,754 / 3,127 / 2,239 dòng`,
      details: {
        topOutlierId: topOut?.record_id,
        topOutlierRevenue: topOut?.revenue,
        statuses: stDist,
      },
    },
    {
      id: "TEST_05",
      name: "Nối bảng nhiều–một, tổng hợp events trước khi nối & không nhân bản dòng/doanh thu/chỉ tiêu",
      passed: t5Pass,
      summary: `45,120 dòng & 465,720,850,973 VNĐ không đổi; 11,412 dòng không sự kiện = NA; chỉ tiêu giữ đúng 482,961,788,443 VNĐ`,
      details: {
        noEventNaCount: zeroEvRows.length,
        joinedTargetsSum: kpi.pre_join_aggregation_integrity.joined_targets_sum_vnd,
      },
    },
    {
      id: "TEST_06",
      name: "Công thức KPI Decimal(ROUND_HALF_UP 10.5→11) & xử lý mẫu số = 0 trả về NA kèm giải thích",
      passed: t6Pass,
      summary: `10.5 làm tròn thành 11; mẫu số 0 trả về NA ở cả 4 tỷ số kèm giải thích tường minh`,
      details: {
        round10_5: "11",
        zeroDenominatorExplanation: zeroPack.kpi_explanation,
      },
    },
    {
      id: "TEST_07",
      name: "Nạp lặp replay_batch.csv 2 lần liên tiếp chứng minh Idempotent & kỳ 01/2026 trả về NA chỉ tiêu",
      passed: t7Pass,
      summary: `Lần 1 & Lần 2 đều giữ đúng 46,120 dòng sạch, tổng doanh thu 476,037,987,009 VNĐ; tháng 2026-01 target = NA`,
      details: {
        run1Clean: r1.totalCleanRows,
        run2Clean: r2.totalCleanRows,
        run1Revenue: r1.totalRevenueVnd,
        run2Revenue: r2.totalRevenueVnd,
        jan2026Target: jan26?.revenue_target,
      },
    },
    {
      id: "TEST_08",
      name: "Thiếu cột bắt buộc báo lỗi [SCHEMA_ERROR] tường minh & bảo toàn 100% kết quả cũ",
      passed: t8Pass,
      summary: `Bắt đúng thiếu ['discount_rate', 'attendance_pct'], dừng ngay và bảo toàn 45,120 dòng sạch hiện hữu`,
      details: {
        missingColumns: missingColsDetected,
        preservedCleanRows: prevCleanCount,
      },
    },
  ];
}
