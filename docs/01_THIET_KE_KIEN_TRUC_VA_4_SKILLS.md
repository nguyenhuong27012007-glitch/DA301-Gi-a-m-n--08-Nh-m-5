# HỒ SƠ TASK 1: THIẾT KẾ KIẾN TRÚC AGENT, ĐẶC TẢ 4 SKILLS & PHÂN CÔNG NHÓM 5
**Môn học:** DA301 – Thực hành Giữa môn | **Đề tài:** Đề 08 – Trung tâm đào tạo Học Mở  
**Nhóm thực hiện:** Nhóm 5 (5 thành viên)

---

## 1. Bối cảnh Bài toán & Mục tiêu Hệ thống
- **Bài toán quản trị:** Giám đốc Trung tâm Học Mở muốn mở rộng tuyển sinh qua kênh đối tác (`PARTNER`), trong khi Trưởng phòng Đào tạo yêu cầu kiểm chứng thêm mức độ tham gia học tập (`attendance_pct`) trước khi ra quyết định. Dữ liệu điểm danh (`events.csv`) có quan hệ nhiều dòng trên một lượt đăng ký, và danh mục khóa học ở 30 cơ sở có cơ cấu học phí, chiết khấu khác nhau.
- **Câu hỏi trọng tâm cần giải quyết:** *Cơ sở (`campus_id`), kênh tuyển sinh (`channel`) và nhóm khóa học (`category`) nào đóng góp chính vào biến động doanh thu học phí ghi nhận giữa Quý III và Quý IV năm 2025?*
- **Nguyên tắc thiết kế cốt lõi:** **100% Tất định (Deterministic)** — toàn bộ phép làm sạch, nối bảng, làm tròn tiền (`ROUND_HALF_UP`), thống kê, KPI và phân rã biến động được thực thi bằng mã lệnh kiểm chứng được (`Python csv + decimal.Decimal` ở Backend/CLI và `PapaParse + decimal.js` trên Web Agent Vercel). Tuyệt đối không đưa hàng chục nghìn dòng vào prompt để LLM tự cộng số và không làm trên mẫu nhỏ.

---

## 2. Kiến trúc 5 Tầng từ Tiếp nhận Dữ liệu đến Báo cáo

```mermaid
flowchart TD
    subgraph L1["Tầng 1: Tiếp nhận Dữ liệu Gốc (Read-Only Layer)"]
        A1["source_A.csv (24,000 dòng)"]
        A2["source_B.csv (24,480 dòng)"]
        A3["schema_mapping.json & manifest.json"]
        A4["Danh mục: units (30), items (120), parties (6,000)"]
        A5["Bổ sung: events (71,824), targets (360), context (360)"]
        A6[" Kiểm thử: replay_batch.csv (1,050 dòng)"]
    end

    subgraph L2["Tầng 2: Điều phối Trung tâm (Orchestrator Layer)"]
        O1["Bộ điều phối Pipeline (run_pipeline.py & Web Agent State Machine)"]
    end

    subgraph L3["Tầng 3: 4 Skills Chuyên biệt & Tầng 4: Sandbox Tính toán Tất định"]
        S1["Skill 1: data_prep\n(Chuẩn hóa, Khử trùng, Cách ly, IQR, Nối bảng)"]
        C1{"Chốt 1: Khế ước Schema\n& Khóa danh mục"}
        C2{"Chốt 2: Đối soát dòng &\nNgưỡng cách ly <= 5% (HITL)"}
        S2["Skill 2: eda_analysis\n(Thống kê ddof=1, Tương quan, 4 Biểu đồ)"]
        S3["Skill 3: kpi_engine\n(Gộp tháng-cơ sở trước khi nối Targets)"]
        C3{"Chốt 3: Toàn vẹn Nối bảng\n& Chống nhân bản Chỉ tiêu"}
        S4["Skill 4: diagnostic\n(Phân rã 5 chiều Q3-Q4 & 2 Giả thuyết)"]
        C4{"Chốt 4: Đối soát Delta 5 chiều\n& 8/8 Kiểm thử Độc lập"}
    end

    subgraph L5["Tầng 5: Kiểm soát Con người (HITL) & Bàn giao Báo cáo"]
        R1["Hồ sơ CSV/JSON sạch: clean.csv, quarantine.csv, duplicates.csv"]
        R2["Dashboard Web Agent Vercel (5 Tab tương tác trực tuyến)"]
        R3["Báo cáo 3 Insight (F-C-A-I), 2 Hành động & Slide Thuyết trình"]
    end

    A1 & A2 & A3 & A4 & A5 --> O1
    O1 --> C1
    C1 -- "Đủ 12 cột & PK duy nhất (GO)" --> S1
    C1 -- "Thiếu cột / Trùng PK (STOP)" --> R2
    S1 --> C2
    C2 -- "Tỷ lệ cách ly > 5% (5.94%) -> TẠM DỪNG CHỜ NGƯỜI DUYỆT" --> R2
    C2 -- "Con người Phê duyệt / Auto-Approve (GO)" --> S2 & S3
    S3 --> C3
    C3 -- "Không nhân dòng & chỉ tiêu (GO)" --> S4
    S2 & S4 --> C4
    C4 -- "sum(delta_group) == total_delta & 8/8 PASS (GO)" --> R1 & R2 & R3
```

