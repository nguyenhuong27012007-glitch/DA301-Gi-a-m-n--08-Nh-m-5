export type SchemaMapping = Record<string, Record<string, string>>;

export interface UnitMeta {
  campus_id: string;
  unit_name: string;
  region: string;
}

export interface ItemMeta {
  course_id: string;
  item_name: string;
  category: string;
}

export interface PartyMeta {
  learner_id: string;
  segment: string;
}

export interface EventAggItem {
  event_count: number;
  event_score_mean: string;
}

export interface ContextMeta {
  promo_index: string;
  operating_days: string;
}

export interface CatalogBundle {
  units: Map<string, UnitMeta>;
  items: Map<string, ItemMeta>;
  parties: Map<string, PartyMeta>;
  eventsAgg: Map<string, EventAggItem>;
  totalEventsRows: number;
  targets: Map<string, string>; // key: `${month}|${campus_id}` -> exact integer VND string
  context: Map<string, ContextMeta>; // key: `${month}|${campus_id}`
  schemaMapping: SchemaMapping;
}

export interface SourceCsvInput {
  fileName: string;
  csvText: string;
}

export interface CleanRow {
  record_id: string;
  record_date: string;
  month: string;
  campus_id: string;
  unit_name: string;
  region: string;
  course_id: string;
  item_name: string;
  category: string;
  learner_id: string;
  segment: string;
  channel: string;
  quantity: string;
  unit_price: string;
  unit_cost: string;
  discount_rate: string;
  status: string;
  attendance_pct: string;
  revenue: string;
  cost: string;
  gross_profit: string;
  gross_margin: string;
  event_count: number;
  event_score_mean: string;
  is_outlier_quantity: boolean;
  is_outlier_revenue: boolean;
  is_outlier: boolean;
  outlier_flags: string;
  source_file: string;
  source_row: number;
}

export interface DuplicateRow {
  record_id: string;
  record_date: string;
  campus_id: string;
  course_id: string;
  learner_id: string;
  channel: string;
  quantity: string;
  unit_price: string;
  unit_cost: string;
  discount_rate: string;
  status: string;
  attendance_pct: string;
  source_file: string;
  source_row: number;
  kept_source_file: string;
  kept_source_row: number;
  reason: string;
}

export interface QuarantineRow {
  record_id: string;
  record_date: string;
  campus_id: string;
  course_id: string;
  learner_id: string;
  channel: string;
  quantity: string;
  unit_price: string;
  unit_cost: string;
  discount_rate: string;
  status: string;
  attendance_pct: string;
  source_file: string;
  source_row: number;
  reason: string;
}

export interface IqrMetricSummary {
  q1: string;
  q3: string;
  iqr: string;
  lower_fence: string;
  upper_fence: string;
  flagged_rows: number;
}

export interface QualityReport {
  dataset: string;
  source_files: Record<string, number>;
  reconciliation: {
    raw_rows: number;
    clean_rows: number;
    quarantine_rows: number;
    duplicate_rows: number;
    reconciled: boolean;
    equation: string;
    quarantine_rate_pct: string;
  };
  conflict_check: {
    conflict_halt_required: boolean;
    conflicting_record_ids_count: number;
    conflicting_record_ids: string[];
  };
  normalization_summary: {
    trimmed_code_fields: number;
    uppercased_code_fields: number;
    comma_stripped_numbers: number;
    converted_dmy_dates: number;
  };
  quarantine_breakdown: {
    total_quarantined_rows_counted_once: number;
    multi_reason_rows_count: number;
    by_reason_code: Record<string, number>;
  };
  clean_status_distribution: Record<string, number>;
  catalog_uniqueness_checks: {
    units_unique_keys: number;
    items_unique_keys: number;
    parties_unique_keys: number;
    events_unique_event_ids: number;
    events_distinct_record_ids: number;
    all_catalog_keys_unique: boolean;
  };
  join_integrity_checks: {
    rows_before_join: number;
    rows_after_join: number;
    row_count_unchanged: boolean;
    revenue_before_join_vnd: string;
    revenue_after_join_vnd: string;
    revenue_unchanged: boolean;
    clean_records_with_events: number;
    clean_records_without_events_na_score: number;
    quarantined_records_having_events_not_resurrected: number;
  };
  outlier_iqr_summary: {
    policy: string;
    quantity_all_clean: IqrMetricSummary;
    unit_price_all_clean: IqrMetricSummary;
    revenue_completed: IqrMetricSummary;
    total_flagged_clean_rows: number;
  };
}

