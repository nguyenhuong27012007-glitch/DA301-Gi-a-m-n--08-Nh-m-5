# BÁO CÁO PHÂN TÍCH TẤT ĐỊNH & KIỂM ĐỊNH CHẨN ĐOÁN DOANH THU – TƯƠNG TÁC HỌC VIÊN
## ĐỀ 08: TRUNG TÂM ĐÀO TẠO HỌC MỞ (GIỮA MÔN DA301)

- **Nhóm thực hiện:** Nhóm 5 (`Nguyễn Thu Hương` – Trưởng nhóm, `La Thị Ngọc Anh`, `Nguyễn Phương Linh`, `Đào Thị Ánh Tuyết`, `Vũ Anh Thư`)
- **Phạm vi dữ liệu:** Toàn bộ lịch sử năm 2025 (`48,480` dòng giao dịch thô, `71,824` dòng nhật ký tương tác, `30` cơ sở, `120` khóa học, `6,000` học viên, `360` dòng chỉ tiêu & bối cảnh) + lô kiểm thử `replay_batch.csv` (`1,050` dòng).
- **Phương pháp tính toán:** 100% tất định bằng `Python (csv, decimal.Decimal ROUND_HALF_UP)` và `Next.js TypeScript (PapaParse, decimal.js ROUND_HALF_UP)` — sai số đối soát độc lập bằng **`0.00` VNĐ**.

---

## TÓM TẮT ĐIỀU HÀNH: TRẢ LỜI TRỰC DIỆN CÂU HỎI CỦA BAN GIÁM ĐỐC & PHÒNG ĐÀO TẠO

1. **Câu trả lời về mở rộng kênh Đối tác (`PARTNER`):**
   - **Khuyến nghị:** **KHÔNG mở rộng ồ ạt kênh `PARTNER` theo chính sách chiết khấu hiện tại.**
   - **Bằng chứng định lượng:** Cả năm 2025, kênh `PARTNER` có doanh thu thấp nhất trong 3 kênh (`148.84 tỷ VNĐ` so với `DIRECT` `161.11 tỷ` và `WEBSITE` `155.77 tỷ`), biên lợi nhuận gộp thấp nhất (`42.43%` so với `44.86%`) và tỷ lệ hủy/hoàn trả cao nhất (`13.54%` so với `DIRECT` `10.89%`). Đặc biệt trong Quý IV/2025, khi `PARTNER` đẩy mức giảm giá bình quân từ `6.79%` (Q3) vọt lên **`22.81%`** (Q4), doanh thu kênh `PARTNER` không những không tăng mà còn **sụt giảm `-8,928,048,437` VNĐ (`-21.93%`)**, làm bốc hơi **`-8,176,842,217` VNĐ** lợi nhuận gộp.
2. **Câu trả lời cho Trưởng phòng Đào tạo về mức độ tham gia học (`attendance_pct`):**
   - Trên `39,754` giao dịch hoàn tất (`COMPLETED`), tỷ lệ tham gia bình quân toàn trung tâm đạt **`62.57%`**. Giữa 3 kênh hầu như **không có sự khác biệt có ý nghĩa thống kê**: `DIRECT` đạt `62.78%`, `WEBSITE` đạt `62.52%`, `PARTNER` đạt `62.43%` (Kruskal-Wallis `p = 0.4018`; giữ nguyên sau khi chuẩn hóa cơ cấu nhóm khóa học). Việc giảm giá sâu ở kênh `PARTNER` **không làm tăng mức độ tham gia học tập** (`Spearman rho = 0.006832`, `p = 0.1731`).
3. **Động lực biến động Quý III → Quý IV/2025:**
   - Doanh thu toàn hệ thống tăng nhẹ **`+2,316,746,530` VNĐ (`+1.98%`)** (từ `117.29 tỷ` lên `119.61 tỷ`), nhưng lợi nhuận gộp giảm ngược chiều **`-4,362,532,590` VNĐ (`-8.23%`)**.
   - **Đơn vị đóng góp tăng chủ lực:** Kênh `DIRECT` (`+5.84 tỷ`), `WEBSITE` (`+5.40 tỷ`), nhóm khóa **`LANGUAGE` (`+8.10 tỷ`, `+27.57%`)**, vùng `NAM` (`+2.97 tỷ`), phân khúc `REGULAR` (`+1.71 tỷ`) và cơ sở dẫn đầu `U014` (`+1.23 tỷ`).
   - **Đơn vị kéo giảm chính:** Kênh **`PARTNER` (`-8.93 tỷ`)**, nhóm khóa **`OFFICE` (`-3.12 tỷ`, `-10.88%`)**, vùng `TRUNG` (`-1.20 tỷ`), phân khúc `NEW` (`-0.70 tỷ`) và cơ sở giảm sâu nhất `U024` (`-0.86 tỷ`).

---

## PHẦN 1 (TASK 2): KHẢO SÁT, CHUẨN HÓA, LÀM SẠCH & HỢP NHẤT DỮ LIỆU

### 1.1. Khảo sát dữ liệu thô & chuẩn hóa định dạng
Hai tệp giao dịch `source_A.csv` (`24,000` dòng) và `source_B.csv` (`24,480` dòng, đổi tên 12 cột từ tiền tố `src_*` theo `schema_mapping.json`) có tổng cộng **`48,480` dòng thô**. Qua khảo sát tự động toàn tập, hệ thống ghi nhận và xử lý chuẩn hóa:
- **Khoảng trắng & chữ hoa/thường:** Cắt khoảng trắng dư ở `480` trường mã (VD: `D08-000007` có `campus_id = " u002 "` → `"U002"`), chuyển chữ hoa `960` trường mã và trạng thái (VD: `D08-000008` có `status = "completed"` → `"COMPLETED"`).
- **Định dạng số có dấu phẩy hàng nghìn:** Gỡ dấu phẩy ở `480` giá trị số đặt trong ngoặc kép CSV trước khi chuyển sang `Decimal` (VD: `D08-000009` có `unit_price = "4,588,500"` → `4588500`).
- **Định dạng ngày nghiệp vụ:** Chỉ chấp nhận đúng `YYYY-MM-DD` hoặc `DD/MM/YYYY` hợp lệ trên lịch; chuẩn hóa `480` dòng dạng `DD/MM/YYYY` về chuẩn ISO `YYYY-MM-DD` (VD: `D08-000006` từ `09/09/2025` → `2025-09-09`).

