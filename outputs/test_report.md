# BÁO CÁO KIỂM THỬ TẤT ĐỊNH HỆ THỐNG PHÂN TÍCH ĐỀ 08 – TRUNG TÂM HỌC MỞ

- **Thời điểm chạy (UTC):** `2026-12-07T04:33:46.232717+00:00`
- **Tổng số bài kiểm thử bắt buộc:** `8`
- **Số bài đạt (PASS):** `8/8` (`100.0%`)
- **Tính tái lập 2 lần chạy liên tiếp:** `PASS` (Run 1: `21.836s`, Run 2: `19.8182s`)

## Tổng hợp Trạng thái 8 Bài Kiểm Thử Bắt Buộc

| STT | Mã kiểm thử | Nội dung kiểm thử | Kết quả |
|---:|---|---|---|
| 1 | `TEST_01_NORMALIZATION` | Chuẩn hóa mã, chữ hoa, dấu phẩy hàng nghìn và ngày lịch hợp lệ | **PASS** |
| 2 | `TEST_02_DEDUPLICATION_AND_CONFLICT` | Khử trùng tương đương và cách ly toàn bộ nhóm mã xung đột kèm cờ dừng | **PASS** |
| 3 | `TEST_03_QUARANTINE_AND_RECONCILIATION` | Cách ly dòng lỗi không tự điền giá chuẩn, gom nhiều lý do đếm 1 lần và đối soát dòng | **PASS** |
| 4 | `TEST_04_VALID_OUTLIERS_RETENTION` | Đánh dấu ngoại lai hợp lệ bằng IQR không tự xóa và bảo toàn đủ 3 trạng thái | **PASS** |
| 5 | `TEST_05_JOIN_INTEGRITY_AND_EVENTS` | Nối danh mục nhiều-một, tổng hợp events trước khi nối và không nhân bản dòng/doanh thu/chỉ tiêu | **PASS** |
| 6 | `TEST_06_KPI_FORMULAS_AND_ZERO_DIVISION` | Công thức KPI Decimal(ROUND_HALF_UP), xử lý mẫu số = 0 và đối soát độc lập sai số = 0.00 | **PASS** |
| 7 | `TEST_07_IDEMPOTENT_REPLAY_BATCH` | Nạp lặp replay_batch.csv 2 lần liên tiếp chứng minh idempotent và xử lý tháng 01/2026 chưa có chỉ tiêu/events | **PASS** |
| 8 | `TEST_08_MISSING_COLUMNS_AND_OUTPUT_PROTECTION` | Thiếu cột bắt buộc dừng báo lỗi tường minh, bảo toàn kết quả cũ và giữ nguyên dữ liệu gốc Read-Only | **PASS** |

## Bằng Chứng Chi Tiết Từng Bài Kiểm Thử

### 1. Chuẩn hóa mã, chữ hoa, dấu phẩy hàng nghìn và ngày lịch hợp lệ (`TEST_01_NORMALIZATION`)

```json
{
  "production_normalization_counts": {
    "trimmed_code_fields": 480,
    "uppercased_code_fields": 960,
    "comma_stripped_numbers": 480,
    "converted_dmy_dates": 480
  },
  "verified_records": {
    "D08-000007_trim_upper_campus": "U002",
    "D08-000008_upper_status": "COMPLETED",
    "D08-000009_comma_stripped_price": "4588500",
    "D08-000006_dmy_to_iso_date": "2025-09-09",
    "D08-000004_feb30_quarantined_reason": "INVALID_RECORD_DATE"
  },
  "calendar_edge_cases_rejected": [
    "2025-02-30",
    "2025-02-29",
    "31/04/2025",
    "2025/05/01"
  ]
}
```

### 2. Khử trùng tương đương và cách ly toàn bộ nhóm mã xung đột kèm cờ dừng (`TEST_02_DEDUPLICATION_AND_CONFLICT`)