export interface PrepResult {
  cleanRows: CleanRow[];
  duplicateRows: DuplicateRow[];
  quarantineRows: QuarantineRow[];
  qualityReport: QualityReport;
  quarantineRateNum: number;
  checkpoint2NeedsApproval: boolean;
  conflictHaltRequired: boolean;
}

export interface TopOutlierRow {
  rank: number;
  record_id: string;
  campus_id: string;
  course_id: string;
  category: string;
  channel: string;
  quantity: number;
  unit_price: string;
  r: string;
  attendance_pct: string;
  outlier_flags: string;
}

export interface EdaSummary {
  completed_revenue_descriptive_stats: {
    variable: string;
    std_convention: string;
    ddof: number;
    count: number;
    sum_vnd: string;
    mean_vnd: string;
    median_vnd: string;
    std_vnd: string;
    min_vnd: string;
    max_vnd: string;
    P25_vnd: string;
    P75_vnd: string;
    IQR_vnd: string;
    skewness: string;
    CV: string;
    CV_pct: string;
  };
  discount_vs_attendance_correlation: {
    n_valid_pairs: number;
    pearson: { r: number; p_value: number; p_value_formatted: string };
    spearman: { rho: number; p_value: number; p_value_formatted: string };
    discount_rate_skewness: number;
    discount_rate_unique_tiers: number[];
    attendance_pct_skewness: number;
    recommended_metric: string;
    recommendation_rationale: string;
  };
  top_10_valid_outliers: TopOutlierRow[];
  charts_data: {
    revenueHistogram: Array<{ binLabel: string; midMillion: number; count: number }>;
    monthlyTrend2025: Array<{
      month: string;
      label: string;
      revenueBillion: number;
      targetBillion: number;
      achievementPct: number;
    }>;
    channelComparison: Array<{
      channel: string;
      revenueBillion: number;
      meanAttendancePct: number;
      completedCount: number;
    }>;
    categoryComparison: Array<{
      category: string;
      revenueBillion: number;
      meanAttendancePct: number;
      completedCount: number;
    }>;
    discountBands: Array<{
      band: string;
      count: number;
      meanAttendance: number;
      medianAttendance: number;
      p25: number;
      p75: number;
    }>;
    scatterSample: Array<{
      discountPct: number;
      attendancePct: number;
      channel: string;
    }>;
  };
}

export interface KpiPack {
  total_records: number;
  completed_count: number;
  cancelled_count: number;
  returned_count: number;
  total_revenue: string;
  total_cost: string;
  total_gross_profit: string;
  gross_margin: string;
  gross_margin_pct: string;
  avg_completed_value: string;
  mean_attendance_pct: string;
  revenue_target: string;
  target_achievement_rate: string;
  target_achievement_pct: string;
  kpi_explanation: string;
}

export interface MonthlyCampusKpiRow extends KpiPack {
  month: string;
  campus_id: string;
  unit_name: string;
  region: string;
  promo_index: string;
  operating_days: string;
}

export interface KpiSummary {
  overall_kpis: KpiPack;
  pre_join_aggregation_integrity: {
    grain: string;
    monthly_campus_rows: number;
    transactions_before_join: number;
    transactions_after_join: number;
    revenue_before_join_vnd: string;
    revenue_after_join_vnd: string;
    raw_targets_sum_vnd: string;
    joined_targets_sum_vnd: string;
    target_not_multiplied: boolean;
    months_without_targets: string[];
  };
  monthly_summary: Record<string, KpiPack>;
  monthly_campus_rows: MonthlyCampusKpiRow[];
  by_category_reference: Record<string, KpiPack>;
  by_channel_reference: Record<string, KpiPack>;
}

export type DimensionKey = "campus_id" | "channel" | "category" | "region" | "segment";

export interface DecompRow {
  dimension: DimensionKey;
  group_key: string;
  q3_total_records: number;
  q4_total_records: number;
  q3_completed_count: number;
  q4_completed_count: number;
  q3_revenue_vnd: string;
  q4_revenue_vnd: string;
  delta_revenue_vnd: string;
  pct_change: string;
  pct_change_percent: string;
  share_of_total_delta_pct: string;
  q3_gross_profit_vnd: string;
  q4_gross_profit_vnd: string;
  delta_gross_profit_vnd: string;
  q3_mean_discount_rate: string;
  q4_mean_discount_rate: string;
  q3_mean_attendance_pct: string;
  q4_mean_attendance_pct: string;
}

