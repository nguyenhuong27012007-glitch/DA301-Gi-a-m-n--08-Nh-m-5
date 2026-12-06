/**
 * Automated Cross-Verification Script (Node / TypeScript vs Python Outputs).
 *
 * Loads the 12 read-only files from `web-agent/public/data/`, runs the exact browser
 * TypeScript engine (`papaparse` + `decimal.js` `ROUND_HALF_UP`), and compares every KPI,
 * reconciliation count, 5-dimension Q3-Q4 decomposition, and 2x replay batch against
 * `../outputs/kpi_summary.json`, `../outputs/diagnostic_report.json`, `../outputs/quality_report.json`.
 * Exits with code 1 if ANY discrepancy != 0.00 VND is detected!
 */

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { Dec } from "../src/lib/decimalEngine";
import {
  ingestReplayBatchOnState,
  loadCatalogFromTexts,
  runDataPrepInMemory,
} from "../src/lib/dataPrep";
import {
  runAll8MandatoryTestsInMemory,
  runDiagnosticInMemory,
  runEdaInMemory,
  runKpiInMemory,
} from "../src/lib/analyticsEngine";
import { DimensionKey } from "../src/lib/types";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const webAgentRoot = path.resolve(__dirname, "..");
const publicDataDir = path.join(webAgentRoot, "public", "data");
const pythonOutputsDir = path.resolve(webAgentRoot, "..", "outputs");

function readUtf8(filePath: string): string {
  return fs.readFileSync(filePath, "utf-8");
}