### 1.2. Khử trùng, Cách ly & Đối soát bảo toàn dòng
1. **Khử bản ghi xuất lặp (`duplicates.csv`):** Sau chuẩn hóa, phát hiện đúng **`480` cặp mã `record_id` xuất lặp** có nội dung nghiệp vụ tương đương 100% (`0` nhóm xung đột nội dung trong lịch sử). Hệ thống giữ bản đầu tiên, xuất `480` bản dư sang `outputs/duplicates.csv` kèm đầy đủ `source_file`, `source_row`, `kept_source_file`, `kept_source_row`, `reason = DUPLICATE_EQUIVALENT_RECORD_ID`.
2. **Cách ly bản ghi vi phạm quy tắc (`quarantine.csv`):** Tuyệt đối **không tự điền mã, ngày hoặc lấy `standard_price` trong `items.csv` thay thế giá khuyết**. Phát hiện **`2,880` dòng lỗi** (`5.94%` tổng dòng đầu vào), chia đều vào 6 nhóm lỗi độc lập:

| Mã lý do cách ly (`reason`) | Số dòng | Ví dụ thực tế (`source_file`, `source_row`) | Quy tắc xử lý bắt buộc |
|---|---:|---|---|
| `INVALID_FK_COURSE_ID` | `480` | `D08-000001` (`source_A.csv`, dòng `1`, `course_id = UNKNOWN`) | Không thuộc 120 mã chuẩn của `items.csv` → cách ly |
| `NON_POSITIVE_QUANTITY` | `480` | `D08-000002` (`source_B.csv`, dòng `1`, `quantity = 0`) | `quantity <= 0` → cách ly, không diễn giải thành hàng trả |
| `INVALID_UNIT_PRICE_NUMBER` | `480` | `D08-000003` (`source_A.csv`, dòng `2`, `unit_price = not_available`) | Không chuyển kiểu số được → cách ly, cấm bù `standard_price` |
| `INVALID_RECORD_DATE` | `480` | `D08-000004` (`source_B.csv`, dòng `2`, `record_date = 2025-02-30`) | Ngày không tồn tại trên lịch Dương lịch → cách ly |
| `OUT_OF_RANGE_DISCOUNT_RATE` | `480` | `D08-000005` (`source_A.csv`, dòng `3`, `discount_rate = 1.2`) | Ngoài đoạn `[0, 1]` → cách ly |
| `MISSING_CAMPUS_ID` | `480` | `D08-000100` (`source_B.csv`, dòng `50`, `campus_id = ""`) | Khuyết khóa ngoại cơ sở bắt buộc → cách ly |

3. **Phương trình đối soát tổng dòng (mỗi dòng đầu vào thuộc duy nhất 1 tập):**
$$\text{raw\_rows } (48,480) = \text{clean\_rows } (45,120) + \text{quarantine\_rows } (2,880) + \text{duplicate\_rows } (480)$$
Bảng sạch `clean.csv` (`45,120` dòng) giữ đầy đủ cả 3 trạng thái hợp lệ: `COMPLETED` (**`39,754`** dòng), `CANCELLED` (**`3,127`** dòng) và `RETURNED` (**`2,239`** dòng).

### 1.3. Toàn vẹn nối danh mục & tiền tổng hợp `events.csv`
- **Kiểm tra duy nhất khóa danh mục:** `units.csv` (`30/30` `campus_id`), `items.csv` (`120/120` `course_id`), `parties.csv` (`6,000/6,000` `learner_id`), `events.csv` (`71,824/71,824` `event_id`).
- **Tiền tổng hợp `events.csv` trước khi nối:** Gộp `71,824` sự kiện theo `record_id` thành `35,897` dòng duy nhất (`event_count` và `event_score_mean`) rồi mới nối trái (`LEFT JOIN`) vào `clean.csv`:
  - `33,708` giao dịch sạch có sự kiện tương tác.
  - `11,412` giao dịch sạch chưa phát sinh sự kiện được gán `event_count = 0` và `event_score_mean = ""` (`NA`, tuyệt đối không gán `0` để tránh kéo tụt trung bình giả tạo).
  - `2,189` mã giao dịch bị cách ly dù có mặt trong `events.csv` (VD: `D08-000001`) bị chặn hoàn toàn, không kéo ngược lại bảng phân tích.
- **Đối soát trước/sau nối:** Số dòng giao dịch giữ nguyên `45,120 → 45,120`; tổng doanh thu giữ nguyên `465,720,850,973 → 465,720,850,973` VNĐ.

---

## PHẦN 2 (TASK 3): KHÁM PHÁ DỮ LIỆU (EDA) & HÌNH THÀNH GIẢ THUYẾT

### 2.1. Thống kê mô tả doanh thu mỗi giao dịch hoàn tất (`COMPLETED`) và giải thích ý nghĩa thực tế
- **Tập quan sát:** Toàn bộ **`39,754` giao dịch `COMPLETED`** trong `clean.csv` năm 2025.
- **Đơn vị tính:** Đồng Việt Nam (`VNĐ`), làm tròn `ROUND_HALF_UP` đến số nguyên gần nhất trên từng giao dịch; quy ước độ lệch chuẩn mẫu **`ddof = 1`**.

| Chỉ số | Giá trị tính được | Giải thích ý nghĩa cụ thể trong bối cảnh Trung tâm Học Mở |
|---|---:|---|
| **`count`** | `39,754` lượt | Tổng số lượt đăng ký khóa học thực tế hoàn tất và được ghi nhận doanh thu trong năm 2025 (chiếm `88.11%` trên `45,120` giao dịch hợp lệ). |
| **`mean`** | `11,715,068.95` VNĐ | Mức thu học phí bình quân cộng trên mỗi lượt đăng ký hoàn tất (tổng thu `465.72 tỷ VNĐ` chia đều cho `39,754` lượt). |
| **`median` (`P50`)** | `10,094,700.00` VNĐ | Điểm giữa thực tế của tập giao dịch: đúng 50% lượt đăng ký hoàn tất có mức thu từ `10.09 triệu VNĐ` trở xuống (tương đương đăng ký lẻ 2–3 suất học ở mức giá phổ biến `3.5–4.8 triệu VNĐ/suất`). |
| **`std` (`ddof = 1`)** | `16,726,674.96` VNĐ | Độ lệch chuẩn mẫu lớn hơn cả số trung bình (`CV = std / mean = 1.4278` hay **`142.78%`**), phản ánh mức phân tán rất rộng giữa giao dịch cá nhân và giao dịch đăng ký theo đoàn. |
| **`min`** | `1,507,650` VNĐ | Giao dịch hoàn tất nhỏ nhất (1 học viên đăng ký khóa học mức học phí thấp nhất `2,185,000` VNĐ kèm ưu đãi giảm giá `31%`). |
| **`max`** | `721,505,400` VNĐ | Hợp đồng đăng ký theo đoàn lớn nhất hợp lệ (`D08-047932`: `210` suất khóa Ngoại ngữ `P021` tại cơ sở `U028`, kênh `DIRECT`). |
| **`P25` (`Q1`)** | `5,571,750.00` VNĐ | 25% số lượt đăng ký hoàn tất có giá trị thu từ `5.57 triệu VNĐ` trở xuống (nhóm đăng ký lẻ 1–2 suất). |
| **`P75` (`Q3`)** | `15,170,800.00` VNĐ | 75% số lượt đăng ký hoàn tất nằm dưới ngưỡng `15.17 triệu VNĐ` (nhóm đăng ký từ 1 đến 4 suất học). |
| **`IQR` (`P75 - P25`)** | `9,599,050.00` VNĐ | 50% lượng giao dịch cốt lõi của Học Mở tập trung ổn định trong dải từ `5.57 triệu` đến `15.17 triệu VNĐ` (độ rộng dải trung tâm gần `9.60 triệu VNĐ`). |
| **`skewness`** | `23.2880` | Hệ số bất đối xứng dương rất lớn, khẳng định phân phối lệch phải mạnh do đuôi phải kéo dài tới `721.51 triệu VNĐ`. |

