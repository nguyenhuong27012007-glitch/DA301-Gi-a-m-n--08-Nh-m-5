import Decimal from "decimal.js";

/**
 * Dedicated high-precision Decimal constructor matching Python `decimal.Decimal`
 * with `prec = 50` and `ROUND_HALF_UP`.
 */
export const Dec = Decimal.clone({
  precision: 34,
  rounding: Decimal.ROUND_HALF_UP,
  toExpNeg: -100,
  toExpPos: 100,
});

export type DecInstance = InstanceType<typeof Dec>;

const STRICT_NUM_RE = /^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$/;
const DATE_ISO_RE = /^(\d{4})-(\d{2})-(\d{2})$/;
const DATE_DMY_RE = /^(\d{2})\/(\d{2})\/(\d{4})$/;

export function roundHalfUpVnd(value: DecInstance): DecInstance {
  return value.toDecimalPlaces(0, Dec.ROUND_HALF_UP);
}

export function qDec(value: DecInstance, decimalPlaces: number): string {
  const rounded = value.toDecimalPlaces(decimalPlaces, Dec.ROUND_HALF_UP);
  if (rounded.isZero()) {
    return decimalPlaces > 0 ? `0.${"0".repeat(decimalPlaces)}` : "0";
  }
  return rounded.toFixed(decimalPlaces, Dec.ROUND_HALF_UP);
}

export function formatDecimalClean(value: DecInstance): string {
  if (value.isZero()) return "0";
  const s = value.toFixed();
  if (!s.includes(".")) return s;
  const trimmed = s.replace(/\.?0+$/, "");
  return trimmed === "-0" || trimmed === "" ? "0" : trimmed;
}

export function parseCleanDecimal(
  raw: string | null | undefined
): { value: DecInstance | null; hadComma: boolean } {
  const rawStr = (raw ?? "").trim();
  if (!rawStr) return { value: null, hadComma: false };
  const hadComma = rawStr.includes(",");
  const cleaned = rawStr.replace(/,/g, "");
  if (!STRICT_NUM_RE.test(cleaned)) {
    return { value: null, hadComma };
  }
  try {
    const d = new Dec(cleaned);
    if (!d.isFinite()) return { value: null, hadComma };
    return { value: d, hadComma };
  } catch {
    return { value: null, hadComma };
  }
}

export function parseStrictDate(
  raw: string | null | undefined
): { isoDate: string | null; formatUsed: "YYYY-MM-DD" | "DD/MM/YYYY" | null } {
  const text = (raw ?? "").trim();
  if (!text) return { isoDate: null, formatUsed: null };

  const isoMatch = DATE_ISO_RE.exec(text);
  if (isoMatch) {
    const y = Number(isoMatch[1]);
    const m = Number(isoMatch[2]);
    const d = Number(isoMatch[3]);
    if (isValidCalendarYmd(y, m, d)) {
      return {
        isoDate: `${String(y).padStart(4, "0")}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`,
        formatUsed: "YYYY-MM-DD",
      };
    }
    return { isoDate: null, formatUsed: null };
  }

  const dmyMatch = DATE_DMY_RE.exec(text);
  if (dmyMatch) {
    const d = Number(dmyMatch[1]);
    const m = Number(dmyMatch[2]);
    const y = Number(dmyMatch[3]);
    if (isValidCalendarYmd(y, m, d)) {
      return {
        isoDate: `${String(y).padStart(4, "0")}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`,
        formatUsed: "DD/MM/YYYY",
      };
    }
    return { isoDate: null, formatUsed: null };
  }

  return { isoDate: null, formatUsed: null };
}

function isValidCalendarYmd(year: number, month: number, day: number): boolean {
  if (month < 1 || month > 12 || day < 1 || day > 31 || year < 1000 || year > 9999) {
    return false;
  }
  const dt = new Date(Date.UTC(year, month - 1, day));
  return (
    dt.getUTCFullYear() === year &&
    dt.getUTCMonth() === month - 1 &&
    dt.getUTCDate() === day
  );
}