### Bảng Đặc tả Công cụ, Đầu vào & Đầu ra toàn Hệ thống
| Thành phần | Đầu vào (Input) | Công cụ xử lý | Đầu ra (Output) |
|---|---|---|---|
| **Tầng 1 – Nguồn dữ liệu** | 12 tệp trong `Du_lieu/De_08/` (giữ nguyên Read-Only, kiểm tra SHA-256) | `csv` (`utf-8-sig`), `hashlib`, `PapaParse` | Dữ liệu thô gắn dấu vết `source_file`, `source_row` |
| **Tầng 2 – Điều phối** | Trạng thái các Chốt 1–4, cờ xung đột, cấu hình ngưỡng cách ly `5%` | `run_pipeline.py` (Python), React State Machine (`page.tsx`) | Quyết định chuyển bước (`GO`) hoặc dừng an toàn (`STOP` / `HITL`) |
| **Tầng 3 & 4 – 4 Skills & Sandbox** | Bản ghi chuẩn hóa, bảng danh mục, `events.csv`, `targets.csv`, `context.csv` | `decimal.Decimal` / `decimal.js` (`ROUND_HALF_UP`), `scipy.stats`, `matplotlib`, `Recharts` | `clean.csv`, `quarantine.csv`, `duplicates.csv`, JSON báo cáo & 4 biểu đồ PNG 300 DPI |
| **Tầng 5 – Kiểm thử & Bàn giao** | Toàn bộ tệp trong `outputs/` và trạng thái trên Web Agent | `tests/run_all_tests.py`, `verify_kpi_independent.py`, `verify_vs_python.ts`, Vercel | URL trực tuyến trên Vercel, `test_report.md`, `run_logs.json`, Báo cáo F-C-A-I & Slide |

---

## 3. Quy chế 4 Chốt Kiểm tra: Khi nào Agent Đi tiếp (GO) vs Dừng lại (STOP / HITL)

