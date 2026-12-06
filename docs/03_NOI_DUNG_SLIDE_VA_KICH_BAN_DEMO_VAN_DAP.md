# BỘ NỘI DUNG 12 SLIDE THUYẾT TRÌNH, KỊCH BẢN DEMO VERCEL & CẨM NANG VẤN ĐÁP CÁ NHÂN
**Đề tài:** DA301 – Đề 08: Chẩn đoán doanh thu khóa học và tương tác học viên (Trung tâm Học Mở)  
**Nhóm 5:** Nguyễn Thu Hương *(Trưởng nhóm)* • La Thị Ngọc Anh • Nguyễn Phương Linh • Đào Thị Ánh Tuyết • Vũ Anh Thư

---

## PHẦN A: NỘI DUNG CHI TIẾT 12 SLIDE THUYẾT TRÌNH (SẴN SÀNG ĐƯA VÀO CANVA / POWERPOINT)

### Slide 1 – Trang bìa & Thông tin Nhóm 5 *(Người trình bày: Nguyễn Thu Hương)*
- **Tiêu đề lớn:** DATA ANALYTICS AGENT TẤT ĐỊNH – CHẨN ĐOÁN DOANH THU & TƯƠNG TÁC HỌC VIÊN (ĐỀ 08)
- **Phụ đề:** Giải bài toán mở rộng kênh Đối tác (`PARTNER`) và biến động Quý III – Quý IV/2025 cho Trung tâm Đào tạo Học Mở
- **Thành viên Nhóm 5 & Phân vai:**
  1. **Nguyễn Thu Hương (Trưởng nhóm):** Kiến trúc 5 tầng, Điều phối Chốt kiểm tra HITL & Tổng hợp F-C-A-I
  2. **La Thị Ngọc Anh:** Kỹ thuật Dữ liệu – Skill 1 (`data_prep`) & Đối soát chất lượng
  3. **Nguyễn Phương Linh:** Phân tích Khám phá – Skill 2 (`eda_analysis`), Tương quan & Trực quan hóa
  4. **Đào Thị Ánh Tuyết:** Động cơ KPI & Chẩn đoán 5 chiều – Skill 3 (`kpi_engine`) & Skill 4 (`diagnostic`)
  5. **Vũ Anh Thư:** Kiểm thử Độc lập 8 Test Cases, Replay Idempotent & Triển khai Web Agent Vercel

### Slide 2 – Bối cảnh Quản trị & Câu hỏi Trọng tâm *(Người trình bày: Nguyễn Thu Hương)*
- **Mâu thuẫn ra quyết định tại Học Mở:**
  - *Giám đốc Trung tâm:* Muốn đẩy mạnh mở rộng tuyển sinh qua kênh đối tác (`PARTNER`).
  - *Trưởng phòng Đào tạo:* Yêu cầu kiểm tra mức độ tham gia học (`attendance_pct`) trước khi mở rộng.
- **Thách thức dữ liệu:** `48,480` giao dịch thô từ 2 nguồn khác tên cột (`source_A`, `source_B`), nhiều lỗi bẩn, `events.csv` (`71,824` dòng) quan hệ nhiều–một dễ gây nhân bản doanh thu nếu nối sai.
- **Mục tiêu cốt lõi:** Xây dựng Agent **100% Tất định** (`Decimal ROUND_HALF_UP`, không dùng LLM cộng số) trả lời chính xác đơn vị, kênh, nhóm khóa nào tạo nên biến động Q3–Q4.

