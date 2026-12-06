import Papa from "papaparse";
import {
  computeIqrBounds,
  computeTransactionFinancials,
  Dec,
  DecInstance,
  formatDecimalClean,
  parseCleanDecimal,
  parseStrictDate,
  qDec,
} from "./decimalEngine";
import {
  CatalogBundle,
  CleanRow,
  ContextMeta,
  DuplicateRow,
  EventAggItem,
  ItemMeta,
  PartyMeta,
  PrepResult,
  QualityReport,
  QuarantineRow,
  SchemaMapping,
  SourceCsvInput,
  UnitMeta,
} from "./types";

export const REQUIRED_COLUMNS = [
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
] as const;

const VALID_CHANNELS = new Set(["DIRECT", "WEBSITE", "PARTNER"]);
const VALID_STATUSES = new Set(["COMPLETED", "CANCELLED", "RETURNED"]);

export class MissingRequiredColumnsError extends Error {
  public readonly sourceFile: string;
  public readonly missingColumns: string[];
  public readonly actualColumns: string[];

  constructor(sourceFile: string, missingColumns: string[], actualColumns: string[]) {
    super(
      `[SCHEMA_ERROR] Tệp '${sourceFile}' thiếu ${missingColumns.length} cột bắt buộc theo Mục 2 DATA_DICTIONARY.md: [${missingColumns
        .map((c) => `'${c}'`)
        .join(", ")}]. Các cột hiện có sau ánh xạ: [${actualColumns
        .map((c) => `'${c}'`)
        .join(", ")}]. Đã dừng xuất kết quả mới và bảo toàn nguyên vẹn kết quả hợp lệ trước đó.`
    );
    this.name = "MissingRequiredColumnsError";
    this.sourceFile = sourceFile;
    this.missingColumns = missingColumns;
    this.actualColumns = actualColumns;
  }
}

export class DuplicateKeyConflictError extends Error {
  public readonly conflictingIds: string[];
  public readonly prepResult: PrepResult;

  constructor(conflictingIds: string[], prepResult: PrepResult) {
    super(
      `[CONFLICT_HALT] Phát hiện ${conflictingIds.length} mã record_id trùng khóa nhưng khác nội dung nghiệp vụ: ${conflictingIds
        .slice(0, 10)
        .join(", ")}. Đã cách ly toàn bộ nhóm mã xung đột và bật cờ dừng chờ người kiểm tra.`
    );
    this.name = "DuplicateKeyConflictError";
    this.conflictingIds = conflictingIds;
    this.prepResult = prepResult;
  }
}

function stripBom(text: string): string {
  return text.charCodeAt(0) === 0xfeff ? text.slice(1) : text;
}

export function parseCsvRecords(csvText: string): {
  headers: string[];
  rows: Record<string, string>[];
} {
  const cleaned = stripBom(csvText);
  const parsed = Papa.parse<string[]>(cleaned, {
    header: false,
    skipEmptyLines: true,
  });

  if (!parsed.data || parsed.data.length === 0) {
    return { headers: [], rows: [] };
  }

  const headers = parsed.data[0].map((h) => (h ?? "").trim());
  const rows: Record<string, string>[] = [];

  for (let i = 1; i < parsed.data.length; i++) {
    const line = parsed.data[i];
    if (line.length === 1 && (line[0] ?? "").trim() === "") continue;
    const rec: Record<string, string> = {};
    for (let c = 0; c < headers.length; c++) {
      rec[headers[c]] = line[c] ?? "";
    }
    rows.push(rec);
  }

  return { headers, rows };
}

