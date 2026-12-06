# DA301 – Đề 08: Hệ thống Phân tích Tất định cho Trung tâm Đào tạo Học Mở

Dự án gồm hai phần dùng chung một bộ quy tắc nghiệp vụ (theo `Du_lieu/De_08/DATA_DICTIONARY.md`):

1. **Pipeline Python** (`skills/`, `tests/`, `run_pipeline.py`): làm sạch, EDA, KPI, chẩn đoán Q3–Q4 và 8 bài kiểm thử bắt buộc. Mọi phép tính tiền dùng `decimal.Decimal` với `ROUND_HALF_UP`, không dùng LLM để tính số.
2. **Web Analytics Agent** (`web-agent/`): ứng dụng Next.js tính lại toàn bộ kết quả ngay trên trình duyệt bằng `papaparse` + `decimal.js` (`ROUND_HALF_UP`), có Chốt kiểm tra Human-in-the-loop, 5 Tab phân tích và các nút kiểm thử nhanh cho giảng viên. Deploy được lên Vercel.

Hai phần được đối soát chéo bằng script tự động: **68 chỉ số khớp, sai số 0 VNĐ**.

---

## Thành viên Nhóm 5 & Hồ sơ Nộp Chính thức

| STT | Họ và tên | Vai trò & Phần việc chính |
|---:|---|---|
| 1 | **Nguyễn Thu Hương** *(Trưởng nhóm)* | Kiến trúc 5 tầng DA301, Điều phối 4 Chốt kiểm tra HITL (`run_pipeline.py`, `page.tsx`), Test 8 & Tổng hợp F-C-A-I |
| 2 | **La Thị Ngọc Anh** | Kỹ thuật Dữ liệu – Skill 1 (`data_prep.py`, `dataPrep.ts`), Đối soát làm sạch/nối bảng & Test 1, 2, 3, 5 |
| 3 | **Nguyễn Phương Linh** | Phân tích Khám phá – Skill 2 (`eda_analysis.py`, Tab 2), Tương quan Spearman, Ngoại lai IQR, 4 Biểu đồ & Test 4 |
| 4 | **Đào Thị Ánh Tuyết** | Động cơ KPI & Chẩn đoán 5 chiều – Skill 3 (`kpi_engine.py`), Skill 4 (`diagnostic.py`), Kiểm định 2 Giả thuyết & Test 6 |
| 5 | **Vũ Anh Thư** | Kiểm thử Độc lập 8 Test Cases (`run_all_tests.py`, `verify_kpi_independent.py`), Replay Idempotent (Test 7) & Triển khai Vercel |

### Hồ sơ Báo cáo & Thuyết trình đầy đủ trong `docs/`:
- [`docs/01_THIET_KE_KIEN_TRUC_VA_4_SKILLS.md`](docs/01_THIET_KE_KIEN_TRUC_VA_4_SKILLS.md): Thiết kế kiến trúc 5 tầng, 4 Chốt GO/STOP/HITL, đặc tả 4 Skills & Bảng phân việc Nhóm 5 (Task 1).
- [`docs/02_BAO_CAO_PHAN_TICH_CHINH_THUC_DE_08.md`](docs/02_BAO_CAO_PHAN_TICH_CHINH_THUC_DE_08.md): Báo cáo phân tích chính thức đầy đủ Task 2 → Task 5, giải thích chỉ số, 8 Test Cases, 3 Insight F-C-A-I & 2 Hành động đề xuất.
- [`docs/03_NOI_DUNG_SLIDE_VA_KICH_BAN_DEMO_VAN_DAP.md`](docs/03_NOI_DUNG_SLIDE_VA_KICH_BAN_DEMO_VAN_DAP.md): Nội dung chi tiết 12 Slide thuyết trình, kịch bản Demo URL Vercel 6 phút & bộ câu hỏi vấn đáp cá nhân cho 5 thành viên.

---

## 1. Kết quả chính (bộ dữ liệu Đề 08)