### Slide 3 – Kiến trúc 5 Tầng DA301 & 4 Chốt Kiểm tra HITL *(Người trình bày: Nguyễn Thu Hương)*
- **Hình minh họa:** Chèn sơ đồ kiến trúc 5 tầng (hoặc ảnh chụp Header + Thanh 4 Skills & 4 Chốt kiểm tra trên Web Agent).
- **Nội dung chính:**
  - **5 Tầng:** (1) Tiếp nhận Read-Only → (2) Điều phối Orchestrator → (3) 4 Skills chuyên biệt → (4) Sandbox tính toán chính xác → (5) Kiểm soát & HITL.
  - **Quy tắc GO / STOP rõ ràng:**
    - *Chốt 1:* Thiếu cột bắt buộc → **STOP (`[SCHEMA_ERROR]`)**, giữ nguyên kết quả cũ.
    - *Chốt 2:* Trùng khóa khác nội dung → **STOP cứng**; Tỷ lệ cách ly `5.94% > ngưỡng 5%` → **TẠM DỪNG chờ con người phê duyệt (Human-in-the-loop)**.
    - *Chốt 3 & 4:* Kiểm tra không nhân dòng/chỉ tiêu & sai số KPI độc lập = `0.00` VNĐ.

### Slide 4 – Skill 1: Làm sạch, Khử trùng, Cách ly & Toàn vẹn Nối bảng *(Người trình bày: La Thị Ngọc Anh)*
- **Phương trình đối soát tuyệt đối:**
  - **`48,480` dòng gốc = `45,120` dòng sạch (`93.07%`) + `2,880` dòng cách ly (`5.94%`) + `480` dòng trùng (`0.99%`)**
- **6 nhóm lỗi cách ly (`480` dòng/nhóm – mỗi dòng đếm 1 lần, cấm bù `standard_price`):**
  - Sai khóa ngoại `course_id` (`UNKNOWN`), Thiếu `campus_id`, Ngày sai lịch (`2025-02-30`), Giá `not_available`, Số lượng `<= 0`, Giảm giá `> 1` (`1.2`).
- **Nối bảng an toàn:** Tiền tổng hợp `events.csv` theo `record_id` trước khi nối → giữ nguyên `45,120` dòng & `465.72 tỷ VNĐ`; `11,412` dòng không sự kiện nhận `NA` (`""`, không gán `0`); chặn `2,189` dòng cách ly có sự kiện.

### Slide 5 – Skill 2: Phân phối Doanh thu Giao dịch COMPLETED & Ngoại lai Hợp lệ *(Người trình bày: Nguyễn Phương Linh)*
- **Hình minh họa:** Chèn biểu đồ `outputs/charts/01_revenue_distribution.png`.
- **Thống kê trọng tâm (`n = 39,754` COMPLETED, `ddof = 1`):**
  - `Mean = 11.72 triệu VNĐ` > `Median = 10.09 triệu VNĐ` (chênh `+1.62 triệu VNĐ`).
  - `Std = 16.73 triệu VNĐ` (`CV = 142.78%`), `IQR = 9.60 triệu VNĐ` (`P25 = 5.57 tr` – `P75 = 15.17 tr`), `Skewness = 23.2880`.
- **Giải thích nghiệp vụ:** Trung tâm có hai tệp khách hàng song song — học viên lẻ (`1–5` suất) và **`248` hợp đồng đăng ký theo đoàn hợp lệ** (đỉnh `D08-047932`: `210` suất Ngoại ngữ, `721.51 triệu VNĐ`; `D08-007294`: `150` suất Thiết kế, `681.72 triệu VNĐ`) được gắn cờ IQR và giữ nguyên.

### Slide 6 – Xu hướng 12 Tháng & Quan hệ Giảm giá – Tham gia Học tập *(Người trình bày: Nguyễn Phương Linh)*
- **Hình minh họa:** Ghép đôi `02_monthly_revenue_trend.png` và `04_discount_vs_attendance.png`.
- **Điểm nhấn phân tích:**
  - Cả 12 tháng đạt `94.3% – 97.6%` chỉ tiêu; Quý IV (`119.61 tỷ`) tăng nhẹ so với Quý III (`117.29 tỷ`).
  - **Tương quan `discount_rate` vs `attendance_pct` (`n = 39,754`):** Chọn **Spearman `rho = 0.006832` (`p = 0.1731`)** vì `discount_rate` phân bố rời rạc 12 bậc lệch phải (`skew = 1.0317`).
  - **Kết luận:** Giảm giá học phí sâu (`> 20%` ở kênh `PARTNER`) **không làm tăng mức độ chuyên cần** (`~62.2% – 63.1%` ở mọi bậc).