export function computeTransactionFinancials(
  status: string,
  quantity: DecInstance,
  unitPrice: DecInstance,
  unitCost: DecInstance,
  discountRate: DecInstance
): { r: DecInstance; c: DecInstance; g: DecInstance; gmStr: string } {
  if (status === "COMPLETED") {
    const r = roundHalfUpVnd(quantity.mul(unitPrice).mul(new Dec(1).minus(discountRate)));
    const c = roundHalfUpVnd(quantity.mul(unitCost));
    const g = r.minus(c);
    const gmStr = r.gt(0) ? qDec(g.div(r), 6) : "NA";
    return { r, c, g, gmStr };
  }
  const zero = new Dec(0);
  return { r: zero, c: zero, g: zero, gmStr: "NA" };
}

export function decimalPercentileLinear(sortedValues: DecInstance[], pct: number): DecInstance {
  const n = sortedValues.length;
  if (n === 0) return new Dec(0);
  if (n === 1) return sortedValues[0];
  const pos = new Dec(pct).div(100).mul(n - 1);
  const lo = pos.floor().toNumber();
  const hi = Math.min(lo + 1, n - 1);
  const frac = pos.minus(lo);
  return sortedValues[lo].plus(frac.mul(sortedValues[hi].minus(sortedValues[lo])));
}

export function computeIqrBounds(values: DecInstance[]): {
  q1: DecInstance;
  q3: DecInstance;
  iqr: DecInstance;
  lowerFence: DecInstance;
  upperFence: DecInstance;
} {
  if (values.length === 0) {
    const z = new Dec(0);
    return { q1: z, q3: z, iqr: z, lowerFence: z, upperFence: z };
  }
  const sorted = [...values].sort((a, b) => a.cmp(b));
  const q1 = decimalPercentileLinear(sorted, 25);
  const q3 = decimalPercentileLinear(sorted, 75);
  const iqr = q3.minus(q1);
  const step = new Dec("1.5").mul(iqr);
  return {
    q1,
    q3,
    iqr,
    lowerFence: q1.minus(step),
    upperFence: q3.plus(step),
  };
}

// --- Pure Deterministic Statistical Helpers (matching SciPy) ---

function logGamma(z: number): number {
  const g = 7;
  const p = [
    0.99999999999980993,
    676.5203681218851,
    -1259.1392167224028,
    771.32342877765313,
    -176.61502916214059,
    12.507343278686905,
    -0.13857109526572012,
    9.9843695780195716e-6,
    1.5056327351493116e-7,
  ];
  if (z < 0.5) {
    return Math.log(Math.PI / Math.sin(Math.PI * z)) - logGamma(1 - z);
  }
  let x = p[0];
  const zm = z - 1;
  for (let i = 1; i < g + 2; i++) {
    x += p[i] / (zm + i);
  }
  const t = zm + g + 0.5;
  return 0.5 * Math.log(2 * Math.PI) + (zm + 0.5) * Math.log(t) - t + Math.log(x);
}

function betacf(a: number, b: number, x: number): number {
  const MAXIT = 200;
  const EPS = 3e-14;
  const FPMIN = 1e-30;
  const qab = a + b;
  const qap = a + 1;
  const qam = a - 1;
  let c = 1;
  let d = 1 - (qab * x) / qap;
  if (Math.abs(d) < FPMIN) d = FPMIN;
  d = 1 / d;
  let h = d;
  for (let m = 1; m <= MAXIT; m++) {
    const m2 = 2 * m;
    let aa = (m * (b - m) * x) / ((qam + m2) * (a + m2));
    d = 1 + aa * d;
    if (Math.abs(d) < FPMIN) d = FPMIN;
    c = 1 + aa / c;
    if (Math.abs(c) < FPMIN) c = FPMIN;
    d = 1 / d;
    h *= d * c;
    aa = (-(a + m) * (qab + m) * x) / ((a + m2) * (qap + m2));
    d = 1 + aa * d;
    if (Math.abs(d) < FPMIN) d = FPMIN;
    c = 1 + aa / c;
    if (Math.abs(c) < FPMIN) c = FPMIN;
    d = 1 / d;
    const del = d * c;
    h *= del;
    if (Math.abs(del - 1) < EPS) break;
  }
  return h;
}