| Chốt kiểm tra | Vị trí chặn | Điều kiện Agent tự động đi tiếp (GO) | Điều kiện BẮT BUỘC DỪNG để con người kiểm tra (STOP / HITL) | Hành vi bảo vệ dữ liệu khi DỪNG |
|---|---|---|---|---|
| **Chốt 1: Kiểm định Khế ước Schema & Khóa Danh mục** | Trước khi chạy `Skill 1` | - Cả `source_A.csv` và `source_B.csv` (sau ánh xạ `schema_mapping.json`) có đủ **12 cột bắt buộc** ở Mục 2 Từ điển dữ liệu.<br>- Khóa chính `units` (30), `items` (120), `parties` (6,000), `events` (71,824) duy nhất 100%. | - Thiếu bất kỳ cột bắt buộc nào (`MissingRequiredColumnsError` – mã `[SCHEMA_ERROR]`).<br>- Bảng danh mục bị trùng hoặc rỗng khóa chính (`CatalogUniquenessError`). | Dừng ngay lập tức trước khi mở tệp ghi; **bảo toàn 100% thư mục `outputs/` hợp lệ trước đó** (đã chứng minh ở Test 8). |
| **Chốt 2: Đối soát Làm sạch, Xung đột Khóa & Ngưỡng Cách ly (HITL)** | Ngay sau `Skill 1`, trước `Skill 2–4` | - Phương trình `raw_rows == clean_rows + quarantine_rows + duplicate_rows` khớp tuyệt đối.<br>- `0` mã `record_id` trùng khóa nhưng khác nội dung.<br>- Tỷ lệ cách ly `<= 5.00%` (hoặc đã được con người bấm phê duyệt). | - **DỪNG CỨNG (Hard Stop):** Phát hiện `record_id` trùng mã nhưng khác nội dung nghiệp vụ (`DuplicateKeyConflictError` – cách ly toàn bộ nhóm mã xung đột, không tự chọn).<br>- **TẠM DỪNG CHỜ DUYỆT (Human-in-the-loop):** Tỷ lệ cách ly `> 5.00%` (trên Đề 08 thực tế là **`5.94%`** = `2,880 / 48,480` dòng). | Trên Web Agent, hệ thống hiển thị cảnh báo vàng **STOP – CHỜ CON NGƯỜI PHÊ DUYỆT**, liệt kê rõ 6 nhóm lỗi (`480` dòng/nhóm) để chuyên viên kiểm tra Tab 1 rồi bấm **"Phê duyệt & Tiếp tục chạy Skill 2–4"**. |
| **Chốt 3: Toàn vẹn Phép Nối & Chống Nhân bản Chỉ tiêu** | Trong `Skill 1` (nối `events`) & `Skill 3` (nối `targets`) | - `rows_before_join == rows_after_join == 45,120`.<br>- `revenue_before_join == revenue_after_join == 465,720,850,973` VNĐ.<br>- `joined_targets_sum == raw_targets_sum == 482,961,788,443` VNĐ. | - Số dòng giao dịch tăng sau khi nối danh mục/`events.csv`.<br>- Tổng chỉ tiêu tháng bị nhân bản theo số dòng giao dịch.<br>- Bản ghi cách ly bị kéo ngược lại bảng sạch qua `events.csv`. | Ném ngoại lệ `DataPrepError` / `RuntimeError`, hủy phiên xuất hiện tại, yêu cầu kiểm tra lại bước tiền tổng hợp (`pre-aggregation`). |
| **Chốt 4: Đối soát Phân rã Đa chiều & Đối soát KPI Độc lập** | Sau `Skill 4` & trong `Task 5` | - Cả 5 chiều phân rã đều thỏa `sum(delta_group) == total_delta` (`+2,316,746,530` VNĐ).<br>- Sai số giữa `kpi_engine.py`, `verify_kpi_independent.py` và Web Agent = **`0.00` VNĐ**.<br>- Đạt `8/8` bài kiểm thử bắt buộc. | - Tổng đóng góp các nhóm trong một chiều lệch khỏi biến động tổng Q4–Q3.<br>- Sai số KPI độc lập `!= 0.00`.<br>- Kết luận diễn giải vi phạm quy ước (như suy diễn chất lượng giảng dạy từ `event_score`). | Chặn xuất báo cáo cuối cùng (`exit code 1`), đánh dấu bài test `FAIL` trong `test_report.md` để rà soát công thức làm tròn. |

---

## 4. Đặc tả Chi tiết 4 Skills Chuyên biệt

### Skill 1: Chuẩn bị, Làm sạch & Hợp nhất Dữ liệu (`skills/data_prep.py` & `src/lib/dataPrep.ts`)
- **Mục tiêu:** Đọc hai nguồn giao dịch thô, ánh xạ tên cột chuẩn, chuẩn hóa định dạng, khử trùng theo `record_id`, cách ly bản ghi vi phạm quy tắc (tuyệt đối không tự điền giá/mã/ngày), đánh dấu ngoại lai hợp lệ bằng IQR và nối an toàn với bảng danh mục cùng `events.csv` đã tổng hợp trước.
- **Input:** `source_A.csv`, `source_B.csv`, `schema_mapping.json`, `units.csv`, `items.csv`, `parties.csv`, `events.csv` (và `replay_batch.csv` khi chạy chế độ nạp bổ sung).
- **Output:** `outputs/clean.csv` (`45,120` dòng), `outputs/quarantine.csv` (`2,880` dòng), `outputs/duplicates.csv` (`480` dòng), `outputs/quality_report.json`.
- **Cách gọi:**
  - CLI: `python skills/data_prep.py`
  - Python API: `run_data_prep(data_dir, output_dir)` và `ingest_replay_batch_on_state(state_dir, batch_csv_path, data_dir)`
  - Web Agent: `runDataPrepInMemory(sources, catalog)`