> **Lý giải bằng số liệu bài làm: Vì sao `mean` khác xa `median` và `std` cho biết điều gì?**  
> Trong dữ liệu Học Mở, **`mean` (`11,715,068.95` VNĐ) cao hơn `median` (`10,094,700.00` VNĐ) một khoảng `+1,620,368.95` VNĐ (`+16.05%`)**. Nguyên nhân trực tiếp nằm ở cơ cấu khách hàng hai tầng của trung tâm: đại đa số học viên đăng ký nhỏ lẻ từ `1–5` suất (`Q1 = 2`, `Q3 = 4`, tạo nên vùng trung tâm `5.57–15.17 triệu VNĐ`), nhưng trung tâm có **`248` giao dịch vượt ngưỡng trên IQR (`29,569,375` VNĐ)** — trong đó có `78` hợp đồng đào tạo theo lô/doanh nghiệp từ `8` đến `210` học viên với doanh thu từ vài chục triệu đến `721.51 triệu VNĐ`. Chính các hợp đồng quy mô lớn này kéo tổng doanh thu và `mean` dịch chuyển mạnh về phía phải trong khi `median` không bị ảnh hưởng bởi giá trị cực đại.  
> Đồng thời, **`std = 16,726,674.96` VNĐ (bằng `142.78%` so với `mean`)** cho thấy doanh thu từng đơn **không đồng nhất quanh mức trung bình** mà phân tách thành hai phân khúc vận hành rõ rệt (B2C cá nhân vs B2B đoàn thể). Do đó, nếu quản trị dùng riêng `mean` (`11.72 triệu`) để giao định mức cho tư vấn viên bán lẻ sẽ gây áp lực ảo; cần kết hợp song song `median` (`10.09 triệu`) cho kênh lẻ và theo dõi riêng nhóm đơn đoàn thể.

### 2.2. Hệ thống 4 biểu đồ khám phá (`outputs/charts/`)
1. **`01_revenue_distribution.png`:** Kết hợp Histogram + Boxplot vùng trọng tâm `[0 – P99.5]` và toàn dải thang Log10, làm nổi bật dải lõi `5.57–15.17 triệu VNĐ` cùng đuôi phải `248` ngoại lai hợp lệ tới `721.51 triệu VNĐ`.
2. **`02_monthly_revenue_trend.png`:** Xu hướng doanh thu thực hiện và chỉ tiêu qua 12 tháng năm 2025: tất cả 12 tháng đạt từ `94.3%` (T07) đến `97.6%` (T10) chỉ tiêu; Quý IV (`119.61 tỷ`) nhỉnh hơn Quý III (`117.29 tỷ`) nhờ tháng 10 (`40.97 tỷ`) và tháng 12 (`40.48 tỷ`).
3. **`03_channel_category_comparison.png`:** So sánh doanh thu và mức tham gia bình quân theo Kênh (`DIRECT` dẫn đầu `161.11 tỷ`, `PARTNER` thấp nhất `148.84 tỷ`) và Nhóm khóa (`LANGUAGE` cao nhất `122.07 tỷ`, `OFFICE` thấp nhất `110.03 tỷ`), trong khi `attendance_pct` đồng đều quanh `62.3%–62.8%`.
4. **`04_discount_vs_attendance.png`:** Biểu đồ phân tán theo 3 kênh kèm đường xu hướng tuyến tính gần như nằm ngang (`y = 0.02x + 62.4`) và biểu đồ cột 5 bậc ưu đãi cho thấy các bậc giảm giá `> 20%` hoàn toàn tập trung ở kênh `PARTNER` nhưng trung vị/trung bình chuyên cần vẫn giữ nguyên quanh `62–63%`.

### 2.3. Phân tích quan hệ giữa `discount_rate` và `attendance_pct`
- **Số cặp hợp lệ:** **`n_valid_pairs = 39,754`** (toàn bộ giao dịch `COMPLETED` đều có đủ hai giá trị hợp lệ).
- **Kết quả tính toán:**
  - **Pearson:** `r = 0.007110`, `p-value = 0.156289`
  - **Spearman (Lựa chọn chính):** **`rho = 0.006832`**, **`p-value = 0.173122`**
- **Lý do chọn Spearman:** Biến `discount_rate` không phân phối chuẩn liên tục (`normaltest p < 1e-16`, lệch phải `skewness = 1.0317`) mà phân bố rời rạc tại đúng 12 bậc chính sách chiết khấu (`0%, 3%, 5%, 8%, 10%, 15%, 16%, 19%, 21%, 24%, 26%, 31%`), trong đó các bậc `16%–31%` tạo cụm đuôi phải riêng ở kênh `PARTNER`. Hệ số tương quan hạng Spearman đánh giá quan hệ đơn điệu bền vững hơn Pearson trước cấu trúc bậc thang rời rạc này.
- **Diễn giải chiều, mức độ liên hệ & 4 giới hạn của hệ số:**
  - **Chiều & mức độ:** Hệ số mang dấu dương nhưng độ lớn xấp xỉ bằng không (`|rho| = 0.0068 < 0.01`) và `p-value = 0.1731 > 0.05` → **không tồn tại mối liên hệ đơn điệu có ý nghĩa thống kê** giữa mức giảm học phí và tỷ lệ tham gia lớp học.
  - **Giới hạn diễn giải:** (1) Tương quan không đồng nghĩa nhân quả; (2) Chỉ tính trên các giao dịch `COMPLETED` (chưa phản ánh hành vi rời bỏ của nhóm `CANCELLED`/`RETURNED`); (3) Hệ số tổng thể có thể che khuất khác biệt cục bộ nếu không kiểm soát biến nhiễu (`channel`, `category` — sẽ được kiểm tra chéo ở Task 4); (4) `attendance_pct` chỉ đo tỷ lệ có mặt ghi nhận, không đo điểm thi hay chất lượng tiếp thu.