function regularizedIncompleteBeta(a: number, b: number, x: number): number {
  if (x <= 0) return 0;
  if (x >= 1) return 1;
  const bt = Math.exp(
    logGamma(a + b) - logGamma(a) - logGamma(b) + a * Math.log(x) + b * Math.log(1 - x)
  );
  if (x < (a + 1) / (a + b + 2)) {
    return (bt * betacf(a, b, x)) / a;
  }
  return 1 - (bt * betacf(b, a, 1 - x)) / b;
}

function regularizedGammaQ(a: number, x: number): number {
  if (x <= 0) return 1;
  if (x < a + 1) {
    let ap = a;
    let del = 1 / a;
    let sum = del;
    for (let n = 1; n <= 200; n++) {
      ap += 1;
      del *= x / ap;
      sum += del;
      if (Math.abs(del) < Math.abs(sum) * 3e-14) break;
    }
    const p = sum * Math.exp(-x + a * Math.log(x) - logGamma(a));
    return Math.max(0, 1 - p);
  }
  let b = x + 1 - a;
  let c = 1 / 1e-30;
  let d = 1 / b;
  let h = d;
  for (let i = 1; i <= 200; i++) {
    const an = -i * (i - a);
    b += 2;
    d = an * d + b;
    if (Math.abs(d) < 1e-30) d = 1e-30;
    c = b + an / c;
    if (Math.abs(c) < 1e-30) c = 1e-30;
    d = 1 / d;
    const del = d * c;
    h *= del;
    if (Math.abs(del - 1) < 3e-14) break;
  }
  return Math.max(0, Math.exp(-x + a * Math.log(x) - logGamma(a)) * h);
}

export function pearsonCorrelation(x: number[], y: number[]): { r: number; pValue: number } {
  const n = x.length;
  if (n < 3) return { r: 0, pValue: 1 };
  let sumX = 0;
  let sumY = 0;
  for (let i = 0; i < n; i++) {
    sumX += x[i];
    sumY += y[i];
  }
  const meanX = sumX / n;
  const meanY = sumY / n;
  let num = 0;
  let denX = 0;
  let denY = 0;
  for (let i = 0; i < n; i++) {
    const dx = x[i] - meanX;
    const dy = y[i] - meanY;
    num += dx * dy;
    denX += dx * dx;
    denY += dy * dy;
  }
  if (denX === 0 || denY === 0) return { r: 0, pValue: 1 };
  const r = Math.max(-1, Math.min(1, num / Math.sqrt(denX * denY)));
  if (Math.abs(r) === 1) return { r, pValue: 0 };
  const df = n - 2;
  const t2 = (r * r * df) / (1 - r * r);
  const pValue = regularizedIncompleteBeta(0.5 * df, 0.5, df / (df + t2));
  return { r, pValue };
}

export function averageRanks(values: number[]): number[] {
  const n = values.length;
  const indexed = values.map((v, idx) => ({ v, idx })).sort((a, b) => a.v - b.v);
  const ranks = new Array<number>(n);
  let i = 0;
  while (i < n) {
    let j = i;
    while (j + 1 < n && indexed[j + 1].v === indexed[i].v) {
      j++;
    }
    const avgRank = (i + j) / 2 + 1;
    for (let k = i; k <= j; k++) {
      ranks[indexed[k].idx] = avgRank;
    }
    i = j + 1;
  }
  return ranks;
}

export function spearmanCorrelation(x: number[], y: number[]): { rho: number; pValue: number } {
  const rx = averageRanks(x);
  const ry = averageRanks(y);
  const { r, pValue } = pearsonCorrelation(rx, ry);
  return { rho: r, pValue };
}