### Slide 7 – Skill 3: Hệ thống 6 KPI Năm 2025 *(Người trình bày: Đào Thị Ánh Tuyết)*
- **Hình minh họa:** 6 thẻ KPI nổi bật + `03_channel_category_comparison.png`.
- **Bảng số liệu chuẩn xác:**
  1. **Tổng doanh thu `SUM(r)`:** `465,720,850,973` VNĐ
  2. **Tổng lợi nhuận gộp `SUM(g)`:** `205,306,047,493` VNĐ
  3. **Biên lợi nhuận gộp `SUM(g)/SUM(r)`:** `44.08%` (`0.440835`)
  4. **Giá trị giao dịch hoàn tất TB (AOV):** `11,715,068.95` VNĐ
  5. **Tỷ lệ hoàn thành chỉ tiêu:** `96.43%` (gộp `360` ô `(month, campus_id)` trước khi nối `targets.csv` = `482.96 tỷ VNĐ`)
  6. **KPI riêng – Tỷ lệ tham gia TB (`COMPLETED`):** `62.57%`

### Slide 8 – Skill 4: Phân rã 5 Chiều Biến động Q3 → Q4 & Nghịch lý Lợi nhuận *(Người trình bày: Đào Thị Ánh Tuyết)*
- **Nghịch lý Q3 → Q4 (cùng 30 cơ sở):** Doanh thu tăng **`+2,316,746,530` VNĐ (`+1.98%`)** nhưng Lợi nhuận gộp sụt **`-4,362,532,590` VNĐ (`-8.23%`)**!
- **Phân rã 5 chiều độc lập (cả 5 chiều đều khớp `SUM(delta) = +2,316,746,530` VNĐ):**
  - **Kênh (`channel`):** `DIRECT` `+5.84 tỷ` (`+14.96%`), `WEBSITE` `+5.40 tỷ` (`+14.40%`), **`PARTNER` `-8.93 tỷ` (`-21.93%` – chiết khấu vọt từ `6.79%` lên `22.81%`!)**.
  - **Nhóm khóa (`category`):** **`LANGUAGE` `+8.10 tỷ` (`+27.57%`)** gánh toàn bộ mức giảm của `OFFICE` `-3.12 tỷ`, `DESIGN` `-1.90 tỷ`, `BUSINESS` `-0.76 tỷ`.
  - **Vùng / Phân khúc / Cơ sở:** `NAM` (`+2.97 tỷ`) vs `TRUNG` (`-1.20 tỷ`); `REGULAR` (`+1.71 tỷ`) vs `NEW` (`-0.70 tỷ`); `U014` (`+1.23 tỷ`) vs `U024` (`-0.86 tỷ`).

### Slide 9 – Kiểm soát Cơ cấu Nhóm Khóa & Giới hạn Diễn giải *(Người trình bày: Đào Thị Ánh Tuyết)*
- **So sánh `attendance_pct` giữa 3 kênh sau chuẩn hóa cơ cấu `category`:**
  - `DIRECT: 62.78%` • `WEBSITE: 62.52%` • `PARTNER: 62.43%` (`Kruskal-Wallis p = 0.4018` → không khác biệt có ý nghĩa thống kê).
- **Kết luận 2 Giả thuyết:** Cả **H1** và **H2** đều **`PARTIALLY_SUPPORTED`** (xác nhận tác động mạnh lên doanh thu/biên lợi nhuận, bác bỏ giả định tạo khác biệt chuyên cần).
- **Hộp cảnh báo Đạo đức & Giới hạn Dữ liệu:** *Không kết luận chất lượng giảng dạy hay kết quả học tập vì không có điểm đánh giá (`event_score` 1–5 chỉ là nhật ký tương tác).*