| Hạng mục | Kết quả |
|---|---|
| Đối soát dòng | `48,480 = 45,120 sạch + 2,880 cách ly + 480 trùng` (tỷ lệ cách ly 5.94%) |
| Tổng doanh thu 2025 `SUM(r)` | `465,720,850,973` VNĐ |
| Tổng lợi nhuận gộp `SUM(g)` | `205,306,047,493` VNĐ |
| Biên lợi nhuận gộp `SUM(g)/SUM(r)` | `44.08%` |
| Giá trị giao dịch hoàn tất TB | `11,715,068.95` VNĐ |
| Tỷ lệ hoàn thành chỉ tiêu | `96.43%` |
| Tỷ lệ tham gia TB (COMPLETED) | `62.57%` |
| Biến động Q4 – Q3 | Doanh thu `+2,316,746,530` VNĐ (`+1.98%`); Lợi nhuận gộp `-4,362,532,590` VNĐ (`-8.23%`) |
| Nạp `replay_batch.csv` lần 1 và lần 2 | Đều `46,120` dòng sạch, tổng doanh thu `476,037,987,009` VNĐ; tháng `2026-01` có `revenue_target = NA` |

---

## 2. Cấu trúc dự án

```text
.
├── Du_lieu/De_08/                 # 12 tệp dữ liệu gốc (READ-ONLY, khớp SHA-256 trong manifest.json)
├── docs/                          # Hồ sơ Thiết kế Kiến trúc (Task 1), Báo cáo Chính thức, Slide & Vấn đáp Nhóm 5
├── skills/
│   ├── __init__.py                # Định vị thư mục dữ liệu gốc
│   ├── data_prep.py               # Skill 1: chuẩn hóa, khử trùng, cách ly, IQR, nối danh mục/events, replay
│   ├── eda_analysis.py            # Skill 2: thống kê mô tả (ddof=1), Pearson/Spearman, Top 10 ngoại lai, 4 biểu đồ 300 DPI
│   ├── kpi_engine.py              # Skill 3: 5 KPI chung + KPI riêng, gộp (month, campus_id) trước khi nối targets/context
│   └── diagnostic.py              # Skill 4: Q3 vs Q4, phân rã 5 chiều, bảng chéo kênh × nhóm khóa, 2 giả thuyết
├── tests/
│   ├── run_all_tests.py           # Chạy pipeline 2 lần + 8 test bắt buộc → test_report.json/.md, run_logs.json
│   └── verify_kpi_independent.py  # Tính lại 6 KPI chỉ bằng thư viện chuẩn (csv + decimal), không import skills/
├── run_pipeline.py                # Chạy Skill 1 → 4 hai lần liên tiếp, ghi outputs/run_logs.json
├── outputs/                       # Toàn bộ kết quả đã sinh (CSV, JSON, Markdown, biểu đồ PNG)
├── web-agent/                     # Ứng dụng Next.js (App Router, TypeScript, Tailwind, Recharts)
│   ├── public/data/               # Bản sao 12 tệp gốc để trình duyệt tự đọc và tính toán
│   ├── src/lib/                   # Lõi tính toán TypeScript (dataPrep, analyticsEngine, decimalEngine, types)
│   ├── src/components/            # 5 Tab giao diện
│   ├── src/app/page.tsx           # Điều phối 4 Skills + 4 Chốt kiểm tra
│   └── scripts/verify_vs_python.ts # Đối soát chéo kết quả TypeScript với outputs/ của Python
├── requirements.txt
└── README.md
```

### Các tệp trong `outputs/`