- **Điều kiện kiểm tra nghiệm thu:**
  1. Đủ 12 cột bắt buộc; gắn đúng `source_file` và `source_row` (bắt đầu từ 1 sau dòng tiêu đề).
  2. `48,480 == 45,120 + 2,880 + 480` (mỗi dòng đầu vào thuộc duy nhất 1 tập; dòng nhiều lỗi chỉ đếm 1 lần).
  3. Không dùng `items.standard_price` bù cho `unit_price` lỗi (`D08-000003` phải nằm ở `quarantine.csv`).
  4. Giao dịch sạch không có sự kiện (`11,412` dòng) có `event_count = 0` và `event_score_mean = ""` (`NA`, không gán `0`); `2,189` giao dịch cách ly có sự kiện không quay lại bảng sạch.

### Skill 2: Phân tích Khám phá Dữ liệu & Trực quan hóa (`skills/eda_analysis.py` & `src/lib/analyticsEngine.ts`)
- **Mục tiêu:** Tính doanh thu/giá vốn/lợi nhuận gộp từng giao dịch bằng số thập phân chính xác `ROUND_HALF_UP`, tính thống kê mô tả doanh thu giao dịch hoàn tất (`COMPLETED`), kiểm định tương quan `discount_rate` vs `attendance_pct`, trích xuất ngoại lai hợp lệ lớn nhất và xuất 4 biểu đồ chuẩn.
- **Input:** `outputs/clean.csv`, `Du_lieu/De_08/targets.csv`.
- **Output:** `outputs/eda_summary.json`, `outputs/top10_outliers.csv`, và 4 biểu đồ PNG 300 DPI tại `outputs/charts/` (`01_revenue_distribution.png`, `02_monthly_revenue_trend.png`, `03_channel_category_comparison.png`, `04_discount_vs_attendance.png`) + 4 biểu đồ Recharts tương tác trên Tab 2 Web Agent.
- **Cách gọi:**
  - CLI: `python skills/eda_analysis.py`
  - Python API: `run_eda_analysis(data_dir, output_dir)`
  - Web Agent: `runEdaInMemory(cleanRows, catalog)`
- **Điều kiện kiểm tra nghiệm thu:**
  1. `CANCELLED` và `RETURNED` luôn có `r = 0`, `c = 0`, `g = 0`.
  2. Thống kê trên `COMPLETED` (`count = 39,754`) ghi rõ quy ước độ lệch chuẩn mẫu `ddof = 1`.
  3. Xuất đủ số cặp hợp lệ `n_valid_pairs = 39,754`, cả hai hệ số Pearson và Spearman kèm `p-value` và lý do chọn hệ số phù hợp.
  4. 4 biểu đồ có tiêu đề tiếng Việt đầy đủ, rõ đơn vị (`triệu VNĐ`, `tỷ VNĐ`, `%`), không chồng lấn nhãn chữ.

### Skill 3: Động cơ Tính toán KPI Chính xác (`skills/kpi_engine.py` & `src/lib/analyticsEngine.ts`)
- **Mục tiêu:** Tính chính xác 5 KPI chung + 1 KPI riêng (`MEAN(attendance_pct)` trên `COMPLETED`) ở cấp toàn hệ thống, theo tháng, theo nhóm khóa/kênh và theo `(month, campus_id)` với cơ chế gộp trước khi nối `targets.csv` / `context.csv` và an toàn tuyệt đối khi mẫu số bằng `0` hoặc khuyết chỉ tiêu.
- **Input:** `outputs/clean.csv`, `Du_lieu/De_08/targets.csv`, `Du_lieu/De_08/context.csv`, `Du_lieu/De_08/units.csv`.
- **Output:** `outputs/kpi_summary.json`, `outputs/kpi_monthly_campus.csv` (`360` dòng lịch sử năm 2025).
- **Cách gọi:**
  - CLI: `python skills/kpi_engine.py`
  - Python API: `run_kpi_engine(data_dir, output_dir, clean_csv_path)`
  - Web Agent: `runKpiInMemory(cleanRows, catalog)`
- **Điều kiện kiểm tra nghiệm thu:**
  1. Không lấy trung bình cộng các biên lợi nhuận lẻ hoặc tỷ lệ hoàn thành lẻ thay cho tỷ số của tổng (`SUM(g)/SUM(r)` và `SUM(r)/SUM(revenue_target)`).
  2. Tổng chỉ tiêu sau nối bằng đúng tổng `targets.csv` gốc (`482,961,788,443` VNĐ – không nhân bản theo số giao dịch).
  3. Mẫu số bằng `0` hoặc kỳ chưa có chỉ tiêu (như tháng `2026-01` trong `replay_batch.csv`) trả về `"NA"` kèm trường giải thích `kpi_explanation`, tuyệt đối không gán `0`.