### Slide 10 – Task 5: Hồ sơ 8 Test Cases, Đối soát Độc lập & Replay Idempotent *(Người trình bày: Vũ Anh Thư)*
- **Bảng tóm tắt 8/8 PASS:** Chuẩn hóa • Khử trùng & Xung đột • Cách ly • Ngoại lai IQR • Toàn vẹn nối bảng • Công thức KPI (`10.5→11`) & Chia `0` • Replay 2 lần • Thiếu cột bắt buộc.
- **3 Bằng chứng Vàng về Độ tin cậy:**
  1. `verify_kpi_independent.py` (thuần stdlib, 0 import `skills/`): khớp **6/6 KPI sai số `0.00` VNĐ**.
  2. `verify_vs_python.ts`: khớp **68/68 chỉ số** giữa Web Agent và Python, sai số **`0.00` VNĐ**.
  3. Nạp `replay_batch.csv` Lần 1 & Lần 2: giữ đúng **`46,120` dòng sạch**, tổng thu **`476,037,987,009` VNĐ**, tháng `2026-01` trả về `revenue_target = NA` (không gán `0`).

### Slide 11 – Demo Sản phẩm Web Agent Trực tuyến trên Vercel *(Người trình bày: Vũ Anh Thư)*
- **Ảnh chụp giao diện Web Agent trên Vercel** + QR Code / Link trực tiếp.
- **Điểm mạnh kiến trúc Web:**
  - Chế độ 1 (1-Click Đề 08) dừng thực tế tại **Chốt 2 HITL (`5.94% > 5%`)** chờ người duyệt.
  - Chế độ 2 cho phép giảng viên **upload CSV mới bất kỳ**, bấm test trực tiếp **Replay Lần 1/Lần 2** và **File thiếu cột `[SCHEMA_ERROR]`** ngay trên trình duyệt, tải trực tiếp `clean.csv`, `quarantine.csv`, `duplicates.csv`, `run_log.json`, báo cáo `.md`.

### Slide 12 – 3 Insight (F-C-A-I) & 2 Hành động Khuyến nghị cho Ban Giám đốc *(Người trình bày: Nguyễn Thu Hương)*
- **3 Insight (High Confidence):**
  1. Chiết khấu sâu Q4 kênh `PARTNER` (`22.81%`) làm mất `-8.18 tỷ` lợi nhuận gộp kênh này.
  2. Giảm giá đầu vào không làm tăng chuyên cần (`rho = 0.0068`).
  3. `LANGUAGE` (`+8.10 tỷ`) và hợp đồng đoàn thể dẫn dắt tăng trưởng, bù đắp `OFFICE` (`-3.12 tỷ`).
- **2 Hành động cụ thể:**
  - **Hành động 1 (Tư vấn tuyển sinh):** Khóa trần chiết khấu `PARTNER <= 15%` gắn với hoàn tất khóa học; dồn nguồn lực `DIRECT`/`WEBSITE` đẩy gói B2B `LANGUAGE` & nâng cấp `OFFICE` *(KPI: Biên LN PARTNER >= 44.5%, Đạt chỉ tiêu >= 100%)*.
  - **Hành động 2 (Hỗ trợ học viên):** Cảnh báo học vụ sớm trong 48h khi `attendance_pct < 50%` & thưởng hoàn phí chuyên cần khi `>= 80%` *(KPI: Tham gia TB >= 68%, RETURNED <= 3.5%; Giới hạn: chưa có điểm thi đầu ra)*.

---

## PHẦN B: KỊCH BẢN DEMO TRỰC TIẾP TRÊN URL VERCEL (6 PHÚT ẤN TƯỢNG TUYỆT ĐỐI)