```json
{
  "historical_equivalent_duplicates_count": 480,
  "sample_historical_duplicate": {
    "record_id": "D08-000050",
    "source_file": "source_B.csv",
    "source_row": "24001",
    "kept_source_file": "source_B.csv",
    "kept_source_row": "25",
    "reason": "DUPLICATE_EQUIVALENT_RECORD_ID"
  },
  "synthetic_conflict_verification": {
    "equivalent_pair_kept_in_clean": [
      "D08-EQV01"
    ],
    "equivalent_pair_excess_in_duplicates": [
      "D08-EQV01"
    ],
    "conflicting_group_all_quarantined": [
      "D08-CONF01",
      "D08-CONF01"
    ],
    "conflict_halt_flag_raised": true
  }
}
```

### 3. Cách ly dòng lỗi không tự điền giá chuẩn, gom nhiều lý do đếm 1 lần và đối soát dòng (`TEST_03_QUARANTINE_AND_RECONCILIATION`)

```json
{
  "production_reconciliation": {
    "raw_rows": 48480,
    "clean_rows": 45120,
    "quarantine_rows": 2880,
    "duplicate_rows": 480,
    "reconciled": true,
    "equation": "48480 == 45120 + 2880 + 480"
  },
  "production_quarantine_by_reason": {
    "INVALID_FK_COURSE_ID": 480,
    "INVALID_RECORD_DATE": 480,
    "INVALID_UNIT_PRICE_NUMBER": 480,
    "MISSING_CAMPUS_ID": 480,
    "NON_POSITIVE_QUANTITY": 480,
    "OUT_OF_RANGE_DISCOUNT_RATE": 480
  },
  "no_standard_price_imputation_verified_on": {
    "record_id": "D08-000003",
    "raw_unit_price": "not_available",
    "quarantined_reason": "INVALID_UNIT_PRICE_NUMBER"
  },
  "multi_reason_single_row_verified": {
    "raw_rows": 1,
    "quarantine_rows_counted_once": 1,
    "reasons_captured_count": 11,
    "combined_reason": "INVALID_FK_CAMPUS_ID; INVALID_FK_COURSE_ID; INVALID_FK_LEARNER_ID; INVALID_RECORD_DATE; INVALID_CHANNEL; INVALID_STATUS; NON_INTEGER_QUANTITY; NEGATIVE_UNIT_PRICE; NEGATIVE_UNIT_COST; OUT_OF_RANGE_DISCOUNT_RATE; OUT_OF_RANGE_ATTENDANCE_PCT"
  }
}
```

### 4. Đánh dấu ngoại lai hợp lệ bằng IQR không tự xóa và bảo toàn đủ 3 trạng thái (`TEST_04_VALID_OUTLIERS_RETENTION`)

```json
{
  "outlier_iqr_summary": {
    "policy": "FLAG_ONLY_DO_NOT_DELETE",
    "quantity_all_clean": {
      "q1": "2",
      "q3": "4",
      "iqr": "2",
      "lower_fence": "-1",
      "upper_fence": "7",
      "flagged_rows": 87
    },
    "unit_price_all_clean": {
      "q1": "2971600",
      "q3": "4784000",
      "iqr": "1812400",
      "lower_fence": "253000",
      "upper_fence": "7502600",
      "flagged_rows": 0
    },
    "revenue_completed": {
      "q1": "5571750",
      "q3": "15170800",
      "iqr": "9599050",
      "lower_fence": "-8826825",
      "upper_fence": "29569375",
      "flagged_rows": 248
    },
    "total_flagged_clean_rows": 257
  },
  "largest_valid_outlier_retained": {
    "record_id": "D08-047932",
    "quantity": "210",
    "revenue_vnd": "721505400",
    "outlier_flags": "OUTLIER_QUANTITY_IQR;OUTLIER_REVENUE_IQR"
  },
  "clean_status_distribution": {
    "CANCELLED": 3127,
    "COMPLETED": 39754,
    "RETURNED": 2239
  },
  "top_3_outliers": [
    {
      "rank": 1,
      "record_id": "D08-047932",
      "campus_id": "U028",
      "course_id": "P021",
      "category": "LANGUAGE",
      "channel": "DIRECT",
      "quantity": 210,
      "unit_price": "3542000",
      "r": "721505400",
      "attendance_pct": "36",
      "outlier_flags": "OUTLIER_QUANTITY_IQR;OUTLIER_REVENUE_IQR"
    },
    {
      "rank": 2,
      "record_id": "D08-007294",
      "campus_id": "U009",
      "course_id": "P051",
      "category": "DESIGN",
      "channel": "DIRECT",
      "quantity": 150,
      "unit_price": "4784000",
      "r": "681720000",
      "attendance_pct": "30",
      "outlier_flags": "OUTLIER_QUANTITY_IQR;OUTLIER_REVENUE_IQR"
    },
    {
      "rank": 3,
      "record_id": "D08-044806",
      "campus_id": "U008",
      "course_id": "P033",
      "category": "LANGUAGE",
      "channel": "DIRECT",
      "quantity": 150,
      "unit_price": "4784000",
      "r": "660192000",
      "attendance_pct": "73",
      "outlier_flags": "OUTLIER_QUANTITY_IQR;OUTLIER_REVENUE_IQR"
    }
  ]
}
```