export function loadCatalogFromTexts(files: {
  unitsCsv: string;
  itemsCsv: string;
  partiesCsv: string;
  eventsCsv: string;
  targetsCsv: string;
  contextCsv: string;
  schemaMappingJson: string;
}): CatalogBundle {
  const schemaMapping: SchemaMapping = JSON.parse(stripBom(files.schemaMappingJson));

  const units = new Map<string, UnitMeta>();
  for (const r of parseCsvRecords(files.unitsCsv).rows) {
    const cid = (r["campus_id"] ?? "").trim().toUpperCase();
    if (!cid || units.has(cid)) {
      throw new Error(`Vi phạm tính duy nhất khóa chính campus_id='${cid}' trong units.csv`);
    }
    units.set(cid, {
      campus_id: cid,
      unit_name: (r["unit_name"] ?? "").trim(),
      region: (r["region"] ?? "").trim().toUpperCase(),
    });
  }

  const items = new Map<string, ItemMeta>();
  for (const r of parseCsvRecords(files.itemsCsv).rows) {
    const coid = (r["course_id"] ?? "").trim().toUpperCase();
    if (!coid || items.has(coid)) {
      throw new Error(`Vi phạm tính duy nhất khóa chính course_id='${coid}' trong items.csv`);
    }
    items.set(coid, {
      course_id: coid,
      item_name: (r["item_name"] ?? "").trim(),
      category: (r["category"] ?? "").trim().toUpperCase(),
    });
  }

  const parties = new Map<string, PartyMeta>();
  for (const r of parseCsvRecords(files.partiesCsv).rows) {
    const lid = (r["learner_id"] ?? "").trim().toUpperCase();
    if (!lid || parties.has(lid)) {
      throw new Error(`Vi phạm tính duy nhất khóa chính learner_id='${lid}' trong parties.csv`);
    }
    parties.set(lid, {
      learner_id: lid,
      segment: (r["segment"] ?? "").trim().toUpperCase(),
    });
  }

  const seenEventIds = new Set<string>();
  const eventScoresByRecord = new Map<string, DecInstance[]>();
  const eventRows = parseCsvRecords(files.eventsCsv).rows;
  for (const r of eventRows) {
    const eid = (r["event_id"] ?? "").trim().toUpperCase();
    if (!eid || seenEventIds.has(eid)) {
      throw new Error(`Vi phạm tính duy nhất khóa event_id='${eid}' trong events.csv`);
    }
    seenEventIds.add(eid);
    const rid = (r["record_id"] ?? "").trim().toUpperCase();
    const { value: scoreDec } = parseCleanDecimal(r["event_score"]);
    if (rid && scoreDec !== null) {
      let arr = eventScoresByRecord.get(rid);
      if (!arr) {
        arr = [];
        eventScoresByRecord.set(rid, arr);
      }
      arr.push(scoreDec);
    }
  }

  const eventsAgg = new Map<string, EventAggItem>();
  for (const [rid, scores] of eventScoresByRecord.entries()) {
    let sum = new Dec(0);
    for (const s of scores) sum = sum.plus(s);
    const meanRounded = sum.div(scores.length).toDecimalPlaces(4, Dec.ROUND_HALF_UP);
    eventsAgg.set(rid, {
      event_count: scores.length,
      event_score_mean: formatDecimalClean(meanRounded),
    });
  }

  const targets = new Map<string, string>();
  for (const r of parseCsvRecords(files.targetsCsv).rows) {
    const key = `${(r["month"] ?? "").trim()}|${(r["campus_id"] ?? "").trim().toUpperCase()}`;
    if (targets.has(key)) {
      throw new Error(`Trùng khóa ghép (month, campus_id)='${key}' trong targets.csv`);
    }
    const { value } = parseCleanDecimal(r["revenue_target"]);
    if (value === null) {
      throw new Error(`revenue_target không hợp lệ tại '${key}'`);
    }
    targets.set(key, formatDecimalClean(value));
  }

  const context = new Map<string, ContextMeta>();
  for (const r of parseCsvRecords(files.contextCsv).rows) {
    const key = `${(r["month"] ?? "").trim()}|${(r["campus_id"] ?? "").trim().toUpperCase()}`;
    if (context.has(key)) {
      throw new Error(`Trùng khóa ghép (month, campus_id)='${key}' trong context.csv`);
    }
    const { value: promo } = parseCleanDecimal(r["promo_index"]);
    const { value: opDays } = parseCleanDecimal(r["operating_days"]);
    context.set(key, {
      promo_index: promo !== null ? formatDecimalClean(promo) : "NA",
      operating_days: opDays !== null ? formatDecimalClean(opDays) : "NA",
    });
  }

  return {
    units,
    items,
    parties,
    eventsAgg,
    totalEventsRows: eventRows.length,
    targets,
    context,
    schemaMapping,
  };
}

interface RawMappedRecord {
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
}

interface NormalizedRecord {
  record_id: string;
  raw_record_date: string;
  record_date: string;
  parsed_date: string | null;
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
  dec_quantity: DecInstance | null;
  dec_unit_price: DecInstance | null;
  dec_unit_cost: DecInstance | null;
  dec_discount_rate: DecInstance | null;
  dec_attendance_pct: DecInstance | null;
  dec_revenue?: DecInstance;
  dec_cost?: DecInstance;
  dec_gross_profit?: DecInstance;
  gross_margin_str?: string;
  business_signature: string;
  source_file: string;
  source_row: number;
}

export function readAndMapSourceCsv(
  csvText: string,
  fileName: string,
  schemaMapping: SchemaMapping
): RawMappedRecord[] {
  const colMap = schemaMapping[fileName] ?? {};
  const { headers, rows } = parseCsvRecords(csvText);
  if (headers.length === 0) {
    throw new MissingRequiredColumnsError(fileName, [...REQUIRED_COLUMNS], []);
  }

  const mappedHeaders = headers.map((h) => colMap[h] ?? h);
  const missing = REQUIRED_COLUMNS.filter((req) => !mappedHeaders.includes(req));
  if (missing.length > 0) {
    throw new MissingRequiredColumnsError(fileName, [...missing], mappedHeaders);
  }

  return rows.map((rawRow, idx) => {
    const mapped: Record<string, string> = {};
    for (const [k, v] of Object.entries(rawRow)) {
      const stdK = colMap[k] ?? k;
      mapped[stdK] = v ?? "";
    }
    return {
      record_id: mapped["record_id"] ?? "",
      record_date: mapped["record_date"] ?? "",
      campus_id: mapped["campus_id"] ?? "",
      course_id: mapped["course_id"] ?? "",
      learner_id: mapped["learner_id"] ?? "",
      channel: mapped["channel"] ?? "",
      quantity: mapped["quantity"] ?? "",
      unit_price: mapped["unit_price"] ?? "",
      unit_cost: mapped["unit_cost"] ?? "",
      discount_rate: mapped["discount_rate"] ?? "",
      status: mapped["status"] ?? "",
      attendance_pct: mapped["attendance_pct"] ?? "",
      source_file: fileName,
      source_row: idx + 1,
    };
  });
}