1. **Phút 0:00 – 1:00 (Thu Hương mở URL Vercel):** Chỉ vào 5 thẻ Kiến trúc 5 Tầng DA301 trên Header, giữ công tắc *"Tự động duyệt qua Chốt 2"* ở trạng thái **TẮT**, bấm nút **"Kích hoạt Agent phân tích"**.
2. **Phút 1:00 – 2:15 (Ngọc Anh giải thích Chốt 2 HITL & Tab 1):** Chỉ vào hộp cảnh báo vàng **CHỐT 2: STOP – CHỜ CON NGƯỜI PHÊ DUYỆT (`5.94% > 5.00%`)** và 6 ô lỗi `480` dòng/nhóm. Kéo xuống **Tab 1** bấm lọc thử mã `INVALID_UNIT_PRICE_NUMBER` cho giảng viên thấy `D08-000003` (`not_available`) bị cách ly kèm `source_file = source_A.csv, source_row = 2` chứ không bù giá chuẩn, rồi bấm tải thử `quarantine.csv`. Sau đó bấm nút xanh **"Phê duyệt & Tiếp tục chạy Skill 2–4"**.
3. **Phút 2:15 – 3:30 (Phương Linh & Ánh Tuyết lướt Tab 2 & Tab 3):**
   - Mở **Tab 2**: chỉ vào `Spearman rho = 0.006832`, 4 biểu đồ tương tác và dòng #1 bảng Top 10 ngoại lai (`D08-047932`: `210` suất, `721,505,400` VNĐ).
   - Mở **Tab 3**: chỉ vào 6 thẻ KPI (`465,720,850,973` VNĐ), bảng Q3 vs Q4 (`+2.32 tỷ` DT vs `-4.36 tỷ` LN gộp), bấm chuyển bộ lọc giữa `Theo Kênh`, `Theo Nhóm khóa`, `Theo Cơ sở` chỉ vào dòng chân bảng màu xanh **TỔNG ĐỐI SOÁT Khớp 100%**, và chỉ vào hộp vàng **Giới hạn diễn giải** dưới bảng chéo.
4. **Phút 3:30 – 5:00 (Anh Thư trình diễn Tab 4 – Kiểm thử sống):**
   - Bấm **"Nạp thử replay_batch.csv (Lần 1)"** → chỉ cho giảng viên thấy dòng sạch tăng lên `46,120`, doanh thu `476,037,987,009` VNĐ, `Target 2026-01 = NA`.
   - Bấm tiếp **"Nạp thử replay_batch.csv (Lần 2)"** → chỉ vào `+0` dòng mới, `+1,050` vào `duplicates`, tổng dòng vẫn `46,120` và doanh thu giữ nguyên `476,037,987,009` VNĐ!
   - Bấm **"Thử file thiếu cột bắt buộc"** → hộp đỏ `[SCHEMA_ERROR]` báo thiếu `['discount_rate', 'attendance_pct']` trong khi toàn bộ kết quả `45,120` dòng của hệ thống vẫn nguyên vẹn!
5. **Phút 5:00 – 6:00 (Thu Hương chốt Tab 5):** Mở **Tab 5**, chỉ vào 3 thẻ Insight gắn nhãn `✓ High Confidence`, 2 Khuyến nghị Hành động và bấm **"Tải Báo cáo Phân tích (.md)"** kết thúc phần demo.

---

## PHẦN C: CẨM NANG VẤN ĐÁP CÁ NHÂN CHO TỪNG THÀNH VIÊN (MỖI NGƯỜI NẮM CHẮC PHẦN MÌNH)

### 1. Nguyễn Thu Hương *(Trưởng nhóm – Kiến trúc, Điều phối & Báo cáo Chiến lược)*
- **Tóm tắt 45 giây khi giảng viên hỏi "Em làm phần nào?":**
  > *"Em phụ trách thiết kế kiến trúc 5 tầng DA301, cơ chế điều phối 4 Chốt kiểm tra trên `run_pipeline.py` và `web-agent`, trực tiếp kiểm soát Test 8 (bảo vệ hệ thống khi thiếu cột bắt buộc & giữ nguyên dữ liệu gốc Read-Only) và tổng hợp 3 Insight F-C-A-I cùng 2 hành động tư vấn cho Ban Giám đốc."*
