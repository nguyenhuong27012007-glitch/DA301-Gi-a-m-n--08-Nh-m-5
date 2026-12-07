# HỒ SƠ TASK 1: THIẾT KẾ KIẾN TRÚC AGENT, ĐẶC TẢ 4 SKILLS & PHÂN CÔNG NHÓM 5
**Môn học:** DA301 – Thực hành Giữa môn | **Đề tài:** Đề 08 – Trung tâm đào tạo Học Mở  
**Nhóm thực hiện:** Nhóm 5 (5 thành viên)

---

## 1. Bối cảnh Bài toán & Mục tiêu Hệ thống
- **Bài toán kinh doanh:** Ban Giám đốc Trung tâm Học Mở đẩy mạnh kênh Đối tác (`PARTNER`) để tăng doanh thu, trong khi Phòng Đào tạo yêu cầu kiểm chứng mức độ tham gia thực tế (`attendance_pct`) trước khi đầu tư mở rộng. Dữ liệu gồm `48,480` lượt đăng ký từ 2 nguồn và `71,824` lượt điểm danh (`events.csv`, quan hệ nhiều dòng trên một lượt đăng ký) lẫn trùng lặp, lỗi nhập liệu và chưa giải mã biến động Quý III – Quý IV năm 2025 trên 30 cơ sở.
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

### Bảng Đặc tả Công cụ, Đầu vào & Đầu ra của Kiến trúc 5 Tầng Hệ thống Tự chủ
| Thành phần | Đầu vào (Input) | Công cụ xử lý | Đầu ra (Output) |
|---|---|---|---|
| **Tầng 1 – Tiếp nhận & Kết nối** | 12 tập dữ liệu gốc trong `Du_lieu/De_08/` ở chế độ chỉ đọc (kiểm tra SHA-256) | `csv` (`utf-8-sig`), `hashlib`, `PapaParse` | Dữ liệu thô gắn dấu vết nguồn (`source_file`, `source_row`) để đối soát |
| **Tầng 2 – Lập kế hoạch & Điều phối** | Trạng thái 4 chốt kiểm tra chất lượng, cấu hình ngưỡng lỗi cách ly `5%` | `run_pipeline.py` (Python), React State Machine (`page.tsx`) | Điều khiển tuần tự quy trình và kích hoạt chốt kiểm tra giữa các chặng (`GO` / `STOP` / `HITL`) |
| **Tầng 3 – 4 Kỹ năng chuyên biệt** | Dữ liệu đã qua kiểm định khế ước cột, bảng danh mục, `events.csv`, `targets.csv`, `context.csv` | `data_prep` → `eda_analysis` → `kpi_engine` → `diagnostic` | Chuỗi xử lý khép kín: Làm sạch → Khám phá → Tính KPI → Chẩn đoán đa chiều |
| **Tầng 4 – Sandbox số học cô lập** | Các trường số lượng, đơn giá, chiết khấu, chi phí trực tiếp, chỉ tiêu | `decimal.Decimal` / `decimal.js` (`ROUND_HALF_UP`), `scipy.stats`, `matplotlib`, `Recharts` | Phép tính tài chính và thống kê chuẩn xác đến từng đồng VNĐ, không để AI tự ước lượng |
| **Tầng 5 – Kiểm soát & Phê duyệt** | Toàn bộ tệp trong `outputs/` và phiên tương tác trên trình duyệt | Cổng phê duyệt con người (HITL), `run_all_tests.py`, `verify_kpi_independent.py`, Vercel | Bảng điều khiển Web Agent trực tuyến 5 Tab, hồ sơ 8/8 test PASS, Báo cáo & Slide 17 trang |

### Ba Cơ chế Kiểm soát An toàn Bắt buộc
1. **Cơ chế 01 – Chỉ đọc dữ liệu gốc (*Read-only Data Guard*):** Bảo vệ nguyên vẹn 12 tập dữ liệu nguồn trong `Du_lieu/De_08/`, tuyệt đối không ghi đè hay tự điền bù giá trị gốc.
2. **Cơ chế 02 – Bắt buộc gọi công cụ tính toán (*Deterministic Tool Enforcement*):** Mọi chỉ số tài chính và kiểm định thống kê chạy trong Sandbox cô lập, cấm AI tự ước lượng số liệu.
3. **Cơ chế 03 – Cổng phê duyệt con người (*Human-in-the-loop Gate*):** Tự động dừng luồng xử lý khi dữ liệu vượt ngưỡng rủi ro (`> 5%`) để chuyên viên thẩm định trước khi chạy tiếp.

---