function normalizeRecord(
  raw: RawMappedRecord,
  stats?: {
    trimmed_code_fields: number;
    uppercased_code_fields: number;
    comma_stripped_numbers: number;
    converted_dmy_dates: number;
  }
): NormalizedRecord {
  const upperFields = [
    "record_id",
    "campus_id",
    "course_id",
    "learner_id",
    "channel",
    "status",
  ] as const;

  const codes: Record<string, string> = {};
  for (const f of upperFields) {
    const orig = raw[f] ?? "";
    const stripped = orig.trim();
    if (stats && stripped !== orig) stats.trimmed_code_fields += 1;
    const upper = stripped.toUpperCase();
    if (stats && upper !== stripped) stats.uppercased_code_fields += 1;
    codes[f] = upper;
  }

  const rawDate = (raw.record_date ?? "").trim();
  const { isoDate, formatUsed } = parseStrictDate(rawDate);
  if (stats && formatUsed === "DD/MM/YYYY") stats.converted_dmy_dates += 1;

  const qParsed = parseCleanDecimal(raw.quantity);
  const upParsed = parseCleanDecimal(raw.unit_price);
  const ucParsed = parseCleanDecimal(raw.unit_cost);
  const drParsed = parseCleanDecimal(raw.discount_rate);
  const apParsed = parseCleanDecimal(raw.attendance_pct);

  if (stats) {
    for (const p of [qParsed, upParsed, ucParsed, drParsed, apParsed]) {
      if (p.hadComma) stats.comma_stripped_numbers += 1;
    }
  }

  const qStr = qParsed.value !== null ? formatDecimalClean(qParsed.value) : (raw.quantity ?? "").trim();
  const upStr = upParsed.value !== null ? formatDecimalClean(upParsed.value) : (raw.unit_price ?? "").trim();
  const ucStr = ucParsed.value !== null ? formatDecimalClean(ucParsed.value) : (raw.unit_cost ?? "").trim();
  const drStr = drParsed.value !== null ? formatDecimalClean(drParsed.value) : (raw.discount_rate ?? "").trim();
  const apStr = apParsed.value !== null ? formatDecimalClean(apParsed.value) : (raw.attendance_pct ?? "").trim();

  const sigParts = [
    codes.record_id,
    isoDate !== null ? `DATE:${isoDate}` : `RAW_DATE:${rawDate}`,
    codes.campus_id,
    codes.course_id,
    codes.learner_id,
    codes.channel,
    qParsed.value !== null ? `DEC:${qStr}` : `RAW:${qStr}`,
    upParsed.value !== null ? `DEC:${upStr}` : `RAW:${upStr}`,
    ucParsed.value !== null ? `DEC:${ucStr}` : `RAW:${ucStr}`,
    drParsed.value !== null ? `DEC:${drStr}` : `RAW:${drStr}`,
    codes.status,
    apParsed.value !== null ? `DEC:${apStr}` : `RAW:${apStr}`,
  ];

  return {
    record_id: codes.record_id,
    raw_record_date: rawDate,
    record_date: isoDate ?? rawDate,
    parsed_date: isoDate,
    campus_id: codes.campus_id,
    course_id: codes.course_id,
    learner_id: codes.learner_id,
    channel: codes.channel,
    quantity: qStr,
    unit_price: upStr,
    unit_cost: ucStr,
    discount_rate: drStr,
    status: codes.status,
    attendance_pct: apStr,
    dec_quantity: qParsed.value,
    dec_unit_price: upParsed.value,
    dec_unit_cost: ucParsed.value,
    dec_discount_rate: drParsed.value,
    dec_attendance_pct: apParsed.value,
    business_signature: sigParts.join("\x1f"),
    source_file: raw.source_file,
    source_row: raw.source_row,
  };
}