function main(): void {
  console.log("=== [VERIFY] Đối soát Chéo Web-Agent TypeScript (decimal.js) vs Python Outputs ===");

  const catalog = loadCatalogFromTexts({
    unitsCsv: readUtf8(path.join(publicDataDir, "units.csv")),
    itemsCsv: readUtf8(path.join(publicDataDir, "items.csv")),
    partiesCsv: readUtf8(path.join(publicDataDir, "parties.csv")),
    eventsCsv: readUtf8(path.join(publicDataDir, "events.csv")),
    targetsCsv: readUtf8(path.join(publicDataDir, "targets.csv")),
    contextCsv: readUtf8(path.join(publicDataDir, "context.csv")),
    schemaMappingJson: readUtf8(path.join(publicDataDir, "schema_mapping.json")),
  });

  const sourceACsv = readUtf8(path.join(publicDataDir, "source_A.csv"));
  const sourceBCsv = readUtf8(path.join(publicDataDir, "source_B.csv"));
  const replayCsv = readUtf8(path.join(publicDataDir, "replay_batch.csv"));

  const prep = runDataPrepInMemory(
    [
      { fileName: "source_A.csv", csvText: sourceACsv },
      { fileName: "source_B.csv", csvText: sourceBCsv },
    ],
    catalog
  );
  const eda = runEdaInMemory(prep.cleanRows, catalog);
  const kpi = runKpiInMemory(prep.cleanRows, catalog);
  const diag = runDiagnosticInMemory(prep.cleanRows, catalog);

  const pyQuality = JSON.parse(readUtf8(path.join(pythonOutputsDir, "quality_report.json")));
  const pyKpi = JSON.parse(readUtf8(path.join(pythonOutputsDir, "kpi_summary.json")));
  const pyDiag = JSON.parse(readUtf8(path.join(pythonOutputsDir, "diagnostic_report.json")));

  const checks: Array<{ metric: string; webValue: string; pythonValue: string; diff: string }> = [];

  function compareExact(metric: string, webVal: string | number, pyVal: string | number): void {
    const wStr = String(webVal);
    const pStr = String(pyVal);
    let diffStr = "0";
    if (wStr !== "NA" && pStr !== "NA") {
      diffStr = new Dec(wStr).minus(new Dec(pStr)).abs().toFixed();
    } else {
      diffStr = wStr === pStr ? "0" : "MISMATCH";
    }
    checks.push({ metric, webValue: wStr, pythonValue: pStr, diff: diffStr });
    if (diffStr !== "0") {
      throw new Error(`SAI LỆCH tại ${metric}: Web=${wStr} vs Python=${pStr} (diff=${diffStr})`);
    }
  }

  // 1. Reconciliation counts
  compareExact("raw_rows", prep.qualityReport.reconciliation.raw_rows, pyQuality.reconciliation.raw_rows);
  compareExact("clean_rows", prep.qualityReport.reconciliation.clean_rows, pyQuality.reconciliation.clean_rows);
  compareExact("quarantine_rows", prep.qualityReport.reconciliation.quarantine_rows, pyQuality.reconciliation.quarantine_rows);
  compareExact("duplicate_rows", prep.qualityReport.reconciliation.duplicate_rows, pyQuality.reconciliation.duplicate_rows);

  // 2. All 6 Overall KPIs
  compareExact("total_revenue_vnd", kpi.overall_kpis.total_revenue, pyKpi.overall_kpis.total_revenue);
  compareExact("total_cost_vnd", kpi.overall_kpis.total_cost, pyKpi.overall_kpis.total_cost);
  compareExact("total_gross_profit_vnd", kpi.overall_kpis.total_gross_profit, pyKpi.overall_kpis.total_gross_profit);
  compareExact("gross_margin_ratio", kpi.overall_kpis.gross_margin, pyKpi.overall_kpis.gross_margin);
  compareExact("gross_margin_pct", kpi.overall_kpis.gross_margin_pct, pyKpi.overall_kpis.gross_margin_pct);
  compareExact("avg_completed_value_vnd", kpi.overall_kpis.avg_completed_value, pyKpi.overall_kpis.avg_completed_value);
  compareExact("revenue_target_vnd", kpi.overall_kpis.revenue_target, pyKpi.overall_kpis.revenue_target);
  compareExact("target_achievement_rate", kpi.overall_kpis.target_achievement_rate, pyKpi.overall_kpis.target_achievement_rate);
  compareExact("target_achievement_pct", kpi.overall_kpis.target_achievement_pct, pyKpi.overall_kpis.target_achievement_pct);
  compareExact("mean_attendance_pct", kpi.overall_kpis.mean_attendance_pct, pyKpi.overall_kpis.mean_attendance_pct);

  // 3. Q3 vs Q4 & All 5-Dimension Decompositions
  compareExact(
    "q3_to_q4_delta_revenue_vnd",
    diag.q3_vs_q4_overview.variance_summary.delta_revenue_vnd,
    pyDiag.q3_vs_q4_overview.variance_summary.delta_revenue_vnd
  );
  compareExact(
    "q3_to_q4_delta_gross_profit_vnd",
    diag.q3_vs_q4_overview.variance_summary.delta_gross_profit_vnd,
    pyDiag.q3_vs_q4_overview.variance_summary.delta_gross_profit_vnd
  );

  const dims: DimensionKey[] = ["campus_id", "channel", "category", "region", "segment"];
  for (const dim of dims) {
    compareExact(
      `decomp_${dim}_sum_delta`,
      diag.five_dimension_reconciliation.by_dimension[dim].sum_delta_group_vnd,
      pyDiag.five_dimension_reconciliation.by_dimension[dim].sum_delta_group_vnd
    );
    const webRows = diag.decompositions_5d[dim];
    const pyRows = pyDiag.decompositions_5d[dim];
    for (let i = 0; i < webRows.length; i++) {
      compareExact(
        `decomp_${dim}_${webRows[i].group_key}_delta_rev`,
        webRows[i].delta_revenue_vnd,
        pyRows[i].delta_revenue_vnd
      );
    }
  }

  // 4. Replay batch 2x verification
  const r1 = ingestReplayBatchOnState(
    {
      cleanRows: prep.cleanRows,
      duplicateRows: prep.duplicateRows,
      quarantineRows: prep.quarantineRows,
    },
    replayCsv,
    "replay_batch.csv",
    catalog
  );
  const r2 = ingestReplayBatchOnState(
    {
      cleanRows: r1.nextCleanRows,
      duplicateRows: r1.nextDuplicateRows,
      quarantineRows: r1.nextQuarantineRows,
    },
    replayCsv,
    "replay_batch.csv",
    catalog
  );
  compareExact("replay_1_clean_rows", r1.totalCleanRows, 46120);
  compareExact("replay_2_clean_rows", r2.totalCleanRows, 46120);
  compareExact("replay_1_total_revenue_vnd", r1.totalRevenueVnd, "476037987009");
  compareExact("replay_2_total_revenue_vnd", r2.totalRevenueVnd, "476037987009");

  // 5. All 8 live test cases
  const tests = runAll8MandatoryTestsInMemory(prep, eda, kpi, catalog, replayCsv);
  const passedCount = tests.filter((t) => t.passed).length;
  if (passedCount !== 8) {
    throw new Error(`Tests failed: only ${passedCount}/8 passed`);
  }

  console.log(
    JSON.stringify(
      {
        status: "PASS_100_PERCENT_ZERO_ERROR",
        total_metrics_verified: checks.length,
        max_discrepancy_vnd: "0.00",
        checkpoint_2_quarantine_rate_pct: prep.qualityReport.reconciliation.quarantine_rate_pct,
        checkpoint_2_human_approval_triggered: prep.checkpoint2NeedsApproval,
        replay_run1_and_run2_revenue_vnd: r2.totalRevenueVnd,
        browser_8_tests_passed: `${passedCount}/8`,
        sample_verified_kpis: checks.slice(0, 16),
      },
      null,
      2
    )
  );
}

main();