### 2.4. Kiểm tra chi tiết các ngoại lai hợp lệ & Hình thành 2 giả thuyết kiểm chứng
- **Kiểm tra 3 bản ghi ngoại lai lớn nhất (đều được giữ nguyên và gắn cờ `OUTLIER_QUANTITY_IQR;OUTLIER_REVENUE_IQR`):**
  1. **`D08-047932`** (`source_B.csv`, ngày `2025-10-14`, cơ sở `U028`, khóa `P021 – LANGUAGE`, học viên `C01591 – REGULAR`, kênh `DIRECT`): `quantity = 210` (nguyên dương), `unit_price = 3,542,000` VNĐ, `discount_rate = 0.03`, `status = COMPLETED` → `r = 721,505,400` VNĐ, `attendance_pct = 36%`. Khóa ngoại hợp lệ 100% — đây là hợp đồng đăng ký đào tạo Ngoại ngữ theo đoàn quy mô lớn trong Q4.
  2. **`D08-007294`** (`source_B.csv`, cơ sở `U009`, khóa `P051 – DESIGN`, kênh `DIRECT`): `quantity = 150`, `unit_price = 4,784,000` VNĐ, `discount_rate = 0.05`, `status = COMPLETED` → `r = 681,720,000` VNĐ, `attendance_pct = 30%`.
  3. **`D08-044806`** (`source_B.csv`, cơ sở `U008`, khóa `P033 – LANGUAGE`, kênh `DIRECT`): `quantity = 150`, `unit_price = 4,784,000` VNĐ, `discount_rate = 0.08`, `status = COMPLETED` → `r = 660,192,000` VNĐ, `attendance_pct = 73%`.
  - *Kết luận xử lý:* Theo Mục 2 & Mục 4 Từ điển dữ liệu (*"Không đặt ngưỡng trên để tự xóa giao dịch lớn"*), toàn bộ `257` dòng sạch vượt rào IQR đều là giao dịch lô hợp lệ, nếu tự ý xóa sẽ làm sai lệch nghiêm trọng doanh thu thực tế của trung tâm.
- **Hai giả thuyết nghiệp vụ đưa vào kiểm chứng định lượng ở Task 4:**
  - **Giả thuyết H1:** *Chính sách ưu đãi học phí cao (`discount_rate`) tập trung ở kênh đối tác (`PARTNER`) làm bào mòn biên lợi nhuận gộp và gây suy giảm doanh thu ghi nhận Q4, nhưng không giúp cải thiện tỷ lệ tham gia học tập (`attendance_pct`) so với kênh `DIRECT` và `WEBSITE`.*
  - **Giả thuyết H2:** *Sự dịch chuyển cơ cấu nhóm khóa học (`category`: `LANGUAGE`, `OFFICE`, `DESIGN`, `BUSINESS`) đóng vai trò quyết định đối với biến động doanh thu giữa Quý III và Quý IV, đồng thời tạo ra khác biệt về mức độ tham gia học tập giữa các nhóm môn.*

---

## PHẦN 3 (TASK 4): HỆ THỐNG KPI & PHÂN TÍCH CHẨN ĐOÁN ĐA CHIỀU

### 3.1. Bảng đặc tả và kết quả 5 KPI chung + 1 KPI riêng năm 2025

| STT | Tên KPI | Công thức chuẩn | Đơn vị & Cấp dữ liệu (Grain) | Tử số & Mẫu số | Quy tắc khi Mẫu số = 0 / Khuyết | Giá trị năm 2025 & Ý nghĩa đối với Học Mở |
|---:|---|---|---|---|---|---|
| 1 | **Tổng doanh thu** | `SUM(r)` với `r = round_half_up(qty * price * (1 - disc))` trên `COMPLETED`, còn lại `r = 0` | `VNĐ` • Toàn hệ thống / Tháng / Cơ sở | Không có mẫu số (phép tổng chính xác) | Tập rỗng hoặc chỉ có hủy/trả → `0` VNĐ | **`465,720,850,973` VNĐ** (~465.72 tỷ VNĐ): Quy mô thu học phí thực nhận từ các khóa hoàn tất trên 30 cơ sở. |
| 2 | **Tổng lợi nhuận gộp** | `SUM(g)` với `g = r - c`, `c = qty * unit_cost` trên `COMPLETED`, còn lại `0` | `VNĐ` • Toàn hệ thống / Tháng / Cơ sở | Không có mẫu số (`SUM(c) = 260,414,803,480` VNĐ) | Tập rỗng hoặc chỉ có hủy/trả → `0` VNĐ | **`205,306,047,493` VNĐ** (~205.31 tỷ VNĐ): Phần thặng dư sau chi phí trực tiếp để trang trải định phí vận hành cơ sở và sinh lời. |
| 3 | **Biên lợi nhuận gộp** | `SUM(g) / SUM(r)` *(tỷ số của tổng, không lấy TB các biên lẻ)* | Tỷ lệ / `%` • Cùng cấp gộp của `g` và `r` | Tử: `SUM(g)`<br>Mẫu: `SUM(r)` | `SUM(r) == 0` → trả về **`NA`** kèm giải thích | **`0.440835` (`44.08%`)**: Cứ 100 đồng doanh thu học phí giữ lại được 44.08 đồng lợi nhuận gộp; nhạy cảm mạnh với mức chiết khấu kênh `PARTNER`. |
| 4 | **Giá trị giao dịch hoàn tất bình quân (AOV)** | `SUM(r) / COUNT(COMPLETED)` | `VNĐ/giao dịch` • Tập `COMPLETED` | Tử: `SUM(r)`<br>Mẫu: `COUNT(COMPLETED)` (`39,754`) | `COUNT(COMPLETED) == 0` → trả về **`NA`** kèm giải thích | **`11,715,068.95` VNĐ**: Quy mô thu bình quân một lượt ghi danh thành công, được nâng đỡ tốt bởi các đơn đăng ký nhóm/B2B. |
| 5 | **Tỷ lệ hoàn thành chỉ tiêu** | `SUM(r) / SUM(revenue_target)` *(gộp giao dịch theo `(month, campus_id)` TRƯỚC khi nối `targets.csv`)* | Tỷ lệ / `%` • Cấp `(month, campus_id)` đồng bộ | Tử: `SUM(r)`<br>Mẫu: `SUM(revenue_target)` (`482,961,788,443` VNĐ) | Kỳ chưa có chỉ tiêu hoặc `target == 0` → trả về **`NA`** (không gán `0`) | **`0.964302` (`96.43%`)**: Toàn hệ thống còn hụt `3.57%` (`17.24 tỷ VNĐ`) so với kế hoạch năm do cú sụt giảm của kênh `PARTNER` và nhóm `OFFICE` cuối năm. |
| 6 | **KPI riêng: Tỷ lệ tham gia bình quân** | `MEAN(attendance_pct)` chỉ tính trên giao dịch `COMPLETED` | `%` • Tập `COMPLETED` (chung & theo nhóm khóa/kênh) | Tử: `SUM(attendance_pct_COMPLETED)`<br>Mẫu: `COUNT(COMPLETED)` (`39,754`) | `COUNT(COMPLETED) == 0` → trả về **`NA`** kèm giải thích | **`62.57%`**: Học viên hoàn tất khóa học trung bình tham dự khoảng gần 2/3 thời lượng ghi nhận — còn dư địa lớn để cải thiện chuyên cần học vụ. |