function validateRecord(norm: NormalizedRecord, catalog: CatalogBundle): string[] {
  const reasons: string[] = [];

  if (!norm.record_id) reasons.push("MISSING_RECORD_ID");

  if (!norm.campus_id) reasons.push("MISSING_CAMPUS_ID");
  else if (!catalog.units.has(norm.campus_id)) reasons.push("INVALID_FK_CAMPUS_ID");

  if (!norm.course_id) reasons.push("MISSING_COURSE_ID");
  else if (!catalog.items.has(norm.course_id)) reasons.push("INVALID_FK_COURSE_ID");

  if (!norm.learner_id) reasons.push("MISSING_LEARNER_ID");
  else if (!catalog.parties.has(norm.learner_id)) reasons.push("INVALID_FK_LEARNER_ID");

  if (!norm.raw_record_date) reasons.push("MISSING_RECORD_DATE");
  else if (norm.parsed_date === null) reasons.push("INVALID_RECORD_DATE");

  if (!VALID_CHANNELS.has(norm.channel)) reasons.push("INVALID_CHANNEL");
  if (!VALID_STATUSES.has(norm.status)) reasons.push("INVALID_STATUS");

  if (norm.dec_quantity === null) reasons.push("INVALID_QUANTITY_NUMBER");
  else if (!norm.dec_quantity.isInteger()) reasons.push("NON_INTEGER_QUANTITY");
  else if (norm.dec_quantity.lte(0)) reasons.push("NON_POSITIVE_QUANTITY");

  if (norm.dec_unit_price === null) reasons.push("INVALID_UNIT_PRICE_NUMBER");
  else if (norm.dec_unit_price.lt(0)) reasons.push("NEGATIVE_UNIT_PRICE");

  if (norm.dec_unit_cost === null) reasons.push("INVALID_UNIT_COST_NUMBER");
  else if (norm.dec_unit_cost.lt(0)) reasons.push("NEGATIVE_UNIT_COST");

  if (norm.dec_discount_rate === null) reasons.push("INVALID_DISCOUNT_RATE_NUMBER");
  else if (norm.dec_discount_rate.lt(0) || norm.dec_discount_rate.gt(1)) {
    reasons.push("OUT_OF_RANGE_DISCOUNT_RATE");
  }

  if (norm.dec_attendance_pct === null) reasons.push("INVALID_ATTENDANCE_PCT_NUMBER");
  else if (norm.dec_attendance_pct.lt(0) || norm.dec_attendance_pct.gt(100)) {
    reasons.push("OUT_OF_RANGE_ATTENDANCE_PCT");
  }

  return reasons;
}