| Tệp | Nội dung |
|---|---|
| `clean.csv`, `quarantine.csv`, `duplicates.csv` | Bảng sạch đã nối danh mục; bản ghi cách ly và bản trùng kèm `source_file`, `source_row`, `reason` |
| `quality_report.json` | Chất lượng dữ liệu trước/sau, phân rã lý do cách ly, kiểm tra nối bảng, ngưỡng IQR |
| `eda_summary.json`, `top10_outliers.csv`, `charts/*.png` | Thống kê mô tả, tương quan, Top 10 ngoại lai, 4 biểu đồ |
| `kpi_summary.json`, `kpi_monthly_campus.csv` | KPI tổng, theo tháng, theo tháng × cơ sở |
| `diagnostic_report.json`, `diagnostic_*.csv` | So sánh Q3–Q4, phân rã 5 chiều, bảng chéo, kiểm định giả thuyết |
| `test_report.json`, `test_report.md`, `run_logs.json` | Bằng chứng 8 test và thời gian chạy 2 lần liên tiếp |
| `bugfix_log.md` | Nhật ký các lỗi đã sửa |

---

## 3. Chạy pipeline Python và 8 test cases

Yêu cầu: Python 3.12 (đã kiểm tra trên 3.12.10).

```bash
# 1. Cài thư viện
pip install -r requirements.txt

# 2. Chạy toàn bộ pipeline (Skill 1 → 4) hai lần liên tiếp, ghi kết quả vào outputs/
python run_pipeline.py

# 3. Chạy 8 test bắt buộc (tự chạy lại pipeline 2 lần trước khi test, mất khoảng 1 phút)
python tests/run_all_tests.py

# 4. Đối soát KPI độc lập bằng thư viện chuẩn (sai số phải bằng 0.00)
python tests/verify_kpi_independent.py
```

Có thể chạy riêng từng Skill theo thứ tự: `python skills/data_prep.py` → `python skills/eda_analysis.py` → `python skills/kpi_engine.py` → `python skills/diagnostic.py`.

**8 test bắt buộc** (kết quả hiện tại: 8/8 PASS):

1. Chuẩn hóa (cắt khoảng trắng, chữ hoa, dấu phẩy hàng nghìn, ngày hợp lệ trên lịch)
2. Bản lặp (giữ 1 bản tương đương; trùng mã khác nội dung thì cách ly cả nhóm và bật cờ dừng)
3. Cách ly (không tự điền giá/mã/ngày, nhiều lý do vẫn chỉ đếm 1 dòng, đối soát tổng dòng)
4. Ngoại lai hợp lệ (gắn cờ IQR, không xóa)
5. Nối bảng không tăng dòng/doanh thu, không nhân chỉ tiêu
6. Công thức KPI (`10.5 → 11`) và mẫu số bằng 0 trả về `NA` kèm giải thích
7. Nạp lại `replay_batch.csv` 2 lần trên bản sao trạng thái (idempotent, tháng 01/2026 trả về `NA`)
8. Thiếu cột bắt buộc báo `[SCHEMA_ERROR]` và giữ nguyên kết quả hợp lệ trước đó

> Thư mục `Du_lieu/De_08/` không bao giờ bị ghi. Test 8 kiểm tra lại SHA-256 của các tệp gốc theo `manifest.json`.

---

## 4. Chạy Web Agent ở máy local

Yêu cầu: Node.js ≥ 18.18 và npm.

```bash
cd web-agent
npm install
npm run dev        # mở http://localhost:3000
```

Các lệnh khác:

```bash
npm run lint       # kiểm tra kiểu TypeScript (tsc --noEmit)
npm run build      # build bản production
npm run verify     # đối soát chéo kết quả TypeScript với ../outputs/*.json (cần chạy pipeline Python trước)
```

`npm run verify` so sánh 68 chỉ số (đối soát dòng, 6 KPI, Q3–Q4, toàn bộ phân rã 5 chiều, replay 2 lần) và chạy lại 8 test trong lõi TypeScript. Script dừng với mã lỗi 1 nếu có bất kỳ chênh lệch nào khác 0.

---

## 5. Deploy lên Vercel