### 5. Nối danh mục nhiều-một, tổng hợp events trước khi nối và không nhân bản dòng/doanh thu/chỉ tiêu (`TEST_05_JOIN_INTEGRITY_AND_EVENTS`)

```json
{
  "catalog_uniqueness": {
    "units_unique_keys": 30,
    "items_unique_keys": 120,
    "parties_unique_keys": 6000,
    "events_unique_event_ids": 71824,
    "events_distinct_record_ids": 35897,
    "all_catalog_keys_unique": true
  },
  "join_integrity": {
    "rows_before_join": 45120,
    "rows_after_join": 45120,
    "row_count_unchanged": true,
    "revenue_before_join_vnd": "465720850973",
    "revenue_after_join_vnd": "465720850973",
    "revenue_unchanged": true,
    "clean_records_with_events": 33708,
    "clean_records_without_events_na_score": 11412,
    "quarantined_records_having_events_not_resurrected": 2189
  },
  "sample_no_event_clean_record": {
    "record_id": "D08-000006",
    "event_count": 0,
    "event_score_mean": "NA (empty in CSV)"
  },
  "quarantined_record_with_event_blocked": "D08-000001",
  "target_join_integrity": {
    "grain": "(month, campus_id)",
    "monthly_campus_rows": 360,
    "transactions_before_join": 45120,
    "transactions_after_join": 45120,
    "revenue_before_join_vnd": "465720850973",
    "revenue_after_join_vnd": "465720850973",
    "raw_targets_sum_vnd": "482961788443",
    "joined_targets_sum_vnd": "482961788443",
    "target_not_multiplied": true,
    "months_without_targets": []
  }
}
```

### 6. Công thức KPI Decimal(ROUND_HALF_UP), xử lý mẫu số = 0 và đối soát độc lập sai số = 0.00 (`TEST_06_KPI_FORMULAS_AND_ZERO_DIVISION`)

```json
{
  "half_up_rounding_10_5_to_11": "11",
  "zero_denominator_output": {
    "total_records": 1,
    "completed_count": 0,
    "cancelled_count": 1,
    "returned_count": 0,
    "total_revenue": "0",
    "total_cost": "0",
    "total_gross_profit": "0",
    "gross_margin": "NA",
    "gross_margin_pct": "NA",
    "avg_completed_value": "NA",
    "mean_attendance_pct": "NA",
    "revenue_target": "0",
    "target_achievement_rate": "NA",
    "target_achievement_pct": "NA",
    "kpi_explanation": "Biên lợi nhuận = NA vì tổng doanh thu SUM(r) = 0. | Giá trị giao dịch hoàn tất TB = NA vì COUNT(COMPLETED) = 0. | Tỷ lệ tham gia bình quân = NA vì không có giao dịch COMPLETED hợp lệ. | Tỷ lệ hoàn thành chỉ tiêu = NA vì tổng chỉ tiêu SUM(revenue_target) = 0."
  },
  "independent_verifier_imports": [
    "__future__",
    "csv",
    "datetime",
    "decimal",
    "json",
    "pathlib",
    "re",
    "typing"
  ],
  "independent_kpi_verification": {
    "pure_stdlib_only": true,
    "skills_imported": false,
    "independent_clean_rows": 45120,
    "independent_completed_rows": 39754,
    "kpis_compared_count": 6,
    "all_errors_zero": true,
    "comparisons": [
      {
        "kpi": "total_revenue",
        "independent_value": "465720850973",
        "pipeline_value": "465720850973",
        "abs_error": "0.00",
        "exact_match": true
      },
      {
        "kpi": "total_gross_profit",
        "independent_value": "205306047493",
        "pipeline_value": "205306047493",
        "abs_error": "0.00",
        "exact_match": true
      },
      {
        "kpi": "gross_margin",
        "independent_value": "0.440835",
        "pipeline_value": "0.440835",
        "abs_error": "0.00",
        "exact_match": true
      },
      {
        "kpi": "avg_completed_value",
        "independent_value": "11715068.95",
        "pipeline_value": "11715068.95",
        "abs_error": "0.00",
        "exact_match": true
      },
      {
        "kpi": "target_achievement_rate",
        "independent_value": "0.964302",
        "pipeline_value": "0.964302",
        "abs_error": "0.00",
        "exact_match": true
      },
      {
        "kpi": "mean_attendance_pct",
        "independent_value": "62.57",
        "pipeline_value": "62.57",
        "abs_error": "0.00",
        "exact_match": true
      }
    ]
  }
}
```