### 3.2. So sánh Quý III (`07–09/2025`) vs Quý IV (`10–12/2025`) và Phân rã 5 chiều độc lập
- **Kiểm tra đồng nhất phạm vi đơn vị:** Cả Quý III và Quý IV đều phát sinh giao dịch trên đúng **`30/30` cơ sở (`U001..U030`)**.
- **Tổng quan biến động Q3 → Q4:**
  - Doanh thu: Q3 = `117,288,398,340` VNĐ → Q4 = `119,605,144,870` VNĐ (**`Delta = +2,316,746,530` VNĐ**, **`+1.98%`**).
  - Lợi nhuận gộp: Q3 = `53,025,851,400` VNĐ → Q4 = `48,663,318,810` VNĐ (**`Delta = -4,362,532,590` VNĐ**, **`-8.23%`**); biên lợi nhuận gộp rơi mạnh từ **`45.21%` xuống `40.69%`** (`-4.52` điểm %).
  - Số lượt hoàn tất `COMPLETED`: Q3 = `10,118` → Q4 = `9,789` (`-329` lượt); tỷ lệ tham gia TB: `62.52%` → `62.62%` (`+0.10` điểm %).

#### Bảng Phân rã Độc lập theo 5 Chiều *(Mỗi chiều đều đối soát khớp tuyệt đối `SUM(delta_group) = +2,316,746,530` VNĐ; không cộng chéo giữa các chiều)*

1. **Theo Kênh tuyển sinh (`channel`):**
   - `DIRECT`: Q3 `39,065,884,169` → Q4 `44,910,575,974` | **Delta: `+5,844,691,805` VNĐ (`+14.96%`)** | Giảm giá TB: `6.86% → 6.86%`
   - `WEBSITE`: Q3 `37,503,277,072` → Q4 `42,903,380,234` | **Delta: `+5,400,103,162` VNĐ (`+14.40%`)** | Giảm giá TB: `6.83% → 6.88%`
   - `PARTNER`: Q3 `40,719,237,099` → Q4 `31,791,188,662` | **Delta: `-8,928,048,437` VNĐ (`-21.93%`)** | Giảm giá TB: **`6.79% → 22.81%`**
   - *Tổng đối soát chiều Kênh:* **`+2,316,746,530` VNĐ** (Khớp 100%).

2. **Theo Nhóm khóa học (`category`):**
   - `LANGUAGE`: Q3 `29,382,206,336` → Q4 `37,483,054,161` | **Delta: `+8,100,847,825` VNĐ (`+27.57%`)**
   - `BUSINESS`: Q3 `28,527,656,010` → Q4 `27,766,734,337` | **Delta: `-760,921,673` VNĐ (`-2.67%`)**
   - `DESIGN`: Q3 `30,695,892,943` → Q4 `28,792,430,768` | **Delta: `-1,903,462,175` VNĐ (`-6.20%`)**
   - `OFFICE`: Q3 `28,682,643,051` → Q4 `25,562,925,604` | **Delta: `-3,119,717,447` VNĐ (`-10.88%`)**
   - *Tổng đối soát chiều Nhóm khóa:* **`+2,316,746,530` VNĐ** (Khớp 100%).

3. **Theo Vùng địa lý (`region`):**
   - `NAM`: `+2,970,665,740` VNĐ (`+7.60%`) | `BAC`: `+547,780,029` VNĐ (`+1.41%`) | `TRUNG`: `-1,201,699,239` VNĐ (`-3.05%`) → Tổng = **`+2,316,746,530` VNĐ**.
4. **Theo Phân khúc học viên (`segment`):**
   - `REGULAR`: `+1,709,519,827` VNĐ (`+4.36%`) | `PRIORITY`: `+1,309,912,100` VNĐ (`+3.36%`) | `NEW`: `-702,685,397` VNĐ (`-1.80%`) → Tổng = **`+2,316,746,530` VNĐ**.
5. **Theo Cơ sở (`campus_id` – 30 đơn vị, chi tiết tại `outputs/diagnostic_q3_q4_campus_id.csv`):**
   - Top 3 tăng mạnh nhất: `U014` (`+1,226,021,601` VNĐ), `U028` (`+1,184,512,390` VNĐ), `U008` (`+958,412,110` VNĐ); giảm sâu nhất: `U024` (`-862,927,777` VNĐ) → Tổng 30 cơ sở = **`+2,316,746,530` VNĐ**.

### 3.3. So sánh mức tham gia giữa các kênh (có kiểm soát cơ cấu nhóm khóa) & Kiểm định 2 giả thuyết
- **Đối chiếu bảng chéo `channel × category` (`outputs/diagnostic_channel_category_attendance.csv`):**
  - Cơ cấu 4 nhóm khóa phân bổ rất cân bằng trong từng kênh (`~24.4% – 25.5%` mỗi nhóm khóa).
  - Tỷ lệ tham gia thô: `DIRECT = 62.78%` (`n = 13,294`), `WEBSITE = 62.52%` (`n = 13,342`), `PARTNER = 62.43%` (`n = 13,118`).
  - Tỷ lệ tham gia sau khi **chuẩn hóa trực tiếp theo trọng số cơ cấu nhóm khóa toàn trung tâm**: `DIRECT = 62.78%`, `WEBSITE = 62.52%`, `PARTNER = 62.43%` (ANOVA `F = 0.9098, p = 0.4026`; Kruskal-Wallis `H = 1.8239, p = 0.4018`).
  - **Giới hạn diễn giải bắt buộc:** *Tuyệt đối không kết luận về chất lượng giảng dạy của giảng viên hoặc kết quả/điểm thi học tập của học viên ở các kênh hay cơ sở, vì bộ dữ liệu hoàn toàn không có điểm đánh giá học lực (`event_score` 1–5 trong `events.csv` chỉ là điểm mã hóa nhật ký tương tác).*