export function sampleSkewness(values: number[]): number {
  const n = values.length;
  if (n < 3) return 0;
  const mean = values.reduce((a, b) => a + b, 0) / n;
  let m2 = 0;
  let m3 = 0;
  for (const v of values) {
    const d = v - mean;
    m2 += d * d;
    m3 += d * d * d;
  }
  const s = Math.sqrt(m2 / (n - 1));
  if (s === 0) return 0;
  return (n / ((n - 1) * (n - 2))) * (m3 / (s * s * s));
}

export function oneWayAnova(groups: number[][]): { fStat: number; pValue: number } {
  const nonEmpty = groups.filter((g) => g.length > 0);
  const k = nonEmpty.length;
  const nTotal = nonEmpty.reduce((acc, g) => acc + g.length, 0);
  if (k < 2 || nTotal <= k) return { fStat: 0, pValue: 1 };

  let grandSum = 0;
  for (const g of nonEmpty) {
    for (const v of g) grandSum += v;
  }
  const grandMean = grandSum / nTotal;

  let ssBetween = 0;
  let ssWithin = 0;
  for (const g of nonEmpty) {
    const m = g.reduce((a, b) => a + b, 0) / g.length;
    ssBetween += g.length * (m - grandMean) * (m - grandMean);
    for (const v of g) {
      const d = v - m;
      ssWithin += d * d;
    }
  }
  const df1 = k - 1;
  const df2 = nTotal - k;
  if (ssWithin === 0) return { fStat: 0, pValue: 1 };
  const fStat = (ssBetween / df1) / (ssWithin / df2);
  const pValue = regularizedIncompleteBeta(0.5 * df2, 0.5 * df1, df2 / (df2 + df1 * fStat));
  return { fStat, pValue };
}

export function kruskalWallis(groups: number[][]): { hStat: number; pValue: number } {
  const nonEmpty = groups.filter((g) => g.length > 0);
  const k = nonEmpty.length;
  if (k < 2) return { hStat: 0, pValue: 1 };

  const flat: Array<{ val: number; gIdx: number }> = [];
  nonEmpty.forEach((g, gIdx) => {
    for (const v of g) flat.push({ val: v, gIdx });
  });
  const N = flat.length;
  flat.sort((a, b) => a.val - b.val);

  const groupRankSums = new Array<number>(k).fill(0);
  let tieCorrectionSum = 0;
  let i = 0;
  while (i < N) {
    let j = i;
    while (j + 1 < N && flat[j + 1].val === flat[i].val) j++;
    const tieCount = j - i + 1;
    if (tieCount > 1) {
      tieCorrectionSum += tieCount * tieCount * tieCount - tieCount;
    }
    const avgRank = (i + j) / 2 + 1;
    for (let m = i; m <= j; m++) {
      groupRankSums[flat[m].gIdx] += avgRank;
    }
    i = j + 1;
  }

  let sumSq = 0;
  for (let gIdx = 0; gIdx < k; gIdx++) {
    const ni = nonEmpty[gIdx].length;
    sumSq += (groupRankSums[gIdx] * groupRankSums[gIdx]) / ni;
  }

  let h = (12 / (N * (N + 1))) * sumSq - 3 * (N + 1);
  const denom = 1 - tieCorrectionSum / (N * N * N - N);
  if (denom > 0) h /= denom;

  const df = k - 1;
  const pValue = regularizedGammaQ(0.5 * df, 0.5 * h);
  return { hStat: h, pValue };
}

export function formatVnd(vndStrOrNum: string | number): string {
  const s = String(vndStrOrNum).trim();
  if (s === "NA" || s === "") return "NA";
  const neg = s.startsWith("-");
  const unsigned = neg ? s.slice(1) : s;
  const [intPart, decPart] = unsigned.split(".");
  const formattedInt = intPart.replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  const res = decPart !== undefined ? `${formattedInt}.${decPart}` : formattedInt;
  return neg ? `-${res}` : res;
}
