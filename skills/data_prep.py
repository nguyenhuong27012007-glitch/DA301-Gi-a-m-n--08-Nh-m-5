"""Skill 1: Deterministic Data Preparation, Deduplication, Quarantine & Enrichment (De 08).

100% deterministic pure-Python logic using standard `csv` and `decimal.Decimal`.
Never modifies input directory `Du_lieu/De_08` and preserves prior valid `outputs/` on schema/halt errors.
"""

from __future__ import annotations

import csv
import json
import re
import shutil
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from skills import PROJECT_ROOT, resolve_data_dir

REQUIRED_COLUMNS: tuple[str, ...] = (
    "record_id",
    "record_date",
    "campus_id",
    "course_id",
    "learner_id",
    "channel",
    "quantity",
    "unit_price",
    "unit_cost",
    "discount_rate",
    "status",
    "attendance_pct",
)

VALID_CHANNELS: frozenset[str] = frozenset({"DIRECT", "WEBSITE", "PARTNER"})
VALID_STATUSES: frozenset[str] = frozenset({"COMPLETED", "CANCELLED", "RETURNED"})

DATE_ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DATE_DMY_RE = re.compile(r"^\d{2}/\d{2}/\d{4}$")

CLEAN_FIELDNAMES: tuple[str, ...] = (
    "record_id",
    "record_date",
    "month",
    "campus_id",
    "unit_name",
    "region",
    "course_id",
    "item_name",
    "category",
    "learner_id",
    "segment",
    "channel",
    "quantity",
    "unit_price",
    "unit_cost",
    "discount_rate",
    "status",
    "attendance_pct",
    "revenue",
    "cost",
    "gross_profit",
    "gross_margin",
    "event_count",
    "event_score_mean",
    "is_outlier_quantity",
    "is_outlier_revenue",
    "is_outlier",
    "outlier_flags",
    "source_file",
    "source_row",
)

DUPLICATE_FIELDNAMES: tuple[str, ...] = (
    "record_id",
    "record_date",
    "campus_id",
    "course_id",
    "learner_id",
    "channel",
    "quantity",
    "unit_price",
    "unit_cost",
    "discount_rate",
    "status",
    "attendance_pct",
    "source_file",
    "source_row",
    "kept_source_file",
    "kept_source_row",
    "reason",
)

QUARANTINE_FIELDNAMES: tuple[str, ...] = (
    "record_id",
    "record_date",
    "campus_id",
    "course_id",
    "learner_id",
    "channel",
    "quantity",
    "unit_price",
    "unit_cost",
    "discount_rate",
    "status",
    "attendance_pct",
    "source_file",
    "source_row",
    "reason",
)


class DataPrepError(Exception):
    """Base exception for deterministic data preparation errors."""


class MissingRequiredColumnsError(DataPrepError):
    """Raised when one or more mandatory columns (Section 2 DATA_DICTIONARY.md) are missing."""

    def __init__(self, source_file: str, missing_columns: list[str], actual_columns: list[str]) -> None:
        self.source_file = source_file
        self.missing_columns = missing_columns
        self.actual_columns = actual_columns
        msg = (
            f"[SCHEMA_ERROR] Tệp '{source_file}' thiếu {len(missing_columns)} cột bắt buộc "
            f"theo Mục 2 DATA_DICTIONARY.md: {missing_columns}. "
            f"Các cột hiện có sau ánh xạ: {actual_columns}. "
            f"Đã dừng xuất kết quả mới và bảo toàn nguyên vẹn thư mục outputs/ trước đó."
        )
        super().__init__(msg)


class CatalogUniquenessError(DataPrepError):
    """Raised when a master catalog table violates primary key uniqueness."""


class DuplicateKeyConflictError(DataPrepError):
    """Raised when duplicate record_id rows have conflicting business content."""

    def __init__(self, conflicting_ids: list[str], prep_result: dict[str, Any]) -> None:
        self.conflicting_ids = conflicting_ids
        self.prep_result = prep_result
        msg = (
            f"[CONFLICT_HALT] Phát hiện {len(conflicting_ids)} mã record_id trùng khóa nhưng khác nội dung nghiệp vụ: "
            f"{conflicting_ids[:10]}. Đã cách ly toàn bộ nhóm mã xung đột và bật cờ dừng chờ người kiểm tra."
        )
        super().__init__(msg)


def round_half_up_vnd(value: Decimal) -> Decimal:
    """Round exact Decimal to nearest integer VND using ROUND_HALF_UP (e.g. 10.5 -> 11)."""
    return value.quantize(Decimal("1"), rounding=ROUND_HALF_UP)


def format_decimal_clean(value: Decimal) -> str:
    """Format Decimal cleanly without scientific notation or trailing insignificant zeros."""
    normalized = value.normalize()
    sign, digits, exponent = normalized.as_tuple()
    if exponent >= 0:
        int_str = "".join(map(str, digits)) + ("0" * exponent)
        return f"-{int_str}" if sign and int_str != "0" else (int_str or "0")
    fixed = format(value, "f")
    if "." in fixed:
        fixed = fixed.rstrip("0").rstrip(".")
    return "0" if fixed in ("", "-0") else fixed


def parse_strict_date(raw_date: str | None) -> tuple[str | None, str | None]:
    """Parse date accepting ONLY YYYY-MM-DD or DD/MM/YYYY and checking calendar validity.

    Returns (canonical_iso_date, format_used) or (None, None) if invalid/empty.
    """
    text = (raw_date or "").strip()
    if not text:
        return None, None
    if DATE_ISO_RE.match(text):
        try:
            dt = datetime.strptime(text, "%Y-%m-%d")
            return dt.strftime("%Y-%m-%d"), "YYYY-MM-DD"
        except ValueError:
            return None, None
    if DATE_DMY_RE.match(text):
        try:
            dt = datetime.strptime(text, "%d/%m/%Y")
            return dt.strftime("%Y-%m-%d"), "DD/MM/YYYY"
        except ValueError:
            return None, None
    return None, None