- **Câu hỏi xoáy 1:** *Vì sao nhóm đặt ngưỡng dừng Chốt 2 ở mức 5% và khi dừng thì con người kiểm tra cái gì trước khi bấm duyệt?*
  - **Trả lời:** Trong vận hành dữ liệu thực tế, tỷ lệ lỗi thông thường chỉ quanh 1–3%; khi vọt quá 5% (bộ Đề 08 là `5.94%` = `2,880 / 48,480` dòng), có nguy cơ lỗi hệ thống xuất file hoặc đổi mã danh mục hàng loạt. Agent tạm dừng để con người kiểm tra bảng phân rã lý do ở Tab 1: xác nhận đây là 6 nhóm lỗi dữ liệu bẩn độc lập (`480` dòng/nhóm), không phải lỗi ánh xạ cột sai của Agent, khi đó mới bấm phê duyệt tính KPI.
- **Câu hỏi xoáy 2:** *Làm sao đảm bảo khi file mới bị thiếu cột bắt buộc, kết quả hợp lệ cũ trong `outputs/` không bị mất?*
  - **Trả lời:** Hàm `read_and_map_source_file` kiểm tra đủ 12 cột bắt buộc ở Mục 2 `DATA_DICTIONARY.md` ngay trên bộ nhớ trước khi mở bất kỳ tệp ghi nào, đồng thời `run_data_prep` ghi qua thư mục tạm (`tempfile.TemporaryDirectory`) rồi mới thay thế nguyên tử (`atomic replace`). Ở Test 8, mã băm SHA-256 của cả 5 tệp kết quả trước và sau khi nạp file lỗi trùng khớp 100%.

---

### 2. La Thị Ngọc Anh *(Phụ trách Skill 1 `data_prep` – Làm sạch, Khử trùng, Cách ly & Nối bảng)*
- **Tóm tắt 45 giây:**
  > *"Em phụ trách Skill 1 (`skills/data_prep.py` và `src/lib/dataPrep.ts`): ánh xạ `source_B.csv`, chuẩn hóa mã/số/ngày, khử `480` bản trùng, cách ly `2,880` dòng lỗi, gắn cờ IQR, tiền tổng hợp `events.csv` trước khi nối ra `45,120` dòng sạch, và phụ trách các Test 1, 2, 3, 5."*
- **Câu hỏi xoáy 1:** *Tại dòng `D08-000003`, `unit_price = not_available` nhưng `course_id = P022` có `standard_price` trong `items.csv`. Sao em không lấy `standard_price` điền vào để cứu dòng dữ liệu đó?*
  - **Trả lời:** Mục 3 và Mục 4 `DATA_DICTIONARY.md` quy định rõ `standard_price` chỉ là giá tham chiếu, **cấm dùng thay giá giao dịch bị khuyết** vì mỗi cơ sở và thời điểm có chính sách giá bán thực tế khác nhau. Tự điền sẽ làm giả mạo doanh thu, nên bắt buộc cách ly vào `quarantine.csv` với lý do `INVALID_UNIT_PRICE_NUMBER`.
- **Câu hỏi xoáy 2:** *Nếu một dòng vừa sai ngày `2025-02-30`, vừa có `discount_rate = 1.5`, phương trình đối soát có bị lệch không? Và khi nối `events.csv`, giao dịch không có sự kiện xử lý thế nào?*
  - **Trả lời:** Không lệch ạ. Mọi mã lỗi của dòng đó được gom vào chuỗi `reason` cách nhau bởi dấu `"; "` nhưng bản ghi chỉ đẩy vào `quarantine.csv` đúng 1 lần (đã chứng minh ở Test 3 với dòng `11` lỗi). Khi nối `events.csv`, em gộp `71,824` dòng theo `record_id` trước khi `LEFT JOIN`; `11,412` dòng sạch không có sự kiện nhận `event_count = 0` và `event_score_mean = ""` (`NA`), tuyệt đối không gán `0`.