export function runDataPrepInMemory(
  sources: SourceCsvInput[],
  catalog: CatalogBundle,
  options?: { quarantineThresholdPct?: number; raiseOnConflict?: boolean }
): PrepResult {
  const thresholdPct = options?.quarantineThresholdPct ?? 5.0;
  const raiseOnConflict = options?.raiseOnConflict ?? true;

  // Validate mandatory columns on ALL files BEFORE producing any output
  const rawRecords: RawMappedRecord[] = [];
  const sourceCounts: Record<string, number> = {};
  for (const src of sources) {
    const fileRows = readAndMapSourceCsv(src.csvText, src.fileName, catalog.schemaMapping);
    sourceCounts[src.fileName] = fileRows.length;
    for (const r of fileRows) rawRecords.push(r);
  }

  const normStats = {
    trimmed_code_fields: 0,
    uppercased_code_fields: 0,
    comma_stripped_numbers: 0,
    converted_dmy_dates: 0,
  };

  const normalized = rawRecords.map((r) => normalizeRecord(r, normStats));

  const groupedById = new Map<string, NormalizedRecord[]>();
  const missingIdRecords: NormalizedRecord[] = [];

  for (const n of normalized) {
    if (!n.record_id) {
      missingIdRecords.push(n);
    } else {
      let grp = groupedById.get(n.record_id);
      if (!grp) {
        grp = [];
        groupedById.set(n.record_id, grp);
      }
      grp.push(n);
    }
  }

  const dedupSurvivors: NormalizedRecord[] = [];
  const duplicateRows: DuplicateRow[] = [];
  const quarantineRows: QuarantineRow[] = [];
  const reasonCounter: Record<string, number> = {};
  const conflictingIds: string[] = [];

  for (const [rid, grp] of groupedById.entries()) {
    if (grp.length === 1) {
      dedupSurvivors.push(grp[0]);
      continue;
    }
    const distinctSigs = new Set(grp.map((x) => x.business_signature));
    if (distinctSigs.size > 1) {
      conflictingIds.push(rid);
      for (const item of grp) {
        reasonCounter["CONFLICTING_DUPLICATE_RECORD_ID"] =
          (reasonCounter["CONFLICTING_DUPLICATE_RECORD_ID"] ?? 0) + 1;
        quarantineRows.push({
          record_id: item.record_id,
          record_date: item.record_date,
          campus_id: item.campus_id,
          course_id: item.course_id,
          learner_id: item.learner_id,
          channel: item.channel,
          quantity: item.quantity,
          unit_price: item.unit_price,
          unit_cost: item.unit_cost,
          discount_rate: item.discount_rate,
          status: item.status,
          attendance_pct: item.attendance_pct,
          source_file: item.source_file,
          source_row: item.source_row,
          reason: "CONFLICTING_DUPLICATE_RECORD_ID",
        });
      }
    } else {
      const kept = grp[0];
      dedupSurvivors.push(kept);
      for (let i = 1; i < grp.length; i++) {
        const dup = grp[i];
        duplicateRows.push({
          record_id: dup.record_id,
          record_date: dup.record_date,
          campus_id: dup.campus_id,
          course_id: dup.course_id,
          learner_id: dup.learner_id,
          channel: dup.channel,
          quantity: dup.quantity,
          unit_price: dup.unit_price,
          unit_cost: dup.unit_cost,
          discount_rate: dup.discount_rate,
          status: dup.status,
          attendance_pct: dup.attendance_pct,
          source_file: dup.source_file,
          source_row: dup.source_row,
          kept_source_file: kept.source_file,
          kept_source_row: kept.source_row,
          reason: "DUPLICATE_EQUIVALENT_RECORD_ID",
        });
      }
    }
  }

  const candidates = [...dedupSurvivors, ...missingIdRecords];
  const preJoinClean: NormalizedRecord[] = [];

  for (const norm of candidates) {
    const reasons = validateRecord(norm, catalog);
    if (reasons.length > 0) {
      for (const rsn of reasons) {
        reasonCounter[rsn] = (reasonCounter[rsn] ?? 0) + 1;
      }
      quarantineRows.push({
        record_id: norm.record_id,
        record_date: norm.record_date,
        campus_id: norm.campus_id,
        course_id: norm.course_id,
        learner_id: norm.learner_id,
        channel: norm.channel,
        quantity: norm.quantity,
        unit_price: norm.unit_price,
        unit_cost: norm.unit_cost,
        discount_rate: norm.discount_rate,
        status: norm.status,
        attendance_pct: norm.attendance_pct,
        source_file: norm.source_file,
        source_row: norm.source_row,
        reason: reasons.join("; "),
      });
    } else {
      const fin = computeTransactionFinancials(
        norm.status,
        norm.dec_quantity!,
        norm.dec_unit_price!,
        norm.dec_unit_cost!,
        norm.dec_discount_rate!
      );
      norm.dec_revenue = fin.r;
      norm.dec_cost = fin.c;
      norm.dec_gross_profit = fin.g;
      norm.gross_margin_str = fin.gmStr;
      preJoinClean.push(norm);
    }
  }

  const rowsBeforeJoin = preJoinClean.length;
  let revBeforeJoin = new Dec(0);
  for (const r of preJoinClean) revBeforeJoin = revBeforeJoin.plus(r.dec_revenue!);

  const qtyBounds = computeIqrBounds(preJoinClean.map((r) => r.dec_quantity!));
  const priceBounds = computeIqrBounds(preJoinClean.map((r) => r.dec_unit_price!));
  const revBounds = computeIqrBounds(
    preJoinClean.filter((r) => r.status === "COMPLETED").map((r) => r.dec_revenue!)
  );

  const cleanRows: CleanRow[] = [];
  let cleanWithoutEvents = 0;
  let outlierQtyCount = 0;
  let outlierPriceCount = 0;
  let outlierRevCount = 0;
  let outlierAnyCount = 0;
  const statusCounter: Record<string, number> = {};

  for (const item of preJoinClean) {
    const unitInfo = catalog.units.get(item.campus_id)!;
    const itemInfo = catalog.items.get(item.course_id)!;
    const partyInfo = catalog.parties.get(item.learner_id)!;
    const evInfo = catalog.eventsAgg.get(item.record_id);

    let evCount = 0;
    let evMean = "";
    if (!evInfo) {
      cleanWithoutEvents += 1;
    } else {
      evCount = evInfo.event_count;
      evMean = evInfo.event_score_mean;
    }

    const qd = item.dec_quantity!;
    const upd = item.dec_unit_price!;
    const rd = item.dec_revenue!;

    const isOutQty = qd.lt(qtyBounds.lowerFence) || qd.gt(qtyBounds.upperFence);
    const isOutPrice = upd.lt(priceBounds.lowerFence) || upd.gt(priceBounds.upperFence);
    const isOutRev =
      item.status === "COMPLETED" &&
      (rd.lt(revBounds.lowerFence) || rd.gt(revBounds.upperFence));

    if (isOutPrice) outlierPriceCount += 1;
    const flags: string[] = [];
    if (isOutQty) {
      outlierQtyCount += 1;
      flags.push("OUTLIER_QUANTITY_IQR");
    }
    if (isOutRev) {
      outlierRevCount += 1;
      flags.push("OUTLIER_REVENUE_IQR");
    }
    const isOutAny = flags.length > 0;
    if (isOutAny) outlierAnyCount += 1;

    statusCounter[item.status] = (statusCounter[item.status] ?? 0) + 1;

    cleanRows.push({
      record_id: item.record_id,
      record_date: item.parsed_date!,
      month: item.parsed_date!.slice(0, 7),
      campus_id: item.campus_id,
      unit_name: unitInfo.unit_name,
      region: unitInfo.region,
      course_id: item.course_id,
      item_name: itemInfo.item_name,
      category: itemInfo.category,
      learner_id: item.learner_id,
      segment: partyInfo.segment,
      channel: item.channel,
      quantity: qd.toFixed(0),
      unit_price: formatDecimalClean(upd),
      unit_cost: formatDecimalClean(item.dec_unit_cost!),
      discount_rate: formatDecimalClean(item.dec_discount_rate!),
      status: item.status,
      attendance_pct: formatDecimalClean(item.dec_attendance_pct!),
      revenue: rd.toFixed(0),
      cost: item.dec_cost!.toFixed(0),
      gross_profit: item.dec_gross_profit!.toFixed(0),
      gross_margin: item.gross_margin_str!,
      event_count: evCount,
      event_score_mean: evMean,
      is_outlier_quantity: isOutQty,
      is_outlier_revenue: isOutRev,
      is_outlier: isOutAny,
      outlier_flags: flags.join(";"),
      source_file: item.source_file,
      source_row: item.source_row,
    });
  }

  cleanRows.sort((a, b) => a.record_id.localeCompare(b.record_id));
  quarantineRows.sort((a, b) =>
    a.source_file === b.source_file
      ? a.source_row - b.source_row
      : a.source_file.localeCompare(b.source_file)
  );
  duplicateRows.sort((a, b) =>
    a.source_file === b.source_file
      ? a.source_row - b.source_row
      : a.source_file.localeCompare(b.source_file)
  );

  const rowsAfterJoin = cleanRows.length;
  let revAfterJoin = new Dec(0);
  for (const r of cleanRows) revAfterJoin = revAfterJoin.plus(new Dec(r.revenue));

  const rawTotal = rawRecords.length;
  const cleanTotal = cleanRows.length;
  const quarantineTotal = quarantineRows.length;
  const duplicateTotal = duplicateRows.length;

  if (rawTotal !== cleanTotal + quarantineTotal + duplicateTotal) {
    throw new Error(
      `Sai lệch đối soát dòng: ${rawTotal} != ${cleanTotal} + ${quarantineTotal} + ${duplicateTotal}`
    );
  }
  if (rowsBeforeJoin !== rowsAfterJoin || !revBeforeJoin.eq(revAfterJoin)) {
    throw new Error("Sai lệch số dòng hoặc tổng doanh thu sau nối bảng!");
  }

  const quarantinedIds = new Set(quarantineRows.map((q) => q.record_id).filter(Boolean));
  let quarantinedWithEvents = 0;
  for (const qid of quarantinedIds) {
    if (catalog.eventsAgg.has(qid)) quarantinedWithEvents += 1;
  }

  const sortedReasonBreakdown: Record<string, number> = {};
  for (const k of Object.keys(reasonCounter).sort()) {
    sortedReasonBreakdown[k] = reasonCounter[k];
  }

  const sortedStatusDist: Record<string, number> = {};
  for (const k of Object.keys(statusCounter).sort()) {
    sortedStatusDist[k] = statusCounter[k];
  }

  const qRateDec =
    rawTotal > 0 ? new Dec(quarantineTotal).div(rawTotal).mul(100) : new Dec(0);
  const qRateNum = qRateDec.toNumber();

  const qualityReport: QualityReport = {
    dataset: "De_08 - Trung tam dao tao Hoc Mo",
    source_files: sourceCounts,
    reconciliation: {
      raw_rows: rawTotal,
      clean_rows: cleanTotal,
      quarantine_rows: quarantineTotal,
      duplicate_rows: duplicateTotal,
      reconciled: true,
      equation: `${rawTotal} == ${cleanTotal} + ${quarantineTotal} + ${duplicateTotal}`,
      quarantine_rate_pct: qDec(qRateDec, 2),
    },
    conflict_check: {
      conflict_halt_required: conflictingIds.length > 0,
      conflicting_record_ids_count: conflictingIds.length,
      conflicting_record_ids: [...conflictingIds].sort(),
    },
    normalization_summary: normStats,
    quarantine_breakdown: {
      total_quarantined_rows_counted_once: quarantineTotal,
      multi_reason_rows_count: quarantineRows.filter((r) => r.reason.includes("; ")).length,
      by_reason_code: sortedReasonBreakdown,
    },
    clean_status_distribution: sortedStatusDist,
    catalog_uniqueness_checks: {
      units_unique_keys: catalog.units.size,
      items_unique_keys: catalog.items.size,
      parties_unique_keys: catalog.parties.size,
      events_unique_event_ids: catalog.totalEventsRows,
      events_distinct_record_ids: catalog.eventsAgg.size,
      all_catalog_keys_unique: true,
    },
    join_integrity_checks: {
      rows_before_join: rowsBeforeJoin,
      rows_after_join: rowsAfterJoin,
      row_count_unchanged: rowsBeforeJoin === rowsAfterJoin,
      revenue_before_join_vnd: revBeforeJoin.toFixed(0),
      revenue_after_join_vnd: revAfterJoin.toFixed(0),
      revenue_unchanged: revBeforeJoin.eq(revAfterJoin),
      clean_records_with_events: cleanTotal - cleanWithoutEvents,
      clean_records_without_events_na_score: cleanWithoutEvents,
      quarantined_records_having_events_not_resurrected: quarantinedWithEvents,
    },
    outlier_iqr_summary: {
      policy: "FLAG_ONLY_DO_NOT_DELETE",
      quantity_all_clean: {
        q1: formatDecimalClean(qtyBounds.q1),
        q3: formatDecimalClean(qtyBounds.q3),
        iqr: formatDecimalClean(qtyBounds.iqr),
        lower_fence: formatDecimalClean(qtyBounds.lowerFence),
        upper_fence: formatDecimalClean(qtyBounds.upperFence),
        flagged_rows: outlierQtyCount,
      },
      unit_price_all_clean: {
        q1: formatDecimalClean(priceBounds.q1),
        q3: formatDecimalClean(priceBounds.q3),
        iqr: formatDecimalClean(priceBounds.iqr),
        lower_fence: formatDecimalClean(priceBounds.lowerFence),
        upper_fence: formatDecimalClean(priceBounds.upperFence),
        flagged_rows: outlierPriceCount,
      },
      revenue_completed: {
        q1: formatDecimalClean(revBounds.q1),
        q3: formatDecimalClean(revBounds.q3),
        iqr: formatDecimalClean(revBounds.iqr),
        lower_fence: formatDecimalClean(revBounds.lowerFence),
        upper_fence: formatDecimalClean(revBounds.upperFence),
        flagged_rows: outlierRevCount,
      },
      total_flagged_clean_rows: outlierAnyCount,
    },
  };

  const result: PrepResult = {
    cleanRows,
    duplicateRows,
    quarantineRows,
    qualityReport,
    quarantineRateNum: qRateNum,
    checkpoint2NeedsApproval: qRateNum > thresholdPct,
    conflictHaltRequired: conflictingIds.length > 0,
  };

  if (result.conflictHaltRequired && raiseOnConflict) {
    throw new DuplicateKeyConflictError([...conflictingIds].sort(), result);
  }

  return result;
}