## 3. Quy chế 4 Chốt Kiểm tra Chất lượng: Khi nào Agent Đi tiếp (GO) vs Dừng lại (STOP / HITL)

| Chốt kiểm tra | Vị trí chặn | Điều kiện Agent tự động đi tiếp (GO) | Điều kiện BẮT BUỘC DỪNG để con người kiểm tra (STOP / HITL) | Hành vi bảo vệ dữ liệu khi DỪNG |
|---|---|---|---|---|
| **Chốt 1 – Kiểm tra đầu vào** (*Input & Schema Check*) | Trước khi chạy `Skill 1` | - Cả `source_A.csv` và `source_B.csv` (sau ánh xạ `schema_mapping.json`) có đủ **12 trường bắt buộc**.<br>- Khóa danh mục `units` (30), `items` (120), `parties` (6,000), `events` (71,824) duy nhất 100%. | - Thiếu bất kỳ cột bắt buộc nào (`MissingRequiredColumnsError` – mã `[SCHEMA_ERROR]`).<br>- Bảng danh mục bị trùng hoặc rỗng khóa chính. | Tự ngắt an toàn ngay lập tức trước khi mở tệp ghi; **giữ nguyên 100% kết quả hợp lệ trước đó** (Test 8). |
| **Chốt 2 – Ngưỡng lỗi & phê duyệt con người** (*Human-in-the-loop Gate*) | Ngay sau `Skill 1`, trước `Skill 2–4` | - Phương trình `raw_rows == clean_rows + quarantine_rows + duplicate_rows` khớp tuyệt đối.<br>- `0` mã `record_id` xung đột nội dung.<br>- Tỷ lệ lỗi cách ly `<= 5.00%` (hoặc đã được chuyên viên phê duyệt). | - **DỪNG CỨNG (Hard Stop):** Phát hiện `record_id` trùng mã nhưng khác nội dung (cách ly toàn bộ nhóm mã xung đột).<br>- **TẠM DỪNG CHỜ DUYỆT (HITL):** Tỷ lệ lỗi vượt trần `5.00%` (thực tế Đề 08 là **`5.94%`** = `2,880 / 48,480` dòng). | Tạm dừng luồng xử lý, hiển thị cảnh báo **STOP – CHỜ CON NGƯỜI PHÊ DUYỆT** kèm phân rã 6 nhóm lỗi (`480` dòng/nhóm) để chuyên viên thẩm định trước khi chạy tiếp. |
| **Chốt 3 – Đối soát tổng kiểm tra** (*Reconciliation Check*) | Trong `Skill 1` (nối `events`) & `Skill 3` (nối `targets`) | - Số giao dịch giữ nguyên `45,120`, tổng doanh thu giữ nguyên `465,720,850,973` VNĐ.<br>- Tổng chỉ tiêu kế hoạch trước – sau ghép nối khớp 100% (`482,961,788,443` VNĐ), không nhân bản số liệu. | - Số dòng giao dịch tăng sau khi ghép nối danh mục/`events.csv`.<br>- Tổng chỉ tiêu tháng bị nhân bản theo số dòng giao dịch.<br>- Bản ghi cách ly bị kéo ngược lại bảng sạch. | Ném ngoại lệ kiểm soát, hủy phiên xuất hiện tại để rà soát bước tiền tổng hợp (`pre-aggregation`). |
| **Chốt 4 – Hợp lý & nghiệm thu độc lập** (*Sanity & Independent Check*) | Sau `Skill 4` & trong `Task 5` | - Phân rã 5 chiều khớp hoàn toàn biến động toàn hệ thống (`+2,316,746,530` VNĐ).<br>- Kiểm chứng độc lập không lệch 1 đồng nào (`0.00` VNĐ) và đạt `8/8` kịch bản kiểm thử (nạp lặp 2 lần không cộng dồn; thiếu cột tự ngắt an toàn & giữ nguyên kết quả cũ). | - Tổng đóng góp thành phần lệch khỏi biến động tổng Q4–Q3.<br>- Sai số KPI độc lập `!= 0.00` hoặc vi phạm giới hạn diễn giải. | Chặn xuất báo cáo cuối cùng (`exit code 1`), đánh dấu bài test `FAIL` trong `test_report.md`. |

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

## 5. Bảng Phân công Nhiệm vụ Thực tế của 5 Thành viên Nhóm 5 & Cơ chế Tích hợp