---

### 3. Nguyễn Phương Linh *(Phụ trách Skill 2 `eda_analysis` – Thống kê EDA, Tương quan, Ngoại lai & 4 Biểu đồ)*
- **Tóm tắt 45 giây:**
  > *"Em phụ trách Skill 2 (`skills/eda_analysis.py` và Tab 2): tính thống kê mô tả doanh thu giao dịch `COMPLETED` (`n = 39,754`, `ddof = 1`), phân tích tương quan Pearson/Spearman giữa giảm giá và chuyên cần, rà soát Top 10 ngoại lai hợp lệ, thiết kế 4 biểu đồ và kiểm chứng Test 4."*
- **Câu hỏi xoáy 1:** *Giải thích ngắn gọn bằng con số của bài: tại sao `mean` là `11.72 triệu` còn `median` chỉ `10.09 triệu`, và sao không xóa dòng `721.5 triệu` đi cho phân phối đẹp hơn?*
  - **Trả lời:** Vì dữ liệu có `248` đơn hàng lớn vượt ngưỡng trên IQR (`29.57 triệu`), tiêu biểu như `D08-047932` đăng ký đoàn `210` học viên thu `721.51 triệu VNĐ`, kéo đuôi phải rất dài (`skewness = 23.29`) làm `mean` cao hơn `median` `1.62 triệu VNĐ`. Em kiểm tra `D08-047932` có khóa ngoại cơ sở `U028`, khóa `P021`, số lượng nguyên dương hợp lệ nên đây là doanh thu đoàn thể thật — nếu xóa sẽ làm mất hàng chục tỷ đồng doanh thu thực của trung tâm.
- **Câu hỏi xoáy 2:** *Vì sao em chọn Spearman thay vì Pearson cho cặp `discount_rate` và `attendance_pct`?*
  - **Trả lời:** Vì `discount_rate` không tuân theo phân phối chuẩn (`normaltest p < 1e-16`, `skewness = 1.0317`) mà chỉ nhận 12 mức bậc thang rời rạc từ `0%` đến `31%`. Hệ số hạng Spearman (`rho = 0.006832, p = 0.1731`) bền vững hơn với biến bậc thang lệch phải; dù vậy cả hai hệ số đều xấp xỉ `0` và `p > 0.05`, khẳng định giảm giá không có tương quan với chuyên cần.

---

### 4. Đào Thị Ánh Tuyết *(Phụ trách Skill 3 `kpi_engine` & Skill 4 `diagnostic` – 6 KPI, Q3–Q4 & 2 Giả thuyết)*
- **Tóm tắt 45 giây:**
  > *"Em phụ trách Skill 3 và Skill 4: xây dựng động cơ 6 KPI bằng `Decimal(ROUND_HALF_UP)` chống nhân bản chỉ tiêu và an toàn chia 0 (Test 6), phân rã biến động doanh thu Q3–Q4 trên cả 5 chiều, lập bảng chéo kênh × nhóm khóa và kiểm định 2 giả thuyết H1, H2."*
- **Câu hỏi xoáy 1:** *Chuyện gì xảy ra nếu nối thẳng `clean.csv` với `targets.csv` theo `(month, campus_id)` rồi mới cộng `revenue_target`? Em xử lý thế nào?*
  - **Trả lời:** Một cơ sở trong 1 tháng có trung bình hơn 125 giao dịch; nếu nối thẳng trước khi gộp thì chỉ tiêu tháng của cơ sở đó sẽ bị nhân lên 125 lần, làm tỷ lệ hoàn thành chỉ tiêu tụt sai còn dưới 1%! Vì vậy trong `kpi_engine.py`, em bắt buộc gộp giao dịch về đúng cấp khóa `(month, campus_id)` (`360` ô) trước khi nối `targets.csv`, và kiểm tra đối soát tổng chỉ tiêu trước/sau nối giữ nguyên đúng `482,961,788,443` VNĐ (`96.43%`).