export function ingestReplayBatchOnState(
  state: {
    cleanRows: CleanRow[];
    duplicateRows: DuplicateRow[];
    quarantineRows: QuarantineRow[];
  },
  batchCsvText: string,
  batchFileName: string,
  catalog: CatalogBundle
): {
  nextCleanRows: CleanRow[];
  nextDuplicateRows: DuplicateRow[];
  nextQuarantineRows: QuarantineRow[];
  batchRowsRead: number;
  newCleanAdded: number;
  newDuplicatesAdded: number;
  newQuarantineAdded: number;
  totalCleanRows: number;
  totalDuplicateRows: number;
  totalQuarantineRows: number;
  totalRevenueVnd: string;
} {
  const incomingRaw = readAndMapSourceCsv(batchCsvText, batchFileName, catalog.schemaMapping);
  const incomingNorm = incomingRaw.map((r) => normalizeRecord(r));

  const existingById = new Map<
    string,
    { kind: "clean" | "quarantine"; source_file: string; source_row: number; sig: string }
  >();

  for (const r of state.cleanRows) {
    const sig = [
      r.record_id,
      `DATE:${r.record_date}`,
      r.campus_id,
      r.course_id,
      r.learner_id,
      r.channel,
      `DEC:${r.quantity}`,
      `DEC:${r.unit_price}`,
      `DEC:${r.unit_cost}`,
      `DEC:${r.discount_rate}`,
      r.status,
      `DEC:${r.attendance_pct}`,
    ].join("\x1f");
    existingById.set(r.record_id, {
      kind: "clean",
      source_file: r.source_file,
      source_row: r.source_row,
      sig,
    });
  }

  for (const r of state.quarantineRows) {
    const nr = normalizeRecord({
      record_id: r.record_id,
      record_date: r.record_date,
      campus_id: r.campus_id,
      course_id: r.course_id,
      learner_id: r.learner_id,
      channel: r.channel,
      quantity: r.quantity,
      unit_price: r.unit_price,
      unit_cost: r.unit_cost,
      discount_rate: r.discount_rate,
      status: r.status,
      attendance_pct: r.attendance_pct,
      source_file: r.source_file,
      source_row: r.source_row,
    });
    if (nr.record_id && !existingById.has(nr.record_id)) {
      existingById.set(nr.record_id, {
        kind: "quarantine",
        source_file: r.source_file,
        source_row: r.source_row,
        sig: nr.business_signature,
      });
    }
  }

  const seenInBatch = new Map<string, NormalizedRecord>();
  const newCleanNorms: NormalizedRecord[] = [];
  const addedDuplicates: DuplicateRow[] = [];
  const addedQuarantine: QuarantineRow[] = [];

  for (const norm of incomingNorm) {
    const rid = norm.record_id;
    if (rid && existingById.has(rid)) {
      const ex = existingById.get(rid)!;
      if (norm.business_signature === ex.sig) {
        addedDuplicates.push({
          record_id: norm.record_id,
          record_date: norm.record_date,
          campus_id: norm.campus_id,
          course_id: norm.course_id,
          learner_id: norm.learner_id,
          channel: norm.channel,
          quantity: norm.quantity,
          unit_price: norm.unit_price,
          unit_cost: norm.unit_cost,
          discount_rate: norm.discount_rate,
          status: norm.status,
          attendance_pct: norm.attendance_pct,
          source_file: norm.source_file,
          source_row: norm.source_row,
          kept_source_file: ex.source_file,
          kept_source_row: ex.source_row,
          reason: "DUPLICATE_EQUIVALENT_RECORD_ID",
        });
      } else {
        throw new Error(`Xung đột khóa khi replay tại record_id='${rid}'`);
      }
      continue;
    }

    if (rid && seenInBatch.has(rid)) {
      const first = seenInBatch.get(rid)!;
      if (norm.business_signature === first.business_signature) {
        addedDuplicates.push({
          record_id: norm.record_id,
          record_date: norm.record_date,
          campus_id: norm.campus_id,
          course_id: norm.course_id,
          learner_id: norm.learner_id,
          channel: norm.channel,
          quantity: norm.quantity,
          unit_price: norm.unit_price,
          unit_cost: norm.unit_cost,
          discount_rate: norm.discount_rate,
          status: norm.status,
          attendance_pct: norm.attendance_pct,
          source_file: norm.source_file,
          source_row: norm.source_row,
          kept_source_file: first.source_file,
          kept_source_row: first.source_row,
          reason: "DUPLICATE_EQUIVALENT_RECORD_ID",
        });
      } else {
        throw new Error(`Xung đột khóa ngay trong lô replay tại record_id='${rid}'`);
      }
      continue;
    }

    if (rid) seenInBatch.set(rid, norm);

    const reasons = validateRecord(norm, catalog);
    if (reasons.length > 0) {
      addedQuarantine.push({
        record_id: norm.record_id,
        record_date: norm.record_date,
        campus_id: norm.campus_id,
        course_id: norm.course_id,
        learner_id: norm.learner_id,
        channel: norm.channel,
        quantity: norm.quantity,
        unit_price: norm.unit_price,
        unit_cost: norm.unit_cost,
        discount_rate: norm.discount_rate,
        status: norm.status,
        attendance_pct: norm.attendance_pct,
        source_file: norm.source_file,
        source_row: norm.source_row,
        reason: reasons.join("; "),
      });
    } else {
      const fin = computeTransactionFinancials(
        norm.status,
        norm.dec_quantity!,
        norm.dec_unit_price!,
        norm.dec_unit_cost!,
        norm.dec_discount_rate!
      );
      norm.dec_revenue = fin.r;
      norm.dec_cost = fin.c;
      norm.dec_gross_profit = fin.g;
      norm.gross_margin_str = fin.gmStr;
      newCleanNorms.push(norm);
    }
  }

  const combinedClean: CleanRow[] = state.cleanRows.map((c) => ({ ...c }));
  for (const item of newCleanNorms) {
    const u = catalog.units.get(item.campus_id)!;
    const it = catalog.items.get(item.course_id)!;
    const p = catalog.parties.get(item.learner_id)!;
    const ev = catalog.eventsAgg.get(item.record_id);

    combinedClean.push({
      record_id: item.record_id,
      record_date: item.parsed_date!,
      month: item.parsed_date!.slice(0, 7),
      campus_id: item.campus_id,
      unit_name: u.unit_name,
      region: u.region,
      course_id: item.course_id,
      item_name: it.item_name,
      category: it.category,
      learner_id: item.learner_id,
      segment: p.segment,
      channel: item.channel,
      quantity: item.dec_quantity!.toFixed(0),
      unit_price: formatDecimalClean(item.dec_unit_price!),
      unit_cost: formatDecimalClean(item.dec_unit_cost!),
      discount_rate: formatDecimalClean(item.dec_discount_rate!),
      status: item.status,
      attendance_pct: formatDecimalClean(item.dec_attendance_pct!),
      revenue: item.dec_revenue!.toFixed(0),
      cost: item.dec_cost!.toFixed(0),
      gross_profit: item.dec_gross_profit!.toFixed(0),
      gross_margin: item.gross_margin_str!,
      event_count: ev ? ev.event_count : 0,
      event_score_mean: ev ? ev.event_score_mean : "",
      is_outlier_quantity: false,
      is_outlier_revenue: false,
      is_outlier: false,
      outlier_flags: "",
      source_file: item.source_file,
      source_row: item.source_row,
    });
  }

  const qtyBounds = computeIqrBounds(combinedClean.map((r) => new Dec(r.quantity)));
  const revBounds = computeIqrBounds(
    combinedClean.filter((r) => r.status === "COMPLETED").map((r) => new Dec(r.revenue))
  );

  let totalRev = new Dec(0);
  for (const r of combinedClean) {
    const qd = new Dec(r.quantity);
    const rd = new Dec(r.revenue);
    totalRev = totalRev.plus(rd);
    const oq = qd.lt(qtyBounds.lowerFence) || qd.gt(qtyBounds.upperFence);
    const orv =
      r.status === "COMPLETED" &&
      (rd.lt(revBounds.lowerFence) || rd.gt(revBounds.upperFence));
    const flags: string[] = [];
    if (oq) flags.push("OUTLIER_QUANTITY_IQR");
    if (orv) flags.push("OUTLIER_REVENUE_IQR");
    r.is_outlier_quantity = oq;
    r.is_outlier_revenue = orv;
    r.is_outlier = flags.length > 0;
    r.outlier_flags = flags.join(";");
  }

  combinedClean.sort((a, b) => a.record_id.localeCompare(b.record_id));

  const nextDuplicateRows = [...state.duplicateRows, ...addedDuplicates];
  const nextQuarantineRows = [...state.quarantineRows, ...addedQuarantine];

  return {
    nextCleanRows: combinedClean,
    nextDuplicateRows,
    nextQuarantineRows,
    batchRowsRead: incomingRaw.length,
    newCleanAdded: newCleanNorms.length,
    newDuplicatesAdded: addedDuplicates.length,
    newQuarantineAdded: addedQuarantine.length,
    totalCleanRows: combinedClean.length,
    totalDuplicateRows: nextDuplicateRows.length,
    totalQuarantineRows: nextQuarantineRows.length,
    totalRevenueVnd: totalRev.toFixed(0),
  };
}

export function serializeRowsToCsv<T extends object>(rows: T[]): string {
  return Papa.unparse(rows);
}