### Skill 4: Phân tích Chẩn đoán Đa chiều & Kiểm định Giả thuyết (`skills/diagnostic.py` & `src/lib/analyticsEngine.ts`)
- **Mục tiêu:** So sánh Quý III (`07–09/2025`) và Quý IV (`10–12/2025`) trên cùng phạm vi `30` cơ sở, phân rã độc lập biến động doanh thu theo cả 5 chiều, đối chiếu mức tham gia giữa các kênh có kiểm soát cơ cấu nhóm khóa học và kiểm định định lượng 2 giả thuyết nghiệp vụ.
- **Input:** `outputs/clean.csv`, `Du_lieu/De_08/targets.csv`, `Du_lieu/De_08/units.csv`.
- **Output:** `outputs/diagnostic_report.json`, 5 bảng CSV đóng góp (`diagnostic_q3_q4_campus_id.csv`, `_channel.csv`, `_category.csv`, `_region.csv`, `_segment.csv`) và `diagnostic_channel_category_attendance.csv`.
- **Cách gọi:**
  - CLI: `python skills/diagnostic.py`
  - Python API: `run_diagnostic(data_dir, output_dir)`
  - Web Agent: `runDiagnosticInMemory(cleanRows, catalog)`
- **Điều kiện kiểm tra nghiệm thu:**
  1. Xác nhận Q3 và Q4 có cùng tập `30` `campus_id`.
  2. Từng chiều phân rã thỏa mãn `sum(delta_group) == total_delta == +2,316,746,530` VNĐ; không cộng chéo đóng góp của hai chiều khác nhau.
  3. Bảng so sánh kênh có chuẩn hóa cơ cấu `category` và nêu rõ giới hạn: không suy diễn chất lượng giảng dạy hay điểm thi từ `event_score`.

---

## 5. Bảng Phân công Công việc Thực tế của 5 Thành viên Nhóm 5 & Cơ chế Tích hợp