| STT | Thành viên | Mảng công việc phụ trách | Chi tiết hạng mục bàn giao & Nội dung giải trình khi bảo vệ | Mức độ hoàn thành |
|---:|---|---|---|:---:|
| 1 | **Nguyễn Thu Hương** *(Trưởng nhóm)* | **Thiết lập Skill, Xây dựng Web** | - Thiết lập toàn bộ 4 Skills tất định (`data_prep`, `eda_analysis`, `kpi_engine`, `diagnostic`), bộ kiểm thử 8 kịch bản (`run_all_tests.py`, `verify_kpi_independent.py`).<br>- Xây dựng ứng dụng `web-agent/` (Next.js + `decimal.js`), điều phối cổng HITL tại Chốt 2 & triển khai lên Vercel.<br>- Giải trình kiến trúc kỹ thuật, mã nguồn 4 Skills, cơ chế HITL & kiểm thử trực tuyến. | **100%** |
| 2 | **La Thị Ngọc Anh** | **Thiết kế Slide** | - Thiết kế bộ Slide thuyết trình chính thức 17 trang (`DA301_De_08_Nhom_5_Slide_Thuyet_Trinh.pptx`/`.pdf`).<br>- Trực quan hóa sơ đồ kiến trúc 5 tầng, 3 cơ chế kiểm soát an toàn, 4 chốt chất lượng, biểu đồ phân tích & khung F-C-A-I.<br>- Giải trình bối cảnh bài toán quản trị, luồng trình bày trực quan & tổng quan hệ thống. | **100%** |
| 3 | **Nguyễn Phương Linh** | **Soạn báo cáo** | - Biên soạn Lời mở đầu, Phần 1 (Tổng quan bài toán kinh doanh, kiến trúc 5 tầng, 3 cơ chế kiểm soát an toàn, 4 chốt kiểm tra, đặc tả 4 Skills) & Phần 2 (Khảo sát, chuẩn hóa, khử trùng, cách ly, ghép nối dữ liệu).<br>- Giải trình phương trình đối soát `48,480 = 45,120 + 2,880 + 480`, 6 nhóm lý do cách ly, tiền tổng hợp `events.csv` (`11,412` dòng `NA`) & Test 1–3, Test 5. | **100%** |
| 4 | **Đào Thị Ánh Tuyết** | **Soạn báo cáo** | - Biên soạn Phần 3 (Thống kê mô tả `COMPLETED` với `ddof=1`, phân tích 4 biểu đồ 300 DPI, kiểm định tương quan Spearman `rho = 0.006832, p = 0.173 > 0.05`, xét ngoại lai hợp lệ) & Phần 4 (Hệ thống 6 KPI năm 2025, phân rã 5 chiều Q3–Q4, kiểm định 2 giả thuyết).<br>- Giải trình ý nghĩa `mean` vs `median`, `std` (`CV = 142.78%`), `Spearman rho = 0.006832`, 6 KPI, nghịch lý Q3–Q4 & Test 4, Test 6. | **100%** |
| 5 | **Vũ Anh Thư** | **Soạn báo cáo** | - Biên soạn Phần 5 (Hồ sơ bằng chứng 8 kịch bản kiểm thử, thực nghiệm nạp lặp `replay_batch.csv` 2 lần, 3 Insight F-C-A-I, 2 Hành động quản trị) & Kết luận.<br>- Giải trình đối soát độc lập `0.00` VNĐ, tính lũy đẳng Replay (`46,120` dòng, kỳ `2026-01 = NA`), Test 7–8 & 2 Hành động đề xuất. | **100%** |

### Cơ chế Tích hợp thành Một Agent Hoạt động Thống nhất
1. **Hợp đồng Giao diện Dữ liệu (Data Contract):** Cả 5 thành viên thống nhất cấu trúc 30 trường của `clean.csv` và quy tắc số học duy nhất `ROUND_HALF_UP` đến đồng VNĐ nguyên trên từng giao dịch `COMPLETED`.
2. **Tích hợp Hai Môi trường Đồng bộ:**
   - **Tầng CLI / Backend Kiểm chứng (`run_pipeline.py`):** Gọi tuần tự `Skill 1 → Skill 2 → Skill 3 → Skill 4` và kiểm tra tự động qua `tests/run_all_tests.py` + `tests/verify_kpi_independent.py`.
   - **Tầng Trực tuyến Vercel (`web-agent/`):** Chuyển đổi nguyên bản 1–1 toàn bộ 4 Skills sang TypeScript (`PapaParse` + `decimal.js`), được kiểm chứng tự động bằng `npm run verify` (`68` chỉ số khớp `outputs/*.json` với sai số tuyệt đối `0.00` VNĐ), cho phép giảng viên tương tác trực tiếp qua URL mà không phụ thuộc máy cục bộ.