- **Câu hỏi xoáy 2:** *Vì sao Quý IV doanh thu tăng `+2.32 tỷ VNĐ` nhưng lợi nhuận gộp lại giảm `-4.36 tỷ VNĐ`? Và kênh `PARTNER` có dạy kém hơn kênh `DIRECT` không?*
  - **Trả lời:** Do trong Q4 kênh `PARTNER` tăng vọt giảm giá bình quân từ `6.79%` lên `22.81%` trên giá bán trong khi giá vốn `unit_cost` mỗi suất học không giảm, khiến biên lợi nhuận gộp toàn trung tâm rơi từ `45.21%` xuống `40.69%`. Về chất lượng đào tạo, nhóm tuyệt đối **không kết luận** kênh nào dạy tốt hay kém hơn vì `attendance_pct` 3 kênh tương đương nhau (`~62.5%`, `p = 0.4018`) và bộ dữ liệu không có điểm thi đánh giá đầu ra.

---

### 5. Vũ Anh Thư *(Phụ trách Task 5 – Kiểm thử 8 Test, Đối soát Độc lập, Replay & Triển khai Vercel)*
- **Tóm tắt 45 giây:**
  > *"Em phụ trách Task 5: viết bộ kiểm thử 8 test bắt buộc (`run_all_tests.py`), trình đối soát KPI độc lập thuần thư viện chuẩn (`verify_kpi_independent.py`), kiểm chứng nạp lặp `replay_batch.csv` 2 lần (Test 7), đối soát chéo Node vs Python (`verify_vs_python.ts`), ghi `bugfix_log.md` và triển khai Web Agent lên Vercel."*
- **Câu hỏi xoáy 1:** *Làm sao giảng viên tin được file `verify_kpi_independent.py` là tính độc lập thật chứ không gọi lại hàm của `skills/`?*
  - **Trả lời:** Trong `verify_kpi_independent.py`, em chỉ dùng thư viện chuẩn của Python (`csv`, `decimal`, `json`, `datetime`, `re`, `pathlib`) đọc thẳng từ `source_A.csv`, `source_B.csv` gốc và tự tính lại toàn bộ 6 KPI. Thậm chí trong Test 6 của `run_all_tests.py`, em dùng cây cú pháp `ast.parse` quét mã nguồn `verify_kpi_independent.py` để chứng minh tự động `0` lệnh import nào từ `skills/`, và cả 6/6 KPI đều có `abs_error = 0.00`.
- **Câu hỏi xoáy 2:** *Giải thích kết quả khi nạp `replay_batch.csv` lần 1 và lần 2? Với 1,000 giao dịch tháng `01/2026` chưa có `targets.csv`, tỷ lệ hoàn thành chỉ tiêu ra bao nhiêu?*
  - **Trả lời:** `replay_batch.csv` có `1,050` dòng (`1,000` mã mới `D08-N*` tháng `01/2026` và `50` mã cũ năm `2025`, trong đó `D08-000006` khác định dạng ngày `2025-09-09` vs `09/09/2025`). Lần 1 nạp trên bản sao trạng thái: `50` mã cũ nhận diện tương đương sau chuẩn hóa nên vào `duplicates.csv`, `1,000` mã mới vào `clean.csv` nâng tổng lên `46,120` dòng, tổng doanh thu `476,037,987,009` VNĐ. Lần 2 nạp tiếp: cả `1,050` dòng đều vào `duplicates.csv`, giữ nguyên `46,120` khóa và `476,037,987,009` VNĐ (chứng minh Idempotent). Riêng kỳ `2026-01` chưa được giao chỉ tiêu nên trả về `revenue_target = NA` và `target_achievement_rate = NA` kèm giải thích, tuyệt đối không gán `0` hay coi là không đạt.