def parse_clean_decimal(raw_val: str | None) -> tuple[Decimal | None, bool]:
    """Strip whitespace and thousand-separator commas, then parse as finite Decimal.

    Returns (decimal_value_or_None, had_comma_stripped).
    """
    raw_str = (raw_val or "").strip()
    if not raw_str:
        return None, False
    had_comma = "," in raw_str
    cleaned = raw_str.replace(",", "")
    try:
        dec = Decimal(cleaned)
        if not dec.is_finite():
            return None, had_comma
        return dec, had_comma
    except InvalidOperation:
        return None, had_comma


def compute_transaction_financials(
    status: str,
    quantity: Decimal,
    unit_price: Decimal,
    unit_cost: Decimal,
    discount_rate: Decimal,
) -> tuple[Decimal, Decimal, Decimal, str]:
    """Compute exact (revenue r, cost c, gross_profit g, gross_margin_str) per Section 5 rules."""
    if status == "COMPLETED":
        r = round_half_up_vnd(quantity * unit_price * (Decimal("1") - discount_rate))
        c = round_half_up_vnd(quantity * unit_cost)
        g = r - c
        if r > Decimal("0"):
            gm = format((g / r).quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP), "f")
        else:
            gm = "NA"
        return r, c, g, gm
    return Decimal("0"), Decimal("0"), Decimal("0"), "NA"


def decimal_percentile_linear(sorted_values: list[Decimal], pct: Decimal) -> Decimal:
    """Compute exact linear-interpolated percentile (Type-7 quantile, pct in [0, 100]) in Decimal."""
    n = len(sorted_values)
    if n == 0:
        return Decimal("0")
    if n == 1:
        return sorted_values[0]
    pos = (pct / Decimal("100")) * Decimal(n - 1)
    lo = int(pos)
    hi = min(lo + 1, n - 1)
    frac = pos - Decimal(lo)
    return sorted_values[lo] + frac * (sorted_values[hi] - sorted_values[lo])


def compute_iqr_bounds(values: list[Decimal]) -> dict[str, Decimal]:
    """Compute Q1, Q3, IQR, lower_fence (Q1 - 1.5*IQR), upper_fence (Q3 + 1.5*IQR)."""
    if not values:
        zero = Decimal("0")
        return {"q1": zero, "q3": zero, "iqr": zero, "lower_fence": zero, "upper_fence": zero}
    s = sorted(values)
    q1 = decimal_percentile_linear(s, Decimal("25"))
    q3 = decimal_percentile_linear(s, Decimal("75"))
    iqr = q3 - q1
    lower = q1 - Decimal("1.5") * iqr
    upper = q3 + Decimal("1.5") * iqr
    return {
        "q1": q1,
        "q3": q3,
        "iqr": iqr,
        "lower_fence": lower,
        "upper_fence": upper,
    }