- **Kết luận kiểm định 2 giả thuyết:**
  - **Giả thuyết H1 (`PARTIALLY_SUPPORTED` – Xác nhận một phần):** Đúng ở vế tài chính (`discount_rate` tương quan nghịch rất mạnh với biên lợi nhuận gộp giao dịch `Spearman rho = -0.8591, p < 1e-16`; cú tăng chiết khấu Q4 lên `22.81%` kèm hủy/trả `13.54%` làm sụt mạnh doanh thu và lợi nhuận kênh `PARTNER`), và xác nhận vế chuyên cần là giảm giá cao không làm tăng `attendance_pct`.
  - **Giả thuyết H2 (`PARTIALLY_SUPPORTED` – Xác nhận một phần):** Đúng ở vế doanh thu (`LANGUAGE` tăng `+8.10 tỷ` kéo toàn trung tâm đi lên, `OFFICE` giảm `-3.12 tỷ`), nhưng bác bỏ vế chuyên cần do `attendance_pct` giữa 4 nhóm khóa không khác biệt có ý nghĩa thống kê (`62.34% – 62.77%`, Kruskal-Wallis `H = 2.5350, p = 0.4690`).

---

## PHẦN 4 (TASK 5): HỒ SƠ KIỂM THỬ 8 TEST BẮT BUỘC, ĐỐI SOÁT ĐỘC LẬP & NHẬT KÝ VẬN HÀNH

### 4.1. Bảng 8 Bài Kiểm thử Bắt buộc (`8/8 PASS`)

| Mã Test | Đầu vào (Input) | Kết quả kỳ vọng (Expected) | Kết quả thực tế (Actual) | Kết luận |
|---|---|---|---|---|
| **Test 1: Chuẩn hóa** | Dòng lịch sử `D08-000007` (`" u002 "`), `D08-000008` (`"completed"`), `D08-000009` (`"4,588,500"`), `D08-000006` (`09/09/2025`), `D08-000004` (`2025-02-30`) & ngày giả lập `2025-02-29`, `31/04/2025`, `2025/05/01`. | Mã được trim & viết hoa; số bỏ dấu phẩy; ngày `DD/MM/YYYY` hợp lệ chuyển sang `YYYY-MM-DD`; mọi ngày sai lịch bị từ chối và cách ly. | `D08-000007 → U002`, `D08-000008 → COMPLETED`, `D08-000009 → 4588500`, `D08-000006 → 2025-09-09`; `D08-000004` vào `quarantine.csv` (`INVALID_RECORD_DATE`); cả 4 ngày sai lịch đều trả về `None`. | **PASS** |
| **Test 2: Bản lặp & Xung đột** | (a) `480` cặp lặp lịch sử; (b) Lô thử gồm cặp tương đương khác định dạng `D08-EQV01` và cặp trùng mã khác `quantity` (`1` vs `3`) `D08-CONF01`. | Cặp tương đương giữ 1 bản sạch, lưu bản dư vào `duplicates.csv`; cặp khác nội dung phải cách ly **cả nhóm** và bật cờ dừng. | `480` bản dư vào `duplicates.csv`; ở lô thử, `D08-EQV01` giữ 1 bản sạch + 1 bản dư, còn **cả 2 dòng** `D08-CONF01` bị đẩy vào `quarantine.csv` và ném `DuplicateKeyConflictError` (`conflict_halt_required = True`). | **PASS** |
| **Test 3: Cách ly & Đối soát** | Toàn bộ `48,480` dòng gốc (gồm `D08-000003` giá `not_available`) + dòng giả lập `D08-MULTI01` vi phạm đồng thời `11` quy tắc. | Không bù `standard_price`; gom đủ lý do nhưng chỉ đếm dòng lỗi 1 lần; khớp `raw = clean + quarantine + duplicate`. | `48,480 = 45,120 + 2,880 + 480`; `D08-000003` nằm trong `quarantine.csv`; `D08-MULTI01` ghi đủ 11 mã lỗi nối bằng `"; "` nhưng `quarantine_rows` chỉ tăng đúng `1`. | **PASS** |
| **Test 4: Ngoại lai hợp lệ** | Tập `clean.csv` có các đơn số lượng lớn như `D08-047932` (`qty = 210`, `r = 721,505,400` VNĐ) và 3 trạng thái giao dịch. | Đánh cờ IQR nhưng giữ nguyên không xóa; bảng sạch giữ đủ `COMPLETED`, `CANCELLED`, `RETURNED`. | `D08-047932` được giữ trong `clean.csv` với `is_outlier = True` (`257` dòng gắn cờ); giữ đủ `39,754` COMPLETED, `3,127` CANCELLED, `2,239` RETURNED. | **PASS** |
| **Test 5: Toàn vẹn Nối bảng** | Nối `clean` với `units`, `items`, `parties`, `events` (gộp trước) và nối KPI với `targets`, `context` (gộp tháng-cơ sở trước). | Khóa danh mục duy nhất; không tăng dòng/doanh thu/chỉ tiêu; không có sự kiện → `event_score_mean = NA`; không hồi sinh dòng cách ly. | Dòng `45,120 → 45,120`, doanh thu giữ nguyên `465,720,850,973` VNĐ, chỉ tiêu giữ nguyên `482,961,788,443` VNĐ; `11,412` dòng không sự kiện để trống `""`; `D08-000001` vẫn bị chặn ở cách ly. | **PASS** |
| **Test 6: Công thức KPI & Chia 0** | Giao dịch biên `qty=1, price=21, disc=0.5` (`10.5` VNĐ); tập chỉ có `CANCELLED` & `target = 0`; chạy độc lập `verify_kpi_independent.py`. | `10.5` làm tròn lên `11` (`ROUND_HALF_UP`); mẫu số `0` trả về `NA` kèm giải thích; đối soát độc lập không import `skills/` sai số `0.00`. | `round_half_up_vnd(10.5) == 11`; tập mẫu số `0` trả về `NA` ở cả 4 tỷ số kèm chuỗi giải thích; `verify_kpi_independent.py` khớp **6/6 KPI với `abs_error = 0.00`**. | **PASS** |
| **Test 7: Replay Idempotent** | Nạp `replay_batch.csv` (`1,050` dòng: `1,000` mới tháng `01/2026` + `50` cũ năm `2025`) **2 lần liên tiếp** trên bản sao trạng thái. | Lần 1 và Lần 2 tạo cùng tập khóa hợp lệ và cùng tổng doanh thu; tháng `2026-01` chưa có `targets`/`events` phải trả về `NA`. | Lần 1: `+1,000` sạch, `+50` trùng → `46,120` dòng sạch, DT `476,037,987,009` VNĐ. Lần 2: `+0` sạch, `+1,050` trùng → giữ đúng `46,120` khóa & DT `476,037,987,009` VNĐ; kỳ `2026-01` có `revenue_target = NA`, `target_achievement_rate = NA`. | **PASS** |
| **Test 8: Thiếu cột & Bảo toàn** | Tệp `broken_source.csv` thiếu 2 cột `discount_rate` và `attendance_pct` chạy đè lên thư mục đang chứa kết quả hợp lệ. | Báo lỗi tường minh tên cột thiếu, dừng ngay lập tức, bảo toàn nguyên vẹn SHA-256 kết quả cũ & dữ liệu gốc Read-Only. | Bắt ngoại lệ `MissingRequiredColumnsError` (`['discount_rate', 'attendance_pct']`); mã băm SHA-256 của toàn bộ tệp trong `outputs/` trước và sau lỗi trùng khớp 100%; `9/9` tệp `manifest.json` nguyên vẹn. | **PASS** |