1. Đăng nhập [vercel.com](https://vercel.com) → **Add New… → Project** → chọn repo GitHub này.
2. Mục **Root Directory**: bấm **Edit** và chọn **`web-agent`**.
3. **Framework Preset**: Next.js (Vercel tự nhận). Build Command `npm run build`, Output mặc định. Không cần biến môi trường.
4. Bấm **Deploy**. Mỗi lần push lên nhánh chính, Vercel sẽ tự build lại.

Ứng dụng là trang tĩnh: trình duyệt tự tải 12 tệp trong `web-agent/public/data/` và tính toán tại chỗ, không có máy chủ API.

---

## 6. Hướng dẫn thao tác cho giảng viên (trên URL Vercel hoặc localhost)

**Chế độ 1 – Bộ dữ liệu Đề 08 (1 click)**

1. Bấm **"Kích hoạt Agent phân tích"**. Trình duyệt đọc 12 tệp gốc và chạy Skill 1 (vài giây).
2. Tỷ lệ cách ly là 5.94%, vượt ngưỡng 5%, nên Agent dừng ở **Chốt 2: STOP – CHỜ CON NGƯỜI PHÊ DUYỆT** và liệt kê 6 nhóm lỗi (mỗi nhóm 480 dòng). Có thể xem chi tiết ở Tab 1 trước khi duyệt.
3. Bấm **"Phê duyệt & Tiếp tục chạy Skill 2–4"** để mở khóa Tab 2–5. Nếu muốn bỏ qua bước dừng, bật công tắc *"Tự động duyệt qua Chốt 2"* trước khi kích hoạt.

**Chế độ 2 – Upload CSV và kiểm thử nhanh**

- **Chọn tệp CSV từ máy…** rồi bấm **"Chạy Phân tích Tệp Tải lên"**. Agent kiểm tra đủ 12 cột bắt buộc trước khi xử lý.
- **"Nạp thử replay_batch.csv"**: bấm lần 1 rồi lần 2. Cả hai lần đều ra `46,120` dòng sạch và `476,037,987,009` VNĐ; lần 2 không thêm dòng mới nào (1,050 dòng vào `duplicates`).
- **"Thử file thiếu cột bắt buộc"**: nạp một CSV thiếu `discount_rate` và `attendance_pct`. Agent báo `[SCHEMA_ERROR]` và giữ nguyên kết quả đang hiển thị.

**5 Tab**

| Tab | Nội dung |
|---|---|
| 1 – Chất lượng & Đối soát | Phương trình đối soát, bảng lý do cách ly, xem trước bản ghi kèm `source_file`/`source_row`/`reason`, tải `clean.csv`, `quarantine.csv`, `duplicates.csv`, `run_log.json` |
| 2 – Khám phá (EDA) | Thống kê mô tả COMPLETED (`ddof=1`), Pearson vs Spearman (`n = 39,754`), 4 biểu đồ tương tác, Top 10 ngoại lai |
| 3 – KPI & Chẩn đoán Q3–Q4 | 6 thẻ KPI kèm công thức và quy tắc chia 0, bảng Q3 vs Q4, phân rã 5 chiều có dòng tổng đối soát, bảng chéo kênh × nhóm khóa |
| 4 – Kiểm thử | Chạy trực tiếp replay 2 lần, thiếu cột, chia 0, chạy pipeline 2 lần; bảng 8 test và log thời gian |
| 5 – Insight & Hành động | 3 insight theo khung F-C-A-I, 2 hành động đề xuất, tải báo cáo `.md` |

**Lưu ý khi đọc kết quả**

- Không kết luận về chất lượng giảng dạy hoặc kết quả học tập: `event_score` (1–5) chỉ là nhật ký tương tác, không phải điểm đánh giá.
- Lợi nhuận trong đề là lợi nhuận gộp, chưa trừ chi phí cố định.
- Mọi KPI, bảng và biểu đồ được tính lại từ dữ liệu khi chạy. Một số phụ đề biểu đồ ở Tab 2 và phần mô tả hành động ở Tab 5 được viết sẵn cho bộ Đề 08, nên khi upload CSV khác cần đọc số trong bảng/thẻ KPI thay vì phụ đề.