export interface DimensionReconciliation {
  dimension: DimensionKey;
  groups_count: number;
  sum_q3_revenue_vnd: string;
  sum_q4_revenue_vnd: string;
  sum_delta_group_vnd: string;
  total_delta_vnd: string;
  reconciled_exact: boolean;
  top_positive_contributor: string;
  top_positive_delta_vnd: string;
  bottom_contributor: string;
  bottom_delta_vnd: string;
}

export interface ChannelCategoryCrosstabRow {
  channel: string;
  category: string;
  total_records: number;
  completed_count: number;
  cancelled_returned_rate_pct: string;
  category_share_within_channel_pct: string;
  mean_attendance_pct: string;
  median_attendance_pct: string;
  std_attendance_pct: string;
  mean_discount_rate_pct: string;
  total_revenue_vnd: string;
  avg_completed_value_vnd: string;
  gross_margin_pct: string;
}

export interface DiagnosticReport {
  q3_vs_q4_overview: {
    q3_period: string;
    q4_period: string;
    matched_campus_scope_count: number;
    same_unit_scope_verified: boolean;
    q3_kpis: KpiPack;
    q4_kpis: KpiPack;
    variance_summary: {
      delta_revenue_vnd: string;
      revenue_pct_change: string;
      revenue_pct_change_percent: string;
      delta_gross_profit_vnd: string;
      gross_profit_pct_change: string;
      gross_profit_pct_change_percent: string;
      delta_completed_count: number;
      delta_mean_attendance_pct_points: string;
    };
  };
  five_dimension_reconciliation: {
    cross_dimension_summing_prohibited: boolean;
    all_5_dimensions_reconciled_exact: boolean;
    by_dimension: Record<DimensionKey, DimensionReconciliation>;
  };
  decompositions_5d: Record<DimensionKey, DecompRow[]>;
  channel_attendance_and_category_control: {
    by_channel: Record<
      string,
      {
        total_records: number;
        completed_count: number;
        cancelled_or_returned_rate_pct: string;
        mean_attendance_pct: string;
        category_standardized_attendance_pct: string;
        mean_discount_rate_pct: string;
        total_revenue_vnd: string;
        avg_completed_value_vnd: string;
        gross_margin_pct: string;
      }
    >;
    anova_attendance_across_channels: { f_stat: number; p_value: number };
    kruskal_attendance_across_channels: { h_stat: number; p_value: number };
    channel_x_category_crosstab: ChannelCategoryCrosstabRow[];
  };
  hypothesis_testing: {
    hypothesis_1_discount_and_partner_channel: {
      statement: string;
      verdict: string;
      conclusion: string;
      partner_q3_discount_pct: string;
      partner_q4_discount_pct: string;
      spearman_discount_vs_margin_rho: number;
      spearman_discount_vs_attendance_rho: number;
      spearman_discount_vs_attendance_p: number;
    };
    hypothesis_2_category_mix_q3_q4_and_attendance: {
      statement: string;
      verdict: string;
      conclusion: string;
      kruskal_h: number;
      kruskal_p: number;
    };
  };
}

export interface FcaiInsight {
  id: string;
  title: string;
  finding: string;
  cause: string;
  action: string;
  impact: string;
}

export interface ActionRecommendation {
  id: string;
  title: string;
  targetScope: string;
  concreteMechanism: string;
  trackingKpi: string;
  limitationAndGuardrail: string;
}

export interface ReplayStepSummary {
  runIndex: number;
  batchRowsRead: number;
  newCleanAdded: number;
  newDuplicatesAdded: number;
  newQuarantineAdded: number;
  totalCleanRows: number;
  totalDuplicateRows: number;
  totalQuarantineRows: number;
  totalRevenueVnd: string;
  jan2026Kpis: KpiPack;
}

export interface SingleTestCaseResult {
  id: string;
  name: string;
  passed: boolean;
  summary: string;
  details: Record<string, unknown>;
}

export interface PipelineTimingEntry {
  runNumber: number;
  startedAtIso: string;
  totalMs: number;
  skill1Ms: number;
  skill2Ms: number;
  skill3Ms: number;
  skill4Ms: number;
  totalRevenueVnd: string;
  cleanRows: number;
}