### 7. Nạp lặp replay_batch.csv 2 lần liên tiếp chứng minh idempotent và xử lý tháng 01/2026 chưa có chỉ tiêu/events (`TEST_07_IDEMPOTENT_REPLAY_BATCH`)

```json
{
  "replay_run_1": {
    "batch_rows_read": 1050,
    "new_clean_added": 1000,
    "new_duplicates_added": 50,
    "new_quarantine_added": 0,
    "total_clean_rows": 46120,
    "total_duplicate_rows": 530,
    "total_quarantine_rows": 2880,
    "total_revenue_vnd": "476037987009",
    "valid_record_ids_count": 46120
  },
  "replay_run_2": {
    "batch_rows_read": 1050,
    "new_clean_added": 0,
    "new_duplicates_added": 1050,
    "new_quarantine_added": 0,
    "total_clean_rows": 46120,
    "total_duplicate_rows": 1580,
    "total_quarantine_rows": 2880,
    "total_revenue_vnd": "476037987009",
    "valid_record_ids_count": 46120
  },
  "idempotent_keys_equal": true,
  "idempotent_revenue_equal": true,
  "jan_2026_kpi_summary": {
    "total_records": 1000,
    "completed_count": 890,
    "cancelled_count": 51,
    "returned_count": 59,
    "total_revenue": "10317136036",
    "total_cost": "5739825260",
    "total_gross_profit": "4577310776",
    "gross_margin": "0.443661",
    "gross_margin_pct": "44.37",
    "avg_completed_value": "11592287.68",
    "mean_attendance_pct": "61.58",
    "revenue_target": "NA",
    "target_achievement_rate": "NA",
    "target_achievement_pct": "NA",
    "kpi_explanation": "Tỷ lệ hoàn thành chỉ tiêu = NA vì kỳ/đơn vị chưa được giao chỉ tiêu (không tự gán 0 hay coi là không đạt)."
  },
  "jan_2026_events_na_verified_count": 1000
}
```

### 8. Thiếu cột bắt buộc dừng báo lỗi tường minh, bảo toàn kết quả cũ và giữ nguyên dữ liệu gốc Read-Only (`TEST_08_MISSING_COLUMNS_AND_OUTPUT_PROTECTION`)

```json
{
  "missing_columns_detected": [
    "discount_rate",
    "attendance_pct"
  ],
  "error_message": "[SCHEMA_ERROR] Tệp 'broken_source.csv' thiếu 2 cột bắt buộc theo Mục 2 DATA_DICTIONARY.md: ['discount_rate', 'attendance_pct']. Các cột hiện có sau ánh xạ: ['record_id', 'record_date', 'campus_id', 'course_id', 'learner_id', 'channel', 'quantity', 'unit_price', 'unit_cost', 'status']. Đã dừng xuất kết quả mới và bảo toàn nguyên vẹn thư mục outputs/ trước đó.",
  "protected_outputs_sha256_unchanged": true,
  "protected_files_checked": [
    "clean.csv",
    "duplicates.csv",
    "quarantine.csv",
    "quality_report.json",
    "kpi_summary.json"
  ],
  "source_manifest_readonly_sha256_verified": true,
  "manifest_files_checked": 9
}
```