| STT | Họ và tên | Vai trò trong nhóm | Phần việc & Skills phụ trách | Sản phẩm bàn giao cụ thể | Chỉ số & Phép kiểm tra chịu trách nhiệm giải trình |
|---:|---|---|---|---|---|
| 1 | **Nguyễn Thu Hương** *(Trưởng nhóm)* | System Architect & Orchestrator Lead | - Thiết kế kiến trúc 5 tầng DA301 & quy chế 4 Chốt kiểm tra (GO/STOP/HITL).<br>- Xây dựng bộ điều phối `run_pipeline.py` & luồng Chốt 2 HITL trên `web-agent`.<br>- Tổng hợp 3 Insight (F-C-A-I) & 2 Hành động khuyến nghị quản trị. | - `run_pipeline.py`, `src/app/page.tsx`<br>- Tài liệu Kiến trúc Task 1 & Báo cáo Tổng hợp.<br>- Điều phối tích hợp Git & Vercel. | - Ngưỡng dừng Chốt 2 (`5.94% > 5.00%`).<br>- **Test 8:** Thiếu cột bắt buộc báo `[SCHEMA_ERROR]`, bảo toàn kết quả cũ & kiểm tra SHA-256 Read-Only. |
| 2 | **La Thị Ngọc Anh** | Data Engineering Lead (Task 2 / Skill 1) | - Khảo sát chất lượng dữ liệu thô (`48,480` dòng) & ánh xạ `schema_mapping.json`.<br>- Xây dựng `skills/data_prep.py` & `src/lib/dataPrep.ts`: chuẩn hóa, khử trùng, cách ly 6 nhóm lỗi, gắn cờ IQR, tiền tổng hợp `events.csv` trước khi nối. | - `skills/data_prep.py`, `src/lib/dataPrep.ts`<br>- `clean.csv`, `quarantine.csv`, `duplicates.csv`, `quality_report.json`<br>- Giao diện `Tab1Quality.tsx`. | - Đối soát `48,480 = 45,120 + 2,880 + 480`.<br>- Xử lý `11,412` dòng không sự kiện (`NA`) & chặn `2,189` dòng cách ly.<br>- **Test 1, Test 2, Test 3, Test 5.** |
| 3 | **Nguyễn Phương Linh** | Exploratory Analytics & Visualization Lead (Task 3 / Skill 2) | - Xây dựng `skills/eda_analysis.py`: thống kê mô tả `COMPLETED` (`ddof=1`), giải thích `mean` vs `median` & `std`.<br>- Phân tích Pearson vs Spearman (`n = 39,754`), kiểm tra ngoại lai hợp lệ & vẽ 4 biểu đồ 300 DPI + Recharts. | - `skills/eda_analysis.py`, `Tab2EdaCharts.tsx`<br>- `eda_summary.json`, `top10_outliers.csv`<br>- 4 biểu đồ PNG 300 DPI trong `outputs/charts/`. | - `mean` (`11.72 tr`) vs `median` (`10.09 tr`), `std` (`16.73 tr`), `skewness = 23.2880`.<br>- `Spearman rho = 0.006832` (`p = 0.1731`), ngoại lai `D08-047932` (`721.51 tr`).<br>- **Test 4 (Ngoại lai hợp lệ).** |
| 4 | **Đào Thị Ánh Tuyết** | KPI & Diagnostic Analytics Lead (Task 4 / Skill 3 & Skill 4) | - Xây dựng `skills/kpi_engine.py`: 6 KPI chuẩn `Decimal(ROUND_HALF_UP)`, gộp `(month, campus_id)` trước khi nối `targets.csv`, xử lý chia `0` → `NA`.<br>- Xây dựng `skills/diagnostic.py`: Q3 vs Q4, phân rã 5 chiều, bảng chéo `channel × category` & kiểm định 2 giả thuyết. | - `skills/kpi_engine.py`, `skills/diagnostic.py`, `Tab3KpiDiagnostic.tsx`<br>- `kpi_summary.json`, `kpi_monthly_campus.csv`, `diagnostic_report.json` & 6 bảng CSV đóng góp. | - 6 KPI năm 2025 (`465.72 tỷ` doanh thu, `205.31 tỷ` LN gộp, đạt chỉ tiêu `96.43%`, tham gia `62.57%`).<br>- Nghịch lý Q3–Q4 (`+2.32 tỷ` DT nhưng `-4.36 tỷ` LN gộp) & đối soát 5 chiều.<br>- **Test 6 (Làm tròn `10.5→11` & chia 0).** |
| 5 | **Vũ Anh Thư** | QA Verification & Deployment Lead (Task 5 / Testing & Vercel) | - Xây dựng bộ 8 test tự động (`tests/run_all_tests.py`) & đối soát độc lập thuần stdlib (`tests/verify_kpi_independent.py`).<br>- Viết đối soát chéo Node vs Python (`verify_vs_python.ts`), kiểm thử `replay_batch.csv` 2 lần, ghi `bugfix_log.md`, `run_logs.json` & triển khai Vercel. | - `tests/run_all_tests.py`, `tests/verify_kpi_independent.py`, `scripts/verify_vs_python.ts`<br>- `Tab4TestingLab.tsx`, `Tab5InsightsActions.tsx`<br>- `test_report.md`, `bugfix_log.md`, `run_logs.json` & URL Vercel. | - Đối soát độc lập 6/6 KPI sai số `0.00` & 68 chỉ số Web vs Python sai số `0.00`.<br>- **Test 7:** Nạp `replay_batch.csv` 2 lần giữ đúng `46,120` dòng, DT `476,037,987,009` VNĐ, kỳ `01/2026 = NA`. |

### Cơ chế Tích hợp thành Một Agent Hoạt động Thống nhất
1. **Hợp đồng Giao diện Dữ liệu (Data Contract):** Cả 5 thành viên thống nhất cấu trúc 30 trường của `clean.csv` và quy tắc số học duy nhất `ROUND_HALF_UP` đến đồng VNĐ nguyên trên từng giao dịch `COMPLETED`.
2. **Tích hợp Hai Môi trường Đồng bộ:**
   - **Tầng CLI / Backend Kiểm chứng (`run_pipeline.py`):** Gọi tuần tự `Skill 1 → Skill 2 → Skill 3 → Skill 4` và kiểm tra tự động qua `tests/run_all_tests.py` + `tests/verify_kpi_independent.py`.
   - **Tầng Trực tuyến Vercel (`web-agent/`):** Chuyển đổi nguyên bản 1–1 toàn bộ 4 Skills sang TypeScript (`PapaParse` + `decimal.js`), được kiểm chứng tự động bằng `npm run verify` (`68` chỉ số khớp `outputs/*.json` với sai số tuyệt đối `0.00` VNĐ), cho phép giảng viên tương tác trực tiếp qua URL mà không phụ thuộc máy cục bộ.