### 4.2. Nhật ký 2 lần chạy liên tiếp & Nhật ký sửa lỗi (`bugfix_log.md`)
- **Thời gian chạy toàn bộ pipeline 2 lần liên tiếp trên cùng dữ liệu (`outputs/run_logs.json`):**
  - Lần chạy 1: `22.46s` (bao gồm kết xuất 4 biểu đồ PNG 300 DPI) → `45,120` dòng sạch, tổng doanh thu `465,720,850,973` VNĐ.
  - Lần chạy 2: `16.81s` → mã băm SHA-256 của toàn bộ 9 tệp CSV/JSON kết quả giữa Lần 1 và Lần 2 trùng khớp **100% byte-for-byte** (`deterministic_reproducibility_verified = true`).
  - Trên Web Agent trình duyệt: chạy toàn bộ 4 Skills trong `~450 – 900 ms`, đối soát chéo `npm run verify` khớp `68/68` chỉ số với sai số `0.00` VNĐ.
- **Tóm tắt lỗi đã ghi nhận và khắc phục (`outputs/bugfix_log.md`):**
  - *Trước khi sửa:* På biểu đồ `02_monthly_revenue_trend.png`, nhãn tỷ lệ hoàn thành chỉ tiêu (`97.5%`, `97.2%`, `97.6%`) đặt phía trên đỉnh cột (`bar.get_height() + 1.2`) bị đường ngưỡng nét đứt đỏ `100%` cắt ngang; đồng thời trong `diagnostic.py` dùng tham số `"0.02"` thay vì `"0.01"` khi gọi `quantize` 2 chữ số thập phân.
  - *Cách sửa:* Chuyển nhãn phần trăm vào nằm gọn bên trong đỉnh cột bằng chữ trắng tương phản cao (`bar.get_height() - 1.3`, `va="top"`), nới khoảng đệm nhãn đường biểu diễn phía trên và chuẩn hóa toàn bộ 15 tham số làm tròn trong `diagnostic.py` về `"0.01"`.
  - *Kết quả sau sửa:* Biểu đồ sắc nét, không chồng lấn; chạy lại `run_all_tests.py` đạt `8/8 PASS` và xác nhận 6/6 KPI không lệch một đồng nào (`0.00` VNĐ).

---

## PHẦN 5 (SẢN PHẨM NỘP #3): 3 INSIGHT KHUNG F-C-A-I & 2 HÀNH ĐỘNG ĐỀ XUẤT

### 5.1. Ba Insight cốt lõi có dẫn chứng số liệu (High Confidence)

1. **Insight 01 – Nghịch lý Tăng trưởng Q3–Q4: Chiết khấu sâu ở kênh Đối tác (`PARTNER`) ăn mòn lợi nhuận gộp toàn trung tâm**
   - **Finding (Phát hiện):** Quý IV/2025, tổng doanh thu toàn hệ thống tăng **`+2,316,746,530` VNĐ (`+1.98%`)**, nhưng tổng lợi nhuận gộp lại giảm mạnh **`-4,362,532,590` VNĐ (`-8.23%`)**, kéo biên lợi nhuận gộp toàn trung tâm từ `45.21%` (Q3) tụt xuống `40.69%` (Q4).
   - **Cause (Nguyên nhân):** Kênh `PARTNER` nâng tỷ lệ giảm giá bình quân từ `6.79%` (Q3) lên **`22.81%`** (Q4) kèm tỷ lệ hủy/hoàn trả cao (`13.54%`), khiến doanh thu Q4 kênh `PARTNER` sụt `-8.93 tỷ VNĐ` (`-21.93%`) và lợi nhuận gộp kênh này giảm `-8.18 tỷ VNĐ` (`-44.43%`), xóa sạch đà tăng lợi nhuận của `DIRECT` (`+2.02 tỷ`) và `WEBSITE` (`+1.79 tỷ`).
   - **Action (Giải pháp):** Dừng đề xuất mở rộng ồ ạt kênh `PARTNER` theo chiết khấu mở; áp trần ưu đãi học phí kênh `PARTNER <= 15%` và gắn hoa hồng đối tác với trạng thái `COMPLETED`.
   - **Impact (Tác động):** Khôi phục biên lợi nhuận gộp kênh `PARTNER` từ `42.43%` lên vùng `~44.5%`, bảo vệ ước tính `4.0 – 6.5 tỷ VNĐ` lợi nhuận gộp mỗi quý.

2. **Insight 02 – Ưu đãi học phí đầu vào không tạo ra động lực tham gia lớp học (`attendance_pct`)**
   - **Finding (Phát hiện):** Tỷ lệ tham gia bình quân trên `39,754` lượt `COMPLETED` đạt **`62.57%`**, đi ngang hoàn toàn ở mọi bậc giảm giá từ `0%` (`62.2%`) đến `>20%` (`63.1%`) với hệ số `Spearman rho = 0.006832` (`p = 0.1731 > 0.05`) và đồng đều giữa cả 3 kênh sau chuẩn hóa nhóm khóa (`62.43% – 62.78%`).
   - **Cause (Nguyên nhân):** Giảm giá trực tiếp lúc ghi danh không ràng buộc trách nhiệm chuyên cần của học viên trong quá trình học; ngoài ra còn `11,412` giao dịch sạch chưa được ghi nhận sự kiện điểm danh trong `events.csv`.
   - **Action (Giải pháp):** Tái cơ cấu ưu đãi từ giảm thẳng đầu vào sang học bổng hoàn phí cuối khóa khi đạt ngưỡng chuyên cần, kết hợp nhắc học tự động cho nhóm học viên dưới ngưỡng `50%`.
   - **Impact (Tác động):** Nâng mức tham gia bình quân hướng tới mốc `>= 68%–70%` và kéo giảm số ca `RETURNED` (`2,239` ca trong năm 2025).