def load_catalog_and_events(data_dir: Path) -> dict[str, Any]:
    """Load and verify uniqueness of units, items, parties, and pre-aggregate events by record_id."""
    units_map: dict[str, dict[str, str]] = {}
    with (data_dir / "units.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for idx, row in enumerate(csv.DictReader(f), start=1):
            cid = (row.get("campus_id") or "").strip().upper()
            if not cid:
                raise CatalogUniquenessError(f"units.csv dòng {idx} thiếu khóa campus_id.")
            if cid in units_map:
                raise CatalogUniquenessError(f"units.csv trùng khóa chính campus_id='{cid}'.")
            units_map[cid] = {
                "campus_id": cid,
                "unit_name": (row.get("unit_name") or "").strip(),
                "region": (row.get("region") or "").strip().upper(),
            }

    items_map: dict[str, dict[str, str]] = {}
    with (data_dir / "items.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for idx, row in enumerate(csv.DictReader(f), start=1):
            coid = (row.get("course_id") or "").strip().upper()
            if not coid:
                raise CatalogUniquenessError(f"items.csv dòng {idx} thiếu khóa course_id.")
            if coid in items_map:
                raise CatalogUniquenessError(f"items.csv trùng khóa chính course_id='{coid}'.")
            items_map[coid] = {
                "course_id": coid,
                "item_name": (row.get("item_name") or "").strip(),
                "category": (row.get("category") or "").strip().upper(),
            }

    parties_map: dict[str, dict[str, str]] = {}
    with (data_dir / "parties.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for idx, row in enumerate(csv.DictReader(f), start=1):
            lid = (row.get("learner_id") or "").strip().upper()
            if not lid:
                raise CatalogUniquenessError(f"parties.csv dòng {idx} thiếu khóa learner_id.")
            if lid in parties_map:
                raise CatalogUniquenessError(f"parties.csv trùng khóa chính learner_id='{lid}'.")
            parties_map[lid] = {
                "learner_id": lid,
                "segment": (row.get("segment") or "").strip().upper(),
            }

    seen_event_ids: set[str] = set()
    events_by_record: dict[str, list[Decimal]] = defaultdict(list)
    total_events_rows = 0
    with (data_dir / "events.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for idx, row in enumerate(csv.DictReader(f), start=1):
            total_events_rows += 1
            eid = (row.get("event_id") or "").strip().upper()
            if not eid:
                raise CatalogUniquenessError(f"events.csv dòng {idx} thiếu khóa event_id.")
            if eid in seen_event_ids:
                raise CatalogUniquenessError(f"events.csv trùng khóa event_id='{eid}'.")
            seen_event_ids.add(eid)
            rid = (row.get("record_id") or "").strip().upper()
            score_dec, _ = parse_clean_decimal(row.get("event_score"))
            if rid and score_dec is not None:
                events_by_record[rid].append(score_dec)

    events_agg: dict[str, dict[str, Any]] = {}
    for rid, scores in events_by_record.items():
        cnt = len(scores)
        mean_val = (sum(scores, Decimal("0")) / Decimal(cnt)).quantize(
            Decimal("0.0001"), rounding=ROUND_HALF_UP
        )
        events_agg[rid] = {
            "event_count": cnt,
            "event_score_mean": format_decimal_clean(mean_val),
        }

    return {
        "units": units_map,
        "items": items_map,
        "parties": parties_map,
        "events_agg": events_agg,
        "total_events_rows": total_events_rows,
    }


def read_and_map_source_file(
    csv_path: Path,
    schema_mapping: dict[str, dict[str, str]],
    source_label: str | None = None,
) -> list[dict[str, Any]]:
    """Read a CSV source file with utf-8-sig, map columns, enforce 12 required columns, attach lineage."""
    fname = source_label or csv_path.name
    col_map = schema_mapping.get(fname) or schema_mapping.get(csv_path.name) or {}

    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise MissingRequiredColumnsError(fname, list(REQUIRED_COLUMNS), [])

        mapped_headers = [col_map.get(col.strip(), col.strip()) for col in reader.fieldnames]
        missing = [req for req in REQUIRED_COLUMNS if req not in mapped_headers]
        if missing:
            raise MissingRequiredColumnsError(fname, missing, mapped_headers)

        records: list[dict[str, Any]] = []
        for row_idx, raw_row in enumerate(reader, start=1):
            mapped_row: dict[str, Any] = {}
            for raw_k, raw_v in raw_row.items():
                if raw_k is None:
                    continue
                std_k = col_map.get(raw_k.strip(), raw_k.strip())
                mapped_row[std_k] = "" if raw_v is None else raw_v
            mapped_row["source_file"] = fname
            mapped_row["source_row"] = row_idx
            records.append(mapped_row)
    return records


def normalize_raw_record(
    raw_row: dict[str, Any],
    norm_stats: Counter | None = None,
) -> dict[str, Any]:
    """Normalize whitespace, casing, commas, and strict date formats on a mapped transaction row."""
    stats = norm_stats if norm_stats is not None else Counter()

    upper_fields = ("record_id", "campus_id", "course_id", "learner_id", "channel", "status")
    norm: dict[str, Any] = {
        "source_file": raw_row["source_file"],
        "source_row": int(raw_row["source_row"]),
    }

    for field in upper_fields:
        orig = raw_row.get(field) or ""
        stripped = orig.strip()
        if stripped != orig:
            stats["trimmed_code_fields"] += 1
        uppered = stripped.upper()
        if uppered != stripped:
            stats["uppercased_code_fields"] += 1
        norm[field] = uppered

    raw_date = (raw_row.get("record_date") or "").strip()
    iso_date, date_fmt = parse_strict_date(raw_date)
    if date_fmt == "DD/MM/YYYY":
        stats["converted_dmy_dates"] += 1
    norm["raw_record_date"] = raw_date
    norm["record_date"] = iso_date if iso_date is not None else raw_date
    norm["parsed_date"] = iso_date

    numeric_fields = ("quantity", "unit_price", "unit_cost", "discount_rate", "attendance_pct")
    for nf in numeric_fields:
        orig_num = (raw_row.get(nf) or "").strip()
        dec_val, had_comma = parse_clean_decimal(orig_num)
        if had_comma:
            stats["comma_stripped_numbers"] += 1
        norm[f"raw_{nf}"] = orig_num
        norm[f"dec_{nf}"] = dec_val
        norm[nf] = format_decimal_clean(dec_val) if dec_val is not None else orig_num

    # Canonical signature for deduplication equivalence (excluding lineage source_file/source_row)
    sig = (
        norm["record_id"],
        f"DATE:{iso_date}" if iso_date is not None else f"RAW_DATE:{raw_date}",
        norm["campus_id"],
        norm["course_id"],
        norm["learner_id"],
        norm["channel"],
        f"DEC:{format_decimal_clean(norm['dec_quantity'])}"
        if norm["dec_quantity"] is not None
        else f"RAW:{norm['raw_quantity']}",
        f"DEC:{format_decimal_clean(norm['dec_unit_price'])}"
        if norm["dec_unit_price"] is not None
        else f"RAW:{norm['raw_unit_price']}",
        f"DEC:{format_decimal_clean(norm['dec_unit_cost'])}"
        if norm["dec_unit_cost"] is not None
        else f"RAW:{norm['raw_unit_cost']}",
        f"DEC:{format_decimal_clean(norm['dec_discount_rate'])}"
        if norm["dec_discount_rate"] is not None
        else f"RAW:{norm['raw_discount_rate']}",
        norm["status"],
        f"DEC:{format_decimal_clean(norm['dec_attendance_pct'])}"
        if norm["dec_attendance_pct"] is not None
        else f"RAW:{norm['raw_attendance_pct']}",
    )
    norm["business_signature"] = sig
    return norm


def validate_normalized_record(
    norm: dict[str, Any],
    valid_units: set[str],
    valid_items: set[str],
    valid_parties: set[str],
) -> list[str]:
    """Validate a single normalized transaction record against all business & FK rules."""
    reasons: list[str] = []

    if not norm["record_id"]:
        reasons.append("MISSING_RECORD_ID")

    if not norm["campus_id"]:
        reasons.append("MISSING_CAMPUS_ID")
    elif norm["campus_id"] not in valid_units:
        reasons.append("INVALID_FK_CAMPUS_ID")

    if not norm["course_id"]:
        reasons.append("MISSING_COURSE_ID")
    elif norm["course_id"] not in valid_items:
        reasons.append("INVALID_FK_COURSE_ID")

    if not norm["learner_id"]:
        reasons.append("MISSING_LEARNER_ID")
    elif norm["learner_id"] not in valid_parties:
        reasons.append("INVALID_FK_LEARNER_ID")

    if not norm["raw_record_date"]:
        reasons.append("MISSING_RECORD_DATE")
    elif norm["parsed_date"] is None:
        reasons.append("INVALID_RECORD_DATE")

    if norm["channel"] not in VALID_CHANNELS:
        reasons.append("INVALID_CHANNEL")

    if norm["status"] not in VALID_STATUSES:
        reasons.append("INVALID_STATUS")

    q = norm["dec_quantity"]
    if q is None:
        reasons.append("INVALID_QUANTITY_NUMBER")
    elif q != q.to_integral_value():
        reasons.append("NON_INTEGER_QUANTITY")
    elif q <= Decimal("0"):
        reasons.append("NON_POSITIVE_QUANTITY")

    up = norm["dec_unit_price"]
    if up is None:
        reasons.append("INVALID_UNIT_PRICE_NUMBER")
    elif up < Decimal("0"):
        reasons.append("NEGATIVE_UNIT_PRICE")

    uc = norm["dec_unit_cost"]
    if uc is None:
        reasons.append("INVALID_UNIT_COST_NUMBER")
    elif uc < Decimal("0"):
        reasons.append("NEGATIVE_UNIT_COST")

    dr = norm["dec_discount_rate"]
    if dr is None:
        reasons.append("INVALID_DISCOUNT_RATE_NUMBER")
    elif dr < Decimal("0") or dr > Decimal("1"):
        reasons.append("OUT_OF_RANGE_DISCOUNT_RATE")

    ap = norm["dec_attendance_pct"]
    if ap is None:
        reasons.append("INVALID_ATTENDANCE_PCT_NUMBER")
    elif ap < Decimal("0") or ap > Decimal("100"):
        reasons.append("OUT_OF_RANGE_ATTENDANCE_PCT")

    return reasons


def prepare_dataset_in_memory(
    data_dir: Path,
    source_files: list[tuple[Path, str]] | None = None,
) -> dict[str, Any]:
    """Execute full deterministic data preparation in memory without side effects."""
    schema_mapping_path = data_dir / "schema_mapping.json"
    schema_mapping: dict[str, dict[str, str]] = {}
    if schema_mapping_path.exists():
        schema_mapping = json.loads(schema_mapping_path.read_text(encoding="utf-8"))

    catalog = load_catalog_and_events(data_dir)
    units_map = catalog["units"]
    items_map = catalog["items"]
    parties_map = catalog["parties"]
    events_agg = catalog["events_agg"]

    if source_files is None:
        source_files = [
            (data_dir / "source_A.csv", "source_A.csv"),
            (data_dir / "source_B.csv", "source_B.csv"),
        ]

    # Step 1 & 2: Read all source files and check mandatory 12 columns BEFORE doing anything else
    raw_records: list[dict[str, Any]] = []
    source_counts: dict[str, int] = {}
    for path, label in source_files:
        file_rows = read_and_map_source_file(path, schema_mapping, source_label=label)
        source_counts[label] = len(file_rows)
        raw_records.extend(file_rows)

    # Step 3: Normalize all records
    norm_stats: Counter = Counter()
    normalized_records = [normalize_raw_record(r, norm_stats) for r in raw_records]

    # Step 4: Group by non-empty record_id for deduplication & conflict detection
    grouped_by_id: dict[str, list[dict[str, Any]]] = defaultdict(list)
    missing_id_records: list[dict[str, Any]] = []
    for norm in normalized_records:
        if not norm["record_id"]:
            missing_id_records.append(norm)
        else:
            grouped_by_id[norm["record_id"]].append(norm)

    dedup_survivors: list[dict[str, Any]] = []
    duplicate_rows: list[dict[str, Any]] = []
    quarantine_rows: list[dict[str, Any]] = []
    reason_counter: Counter = Counter()
    conflicting_record_ids: list[str] = []

    for rid, group in grouped_by_id.items():
        if len(group) == 1:
            dedup_survivors.append(group[0])
            continue

        distinct_sigs = {item["business_signature"] for item in group}
        if len(distinct_sigs) > 1:
            # Rule 2: Conflicting duplicate record_id -> quarantine ENTIRE group & set halt flag
            conflicting_record_ids.append(rid)
            for item in group:
                reason_counter["CONFLICTING_DUPLICATE_RECORD_ID"] += 1
                quarantine_rows.append(
                    {
                        "record_id": item["record_id"],
                        "record_date": item["record_date"],
                        "campus_id": item["campus_id"],
                        "course_id": item["course_id"],
                        "learner_id": item["learner_id"],
                        "channel": item["channel"],
                        "quantity": item["quantity"],
                        "unit_price": item["unit_price"],
                        "unit_cost": item["unit_cost"],
                        "discount_rate": item["discount_rate"],
                        "status": item["status"],
                        "attendance_pct": item["attendance_pct"],
                        "source_file": item["source_file"],
                        "source_row": item["source_row"],
                        "reason": "CONFLICTING_DUPLICATE_RECORD_ID",
                    }
                )
        else:
            kept = group[0]
            dedup_survivors.append(kept)
            for dup in group[1:]:
                duplicate_rows.append(
                    {
                        "record_id": dup["record_id"],
                        "record_date": dup["record_date"],
                        "campus_id": dup["campus_id"],
                        "course_id": dup["course_id"],
                        "learner_id": dup["learner_id"],
                        "channel": dup["channel"],
                        "quantity": dup["quantity"],
                        "unit_price": dup["unit_price"],
                        "unit_cost": dup["unit_cost"],
                        "discount_rate": dup["discount_rate"],
                        "status": dup["status"],
                        "attendance_pct": dup["attendance_pct"],
                        "source_file": dup["source_file"],
                        "source_row": dup["source_row"],
                        "kept_source_file": kept["source_file"],
                        "kept_source_row": kept["source_row"],
                        "reason": "DUPLICATE_EQUIVALENT_RECORD_ID",
                    }
                )

    # Include missing-ID records in validation pass so they go cleanly to quarantine
    candidates_for_validation = dedup_survivors + missing_id_records

    valid_units_set = set(units_map.keys())
    valid_items_set = set(items_map.keys())
    valid_parties_set = set(parties_map.keys())

    pre_join_clean: list[dict[str, Any]] = []
    for norm in candidates_for_validation:
        reasons = validate_normalized_record(
            norm,
            valid_units=valid_units_set,
            valid_items=valid_items_set,
            valid_parties=valid_parties_set,
        )
        if reasons:
            for rsn in reasons:
                reason_counter[rsn] += 1
            quarantine_rows.append(
                {
                    "record_id": norm["record_id"],
                    "record_date": norm["record_date"],
                    "campus_id": norm["campus_id"],
                    "course_id": norm["course_id"],
                    "learner_id": norm["learner_id"],
                    "channel": norm["channel"],
                    "quantity": norm["quantity"],
                    "unit_price": norm["unit_price"],
                    "unit_cost": norm["unit_cost"],
                    "discount_rate": norm["discount_rate"],
                    "status": norm["status"],
                    "attendance_pct": norm["attendance_pct"],
                    "source_file": norm["source_file"],
                    "source_row": norm["source_row"],
                    "reason": "; ".join(reasons),
                }
            )
        else:
            r_val, c_val, g_val, gm_str = compute_transaction_financials(
                status=norm["status"],
                quantity=norm["dec_quantity"],
                unit_price=norm["dec_unit_price"],
                unit_cost=norm["dec_unit_cost"],
                discount_rate=norm["dec_discount_rate"],
            )
            norm["dec_revenue"] = r_val
            norm["dec_cost"] = c_val
            norm["dec_gross_profit"] = g_val
            norm["gross_margin_str"] = gm_str
            pre_join_clean.append(norm)

    # Pre-join metrics for reconciliation check
    rows_before_join = len(pre_join_clean)
    revenue_before_join = sum((r["dec_revenue"] for r in pre_join_clean), Decimal("0"))

    # Step 5: Compute IQR outlier thresholds (never delete valid outliers!)
    qty_bounds = compute_iqr_bounds([r["dec_quantity"] for r in pre_join_clean])
    price_bounds = compute_iqr_bounds([r["dec_unit_price"] for r in pre_join_clean])
    completed_revs = [r["dec_revenue"] for r in pre_join_clean if r["status"] == "COMPLETED"]
    rev_bounds = compute_iqr_bounds(completed_revs)

    # Step 6: Many-to-one enrichment with catalog tables & pre-aggregated events
    clean_rows: list[dict[str, Any]] = []
    clean_without_events = 0
    outlier_qty_count = 0
    outlier_rev_count = 0
    outlier_any_count = 0
    status_counter: Counter = Counter()

    for item in pre_join_clean:
        rid = item["record_id"]
        cid = item["campus_id"]
        coid = item["course_id"]
        lid = item["learner_id"]

        unit_info = units_map[cid]
        item_info = items_map[coid]
        party_info = parties_map[lid]
        ev_info = events_agg.get(rid)
        if ev_info is None:
            clean_without_events += 1
            ev_count = 0
            ev_mean = ""
        else:
            ev_count = ev_info["event_count"]
            ev_mean = ev_info["event_score_mean"]

        q_dec = item["dec_quantity"]
        r_dec = item["dec_revenue"]
        is_out_qty = q_dec < qty_bounds["lower_fence"] or q_dec > qty_bounds["upper_fence"]
        is_out_rev = (
            item["status"] == "COMPLETED"
            and (r_dec < rev_bounds["lower_fence"] or r_dec > rev_bounds["upper_fence"])
        )
        flags: list[str] = []
        if is_out_qty:
            outlier_qty_count += 1
            flags.append("OUTLIER_QUANTITY_IQR")
        if is_out_rev:
            outlier_rev_count += 1
            flags.append("OUTLIER_REVENUE_IQR")
        is_out_any = bool(flags)
        if is_out_any:
            outlier_any_count += 1

        status_counter[item["status"]] += 1

        clean_rows.append(
            {
                "record_id": rid,
                "record_date": item["parsed_date"],
                "month": item["parsed_date"][:7],
                "campus_id": cid,
                "unit_name": unit_info["unit_name"],
                "region": unit_info["region"],
                "course_id": coid,
                "item_name": item_info["item_name"],
                "category": item_info["category"],
                "learner_id": lid,
                "segment": party_info["segment"],
                "channel": item["channel"],
                "quantity": str(int(q_dec)),
                "unit_price": format_decimal_clean(item["dec_unit_price"]),
                "unit_cost": format_decimal_clean(item["dec_unit_cost"]),
                "discount_rate": format_decimal_clean(item["dec_discount_rate"]),
                "status": item["status"],
                "attendance_pct": format_decimal_clean(item["dec_attendance_pct"]),
                "revenue": str(r_dec),
                "cost": str(item["dec_cost"]),
                "gross_profit": str(item["dec_gross_profit"]),
                "gross_margin": item["gross_margin_str"],
                "event_count": ev_count,
                "event_score_mean": ev_mean,
                "is_outlier_quantity": is_out_qty,
                "is_outlier_revenue": is_out_rev,
                "is_outlier": is_out_any,
                "outlier_flags": ";".join(flags),
                "source_file": item["source_file"],
                "source_row": item["source_row"],
            }
        )

    # Deterministic sorting by record_id for clean output reproducibility
    clean_rows.sort(key=lambda r: r["record_id"])
    quarantine_rows.sort(key=lambda r: (r["source_file"], int(r["source_row"])))
    duplicate_rows.sort(key=lambda r: (r["source_file"], int(r["source_row"])))

    rows_after_join = len(clean_rows)
    revenue_after_join = sum((Decimal(r["revenue"]) for r in clean_rows), Decimal("0"))

    raw_total = len(raw_records)
    clean_total = len(clean_rows)
    quarantine_total = len(quarantine_rows)
    duplicate_total = len(duplicate_rows)

    if raw_total != clean_total + quarantine_total + duplicate_total:
        raise DataPrepError(
            f"Sai lệch đối soát dòng: raw={raw_total} != clean={clean_total} + "
            f"quarantine={quarantine_total} + duplicate={duplicate_total}"
        )
    if rows_before_join != rows_after_join or revenue_before_join != revenue_after_join:
        raise DataPrepError(
            f"Sai lệch sau nối bảng: rows {rows_before_join}->{rows_after_join}, "
            f"revenue {revenue_before_join}->{revenue_after_join}"
        )

    quarantined_ids = {r["record_id"] for r in quarantine_rows if r["record_id"]}
    quarantined_ids_with_events = sum(1 for qid in quarantined_ids if qid in events_agg)

    quality_report: dict[str, Any] = {
        "dataset": "De_08 - Trung tam dao tao Hoc Mo",
        "source_files": source_counts,
        "reconciliation": {
            "raw_rows": raw_total,
            "clean_rows": clean_total,
            "quarantine_rows": quarantine_total,
            "duplicate_rows": duplicate_total,
            "reconciled": raw_total == (clean_total + quarantine_total + duplicate_total),
            "equation": f"{raw_total} == {clean_total} + {quarantine_total} + {duplicate_total}",
        },
        "conflict_check": {
            "conflict_halt_required": len(conflicting_record_ids) > 0,
            "conflicting_record_ids_count": len(conflicting_record_ids),
            "conflicting_record_ids": sorted(conflicting_record_ids),
        },
        "normalization_summary": {
            "trimmed_code_fields": int(norm_stats["trimmed_code_fields"]),
            "uppercased_code_fields": int(norm_stats["uppercased_code_fields"]),
            "comma_stripped_numbers": int(norm_stats["comma_stripped_numbers"]),
            "converted_dmy_dates": int(norm_stats["converted_dmy_dates"]),
        },
        "quarantine_breakdown": {
            "total_quarantined_rows_counted_once": quarantine_total,
            "multi_reason_rows_count": sum(1 for r in quarantine_rows if "; " in r["reason"]),
            "by_reason_code": dict(sorted(reason_counter.items())),
        },
        "clean_status_distribution": dict(sorted(status_counter.items())),
        "catalog_uniqueness_checks": {
            "units_unique_keys": len(units_map),
            "items_unique_keys": len(items_map),
            "parties_unique_keys": len(parties_map),
            "events_unique_event_ids": catalog["total_events_rows"],
            "events_distinct_record_ids": len(events_agg),
            "all_catalog_keys_unique": True,
        },
        "join_integrity_checks": {
            "rows_before_join": rows_before_join,
            "rows_after_join": rows_after_join,
            "row_count_unchanged": rows_before_join == rows_after_join,
            "revenue_before_join_vnd": str(revenue_before_join),
            "revenue_after_join_vnd": str(revenue_after_join),
            "revenue_unchanged": revenue_before_join == revenue_after_join,
            "clean_records_with_events": clean_total - clean_without_events,
            "clean_records_without_events_na_score": clean_without_events,
            "quarantined_records_having_events_not_resurrected": quarantined_ids_with_events,
        },
        "outlier_iqr_summary": {
            "policy": "FLAG_ONLY_DO_NOT_DELETE",
            "quantity_all_clean": {
                "q1": format_decimal_clean(qty_bounds["q1"]),
                "q3": format_decimal_clean(qty_bounds["q3"]),
                "iqr": format_decimal_clean(qty_bounds["iqr"]),
                "lower_fence": format_decimal_clean(qty_bounds["lower_fence"]),
                "upper_fence": format_decimal_clean(qty_bounds["upper_fence"]),
                "flagged_rows": outlier_qty_count,
            },
            "unit_price_all_clean": {
                "q1": format_decimal_clean(price_bounds["q1"]),
                "q3": format_decimal_clean(price_bounds["q3"]),
                "iqr": format_decimal_clean(price_bounds["iqr"]),
                "lower_fence": format_decimal_clean(price_bounds["lower_fence"]),
                "upper_fence": format_decimal_clean(price_bounds["upper_fence"]),
                "flagged_rows": sum(
                    1
                    for r in pre_join_clean
                    if r["dec_unit_price"] < price_bounds["lower_fence"]
                    or r["dec_unit_price"] > price_bounds["upper_fence"]
                ),
            },
            "revenue_completed": {
                "q1": format_decimal_clean(rev_bounds["q1"]),
                "q3": format_decimal_clean(rev_bounds["q3"]),
                "iqr": format_decimal_clean(rev_bounds["iqr"]),
                "lower_fence": format_decimal_clean(rev_bounds["lower_fence"]),
                "upper_fence": format_decimal_clean(rev_bounds["upper_fence"]),
                "flagged_rows": outlier_rev_count,
            },
            "total_flagged_clean_rows": outlier_any_count,
        },
    }

    return {
        "clean_rows": clean_rows,
        "duplicate_rows": duplicate_rows,
        "quarantine_rows": quarantine_rows,
        "quality_report": quality_report,
        "conflict_halt_required": len(conflicting_record_ids) > 0,
        "conflicting_record_ids": sorted(conflicting_record_ids),
    }


def _write_csv_atomic(path: Path, fieldnames: tuple[str, ...], rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(fieldnames), extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def run_data_prep(
    data_dir: str | Path | None = None,
    output_dir: str | Path | None = None,
    source_files: list[tuple[Path, str]] | None = None,
    raise_on_conflict: bool = True,
    write_quarantine_on_conflict: bool = False,
) -> dict[str, Any]:
    """Run Skill 1 end-to-end with atomic staging so valid `outputs/` are never corrupted on error."""
    resolved_data_dir = resolve_data_dir(data_dir)
    resolved_output_dir = Path(output_dir).resolve() if output_dir else (PROJECT_ROOT / "outputs").resolve()

    # Validate & compute everything in memory BEFORE touching output_dir
    result = prepare_dataset_in_memory(resolved_data_dir, source_files=source_files)

    if result["conflict_halt_required"] and raise_on_conflict:
        if write_quarantine_on_conflict:
            resolved_output_dir.mkdir(parents=True, exist_ok=True)
            _write_csv_atomic(
                resolved_output_dir / "quarantine.csv",
                QUARANTINE_FIELDNAMES,
                result["quarantine_rows"],
            )
            (resolved_output_dir / "quality_report.json").write_text(
                json.dumps(result["quality_report"], ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        raise DuplicateKeyConflictError(result["conflicting_record_ids"], result)

    # Write to a temporary staging folder first, then move files atomically into output_dir
    resolved_output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=str(resolved_output_dir.parent)) as tmp_dir_str:
        tmp_dir = Path(tmp_dir_str)
        _write_csv_atomic(tmp_dir / "clean.csv", CLEAN_FIELDNAMES, result["clean_rows"])
        _write_csv_atomic(tmp_dir / "duplicates.csv", DUPLICATE_FIELDNAMES, result["duplicate_rows"])
        _write_csv_atomic(tmp_dir / "quarantine.csv", QUARANTINE_FIELDNAMES, result["quarantine_rows"])
        (tmp_dir / "quality_report.json").write_text(
            json.dumps(result["quality_report"], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        for fname in ("clean.csv", "duplicates.csv", "quarantine.csv", "quality_report.json"):
            shutil.replace(str(tmp_dir / fname), str(resolved_output_dir / fname)) if hasattr(
                shutil, "replace"
            ) else Path(tmp_dir / fname).replace(resolved_output_dir / fname)

    return result


def ingest_replay_batch_on_state(
    state_dir: str | Path,
    batch_csv_path: str | Path,
    data_dir: str | Path | None = None,
    raise_on_conflict: bool = True,
) -> dict[str, Any]:
    """Deterministically ingest a replay batch (e.g. replay_batch.csv) onto a copied state directory.

    Demonstrates strict idempotency:
    - Existing record_ids in state with equivalent business content are routed to duplicates.csv.
    - Existing record_ids with differing business content trigger conflict quarantine + halt flag.
    - New valid records (e.g. 2026-01) are enriched with catalog & events (event_count=0, event_score_mean='' if absent).
    """
    resolved_data_dir = resolve_data_dir(data_dir)
    state_path = Path(state_dir).resolve()
    batch_path = Path(batch_csv_path).resolve()

    schema_mapping_path = resolved_data_dir / "schema_mapping.json"
    schema_mapping = (
        json.loads(schema_mapping_path.read_text(encoding="utf-8"))
        if schema_mapping_path.exists()
        else {}
    )
    catalog = load_catalog_and_events(resolved_data_dir)
    units_map = catalog["units"]
    items_map = catalog["items"]
    parties_map = catalog["parties"]
    events_agg = catalog["events_agg"]

    # Read incoming batch first (validating mandatory 12 columns before touching state_dir)
    incoming_raw = read_and_map_source_file(batch_path, schema_mapping, source_label=batch_path.name)
    incoming_norm = [normalize_raw_record(r) for r in incoming_raw]

    # Load existing state
    with (state_path / "clean.csv").open("r", encoding="utf-8-sig", newline="") as f:
        existing_clean = list(csv.DictReader(f))
    with (state_path / "quarantine.csv").open("r", encoding="utf-8-sig", newline="") as f:
        existing_quarantine = list(csv.DictReader(f))
    with (state_path / "duplicates.csv").open("r", encoding="utf-8-sig", newline="") as f:
        existing_duplicates = list(csv.DictReader(f))

    existing_by_id: dict[str, tuple[str, dict[str, Any], tuple[Any, ...]]] = {}
    for row in existing_clean:
        nr = normalize_raw_record(row)
        existing_by_id[nr["record_id"]] = ("clean", row, nr["business_signature"])
    for row in existing_quarantine:
        nr = normalize_raw_record(row)
        if nr["record_id"] and nr["record_id"] not in existing_by_id:
            existing_by_id[nr["record_id"]] = ("quarantine", row, nr["business_signature"])

    new_clean_norms: list[dict[str, Any]] = []
    added_duplicates: list[dict[str, Any]] = []
    added_quarantine: list[dict[str, Any]] = []
    conflicting_ids: list[str] = []

    seen_in_batch: dict[str, dict[str, Any]] = {}
    valid_units_set = set(units_map.keys())
    valid_items_set = set(items_map.keys())
    valid_parties_set = set(parties_map.keys())

    for norm in incoming_norm:
        rid = norm["record_id"]
        if rid and rid in existing_by_id:
            origin_kind, origin_row, origin_sig = existing_by_id[rid]
            if norm["business_signature"] == origin_sig:
                added_duplicates.append(
                    {
                        "record_id": norm["record_id"],
                        "record_date": norm["record_date"],
                        "campus_id": norm["campus_id"],
                        "course_id": norm["course_id"],
                        "learner_id": norm["learner_id"],
                        "channel": norm["channel"],
                        "quantity": norm["quantity"],
                        "unit_price": norm["unit_price"],
                        "unit_cost": norm["unit_cost"],
                        "discount_rate": norm["discount_rate"],
                        "status": norm["status"],
                        "attendance_pct": norm["attendance_pct"],
                        "source_file": norm["source_file"],
                        "source_row": norm["source_row"],
                        "kept_source_file": origin_row["source_file"],
                        "kept_source_row": origin_row["source_row"],
                        "reason": "DUPLICATE_EQUIVALENT_RECORD_ID",
                    }
                )
            else:
                conflicting_ids.append(rid)
                if origin_kind == "clean":
                    existing_clean = [r for r in existing_clean if r["record_id"] != rid]
                    added_quarantine.append(
                        {
                            **{k: origin_row[k] for k in QUARANTINE_FIELDNAMES if k != "reason"},
                            "reason": "CONFLICTING_DUPLICATE_RECORD_ID",
                        }
                    )
                added_quarantine.append(
                    {
                        "record_id": norm["record_id"],
                        "record_date": norm["record_date"],
                        "campus_id": norm["campus_id"],
                        "course_id": norm["course_id"],
                        "learner_id": norm["learner_id"],
                        "channel": norm["channel"],
                        "quantity": norm["quantity"],
                        "unit_price": norm["unit_price"],
                        "unit_cost": norm["unit_cost"],
                        "discount_rate": norm["discount_rate"],
                        "status": norm["status"],
                        "attendance_pct": norm["attendance_pct"],
                        "source_file": norm["source_file"],
                        "source_row": norm["source_row"],
                        "reason": "CONFLICTING_DUPLICATE_RECORD_ID",
                    }
                )
            continue

        if rid and rid in seen_in_batch:
            first_in_batch = seen_in_batch[rid]
            if norm["business_signature"] == first_in_batch["business_signature"]:
                added_duplicates.append(
                    {
                        "record_id": norm["record_id"],
                        "record_date": norm["record_date"],
                        "campus_id": norm["campus_id"],
                        "course_id": norm["course_id"],
                        "learner_id": norm["learner_id"],
                        "channel": norm["channel"],
                        "quantity": norm["quantity"],
                        "unit_price": norm["unit_price"],
                        "unit_cost": norm["unit_cost"],
                        "discount_rate": norm["discount_rate"],
                        "status": norm["status"],
                        "attendance_pct": norm["attendance_pct"],
                        "source_file": norm["source_file"],
                        "source_row": norm["source_row"],
                        "kept_source_file": first_in_batch["source_file"],
                        "kept_source_row": first_in_batch["source_row"],
                        "reason": "DUPLICATE_EQUIVALENT_RECORD_ID",
                    }
                )
            else:
                conflicting_ids.append(rid)
                new_clean_norms = [x for x in new_clean_norms if x["record_id"] != rid]
                for item in (first_in_batch, norm):
                    added_quarantine.append(
                        {
                            "record_id": item["record_id"],
                            "record_date": item["record_date"],
                            "campus_id": item["campus_id"],
                            "course_id": item["course_id"],
                            "learner_id": item["learner_id"],
                            "channel": item["channel"],
                            "quantity": item["quantity"],
                            "unit_price": item["unit_price"],
                            "unit_cost": item["unit_cost"],
                            "discount_rate": item["discount_rate"],
                            "status": item["status"],
                            "attendance_pct": item["attendance_pct"],
                            "source_file": item["source_file"],
                            "source_row": item["source_row"],
                            "reason": "CONFLICTING_DUPLICATE_RECORD_ID",
                        }
                    )
            continue

        if rid:
            seen_in_batch[rid] = norm

        reasons = validate_normalized_record(
            norm,
            valid_units=valid_units_set,
            valid_items=valid_items_set,
            valid_parties=valid_parties_set,
        )
        if reasons:
            added_quarantine.append(
                {
                    "record_id": norm["record_id"],
                    "record_date": norm["record_date"],
                    "campus_id": norm["campus_id"],
                    "course_id": norm["course_id"],
                    "learner_id": norm["learner_id"],
                    "channel": norm["channel"],
                    "quantity": norm["quantity"],
                    "unit_price": norm["unit_price"],
                    "unit_cost": norm["unit_cost"],
                    "discount_rate": norm["discount_rate"],
                    "status": norm["status"],
                    "attendance_pct": norm["attendance_pct"],
                    "source_file": norm["source_file"],
                    "source_row": norm["source_row"],
                    "reason": "; ".join(reasons),
                }
            )
        else:
            r_val, c_val, g_val, gm_str = compute_transaction_financials(
                status=norm["status"],
                quantity=norm["dec_quantity"],
                unit_price=norm["dec_unit_price"],
                unit_cost=norm["dec_unit_cost"],
                discount_rate=norm["dec_discount_rate"],
            )
            norm["dec_revenue"] = r_val
            norm["dec_cost"] = c_val
            norm["dec_gross_profit"] = g_val
            norm["gross_margin_str"] = gm_str
            new_clean_norms.append(norm)

    if conflicting_ids and raise_on_conflict:
        raise DuplicateKeyConflictError(
            sorted(set(conflicting_ids)),
            {"conflicting_record_ids": sorted(set(conflicting_ids))},
        )

    # Combine existing clean rows and newly validated clean rows, then recompute IQR flags consistently
    combined_clean: list[dict[str, Any]] = list(existing_clean)
    for item in new_clean_norms:
        rid = item["record_id"]
        cid = item["campus_id"]
        coid = item["course_id"]
        lid = item["learner_id"]
        ev_info = events_agg.get(rid)
        combined_clean.append(
            {
                "record_id": rid,
                "record_date": item["parsed_date"],
                "month": item["parsed_date"][:7],
                "campus_id": cid,
                "unit_name": units_map[cid]["unit_name"],
                "region": units_map[cid]["region"],
                "course_id": coid,
                "item_name": items_map[coid]["item_name"],
                "category": items_map[coid]["category"],
                "learner_id": lid,
                "segment": parties_map[lid]["segment"],
                "channel": item["channel"],
                "quantity": str(int(item["dec_quantity"])),
                "unit_price": format_decimal_clean(item["dec_unit_price"]),
                "unit_cost": format_decimal_clean(item["dec_unit_cost"]),
                "discount_rate": format_decimal_clean(item["dec_discount_rate"]),
                "status": item["status"],
                "attendance_pct": format_decimal_clean(item["dec_attendance_pct"]),
                "revenue": str(item["dec_revenue"]),
                "cost": str(item["dec_cost"]),
                "gross_profit": str(item["dec_gross_profit"]),
                "gross_margin": item["gross_margin_str"],
                "event_count": ev_info["event_count"] if ev_info else 0,
                "event_score_mean": ev_info["event_score_mean"] if ev_info else "",
                "is_outlier_quantity": False,
                "is_outlier_revenue": False,
                "is_outlier": False,
                "outlier_flags": "",
                "source_file": item["source_file"],
                "source_row": item["source_row"],
            }
        )

    qty_bounds = compute_iqr_bounds([Decimal(r["quantity"]) for r in combined_clean])
    rev_bounds = compute_iqr_bounds(
        [Decimal(r["revenue"]) for r in combined_clean if r["status"] == "COMPLETED"]
    )
    for r in combined_clean:
        qd = Decimal(r["quantity"])
        rd = Decimal(r["revenue"])
        oq = qd < qty_bounds["lower_fence"] or qd > qty_bounds["upper_fence"]
        orv = r["status"] == "COMPLETED" and (
            rd < rev_bounds["lower_fence"] or rd > rev_bounds["upper_fence"]
        )
        flags: list[str] = []
        if oq:
            flags.append("OUTLIER_QUANTITY_IQR")
        if orv:
            flags.append("OUTLIER_REVENUE_IQR")
        r["is_outlier_quantity"] = oq
        r["is_outlier_revenue"] = orv
        r["is_outlier"] = bool(flags)
        r["outlier_flags"] = ";".join(flags)

    combined_clean.sort(key=lambda r: r["record_id"])
    combined_duplicates = existing_duplicates + added_duplicates
    combined_quarantine = existing_quarantine + added_quarantine

    _write_csv_atomic(state_path / "clean.csv", CLEAN_FIELDNAMES, combined_clean)
    _write_csv_atomic(state_path / "duplicates.csv", DUPLICATE_FIELDNAMES, combined_duplicates)
    _write_csv_atomic(state_path / "quarantine.csv", QUARANTINE_FIELDNAMES, combined_quarantine)

    total_rev = sum((Decimal(r["revenue"]) for r in combined_clean), Decimal("0"))
    return {
        "batch_rows_read": len(incoming_raw),
        "new_clean_added": len(new_clean_norms),
        "new_duplicates_added": len(added_duplicates),
        "new_quarantine_added": len(added_quarantine),
        "total_clean_rows": len(combined_clean),
        "total_duplicate_rows": len(combined_duplicates),
        "total_quarantine_rows": len(combined_quarantine),
        "total_revenue_vnd": str(total_rev),
        "valid_record_ids_count": len({r["record_id"] for r in combined_clean}),
    }


if __name__ == "__main__":
    res = run_data_prep()
    print(json.dumps(res["quality_report"]["reconciliation"], ensure_ascii=False, indent=2))