3. **Insight 03 – Nhóm khóa Ngoại ngữ (`LANGUAGE`) và đơn đăng ký theo đoàn dẫn dắt doanh thu, bù đắp đà giảm của Tin học văn phòng (`OFFICE`)**
   - **Finding (Phát hiện):** Trong Q4, riêng nhóm khóa `LANGUAGE` tăng **`+8,100,847,825` VNĐ (`+27.57%`)**, bằng `349.66%` mức tăng ròng toàn hệ thống, cùng `248` đơn hàng quy mô lớn hợp lệ (đỉnh `D08-047932` đạt `721.51 triệu VNĐ`, `210` suất) giữ AOV ở mức `11.72 triệu VNĐ`; trong khi `OFFICE` giảm **`-3,119,717,447` VNĐ (`-10.88%`)** và phân khúc học viên mới `NEW` giảm `-702.69 triệu VNĐ`.
   - **Cause (Nguyên nhân):** Nhu cầu đào tạo Ngoại ngữ và hợp đồng đào tạo doanh nghiệp tăng cao dịp cuối năm, ngược lại các khóa `OFFICE` cơ bản suy giảm sức hút dù đã tăng giảm giá TB từ `6.97%` lên `11.94%`.
   - **Action (Giải pháp):** Ưu tiên phân bổ tư vấn viên kênh `DIRECT`/`WEBSITE` đẩy gói B2B `LANGUAGE` và làm mới chương trình `OFFICE` theo hướng ứng dụng dữ liệu/AI cho người đi làm.
   - **Impact (Tác động):** Thu hẹp khoảng hụt `3.57%` (`17.24 tỷ VNĐ`) để đưa tỷ lệ hoàn thành chỉ tiêu toàn trung tâm vượt mốc `100%`.

---

### 5.2. Hai Hành động Khuyến nghị Cụ thể (Điều chỉnh Tư vấn Tuyển sinh & Hỗ trợ Học viên)

#### Hành động 1 (Điều chỉnh Tư vấn Tuyển sinh): Thiết lập Khung Chiết khấu Trần Kênh Đối tác & Chuyển dịch Trọng tâm Tư vấn sang Gói Đoàn thể `LANGUAGE` trên `DIRECT`/`WEBSITE`
- **Đối tượng áp dụng:** Bộ phận Tư vấn Tuyển sinh, Phòng Phát triển Đối tác (`PARTNER`) tại 30 cơ sở (đặc biệt giám sát nhóm cơ sở giảm sâu vùng `TRUNG` và `U024`) và Đội ngũ Tư vấn Khách hàng Doanh nghiệp (B2B).
- **Cách thực hiện cụ thể:**
  1. Khóa trần `discount_rate <= 15%` đối với kênh `PARTNER` ngay trên phần mềm ghi danh; mọi đề xuất ưu đãi `> 15%` chỉ áp dụng cho đơn đăng ký theo đoàn `quantity >= 10` học viên và phải qua phê duyệt biên lợi nhuận gộp tối thiểu `44%`.
  2. Điều chuyển chỉ tiêu tư vấn quý tới sang kênh tự chủ `DIRECT` và `WEBSITE` tập trung vào dòng khóa `LANGUAGE` (đang tăng `+27.57%`) và gói nâng cấp `OFFICE` mới cho tệp học viên `NEW` và `REGULAR`.
  3. Bổ sung kiểm tra bắt buộc khóa ngoại `course_id`, `campus_id`, lịch ngày và miền `[0, 1]` ngay trên biểu mẫu nhập liệu nguồn A/B để chặn từ gốc `2,880` lỗi cách ly (`5.94%`).
- **KPI theo dõi:**
  - Biên lợi nhuận gộp kênh `PARTNER` phục hồi từ `42.43%` lên **`>= 44.50%`**.
  - Tỷ lệ hủy và hoàn trả (`CANCELLED + RETURNED`) kênh `PARTNER` giảm từ `13.54%` xuống **`<= 11.00%`**.
  - Tỷ lệ hoàn thành chỉ tiêu doanh thu tháng toàn hệ thống đạt **`>= 100%`**; tỷ lệ dòng cách ly đầu vào giảm xuống **`< 1.0%`**.
- **Giới hạn & Rủi ro kiểm soát:** Dữ liệu hiện tại mới tính **lợi nhuận gộp** (chưa trừ chi phí cố định mặt bằng, lương giảng viên cơ hữu và chi phí marketing từng kênh). Việc siết chiết khấu `PARTNER` có thể làm giảm số lượng hồ sơ giới thiệu từ đối tác trong 2–4 tuần đầu, do đó cần triển khai thí điểm trước tại 10 cơ sở vùng `TRUNG` và `U024` trước khi áp dụng đại trà.

#### Hành động 2 (Tăng cường Hỗ trợ Học viên): Triển khai Cơ chế Cảnh báo Chuyên cần Sớm & Học bổng Hoàn phí theo Mốc Tham gia Học tập
- **Đối tượng áp dụng:** Phòng Đào tạo – Công tác Học viên tại 30 cơ sở và toàn bộ học viên đang theo học (ưu tiên nhóm đăng ký theo lô lớn có `attendance_pct` thấp như `D08-047932` `36%`, `D08-007294` `30%` và `11,412` lượt đăng ký chưa có nhật ký tương tác).
- **Cách thực hiện cụ thể:**
  1. Thiết lập quy trình đồng bộ nhật ký điểm danh hàng tuần vào `events.csv`, rà soát khắc phục tình trạng khuyết log tương tác trên các lớp đang mở.
  2. Kích hoạt kịch bản chăm sóc học vụ tự động 2 tầng: khi tỷ lệ tham gia tích lũy của học viên xuống dưới `50%`, trợ giảng liên hệ tư vấn xếp lịch học bù/kèm phụ đạo trong vòng 48 giờ để ngăn nguy cơ bỏ học hoặc yêu cầu hoàn trả (`RETURNED`).
  3. Chuyển 3%–5% ngân sách giảm giá đầu vào sang **"Quỹ thưởng hoàn học phí chuyên cần"** cho học viên hoàn tất khóa học (`COMPLETED`) đạt `attendance_pct >= 80%`.
- **KPI theo dõi:**
  - Tỷ lệ tham gia bình quân (`MEAN(attendance_pct)` trên `COMPLETED`) tăng từ `62.57%` lên **`>= 68.00%`** sau 1 quý.
  - Tỷ lệ giao dịch hoàn trả (`RETURNED` / tổng giao dịch sạch) giảm từ `4.96%` (`2,239 / 45,120`) xuống **`<= 3.50%`**.
  - Tỷ lệ lượt đăng ký `COMPLETED` có ghi nhận nhật ký tương tác trong `events.csv` đạt **`>= 95%`**.
- **Giới hạn & Rủi ro kiểm soát:** Trường `attendance_pct` và `event_score` (`1–5`) chỉ phản ánh tần suất/mức độ tương tác điểm danh, **không đo lường chất lượng giảng dạy hay điểm thi đầu ra**. Vì vậy không dùng đơn độc chỉ số này để đánh giá năng lực giảng viên hoặc xét tốt nghiệp; trung tâm cần bổ sung cột điểm kiểm tra cuối khóa (`exam_score`) ở giai đoạn nâng cấp dữ liệu tiếp theo.
