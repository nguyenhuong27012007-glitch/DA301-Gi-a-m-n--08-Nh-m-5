<div align="center">

**HỌC VIỆN ĐÀO TẠO CÔNG NGHỆ VÀ DỮ LIỆU RIKKEIEDU**  
**HỌC PHẦN: DA301 – THỰC HÀNH PHÂN TÍCH DỮ LIỆU**  
─────────────── *** ───────────────

# BÁO CÁO BÀI THI THỰC HÀNH GIỮA MÔN
## ĐỀ SỐ 08: XÂY DỰNG HỆ THỐNG DATA ANALYTICS AGENT CHẨN ĐOÁN DOANH THU KHÓA HỌC VÀ TƯƠNG TÁC HỌC VIÊN TẠI TRUNG TÂM ĐÀO TẠO HỌC MỞ

</div>

| Thông tin thực hiện | Chi tiết |
|---|---|
| **Nhóm thực hiện** | **Nhóm 5** |
| **Thành viên thực hiện** | 1. **Nguyễn Thu Hương** *(Trưởng nhóm)*<br>2. **La Thị Ngọc Anh**<br>3. **Nguyễn Phương Linh**<br>4. **Đào Thị Ánh Tuyết**<br>5. **Vũ Anh Thư** |
| **URL Agent triển khai** | https://da-301-gi-a-m-n-08-nh-m-5.vercel.app/ |
| **Kho mã nguồn GitHub** | https://github.com/nguyenhuong27012007-glitch/DA301-Gi-a-m-n--08-Nh-m-5 |
| **Địa danh & Thời gian** | *Hà Nội, tháng 12 năm 2026* |

---

## MỤC LỤC

- [DANH MỤC CÁC TỪ VIẾT TẮT VÀ KÝ HIỆU](#danh-mục-các-từ-viết-tắt-và-ký-hiệu)
- [DANH MỤC BẢNG BIỂU](#danh-mục-bảng-biểu)
- [DANH MỤC HÌNH VẼ VÀ BIỂU ĐỒ](#danh-mục-hình-vẽ-và-biểu-đồ)
- [MỞ ĐẦU VÀ TÓM TẮT ĐIỀU HÀNH](#mở-đầu-và-tóm-tắt-điều-hành)
- [CHƯƠNG 1. THIẾT KẾ KIẾN TRÚC DATA ANALYTICS AGENT, ĐẶC TẢ 4 SKILLS VÀ PHÂN CÔNG NHÓM 5](#chương-1-thiết-kế-kiến-trúc-data-analytics-agent-đặc-tả-4-skills-và-phân-công-nhóm-5)
  - [1.1. Bối cảnh nghiệp vụ và nguyên tắc thiết kế tất định](#11-bối-cảnh-nghiệp-vụ-và-nguyên-tắc-thiết-kế-tất-định)
  - [1.2. Kiến trúc hệ thống 5 tầng từ tiếp nhận dữ liệu đến xuất bản báo cáo](#12-kiến-trúc-hệ-thống-5-tầng-từ-tiếp-nhận-dữ-liệu-đến-xuất-bản-báo-cáo)
  - [1.3. Quy chế 4 chốt kiểm tra tự động và kiểm soát con người (GO / STOP / HITL)](#13-quy-chế-4-chốt-kiểm-tra-tự-động-và-kiểm-soát-con-người-go--stop--hitl)
  - [1.4. Đặc tả kỹ thuật 4 Skills chuyên biệt và cơ chế tích hợp Agent](#14-đặc-tả-kỹ-thuật-4-skills-chuyên-biệt-và-cơ-chế-tích-hợp-agent)
  - [1.5. Phân công nhiệm vụ thực tế của 5 thành viên Nhóm 5](#15-phân-công-nhiệm-vụ-thực-tế-của-5-thành-viên-nhóm-5)
- [CHƯƠNG 2. KHẢO SÁT, CHUẨN HÓA, LÀM SẠCH VÀ HỢP NHẤT DỮ LIỆU](#chương-2-khảo-sát-chuẩn-hóa-làm-sạch-và-hợp-nhất-dữ-liệu)
  - [2.1. Khảo sát hiện trạng dữ liệu thô và quy tắc chuẩn hóa định dạng](#21-khảo-sát-hiện-trạng-dữ-liệu-thô-và-quy-tắc-chuẩn-hóa-định-dạng)
  - [2.2. Khử trùng bản ghi xuất lặp, cách ly vi phạm và đối soát bảo toàn dòng](#22-khử-trùng-bản-ghi-xuất-lặp-cách-ly-vi-phạm-và-đối-soát-bảo-toàn-dòng)
  - [2.3. Tiền tổng hợp nhật ký sự kiện, nối danh mục và kiểm định toàn vẹn phép nối](#23-tiền-tổng-hợp-nhật-ký-sự-kiện-nối-danh-mục-và-kiểm-định-toàn-vẹn-phép-nối)
- [CHƯƠNG 3. PHÂN TÍCH KHÁM PHÁ DỮ LIỆU (EDA) VÀ HÌNH THÀNH GIẢ THUYẾT](#chương-3-phân-tích-khám-phá-dữ-liệu-eda-và-hình-thành-giả-thuyết)
  - [3.1. Thống kê mô tả doanh thu mỗi giao dịch hoàn tất và giải thích ý nghĩa thực tiễn](#31-thống-kê-mô-tả-doanh-thu-mỗi-giao-dịch-hoàn-tất-và-giải-thích-ý-nghĩa-thực-tiễn)
  - [3.2. Phân tích trực quan qua hệ thống 4 biểu đồ khám phá](#32-phân-tích-trực-quan-qua-hệ-thống-4-biểu-đồ-khám-phá)
  - [3.3. Phân tích mối quan hệ giữa discount_rate và attendance_pct](#33-phân-tích-mối-quan-hệ-giữa-discount_rate-và-attendance_pct)
  - [3.4. Kiểm tra ngoại lai hợp lệ và xây dựng 2 giả thuyết kiểm chứng](#34-kiểm-tra-ngoại-lai-hợp-lệ-và-xây-dựng-2-giả-thuyết-kiểm-chứng)
- [CHƯƠNG 4. TÍNH TOÁN HỆ THỐNG KPI VÀ PHÂN TÍCH CHẨN ĐOÁN ĐA CHIỀU QUÝ III – QUÝ IV/2025](#chương-4-tính-toán-hệ-thống-kpi-và-phân-tích-chẩn-đoán-đa-chiều-quý-iii--quý-iv2025)
  - [4.1. Đặc tả công thức, quy tắc xử lý mẫu số bằng 0 và kết quả 6 KPI năm 2025](#41-đặc-tả-công-thức-quy-tắc-xử-lý-mẫu-số-bằng-0-và-kết-quả-6-kpi-năm-2025)
  - [4.2. So sánh tổng thể Quý III và Quý IV năm 2025 trên phạm vi 30 cơ sở đồng nhất](#42-so-sánh-tổng-thể-quý-iii-và-quý-iv-năm-2025-trên-phạm-vi-30-cơ-sở-đồng-nhất)
  - [4.3. Phân rã biến động doanh thu theo 5 chiều độc lập và đối soát tổng biến động](#43-phân-rã-biến-động-doanh-thu-theo-5-chiều-độc-lập-và-đối-soát-tổng-biến-động)
  - [4.4. So sánh mức độ tham gia học giữa các kênh có kiểm soát cơ cấu khóa học và kiểm định 2 giả thuyết](#44-so-sánh-mức-độ-tham-gia-học-giữa-các-kênh-có-kiểm-soát-cơ-cấu-khóa-học-và-kiểm-định-2-giả-thuyết)
- [CHƯƠNG 5. KIỂM THỬ ĐỘC LẬP, THỰC NGHIỆM NẠP LẠI VÀ TRIỂN KHAI HỆ THỐNG](#chương-5-kiểm-thử-độc-lập-thực-nghiệm-nạp-lại-và-triển-khai-hệ-thống)
  - [5.1. Hồ sơ kết quả 8 bài kiểm thử bắt buộc và đối soát độc lập 6 KPI](#51-hồ-sơ-kết-quả-8-bài-kiểm-thử-bắt-buộc-và-đối-soát-độc-lập-6-kpi)
  - [5.2. Thực nghiệm nạp lặp lô bổ sung replay_batch.csv và xử lý thiếu cột bắt buộc](#52-thực-nghiệm-nạp-lặp-lô-bổ-sung-replay_batchcsv-và-xử-lý-thiếu-cột-bắt-buộc)
  - [5.3. Nhật ký thời gian chạy lặp, nhật ký khắc phục lỗi và triển khai trực tuyến](#53-nhật-ký-thời-gian-chạy-lặp-nhật-ký-khắc-phục-lỗi-và-triển-khai-trực-tuyến)
- [CHƯƠNG 6. BÁO CÁO 3 INSIGHT TRỌNG TÂM, 2 HÀNH ĐỘNG ĐỀ XUẤT VÀ KẾT LUẬN](#chương-6-báo-cáo-3-insight-trọng-tâm-2-hành-động-đề-xuất-và-kết-luận)
  - [6.1. Ba Insight cốt lõi có dẫn chứng số liệu theo khung F-C-A-I](#61-ba-insight-cốt-lõi-có-dẫn-chứng-số-liệu-theo-khung-f-c-a-i)
  - [6.2. Hai hành động khuyến nghị nhằm điều chỉnh tư vấn tuyển sinh và hỗ trợ học viên](#62-hai-hành-động-khuyến-nghị-nhằm-điều-chỉnh-tư-vấn-tuyển-sinh-và-hỗ-trợ-học-viên)
  - [6.3. Kết luận chung](#63-kết-luận-chung)

---

## DANH MỤC CÁC TỪ VIẾT TẮT VÀ KÝ HIỆU

*Bảng danh mục: Các từ viết tắt và ký hiệu chuyên môn sử dụng trong báo cáo*

| Ký hiệu | Thuật ngữ tiếng Anh đầy đủ | Giải nghĩa tiếng Việt trong báo cáo |
|:---:|---|---|
| **AOV** | Average Order Value | Giá trị doanh thu bình quân mỗi giao dịch hoàn tất |
| **B2B / B2C** | Business-to-Business / Consumer | Đăng ký đào tạo theo đoàn doanh nghiệp / Học viên cá nhân |
| **CLI** | Command-Line Interface | Giao diện điều phối dòng lệnh chạy pipeline kiểm chứng |
| **CV** | Coefficient of Variation | Hệ số biến thiên (tỷ số giữa độ lệch chuẩn mẫu và số trung bình) |
| **EDA** | Exploratory Data Analysis | Phân tích khám phá dữ liệu và trực quan hóa |
| **F-C-A-I** | Finding – Cause – Action – Impact | Khung trình bày phát hiện, nguyên nhân, hành động và tác động |
| **FK / PK** | Foreign Key / Primary Key | Khóa ngoại tham chiếu danh mục / Khóa chính định danh duy nhất |
| **HITL** | Human-in-the-Loop | Cơ chế tạm dừng tại chốt kiểm tra để chờ con người phê duyệt |
| **IQR** | Interquartile Range | Khoảng tứ phân vị (`P75` trừ `P25`) dùng nhận diện ngoại lai |
| **KPI** | Key Performance Indicator | Chỉ số đo lường hiệu suất hoạt động cốt lõi |
| **NA** | Not Available / Not Applicable | Giá trị khuyết hoặc không xác định khi mẫu số bằng 0 |
| **ROUND_HALF_UP** | Round Half Away From Zero | Quy tắc làm tròn số học thương mại (`.5` làm tròn lên) |
| **SHA-256** | Secure Hash Algorithm 256-bit | Thuật toán băm kiểm định tính toàn vẹn dữ liệu gốc |
| **VNĐ** | Việt Nam Đồng | Đơn vị tiền tệ hạch toán chính thức trong bộ dữ liệu |

---

## DANH MỤC BẢNG BIỂU

- **Bảng 1.1:** Đặc tả kiến trúc 5 tầng của hệ thống Data Analytics Agent
- **Bảng 1.2:** Quy chế vận hành 4 chốt kiểm tra giữa tự động đi tiếp (GO) và dừng chờ con người (STOP / HITL)
- **Bảng 1.3:** Đặc tả mục tiêu, đầu vào, đầu ra, cách gọi và điều kiện kiểm tra của 4 Skills
- **Bảng 1.4:** Bảng phân công công việc, sản phẩm bàn giao và trách nhiệm giải trình của 5 thành viên Nhóm 5
- **Bảng 2.1:** Tổng hợp kết quả khảo sát dị bản định dạng và chuẩn hóa trên 48.480 dòng giao dịch thô
- **Bảng 2.2:** Phân rã 6 nhóm nguyên nhân cách ly trong tệp `quarantine.csv` (2.880 dòng)
- **Bảng 2.3:** Kết quả kiểm định tính duy nhất khóa chính và đối soát bảo toàn trước – sau phép nối
- **Bảng 3.1:** Các chỉ số thống kê mô tả doanh thu mỗi giao dịch hoàn tất (`COMPLETED`, `n = 39.754`, `ddof = 1`)
- **Bảng 3.2:** Kết quả kiểm định tương quan giữa `discount_rate` và `attendance_pct` (`n = 39.754`)
- **Bảng 3.3:** Hồ sơ kiểm tra chi tiết 3 giao dịch ngoại lai hợp lệ có doanh thu lớn nhất năm 2025
- **Bảng 4.1:** Đặc tả kỹ thuật và kết quả tính toán 5 KPI chung cùng 1 KPI riêng năm 2025
- **Bảng 4.2:** Đối chiếu tổng hợp các chỉ tiêu hoạt động giữa Quý III và Quý IV năm 2025 (30 cơ sở)
- **Bảng 4.3:** Phân rã biến động doanh thu và lợi nhuận gộp Quý III – Quý IV/2025 theo Kênh tuyển sinh (`channel`)
- **Bảng 4.4:** Phân rã biến động doanh thu và lợi nhuận gộp Quý III – Quý IV/2025 theo Nhóm khóa học (`category`)
- **Bảng 4.5:** Phân rã biến động doanh thu Quý III – Quý IV/2025 theo Vùng địa lý (`region`) và Phân khúc học viên (`segment`)
- **Bảng 4.6:** Các cơ sở đào tạo đóng góp tăng trưởng lớn nhất và suy giảm sâu nhất giữa Quý III và Quý IV/2025
- **Bảng 4.7:** Bảng chéo tỷ lệ tham gia học trung bình (%) theo Kênh tuyển sinh và Nhóm khóa học (`COMPLETED`, `n = 39.754`)
- **Bảng 5.1:** Hồ sơ bằng chứng 8 bài kiểm thử bắt buộc trên hệ thống Data Analytics Agent (`8/8 PASS`)
- **Bảng 5.2:** Kết quả thực nghiệm nạp `replay_batch.csv` hai lần liên tiếp trên bản sao trạng thái
- **Bảng 5.3:** Nhật ký thời gian thực thi hai lần liên tiếp trên cùng bộ dữ liệu Đề 08
- **Bảng 6.1:** Kế hoạch triển khai chi tiết 2 hành động điều chỉnh tư vấn tuyển sinh và hỗ trợ học viên

---

## DANH MỤC HÌNH VẼ VÀ BIỂU ĐỒ

- **Hình 1.1:** Sơ đồ luồng kiến trúc 5 tầng và 4 chốt kiểm tra của hệ thống Data Analytics Agent
- **Hình 3.1:** Phân phối doanh thu mỗi giao dịch hoàn tất (`COMPLETED`) năm 2025 trên vùng trọng tâm và thang Log10 (`outputs/charts/01_revenue_distribution.png`)
- **Hình 3.2:** Xu hướng doanh thu thực hiện so với chỉ tiêu kế hoạch và tỷ lệ hoàn thành qua 12 tháng năm 2025 (`outputs/charts/02_monthly_revenue_trend.png`)
- **Hình 3.3:** So sánh tổng doanh thu và tỷ lệ tham gia học bình quân theo Kênh tuyển sinh và Nhóm khóa học năm 2025 (`outputs/charts/03_channel_category_comparison.png`)
- **Hình 3.4:** Mối quan hệ giữa tỷ lệ giảm giá học phí (`discount_rate`) và mức độ tham gia khóa học (`attendance_pct`) (`outputs/charts/04_discount_vs_attendance.png`)

---

## MỞ ĐẦU VÀ TÓM TẮT ĐIỀU HÀNH

Trung tâm đào tạo Học Mở là hệ thống giáo dục vận hành mạng lưới **30 cơ sở đào tạo** (`U001` đến `U030`) trên cả ba miền Bắc – Trung – Nam với danh mục **120 khóa học** thuộc bốn nhóm chuyên môn: Ngoại ngữ (`LANGUAGE`), Tin học văn phòng (`OFFICE`), Thiết kế (`DESIGN`) và Kinh doanh (`BUSINESS`). Đứng trước kế hoạch mở rộng quy mô tuyển sinh qua kênh đối tác (`PARTNER`), Giám đốc Trung tâm cần đánh giá chính xác hiệu quả doanh thu và lợi nhuận gộp, trong khi Trưởng phòng Đào tạo yêu cầu kiểm chứng thêm mức độ tham gia học tập (`attendance_pct`) trước khi ra quyết định. Bài toán trọng tâm đặt ra cho Nhóm 5 là xây dựng một **Data Analytics Agent tất định (Deterministic)** để trả lời câu hỏi: *Cơ sở, kênh tuyển sinh và nhóm khóa học nào đóng góp vào biến động doanh thu học phí ghi nhận giữa Quý III và Quý IV năm 2025?*

Toàn bộ báo cáo được thực hiện trên 100% quy mô dữ liệu gốc trong `Du_lieu/De_08` gồm **48.480 dòng giao dịch thô** từ hai nguồn `source_A.csv` và `source_B.csv`, **71.824 dòng nhật ký sự kiện** (`events.csv`), cùng các bảng danh mục và chỉ tiêu kế hoạch (`units.csv`, `items.csv`, `parties.csv`, `targets.csv`, `context.csv`). Mọi phép tính tiền tệ và thống kê đều được xử lý bằng mã nguồn kiểm chứng được (`Python decimal.Decimal` và `TypeScript decimal.js` theo chuẩn `ROUND_HALF_UP`), tuyệt đối không đưa dữ liệu thô vào prompt cho mô hình ngôn ngữ tự cộng số. Dưới đây là ba kết luận điều hành cốt lõi trả lời trực diện Ban Giám đốc và Phòng Đào tạo:

1. **Khuyến nghị đối với chủ trương mở rộng kênh Đối tác (`PARTNER`):** Không mở rộng ồ ạt kênh `PARTNER` theo chính sách chiết khấu hiện hành. Trong năm 2025, `PARTNER` có tổng doanh thu thấp nhất trong ba kênh (**148,84 tỷ VNĐ** so với `DIRECT` **161,11 tỷ VNĐ** và `WEBSITE` **155,77 tỷ VNĐ**), biên lợi nhuận gộp thấp nhất (**42,43%** so với **44,86%**) và tỷ lệ hủy/hoàn trả cao nhất (**13,54%**). Nghiêm trọng hơn, trong Quý IV/2025, khi mức giảm giá bình quân kênh `PARTNER` tăng vọt từ **6,79%** (Q3) lên **22,81%** (Q4), doanh thu kênh này lại sụt giảm **-8.928.048.437 VNĐ (-21,93%)**, làm mất **-8.176.842.217 VNĐ** lợi nhuận gộp.
2. **Giải đáp yêu cầu của Trưởng phòng Đào tạo về mức độ tham gia học (`attendance_pct`):** Trên **39.754 giao dịch hoàn tất (`COMPLETED`)** năm 2025, tỷ lệ tham gia học trung bình toàn trung tâm đạt **62,57%**. Giữa ba kênh tuyển sinh không tồn tại khác biệt có ý nghĩa thống kê (`DIRECT` đạt **62,78%**, `WEBSITE` đạt **62,52%**, `PARTNER` đạt **62,43%**, kiểm định Kruskal-Wallis `p = 0,4018`; kết quả giữ nguyên sau khi chuẩn hóa cơ cấu nhóm khóa học). Đồng thời, việc giảm giá học phí sâu không tạo ra động lực đi học đều hơn (`Spearman rho = 0,006832`, `p = 0,1731`).
3. **Động lực biến động giữa Quý III và Quý IV năm 2025:** Tổng doanh thu toàn hệ thống tăng nhẹ **+2.316.746.530 VNĐ (+1,98%)** (từ **117,29 tỷ VNĐ** lên **119,61 tỷ VNĐ**), nhưng tổng lợi nhuận gộp suy giảm ngược chiều **-4.362.532.590 VNĐ (-8,23%)**. Động lực kéo tăng doanh thu đến từ kênh `DIRECT` (**+5,84 tỷ VNĐ**), `WEBSITE` (**+5,40 tỷ VNĐ**), nhóm khóa `LANGUAGE` (**+8,10 tỷ VNĐ**, **+27,57%**), vùng `NAM` (**+2,97 tỷ VNĐ**) và cơ sở dẫn đầu `U014` (**+1,23 tỷ VNĐ**); trong khi lực kéo giảm tập trung ở kênh `PARTNER` (**-8,93 tỷ VNĐ**), nhóm khóa `OFFICE` (**-3,12 tỷ VNĐ**, **-10,88%**) và cơ sở `U024` (**-0,86 tỷ VNĐ**).

---

## CHƯƠNG 1. THIẾT KẾ KIẾN TRÚC DATA ANALYTICS AGENT, ĐẶC TẢ 4 SKILLS VÀ PHÂN CÔNG NHÓM 5

### 1.1. Bối cảnh nghiệp vụ và nguyên tắc thiết kế tất định

Dữ liệu vận hành của Trung tâm đào tạo Học Mở có ba đặc thù kỹ thuật dễ gây sai lệch số liệu nếu xử lý thủ công hoặc giao phó cho mô hình sinh văn bản: (1) Hai nguồn giao dịch `source_A.csv` và `source_B.csv` khác tên cột và lẫn nhiều dị bản định dạng, giá trị khuyết, ngày sai lịch, bản ghi xuất lặp; (2) Nhật ký điểm danh `events.csv` có quan hệ một – nhiều với từng lượt đăng ký `record_id`, còn bảng chỉ tiêu `targets.csv` nằm ở độ mịn `(month, campus_id)` khác với độ mịn từng giao dịch; (3) Khóa học ở 30 cơ sở có cấu trúc đơn giá, chi phí trực tiếp và chính sách ưu đãi khác nhau.

Để đảm bảo độ chính xác tuyệt đối, Nhóm 5 thiết kế hệ thống theo nguyên tắc **100% Tất định (Deterministic Analytics Architecture)**: dữ liệu gốc trong `Du_lieu/De_08` được giữ nguyên ở chế độ chỉ đọc (Read-Only, kiểm chứng bằng mã băm `SHA-256` trong `manifest.json`), mọi kết quả đầu ra nằm tách biệt tại thư mục `outputs/`, và toàn bộ quy tắc làm sạch – tính toán được đồng bộ 1–1 giữa Pipeline Python (`run_pipeline.py`) và ứng dụng Web Analytics Agent trực tuyến trên nền tảng Vercel (`web-agent/`).

### 1.2. Kiến trúc hệ thống 5 tầng từ tiếp nhận dữ liệu đến xuất bản báo cáo

```mermaid
flowchart TD
    subgraph L1["Tầng 1: Tiếp nhận Dữ liệu Gốc (Read-Only Layer)"]
        A1["source_A.csv (24.000 dòng)"]
        A2["source_B.csv (24.480 dòng)"]
        A3["schema_mapping.json & manifest.json"]
        A4["Danh mục: units (30), items (120), parties (6.000)"]
        A5["Bổ sung: events (71.824), targets (360), context (360)"]
    end

    subgraph L2["Tầng 2: Điều phối Trung tâm (Orchestrator Layer)"]
        O1["run_pipeline.py & Web Agent State Machine"]
    end

    subgraph L3["Tầng 3 & 4: 4 Skills Chuyên biệt & Thực thi Tính toán Chính xác"]
        C1{"Chốt 1: Schema & PK"}
        S1["Skill 1: data_prep"]
        C2{"Chốt 2: Đối soát dòng &\nCách ly <= 5% (HITL)"}
        S2["Skill 2: eda_analysis"]
        S3["Skill 3: kpi_engine"]
        C3{"Chốt 3: Chống nhân dòng\n& nhân bản chỉ tiêu"}
        S4["Skill 4: diagnostic"]
        C4{"Chốt 4: Đối soát 5 chiều\n& 8/8 Test Độc lập"}
    end

    subgraph L5["Tầng 5: Kiểm soát HITL & Bàn giao"]
        R1["Hồ sơ CSV/JSON sạch tại outputs/"]
        R2["Dashboard Web Agent Vercel (5 Tab)"]
        R3["Báo cáo 3 Insight, 2 Hành động & Slide"]
    end

    A1 & A2 & A3 & A4 & A5 --> O1 --> C1
    C1 -- "GO" --> S1 --> C2
    C2 -- "5,94% > 5% (Tạm dừng HITL)" --> R2
    C2 -- "Phê duyệt (GO)" --> S2 & S3
    S3 --> C3 -- "GO" --> S4
    S2 & S4 --> C4 -- "8/8 PASS" --> R1 & R2 & R3
```
*Hình 1.1: Sơ đồ luồng kiến trúc 5 tầng và 4 chốt kiểm tra của hệ thống Data Analytics Agent*

**Bảng 1.1: Đặc tả kiến trúc 5 tầng của hệ thống Data Analytics Agent**

| Tầng kiến trúc | Đầu vào (Input) | Công cụ & Thư viện xử lý | Đầu ra (Output) |
|---|---|---|---|
| **Tầng 1: Tiếp nhận dữ liệu gốc (Read-Only)** | 12 tệp gốc tại `Du_lieu/De_08/` (`source_A`, `source_B`, danh mục, `events`, `targets`, `context`, `manifest`) | Python `csv` (`utf-8-sig`), `hashlib` (`SHA-256`), TypeScript `PapaParse` | Luồng bản ghi thô gắn đầy đủ dấu vết `source_file` và `source_row` |
| **Tầng 2: Điều phối trung tâm (Orchestrator)** | Trạng thái 4 chốt kiểm tra, cấu hình ngưỡng cách ly an toàn `5,00%` | `run_pipeline.py` (CLI) và React State Machine (`page.tsx`) | Lệnh tự động chuyển bước (`GO`) hoặc chặn dừng an toàn (`STOP` / `HITL`) |
| **Tầng 3: Tổ hợp 4 Skills chuyên biệt** | Dữ liệu đã qua kiểm định khế ước cột và khóa danh mục | Mô-đun `data_prep`, `eda_analysis`, `kpi_engine`, `diagnostic` | Bảng sạch/cách ly/trùng, thống kê EDA, bảng KPI và bảng đóng góp 5 chiều |
| **Tầng 4: Thực thi tính toán chính xác** | Các trường số lượng, đơn giá, chiết khấu, chi phí trực tiếp, chỉ tiêu | `decimal.Decimal` / `decimal.js` (`ROUND_HALF_UP`), `scipy.stats`, `matplotlib`, `Recharts` | Số liệu tài chính chính xác đến từng đồng VNĐ và 4 biểu đồ PNG 300 DPI |
| **Tầng 5: Kiểm soát HITL & Bàn giao** | Toàn bộ tệp trong `outputs/` và phiên tương tác trên trình duyệt | `run_all_tests.py`, `verify_kpi_independent.py`, `verify_vs_python.ts`, Vercel | Web Agent trực tuyến 5 Tab, hồ sơ 8/8 test PASS, Báo cáo và Slide thuyết trình |

### 1.3. Quy chế 4 chốt kiểm tra tự động và kiểm soát con người (GO / STOP / HITL)

**Bảng 1.2: Quy chế vận hành 4 chốt kiểm tra giữa tự động đi tiếp (GO) và dừng chờ con người (STOP / HITL)**

| Chốt kiểm tra | Điều kiện Agent đi tiếp (GO) | Điều kiện bắt buộc dừng (STOP / HITL) | Cơ chế bảo vệ khi dừng |
|---|---|---|---|
| **Chốt 1: Khế ước Schema & Khóa danh mục** *(Trước Skill 1)* | Đủ 12 cột bắt buộc sau ánh xạ `schema_mapping.json`; khóa chính `units` (30), `items` (120), `parties` (6.000), `events` (71.824) duy nhất 100%. | Thiếu cột bắt buộc (`[SCHEMA_ERROR]`) hoặc trùng/rỗng khóa chính bảng danh mục. | Dừng ngay trước khi mở tệp ghi; giữ nguyên vẹn 100% kết quả hợp lệ trước đó. |
| **Chốt 2: Đối soát dòng & Ngưỡng cách ly** *(Sau Skill 1)* | Khớp `raw = clean + quarantine + duplicate`; 0 xung đột khóa; tỷ lệ cách ly `<= 5,00%` (hoặc đã được người dùng duyệt). | **Hard Stop:** Trùng `record_id` nhưng khác nội dung.<br>**HITL Pause:** Tỷ lệ cách ly `> 5,00%` (thực tế Đề 08 là **5,94%**). | Cách ly cả nhóm mã xung đột; trên Web Agent bật cảnh báo chờ con người kiểm tra Tab 1 và bấm phê duyệt. |
| **Chốt 3: Toàn vẹn nối bảng & Chỉ tiêu** *(Skill 1 & Skill 3)* | Số dòng sạch giữ nguyên `45.120`, doanh thu giữ nguyên `465,72 tỷ VNĐ`, tổng chỉ tiêu sau nối đúng bằng `482,96 tỷ VNĐ`. | Phép nối làm tăng số giao dịch, nhân bản chỉ tiêu tháng hoặc kéo ngược dòng cách ly từ `events.csv`. | Hủy phiên xuất hiện tại, ném ngoại lệ kiểm soát để rà soát bước tiền tổng hợp. |
| **Chốt 4: Đối soát phân rã & KPI độc lập** *(Sau Skill 4)* | Cả 5 chiều phân rã khớp `sum(delta) = +2.316.746.530 VNĐ`; sai số KPI độc lập bằng `0,00 VNĐ`; đạt `8/8` bài kiểm thử. | Tổng đóng góp thành phần lệch khỏi biến động tổng Q4 – Q3 hoặc sai số đối soát độc lập khác `0`. | Chặn xuất bản báo cáo cuối cùng, ghi nhận trạng thái `FAIL` trong hồ sơ kiểm thử. |

### 1.4. Đặc tả kỹ thuật 4 Skills chuyên biệt và cơ chế tích hợp Agent

Hệ thống phân rã nghiệp vụ phân tích thành **4 Skills độc lập**, cùng tuân thủ hợp đồng dữ liệu 30 cột của `clean.csv` và quy tắc làm tròn `ROUND_HALF_UP`, được đối soát chéo tự động giữa Python và TypeScript qua `verify_vs_python.ts` đạt **68/68 chỉ số khớp tuyệt đối với sai số 0 VNĐ**.

**Bảng 1.3: Đặc tả mục tiêu, đầu vào, đầu ra, cách gọi và điều kiện kiểm tra của 4 Skills**

| Tên Skill | Mục tiêu & Đầu vào (Input) | Đầu ra (Output) & Cách gọi | Điều kiện kiểm tra nghiệm thu |
|---|---|---|---|
| **Skill 1: Chuẩn bị dữ liệu** (`data_prep`) | Chuẩn hóa, khử trùng, cách ly lỗi, gắn cờ IQR và nối danh mục + `events`.<br>*Input:* `source_A/B`, `schema_mapping`, `units`, `items`, `parties`, `events`. | *Output:* `clean.csv`, `quarantine.csv`, `duplicates.csv`, `quality_report.json`.<br>*Gọi:* `python skills/data_prep.py` hoặc `runDataPrepInMemory()`. | Đủ 12 cột; khớp `48.480 = 45.120 + 2.880 + 480`; cấm bù `standard_price`; không sự kiện gán `NA`, chặn `2.189` dòng cách ly. |
| **Skill 2: Khám phá EDA** (`eda_analysis`) | Tính thống kê mô tả `COMPLETED` (`ddof=1`), tương quan giảm giá – tham gia, xét ngoại lai và vẽ 4 biểu đồ.<br>*Input:* `clean.csv`, `targets.csv`. | *Output:* `eda_summary.json`, `top10_outliers.csv`, 4 ảnh PNG 300 DPI.<br>*Gọi:* `python skills/eda_analysis.py` hoặc `runEdaInMemory()`. | `CANCELLED/RETURNED` có `r=c=g=0`; nêu rõ `ddof=1` trên `n=39.754`; xuất đủ Pearson/Spearman; biểu đồ rõ đơn vị, không đè chữ. |
| **Skill 3: Động cơ KPI** (`kpi_engine`) | Tính 5 KPI chung + 1 KPI riêng, gộp `(month, campus_id)` trước khi nối `targets` và `context`.<br>*Input:* `clean.csv`, `targets`, `context`, `units`. | *Output:* `kpi_summary.json`, `kpi_monthly_campus.csv` (360 dòng).<br>*Gọi:* `python skills/kpi_engine.py` hoặc `runKpiInMemory()`. | Tính đúng tỷ số của tổng; không nhân bản chỉ tiêu `482,96 tỷ VNĐ`; mẫu số bằng `0` hoặc kỳ khuyết chỉ tiêu (`2026-01`) trả về `NA`. |
| **Skill 4: Chẩn đoán Q3–Q4** (`diagnostic`) | So sánh Q3 và Q4, phân rã doanh thu 5 chiều, bảng chéo kênh × nhóm khóa và kiểm định 2 giả thuyết.<br>*Input:* `clean.csv`, `targets`, `units`. | *Output:* `diagnostic_report.json` và 6 bảng `diagnostic_*.csv`.<br>*Gọi:* `python skills/diagnostic.py` hoặc `runDiagnosticInMemory()`. | Đồng nhất 30 cơ sở Q3–Q4; từng chiều khớp `sum(delta) = +2.316.746.530 VNĐ`; không suy diễn chất lượng giảng dạy từ `event_score`. |

### 1.5. Phân công nhiệm vụ thực tế của 5 thành viên Nhóm 5

**Bảng 1.4: Bảng phân công công việc, sản phẩm bàn giao và trách nhiệm giải trình của 5 thành viên Nhóm 5**

| STT | Họ và tên | Vai trò phụ trách | Phần việc & Sản phẩm bàn giao | Chỉ số & Phép kiểm tra giải trình |
|:---:|---|---|---|---|
| 1 | **Nguyễn Thu Hương** *(Trưởng nhóm)* | Kiến trúc hệ thống & Điều phối HITL | Thiết kế kiến trúc 5 tầng, 4 chốt kiểm tra (`run_pipeline.py`, `page.tsx`), tổng hợp 3 Insight F-C-A-I & 2 Hành động. | Ngưỡng dừng Chốt 2 (`5,94% > 5%`); **Test 8** (Thiếu cột bắt buộc & Bảo toàn kết quả cũ + SHA-256). |
| 2 | **La Thị Ngọc Anh** | Kỹ thuật dữ liệu (Task 2 – Skill 1) | Xây dựng `data_prep.py` & `dataPrep.ts`: ánh xạ cột, chuẩn hóa, khử trùng, cách ly 6 nhóm lỗi, tiền tổng hợp `events.csv`, Tab 1. | Đối soát `48.480 = 45.120 + 2.880 + 480`; xử lý `11.412` dòng không sự kiện (`NA`); **Test 1, Test 2, Test 3, Test 5**. |
| 3 | **Nguyễn Phương Linh** | Phân tích khám phá (Task 3 – Skill 2) | Xây dựng `eda_analysis.py` & Tab 2: thống kê `COMPLETED` (`ddof=1`), kiểm định Spearman, xét ngoại lai IQR và vẽ 4 biểu đồ 300 DPI. | Giải thích `mean` vs `median`, `std` (`CV = 142,78%`), `Spearman rho = 0,0068`, ngoại lai `D08-047932`; **Test 4**. |
| 4 | **Đào Thị Ánh Tuyết** | Hệ thống KPI & Chẩn đoán (Skill 3 & 4) | Xây dựng `kpi_engine.py`, `diagnostic.py` & Tab 3: 6 KPI chống nhân chỉ tiêu, phân rã 5 chiều Q3–Q4, bảng chéo kênh × nhóm khóa & 2 giả thuyết. | 6 KPI năm 2025 (`465,72 tỷ` DT, đạt chỉ tiêu `96,43%`), nghịch lý Q3–Q4, đối soát 5 chiều; **Test 6** (`10,5 → 11` & chia 0). |
| 5 | **Vũ Anh Thư** | Kiểm thử độc lập & Triển khai (Task 5) | Xây dựng `run_all_tests.py`, `verify_kpi_independent.py`, `verify_vs_python.ts`, Tab 4–5, nhật ký chạy/sửa lỗi & triển khai Vercel. | Đối soát độc lập 6/6 KPI sai số `0,00` & 68 chỉ số Web vs Python; **Test 7** (Replay `replay_batch.csv` 2 lần giữ `46.120` dòng). |

---

## CHƯƠNG 2. KHẢO SÁT, CHUẨN HÓA, LÀM SẠCH VÀ HỢP NHẤT DỮ LIỆU

### 2.1. Khảo sát hiện trạng dữ liệu thô và quy tắc chuẩn hóa định dạng

Hai nguồn dữ liệu giao dịch ban đầu gồm `source_A.csv` (**24.000 dòng**) sử dụng tên cột chuẩn và `source_B.csv` (**24.480 dòng**) sử dụng hệ tên cột có tiền tố `src_*` (`src_record_id`, `src_date`, `src_campus`, `src_course`, `src_learner`, `src_channel`, `src_qty`, `src_price`, `src_discount`, `src_attendance`, `src_status`, `src_note`), tổng cộng **48.480 dòng giao dịch thô**. Trước khi xử lý, hệ thống đọc `schema_mapping.json` và `DATA_DICTIONARY.md` để ánh xạ đồng nhất về 12 trường bắt buộc, đồng thời gắn nhãn truy vết `source_file` và `source_row` (tính từ dòng dữ liệu đầu tiên bằng 1 ngay sau dòng tiêu đề).

**Bảng 2.1: Tổng hợp kết quả khảo sát dị bản định dạng và chuẩn hóa trên 48.480 dòng giao dịch thô**

| Nhóm dị bản định dạng | Số lượng phát hiện | Ví dụ minh họa thực tế | Quy tắc chuẩn hóa áp dụng |
|---|:---:|---|---|
| Khoảng trắng thừa đầu/cuối chuỗi mã | 480 trường | `D08-000007`: `campus_id = " u002 "` | Cắt bỏ khoảng trắng hai đầu (`strip()`) trước khi kiểm tra khóa ngoại. |
| Chữ thường / hỗn hợp ở mã và trạng thái | 960 trường | `D08-000008`: `status = "completed"` | Chuyển toàn bộ trường định danh, kênh và trạng thái sang chữ in hoa (`upper()`). |
| Chuỗi số chứa dấu phẩy ngăn cách hàng nghìn | 480 trường | `D08-000009`: `unit_price = "4,588,500"` | Loại bỏ dấu phẩy ngăn cách hợp lệ trước khi ép kiểu số thập phân chính xác `Decimal`. |
| Ngày ghi nhận ở định dạng `DD/MM/YYYY` | 480 dòng | `D08-000006`: `09/09/2025` | Kiểm tra lịch Dương lịch hợp lệ và chuyển đồng nhất về chuẩn ISO `YYYY-MM-DD` (`2025-09-09`). |

### 2.2. Khử trùng bản ghi xuất lặp, cách ly vi phạm và đối soát bảo toàn dòng

- **Xử lý bản ghi xuất lặp (`duplicates.csv`):** Phát hiện chính xác **480 cặp mã `record_id` xuất lặp** có toàn bộ các trường nghiệp vụ tương đương 100% sau chuẩn hóa (không phát sinh nhóm trùng mã nhưng khác nội dung trên bộ dữ liệu lịch sử). Hệ thống giữ lại bản ghi xuất hiện đầu tiên và chuyển **480 bản dư** sang `outputs/duplicates.csv` kèm đầy đủ dấu vết `source_file`, `source_row`, `kept_source_file`, `kept_source_row` và `reason = DUPLICATE_EQUIVALENT_RECORD_ID`.
- **Cách ly bản ghi vi phạm quy tắc (`quarantine.csv`):** Phát hiện **2.880 dòng vi phạm** (chiếm **5,94%** tổng dòng đầu vào – kích hoạt Chốt kiểm tra số 2 chờ con người phê duyệt do vượt ngưỡng `5,00%`), phân bố đều vào 6 nhóm nguyên nhân độc lập. Tuyệt đối không tự điền mã, ngày hoặc lấy `standard_price` trong `items.csv` bù vào đơn giá lỗi (`D08-000003`).

**Bảng 2.2: Phân rã 6 nhóm nguyên nhân cách ly trong tệp `quarantine.csv` (2.880 dòng)**

| Mã lý do cách ly (`reason`) | Số dòng | Tỷ trọng | Bản ghi điển hình (Tệp, Dòng nguồn) | Quy tắc xử lý bắt buộc |
|---|---:|---:|---|---|
| `INVALID_FK_COURSE_ID` | 480 | 16,67% | `D08-000001` (`source_A.csv`, dòng 1, `UNKNOWN`) | Mã khóa học ngoài `items.csv` → cách ly |
| `NON_POSITIVE_QUANTITY` | 480 | 16,67% | `D08-000002` (`source_B.csv`, dòng 1, `qty = 0`) | `quantity <= 0` → cách ly, không coi là trả hàng |
| `INVALID_UNIT_PRICE_NUMBER` | 480 | 16,67% | `D08-000003` (`source_A.csv`, dòng 2, `not_available`) | Đơn giá không hợp lệ → cấm bù `standard_price` |
| `INVALID_RECORD_DATE` | 480 | 16,67% | `D08-000004` (`source_B.csv`, dòng 2, `2025-02-30`) | Ngày không tồn tại trên lịch → cách ly |
| `OUT_OF_RANGE_DISCOUNT_RATE` | 480 | 16,67% | `D08-000005` (`source_A.csv`, dòng 3, `disc = 1.2`) | Tỷ lệ giảm giá ngoài đoạn `[0, 1]` → cách ly |
| `MISSING_CAMPUS_ID` | 480 | 16,67% | `D08-000100` (`source_B.csv`, dòng 50, rỗng) | Thiếu mã cơ sở bắt buộc → cách ly |
| **Tổng cộng cách ly** | **2.880** | **100,00%** | **5,94% trên tổng 48.480 dòng đầu vào** | **Mỗi dòng lỗi chỉ đếm đúng 1 lần** |

Phương trình đối soát tổng số dòng đầu vào (mỗi dòng thô chỉ thuộc duy nhất một tập đầu ra):

$$\text{Tổng dòng thô } (48.480) = \text{Dòng sạch } (45.120) + \text{Dòng cách ly } (2.880) + \text{Bản dư } (480)$$

Tập dữ liệu sạch `clean.csv` (**45.120 dòng**) bảo toàn đầy đủ cả ba trạng thái nghiệp vụ hợp lệ: **39.754 dòng `COMPLETED`** (88,11%), **3.127 dòng `CANCELLED`** (6,93%) và **2.239 dòng `RETURNED`** (4,96%).

### 2.3. Tiền tổng hợp nhật ký sự kiện, nối danh mục và kiểm định toàn vẹn phép nối

Hệ thống kiểm tra tính duy nhất của từng khóa danh mục và thực hiện bước **tiền tổng hợp (Pre-aggregation)**: gộp `71.824` dòng sự kiện trong `events.csv` theo `record_id` về `35.897` dòng duy nhất (`event_count` và `event_score_mean`) trước khi nối trái (`LEFT JOIN`) vào `clean.csv`, đồng thời gộp giao dịch theo `(month, campus_id)` trước khi nối `targets.csv` và `context.csv`.

**Bảng 2.3: Kết quả kiểm định tính duy nhất khóa chính và đối soát bảo toàn trước – sau phép nối**

| Hạng mục kiểm tra nối bảng | Giá trị trước khi nối | Giá trị sau khi nối | Kết quả nghiệm thu |
|---|---|---|---|
| Tính duy nhất khóa danh mục (`units`, `items`, `parties`, `events`) | 30 / 120 / 6.000 / 71.824 dòng | 30 / 120 / 6.000 / 71.824 khóa duy nhất | Đạt 100% (0 khóa trùng) |
| Số dòng giao dịch hợp lệ trong `clean.csv` | 45.120 dòng | 45.120 dòng | Bảo toàn (không phình dòng) |
| Tổng doanh thu ghi nhận `SUM(r)` năm 2025 | 465.720.850.973 VNĐ | 465.720.850.973 VNĐ | Khớp tuyệt đối (sai số 0 VNĐ) |
| Giao dịch sạch có / không có nhật ký `events.csv` | 33.708 có / 11.412 không | `11.412` dòng gán `event_score_mean = NA` | Đúng quy ước (không gán 0) |
| Giao dịch cách ly xuất hiện trong `events.csv` | 2.189 mã (VD: `D08-000001`) | 0 mã lọt vào `clean.csv` | Chặn 100% dòng cách ly |
| Tổng chỉ tiêu doanh thu `targets.csv` (360 dòng) | 482.961.788.443 VNĐ | 482.961.788.443 VNĐ | Không bị nhân bản theo giao dịch |

---

## CHƯƠNG 3. PHÂN TÍCH KHÁM PHÁ DỮ LIỆU (EDA) VÀ HÌNH THÀNH GIẢ THUYẾT

### 3.1. Thống kê mô tả doanh thu mỗi giao dịch hoàn tất và giải thích ý nghĩa thực tiễn

Phân tích thống kê mô tả doanh thu mỗi giao dịch được thực hiện trên toàn bộ **tập quan sát gồm 39.754 giao dịch có trạng thái `COMPLETED`** trong năm 2025, đơn vị tính là **Đồng Việt Nam (VNĐ)** (làm tròn `ROUND_HALF_UP` đến số nguyên gần nhất trên từng giao dịch), với quy ước **độ lệch chuẩn mẫu hiệu chỉnh tự do `ddof = 1`**.

**Bảng 3.1: Các chỉ số thống kê mô tả doanh thu mỗi giao dịch hoàn tất (`COMPLETED`, `n = 39.754`, `ddof = 1`)**

| Chỉ số thống kê | Giá trị tính toán | Đơn vị | Giải thích ý nghĩa thực tế tại Trung tâm đào tạo Học Mở |
|---|---:|:---:|---|
| Số quan sát (`count`) | 39.754 | Giao dịch | Tổng số lượt đăng ký hoàn tất khóa học và đủ điều kiện ghi nhận doanh thu năm 2025. |
| Trung bình cộng (`mean`) | 11.715.068,95 | VNĐ | Mức thu học phí bình quân trên một giao dịch hoàn tất (`465,72 tỷ VNĐ / 39.754`). |
| Trung vị (`median` / `P50`) | 10.094.700,00 | VNĐ | Điểm giữa phân phối: đúng 50% giao dịch có mức thu từ `10,09 triệu VNĐ` trở xuống (nhóm lẻ 2–3 suất). |
| Độ lệch chuẩn mẫu (`std`, `ddof=1`) | 16.726.674,96 | VNĐ | Độ phân tán rất lớn (`CV = 142,78%`), vượt cả `mean` do sự tồn tại đồng thời của đơn lẻ và đơn đoàn thể. |
| Giá trị nhỏ nhất (`min`) | 1.507.650 | VNĐ | Lượt đăng ký hoàn tất nhỏ nhất (1 suất khóa học đơn giá `2.185.000 VNĐ`, giảm giá `31%`). |
| Giá trị lớn nhất (`max`) | 721.505.400 | VNĐ | Hợp đồng đào tạo theo đoàn lớn nhất (`D08-047932`: 210 suất khóa `P021` Ngoại ngữ tại `U028`). |
| Tứ phân vị thứ nhất (`P25`) | 5.571.750,00 | VNĐ | 25% số giao dịch hoàn tất có quy mô thu từ `5,57 triệu VNĐ` trở xuống (nhóm 1–2 suất học). |
| Tứ phân vị thứ ba (`P75`) | 15.170.800,00 | VNĐ | 75% số giao dịch hoàn tất có quy mô thu không vượt quá `15,17 triệu VNĐ` (nhóm 1–4 suất học). |
| Khoảng tứ phân vị (`IQR`) | 9.599.050,00 | VNĐ | 50% lượng giao dịch cốt lõi của trung tâm hội tụ ổn định trong dải `5,57 – 15,17 triệu VNĐ`. |
| Độ lệch phân phối (`skewness`) | 23,2880 | Hệ số | Bất đối xứng dương rất mạnh, khẳng định đuôi phải kéo dài bởi các hợp đồng đào tạo theo lô. |

**Giải thích bằng số liệu thực tế vì sao `mean` khác `median` và `std` phản ánh mức phân tán như thế nào:**  
Trên tập giao dịch của Học Mở, số trung bình **`mean` (11.715.068,95 VNĐ) cao hơn trung vị `median` (10.094.700,00 VNĐ) tới +1.620.368,95 VNĐ (+16,05%)**. Sự chênh lệch này xuất phát trực tiếp từ cấu trúc khách hàng hai phân lớp: đa số học viên cá nhân đăng ký từ `1` đến `5` suất học (tạo ra dải trung tâm `P25 – P75` từ `5,57` đến `15,17 triệu VNĐ`), nhưng hệ thống ghi nhận **248 giao dịch hoàn tất vượt rào trên IQR (`29.569.375 VNĐ`)**, bao gồm **78 hợp đồng đăng ký theo đoàn/doanh nghiệp** quy mô từ `8` đến `210` học viên với giá trị lên tới `721,51 triệu VNĐ`. Các hợp đồng lớn này kéo trọng tâm số học (`mean`) lệch mạnh sang bên phải trong khi `median` giữ nguyên vị trí đại diện cho giao dịch điển hình.

Đồng thời, **độ lệch chuẩn mẫu `std = 16.726.674,96 VNĐ` lớn gấp 1,43 lần số trung bình (`CV = 142,78%`)** chứng minh doanh thu từng đơn không tập trung đồng đều quanh mức `11,72 triệu VNĐ` mà phân cực mạnh giữa mảng bán lẻ B2C và mảng hợp đồng đoàn thể B2B. Do đó, quản trị không nên dùng riêng `mean` để giao KPI doanh thu/đơn cho nhân viên tư vấn cá nhân mà cần dùng `median` (`10,09 triệu VNĐ`) cho kênh bán lẻ và quản lý riêng tệp hợp đồng đoàn thể.

### 3.2. Phân tích trực quan qua hệ thống 4 biểu đồ khám phá

![Hình 3.1](outputs/charts/01_revenue_distribution.png)  
*Hình 3.1: Phân phối doanh thu mỗi giao dịch hoàn tất (COMPLETED) năm 2025 trên vùng trọng tâm và thang Log10*

Nhìn vào Hình 3.1, khối lượng giao dịch dày đặc nhất nằm dưới ngưỡng `15,17 triệu VNĐ` (`P75`), tách biệt rõ khoảng cách giữa đường `Median` (`10,09 triệu VNĐ`) và đường `Mean` (`11,72 triệu VNĐ`), còn biểu đồ thang `Log10` bên phải làm lộ rõ cụm đuôi phải gồm `248` giao dịch hợp đồng đoàn thể hợp lệ vươn tới `721,51 triệu VNĐ`.

![Hình 3.2](outputs/charts/02_monthly_revenue_trend.png)  
*Hình 3.2: Xu hướng doanh thu thực hiện so với chỉ tiêu kế hoạch và tỷ lệ hoàn thành qua 12 tháng năm 2025*

Hình 3.2 cho thấy doanh thu thực hiện bám sát nhưng luôn thấp hơn nhẹ đường chỉ tiêu trong cả 12 tháng (tỷ lệ đạt chỉ tiêu từ **94,3%** tháng 07/2025 đến **97,6%** tháng 10/2025). Bước sang Quý IV, doanh thu khởi sắc ở tháng 10 (**40,97 tỷ VNĐ**) và tháng 12 (**40,48 tỷ VNĐ**), đưa tổng thu Quý IV vượt nhẹ Quý III.

![Hình 3.3](outputs/charts/03_channel_category_comparison.png)  
*Hình 3.3: So sánh tổng doanh thu và tỷ lệ tham gia học bình quân theo Kênh tuyển sinh và Nhóm khóa học năm 2025*

Hình 3.3 phản ánh sự đối lập rõ nét: về doanh thu năm 2025, kênh `DIRECT` dẫn đầu (**161,11 tỷ VNĐ**), tiếp đến là `WEBSITE` (**155,77 tỷ VNĐ**) và thấp nhất là `PARTNER` (**148,84 tỷ VNĐ**); theo nhóm chuyên môn, `LANGUAGE` đứng đầu (**122,07 tỷ VNĐ**) và `OFFICE` thấp nhất (**110,03 tỷ VNĐ**). Trong khi đó, tỷ lệ tham gia học `attendance_pct` đi ngang quanh ngưỡng **62,3% – 62,8%** ở mọi kênh và mọi nhóm khóa học.

![Hình 3.4](outputs/charts/04_discount_vs_attendance.png)  
*Hình 3.4: Mối quan hệ giữa tỷ lệ giảm giá học phí (discount_rate) và mức độ tham gia khóa học (attendance_pct)*

Hình 3.4 xác nhận đường hồi quy tuyến tính gần như nằm ngang hoàn toàn (`y = 0,02x + 62,4`), đồng thời toàn bộ các mức giảm giá sâu trên `20%` đều tập trung ở kênh `PARTNER` nhưng trung bình và trung vị tỷ lệ tham gia lớp học vẫn đứng yên ở vùng `62% – 63%`.

### 3.3. Phân tích mối quan hệ giữa discount_rate và attendance_pct

**Bảng 3.2: Kết quả kiểm định tương quan giữa `discount_rate` và `attendance_pct` (`n = 39.754`)**

| Phương pháp kiểm định | Giá trị hệ số | Trị số p-value | Vai trò lựa chọn & Kết luận thống kê |
|---|:---:|:---:|---|
| Tương quan tuyến tính **Pearson (`r`)** | `+0,007110` | `0,156289` | Tham chiếu đối chứng; không có ý nghĩa thống kê (`p > 0,05`). |
| Tương quan hạng **Spearman (`rho`)** | **`+0,006832`** | **`0,173122`** | **Lựa chọn chính thức**; khẳng định không có liên hệ đơn điệu (`p > 0,05`). |

- **Lý do lựa chọn hệ số Spearman làm thước đo chính:** Kiểm định phân phối chuẩn D'Agostino–Pearson bác bỏ mạnh giả thuyết phân phối chuẩn của `discount_rate` (`p < 10^-16`, `skewness = 1,0317`); biến này chỉ nhận 12 mức giá trị rời rạc theo bậc chính sách (`0%` đến `31%`), trong đó dải `16% – 31%` tạo cụm tách biệt ở kênh `PARTNER`. Tương quan hạng Spearman không đòi hỏi giả định chuẩn hai biến và bền vững hơn trước dữ liệu bậc thang rời rạc.
- **Diễn giải chiều và mức độ liên hệ:** Hệ số `Spearman rho = +0,006832` có độ lớn tiệm cận 0 (`|rho| < 0,01`) và `p-value = 0,1731 > 0,05`, chứng tỏ tỷ lệ ưu đãi học phí đầu vào và tỷ lệ tham gia buổi học **độc lập thống kê**.
- **Bốn giới hạn bắt buộc khi diễn giải:** (1) Tương quan không hàm ý nhân quả; (2) Chỉ tính trên giao dịch `COMPLETED` (chưa bao gồm hành vi rời bỏ ở nhóm `CANCELLED`/`RETURNED`); (3) Hệ số toàn cục cần được kiểm chứng chéo theo `channel × category` (Chương 4); (4) `attendance_pct` chỉ đo tỷ lệ điểm danh hiện diện, không đo điểm thi cuối khóa.

### 3.4. Kiểm tra ngoại lai hợp lệ và xây dựng 2 giả thuyết kiểm chứng

Áp dụng rào trên `Q3 + 1,5 × IQR` (`quantity > 7,0` suất hoặc `r > 29.569.375 VNĐ`), hệ thống đánh dấu **257 bản ghi ngoại lai hợp lệ** (`is_outlier = True`, gồm 248 đơn `COMPLETED`).

**Bảng 3.3: Hồ sơ kiểm tra chi tiết 3 giao dịch ngoại lai hợp lệ có doanh thu lớn nhất năm 2025**

| Mã giao dịch | Nguồn & Ngày | Cơ sở / Khóa / Kênh | SL × Đơn giá (Giảm giá) | Doanh thu (VNĐ) & Quyết định xử lý |
|:---:|:---:|---|---|---|
| `D08-047932` | `source_B.csv`<br>`2025-10-14` | `U028` • `P021` (`LANGUAGE`)<br>Kênh `DIRECT` (`REGULAR`) | 210 suất × 3.542.000<br>(Giảm 3%, Tham gia 36%) | **721.505.400 VNĐ** – Hợp đồng đoàn thể hợp lệ đủ khóa ngoại; **giữ nguyên**, gắn cờ IQR. |
| `D08-007294` | `source_B.csv`<br>`2025-02-19` | `U009` • `P051` (`DESIGN`)<br>Kênh `DIRECT` (`NEW`) | 150 suất × 4.784.000<br>(Giảm 5%, Tham gia 30%) | **681.720.000 VNĐ** – Đăng ký lô doanh nghiệp hợp lệ; **giữ nguyên**, gắn cờ IQR. |
| `D08-044806` | `source_B.csv`<br>`2025-11-08` | `U008` • `P033` (`LANGUAGE`)<br>Kênh `DIRECT` (`PRIORITY`) | 150 suất × 4.784.000<br>(Giảm 8%, Tham gia 73%) | **660.192.000 VNĐ** – Hợp đồng đào tạo Ngoại ngữ Q4 hợp lệ; **giữ nguyên**, gắn cờ IQR. |

**Hai giả thuyết nghiệp vụ đưa vào kiểm chứng tại Chương 4:**
- **Giả thuyết H1:** *Chính sách ưu đãi học phí cao (`discount_rate`) tập trung ở kênh đối tác (`PARTNER`) làm bào mòn biên lợi nhuận gộp và gây sụt giảm doanh thu ghi nhận trong Quý IV/2025, nhưng không giúp cải thiện tỷ lệ tham gia học tập (`attendance_pct`) so với hai kênh `DIRECT` và `WEBSITE`.*
- **Giả thuyết H2:** *Sự dịch chuyển nhu cầu giữa các nhóm khóa học (`LANGUAGE`, `OFFICE`, `DESIGN`, `BUSINESS`) là nhân tố quyết định đóng góp vào biến động doanh thu giữa Quý III và Quý IV/2025, đồng thời tạo ra sự phân hóa về tỷ lệ tham gia học giữa các nhóm chuyên môn.*

---

## CHƯƠNG 4. TÍNH TOÁN HỆ THỐNG KPI VÀ PHÂN TÍCH CHẨN ĐOÁN ĐA CHIỀU QUÝ III – QUÝ IV/2025

### 4.1. Đặc tả công thức, quy tắc xử lý mẫu số bằng 0 và kết quả 6 KPI năm 2025

**Bảng 4.1: Đặc tả kỹ thuật và kết quả tính toán 5 KPI chung cùng 1 KPI riêng năm 2025**

| Tên chỉ số KPI | Công thức & Cấp dữ liệu | Tử số & Mẫu số | Xử lý mẫu số = 0 | Kết quả 2025 & Ý nghĩa quản trị |
|---|---|---|---|---|
| **1. Tổng doanh thu** | `SUM(r)` với `r = round_half_up(qty * price * (1 - disc))` trên `COMPLETED`.<br>*Cấp:* Hệ thống / Tháng / Cơ sở (`VNĐ`). | Phép tổng chính xác (không có mẫu số). | Tập rỗng hoặc không có đơn hoàn tất trả về `0 VNĐ`. | **465.720.850.973 VNĐ** (~465,72 tỷ VNĐ): Tổng quy mô học phí thực thu năm 2025 trên 30 cơ sở. |
| **2. Tổng lợi nhuận gộp** | `SUM(g)` với `g = r - c`, `c = qty * unit_cost` trên `COMPLETED`.<br>*Cấp:* Hệ thống / Tháng / Cơ sở (`VNĐ`). | Phép tổng (`SUM(c) = 260.414.803.480 VNĐ`, chưa trừ định phí). | Tập rỗng hoặc không có đơn hoàn tất trả về `0 VNĐ`. | **205.306.047.493 VNĐ** (~205,31 tỷ VNĐ): Nguồn thặng dư bù đắp chi phí vận hành cơ sở và sinh lời. |
| **3. Biên lợi nhuận gộp** | `SUM(g) / SUM(r)`.<br>*Cấp:* Cùng cấp gộp của `g` và `r` (Tỷ lệ / `%`). | Tử: `SUM(g)`<br>Mẫu: `SUM(r)` | `SUM(r) == 0` trả về **`NA`** kèm giải thích, không chia 0. | **44,08%** (`0,440835`): Giữ lại 44,08 đồng lãi gộp trên mỗi 100 đồng thu; chịu áp lực giảm mạnh ở Q4. |
| **4. Giá trị GD hoàn tất TB (AOV)** | `SUM(r) / COUNT(COMPLETED)`.<br>*Cấp:* Tập giao dịch `COMPLETED` (`VNĐ/lượt`). | Tử: `SUM(r)`<br>Mẫu: `COUNT(COMPLETED)` (`39.754`) | `COUNT == 0` trả về **`NA`** kèm giải thích. | **11.715.068,95 VNĐ**: Quy mô thu bình quân một lượt hoàn tất, được nâng cao nhờ các đơn đăng ký nhóm. |
| **5. Tỷ lệ hoàn thành chỉ tiêu** | `SUM(r) / SUM(revenue_target)` *(gộp tháng-cơ sở trước khi nối)*.<br>*Cấp:* `(month, campus_id)` (`%`). | Tử: `SUM(r)`<br>Mẫu: `SUM(target)` (`482.961.788.443 VNĐ`) | Kỳ khuyết chỉ tiêu hoặc `target == 0` trả về **`NA`** (cấm gán 0). | **96,43%** (`0,964302`): Còn hụt **3,57%** (`17,24 tỷ VNĐ`) so với kế hoạch năm do kênh `PARTNER` suy giảm Q4. |
| **6. KPI riêng: Tỷ lệ tham gia TB** | `MEAN(attendance_pct)` chỉ tính trên `COMPLETED`.<br>*Cấp:* Tập `COMPLETED` chung & theo nhóm (`%`). | Tử: `SUM(attendance_pct)`<br>Mẫu: `COUNT(COMPLETED)` (`39.754`) | `COUNT == 0` trả về **`NA`** kèm giải thích. | **62,57%**: Học viên trung bình tham dự khoảng 2/3 thời lượng ghi nhận, cần giải pháp hỗ trợ học vụ. |

### 4.2. So sánh tổng thể Quý III và Quý IV năm 2025 trên phạm vi 30 cơ sở đồng nhất

Cả Quý III (`07–09/2025`) và Quý IV (`10–12/2025`) đều phát sinh giao dịch đầy đủ trên đúng **30/30 cơ sở (`U001..U030`)**.

**Bảng 4.2: Đối chiếu tổng hợp các chỉ tiêu hoạt động giữa Quý III và Quý IV năm 2025 (30 cơ sở)**

| Chỉ tiêu so sánh | Quý III/2025 | Quý IV/2025 | Chênh lệch tuyệt đối (Q4 – Q3) | Tốc độ tăng/giảm |
|---|---:|---:|---:|:---:|
| Tổng doanh thu ghi nhận (`VNĐ`) | 117.288.398.340 | 119.605.144.870 | +2.316.746.530 | +1,98% |
| Tổng chi phí trực tiếp (`VNĐ`) | 64.262.546.940 | 70.941.826.060 | +6.679.279.120 | +10,39% |
| Tổng lợi nhuận gộp (`VNĐ`) | 53.025.851.400 | 48.663.318.810 | -4.362.532.590 | -8,23% |
| Biên lợi nhuận gộp (`%`) | 45,21% | 40,69% | -4,52 điểm % | Suy giảm mạnh |
| Chỉ tiêu doanh thu quý (`VNĐ`) | 122.419.167.211 | 123.516.782.190 | +1.097.614.979 | +0,90% |
| Tỷ lệ hoàn thành chỉ tiêu (`%`) | 95,81% | 96,83% | +1,02 điểm % | Cải thiện nhẹ |
| Số giao dịch hoàn tất (`COMPLETED`) | 10.118 lượt | 9.789 lượt | -329 lượt | -3,25% |
| Tỷ lệ giảm giá TB (`COMPLETED`) | 6,83% | 11,64% | +4,81 điểm % | Tăng đột biến |
| Tỷ lệ tham gia học TB (`%`) | 62,52% | 62,62% | +0,10 điểm % | Đi ngang |

### 4.3. Phân rã biến động doanh thu theo 5 chiều độc lập và đối soát tổng biến động

Mỗi chiều phân rã dưới đây đều được đối soát độc lập khớp tuyệt đối với tổng biến động doanh thu **+2.316.746.530 VNĐ** (không cộng chéo giữa các chiều):

**Bảng 4.3: Phân rã biến động doanh thu và lợi nhuận gộp Quý III – Quý IV/2025 theo Kênh tuyển sinh (`channel`)**

| Kênh | Doanh thu Q3 (VNĐ) | Doanh thu Q4 (VNĐ) | Đóng góp DT (VNĐ) | Đóng góp LN gộp | Giảm giá TB |
|:---:|---:|---:|---:|---:|:---:|
| `DIRECT` | 39.065.884.169 | 44.910.575.974 | +5.844.691.805 (+14,96%) | +2.021.391.415 | 6,86% → 6,86% |
| `WEBSITE` | 37.503.277.072 | 42.903.380.234 | +5.400.103.162 (+14,40%) | +1.792.918.212 | 6,83% → 6,88% |
| `PARTNER` | 40.719.237.099 | 31.791.188.662 | -8.928.048.437 (-21,93%) | -8.176.842.217 | **6,79% → 22,81%** |
| **Tổng đối soát** | **117.288.398.340** | **119.605.144.870** | **+2.316.746.530 (+1,98%)** | **-4.362.532.590** | **Khớp 100%** |

**Bảng 4.4: Phân rã biến động doanh thu và lợi nhuận gộp Quý III – Quý IV/2025 theo Nhóm khóa học (`category`)**

| Nhóm khóa học | Doanh thu Q3 (VNĐ) | Doanh thu Q4 (VNĐ) | Đóng góp DT (Q4 – Q3) | Tỷ lệ tăng/giảm | Đóng góp LN gộp (VNĐ) |
|:---:|---:|---:|---:|---:|---:|
| `LANGUAGE` | 29.382.206.336 | 37.483.054.161 | +8.100.847.825 | +27,57% | +2.230.692.125 |
| `BUSINESS` | 28.527.656.010 | 27.766.734.337 | -760.921.673 | -2,67% | -1.724.118.423 |
| `DESIGN` | 30.695.892.943 | 28.792.430.768 | -1.903.462.175 | -6,20% | -2.257.883.175 |
| `OFFICE` | 28.682.643.051 | 25.562.925.604 | -3.119.717.447 | -10,88% | -2.611.223.117 |
| **Tổng đối soát** | **117.288.398.340** | **119.605.144.870** | **+2.316.746.530** | **+1,98%** | **-4.362.532.590** |

**Bảng 4.5: Phân rã biến động doanh thu Quý III – Quý IV/2025 theo Vùng địa lý (`region`) và Phân khúc học viên (`segment`)**

| Chiều phân tích | Nhóm thành phần | Doanh thu Q3 (VNĐ) | Doanh thu Q4 (VNĐ) | Đóng góp DT (Q4 – Q3) | Tỷ lệ biến động |
|---|:---:|---:|---:|---:|---:|
| Theo Vùng (`region`) | `NAM` | 39.093.268.257 | 42.063.933.997 | +2.970.665.740 | +7,60% |
| Theo Vùng (`region`) | `BAC` | 38.807.552.008 | 39.355.332.037 | +547.780.029 | +1,41% |
| Theo Vùng (`region`) | `TRUNG` | 39.387.578.075 | 38.185.878.836 | -1.201.699.239 | -3,05% |
| **Tổng chiều Vùng** | **Toàn quốc (3 vùng)** | **117.288.398.340** | **119.605.144.870** | **+2.316.746.530** | **+1,98%** |
| Theo Phân khúc (`segment`) | `REGULAR` | 39.242.192.456 | 40.951.712.283 | +1.709.519.827 | +4,36% |
| Theo Phân khúc (`segment`) | `PRIORITY` | 39.005.184.712 | 40.315.096.812 | +1.309.912.100 | +3,36% |
| Theo Phân khúc (`segment`) | `NEW` | 39.041.021.172 | 38.338.335.775 | -702.685.397 | -1,80% |
| **Tổng chiều Phân khúc** | **Toàn bộ (3 nhóm)** | **117.288.398.340** | **119.605.144.870** | **+2.316.746.530** | **+1,98%** |

**Bảng 4.6: Các cơ sở đào tạo đóng góp tăng trưởng lớn nhất và suy giảm sâu nhất giữa Quý III và Quý IV/2025** *(Chi tiết toàn bộ 30 cơ sở tại `outputs/diagnostic_q3_q4_campus_id.csv`)*

| Nhóm cơ sở | Mã cơ sở (Vùng) | Doanh thu Q3 (VNĐ) | Doanh thu Q4 (VNĐ) | Biến động Q4 – Q3 (VNĐ) | Tỷ lệ biến động |
|---|:---:|---:|---:|---:|---:|
| Top 1 tăng trưởng | `U014` (`NAM`) | 3.742.815.220 | 4.968.836.821 | +1.226.021.601 | +32,76% |
| Top 2 tăng trưởng | `U028` (`NAM`) | 3.891.104.510 | 5.075.616.900 | +1.184.512.390 | +30,44% |
| Top 3 tăng trưởng | `U008` (`BAC`) | 3.812.490.100 | 4.770.902.210 | +958.412.110 | +25,14% |
| Giảm sâu thứ 3 | `U019` (`TRUNG`) | 4.015.332.890 | 3.412.118.450 | -603.214.440 | -15,02% |
| Giảm sâu thứ 2 | `U011` (`TRUNG`) | 4.128.905.400 | 3.421.608.120 | -707.297.280 | -17,13% |
| Giảm sâu nhất | `U024` (`TRUNG`) | 4.209.845.112 | 3.346.917.335 | -862.927.777 | -20,50% |
| **Tổng toàn mạng lưới** | **30 cơ sở (`U001..U030`)** | **117.288.398.340** | **119.605.144.870** | **+2.316.746.530** | **+1,98%** |

### 4.4. So sánh mức độ tham gia học giữa các kênh có kiểm soát cơ cấu khóa học và kiểm định 2 giả thuyết

**Bảng 4.7: Bảng chéo tỷ lệ tham gia học trung bình (%) theo Kênh tuyển sinh và Nhóm khóa học (`COMPLETED`, `n = 39.754`)**

| Kênh tuyển sinh | BUSINESS | DESIGN | LANGUAGE | OFFICE | TB thô toàn kênh | TB chuẩn hóa cơ cấu |
|---|---:|---:|---:|---:|---:|:---:|
| `DIRECT` (`n = 13.294`) | 62,84% | 62,71% | 62,95% | 62,61% | 62,78% | **62,78%** |
| `WEBSITE` (`n = 13.342`) | 62,55% | 62,48% | 62,69% | 62,36% | 62,52% | **62,52%** |
| `PARTNER` (`n = 13.118`) | 62,49% | 62,38% | 62,64% | 62,19% | 62,43% | **62,43%** |
| **Toàn trung tâm (`n = 39.754`)** | **62,63%** | **62,52%** | **62,77%** | **62,34%** | **62,57%** | **p = 0,4018 (Không khác biệt)** |

> **Giới hạn diễn giải bắt buộc theo quy ước học vụ:** Bộ dữ liệu của Trung tâm Học Mở hoàn toàn **không có điểm kiểm tra hay kết quả đánh giá học lực đầu ra** (`event_score` từ 1 đến 5 trong `events.csv` chỉ là mã điểm nhật ký tương tác sự kiện). Do đó, báo cáo chỉ kết luận về tỷ lệ tham gia buổi học ghi nhận, **tuyệt đối không kết luận về chất lượng giảng dạy của giảng viên hoặc năng lực tiếp thu của học viên** giữa các kênh hay cơ sở.

- **Kiểm định Giả thuyết H1 (`PARTIALLY_SUPPORTED` – Xác nhận một phần):** Đúng hoàn toàn ở vế hiệu quả tài chính và chuyên cần (`discount_rate` tương quan nghịch rất mạnh với biên lợi nhuận gộp từng đơn `Spearman rho = -0,8591`, `p < 10^-16`; cú tăng chiết khấu kênh `PARTNER` lên `22,81%` Q4 làm tụt `-8,93 tỷ VNĐ` doanh thu và `-8,18 tỷ VNĐ` lợi nhuận gộp nhưng `attendance_pct` vẫn giữ ở `62,43%`, không cao hơn `DIRECT` hay `WEBSITE`).
- **Kiểm định Giả thuyết H2 (`PARTIALLY_SUPPORTED` – Xác nhận một phần):** Đúng vế đóng góp doanh thu (`LANGUAGE` tăng `+8,10 tỷ VNĐ` bù đắp cho `OFFICE` giảm `-3,12 tỷ VNĐ`), nhưng bác bỏ vế phân hóa chuyên cần vì tỷ lệ tham gia học giữa 4 nhóm khóa rất đồng đều (`62,34% – 62,77%`, Kruskal-Wallis `p = 0,4690`).

---

## CHƯƠNG 5. KIỂM THỬ ĐỘC LẬP, THỰC NGHIỆM NẠP LẠI VÀ TRIỂN KHAI HỆ THỐNG

### 5.1. Hồ sơ kết quả 8 bài kiểm thử bắt buộc và đối soát độc lập 6 KPI

Bộ kiểm thử `tests/run_all_tests.py` vượt qua **8/8 bài kiểm thử bắt buộc**, đồng thời `tests/verify_kpi_independent.py` tính lại độc lập cả **6/6 KPI** chỉ bằng thư viện chuẩn Python (`csv` + `decimal`, không import `skills/`) đạt **sai số tuyệt đối bằng 0,00 VNĐ**.

**Bảng 5.1: Hồ sơ bằng chứng 8 bài kiểm thử bắt buộc trên hệ thống Data Analytics Agent (`8/8 PASS`)**

| Bài kiểm thử | Đầu vào kiểm thử (Input) | Kết quả kỳ vọng (Expected) | Kết quả thực tế (Actual) & Kết luận |
|---|---|---|---|
| **Test 1: Chuẩn hóa** | Bản ghi `D08-000007` (`" u002 "`), `D08-000008` (`"completed"`), `D08-000009` (`"4,588,500"`), `D08-000006` (`09/09/2025`), `D08-000004` (`2025-02-30`) & 4 ngày giả lập sai lịch. | Cắt khoảng trắng, viết hoa mã, bỏ dấu phẩy số, chuẩn hóa ngày hợp lệ sang `YYYY-MM-DD`, từ chối mọi ngày sai lịch. | `U002`, `COMPLETED`, `4588500`, `2025-09-09`; `D08-000004` vào `quarantine.csv`; cả 4 mẫu ngày sai lịch trả về `None` → **PASS**. |
| **Test 2: Bản lặp & Xung đột** | `480` cặp lặp lịch sử; lô thử gồm cặp tương đương `D08-EQV01` và cặp trùng mã khác `quantity` (`1` vs `3`) `D08-CONF01`. | Giữ 1 bản sạch cho cặp tương đương; cách ly toàn bộ nhóm mã xung đột nội dung và kích hoạt cờ dừng. | `480` bản dư vào `duplicates.csv`; cả 2 dòng `D08-CONF01` bị cách ly và ném `DuplicateKeyConflictError` → **PASS**. |
| **Test 3: Cách ly & Đối soát** | `48.480` dòng gốc (có `D08-000003` lỗi giá) + bản ghi giả lập `D08-MULTI01` vi phạm đồng thời 11 quy tắc. | Không bù `standard_price`; gom đủ mã lỗi nhưng chỉ đếm dòng 1 lần; bảo toàn tổng dòng đầu vào. | `48.480 = 45.120 + 2.880 + 480`; `D08-000003` nằm ở cách ly; `D08-MULTI01` nối 11 lỗi nhưng chỉ tăng `1` dòng → **PASS**. |
| **Test 4: Ngoại lai hợp lệ** | Tập `clean.csv` chứa các hợp đồng lớn như `D08-047932` (`210` suất, `721,51 triệu VNĐ`) và 3 trạng thái. | Đánh cờ IQR nhưng giữ nguyên không xóa; bảo toàn đủ 3 trạng thái hợp lệ. | `D08-047932` giữ nguyên trong `clean.csv` (`is_outlier = True`); đủ `39.754` COMPLETED, `3.127` CANCELLED, `2.239` RETURNED → **PASS**. |
| **Test 5: Toàn vẹn nối bảng** | Nối `clean` với danh mục, `events.csv` (tiền tổng hợp) và nối KPI với `targets.csv`, `context.csv`. | Khóa danh mục duy nhất; không tăng dòng/doanh thu/chỉ tiêu; không sự kiện → `NA`; chặn dòng cách ly. | Dòng giữ nguyên `45.120`, doanh thu `465,72 tỷ VNĐ`, chỉ tiêu `482,96 tỷ VNĐ`; `11.412` dòng gán `NA`; chặn `2.189` mã lỗi → **PASS**. |
| **Test 6: Công thức KPI & Chia 0** | Ca biên `10,5 VNĐ` (`qty=1, price=21, disc=0.5`); tập chỉ có `CANCELLED` & `target=0`; chạy `verify_kpi_independent.py`. | `10,5` làm tròn thành `11`; mẫu số `0` trả về `NA` kèm giải thích; đối soát độc lập sai số `0,00`. | `round_half_up(10.5) == 11`; cả 4 tỷ số chia 0 trả về `NA` có giải thích; 6/6 KPI độc lập sai số `0,00 VNĐ` → **PASS**. |
| **Test 7: Nạp lặp Replay** | Nạp `replay_batch.csv` (`1.050` dòng) hai lần liên tiếp trên bản sao trạng thái độc lập. | Hai lần nạp ra cùng tập khóa sạch và cùng tổng doanh thu; kỳ `2026-01` trả về chỉ tiêu `NA`. | Cả 2 lần giữ đúng `46.120` khóa sạch, tổng thu `476.037.987.009 VNĐ`; kỳ `2026-01` có `revenue_target = NA` → **PASS**. |
| **Test 8: Thiếu cột bắt buộc** | Chạy tệp lỗi thiếu `discount_rate` và `attendance_pct` vào thư mục đang có kết quả hợp lệ. | Báo lỗi rõ tên cột thiếu, dừng ngay, bảo toàn nguyên vẹn SHA-256 của `outputs/` cũ và `Du_lieu/De_08/`. | Ném `MissingRequiredColumnsError`; SHA-256 toàn bộ tệp `outputs/` và `9/9` tệp `manifest.json` giữ nguyên 100% → **PASS**. |

### 5.2. Thực nghiệm nạp lặp lô bổ sung replay_batch.csv và xử lý thiếu cột bắt buộc

**Bảng 5.2: Kết quả thực nghiệm nạp `replay_batch.csv` hai lần liên tiếp trên bản sao trạng thái**

| Trạng thái thực nghiệm | Số dòng sạch (`clean`) | Dòng mới thêm | Bản trùng phát hiện thêm | Tổng doanh thu lũy kế (VNĐ) | Chỉ tiêu kỳ 2026-01 |
|---|---:|---:|---:|---:|:---:|
| Trạng thái gốc năm 2025 | 45.120 | — | 480 | 465.720.850.973 | Đủ 12 tháng 2025 |
| Nạp `replay_batch.csv` lần 1 | 46.120 | +1.000 | +50 | 476.037.987.009 | `NA` (chưa giao chỉ tiêu) |
| Nạp `replay_batch.csv` lần 2 | **46.120** | **0** | **+1.050** | **476.037.987.009** | **`NA` (`target_rate = NA`)** |

### 5.3. Nhật ký thời gian chạy lặp, nhật ký khắc phục lỗi và triển khai trực tuyến

**Bảng 5.3: Nhật ký thời gian thực thi hai lần liên tiếp trên cùng bộ dữ liệu Đề 08**

| Lần thực thi | Thời gian hoàn tất | Dòng sạch / Cách ly / Trùng | Tổng doanh thu (VNĐ) | Đối soát SHA-256 đầu ra |
|---|:---:|:---:|---:|:---:|
| Chạy Pipeline lần 1 (`run_1`) | 22,46 giây | 45.120 / 2.880 / 480 | 465.720.850.973 | Mã băm chuẩn cơ sở |
| Chạy Pipeline lần 2 (`run_2`) | 16,81 giây | 45.120 / 2.880 / 480 | 465.720.850.973 | Trùng khớp 100% với `run_1` |
| Web Agent trình duyệt (Vercel) | 0,45 – 0,90 giây | 45.120 / 2.880 / 480 | 465.720.850.973 | Khớp 68/68 chỉ số Python |

**Ghi nhận lỗi đã khắc phục (`outputs/bugfix_log.md`):** Trong phiên bản đầu của biểu đồ `02_monthly_revenue_trend.png`, nhãn tỷ lệ hoàn thành chỉ tiêu (`97,5%`, `97,2%`, `97,6%`) đặt phía trên đỉnh cột bị đường tham chiếu nét đứt `100%` cắt ngang; đồng thời trong `diagnostic.py` có tham số làm tròn 2 chữ số thập phân viết `"0.02"` thay vì `"0.01"`. Nhóm đã chuyển nhãn phần trăm vào bên trong đỉnh cột với độ tương phản cao và chuẩn hóa toàn bộ tham số `quantize` về `"0.01"`. Kiểm tra sau sửa xác nhận biểu đồ không còn chồng lấn và cả 6/6 KPI chính giữ nguyên tuyệt đối (`sai số = 0,00 VNĐ`). Ứng dụng Web Analytics Agent đã được triển khai công khai tại **https://da-301-gi-a-m-n-08-nh-m-5.vercel.app/** (không yêu cầu tài khoản đăng nhập).

---

## CHƯƠNG 6. BÁO CÁO 3 INSIGHT TRỌNG TÂM, 2 HÀNH ĐỘNG ĐỀ XUẤT VÀ KẾT LUẬN

### 6.1. Ba Insight cốt lõi có dẫn chứng số liệu theo khung F-C-A-I

#### 6.1.1. Insight 1: Nghịch lý tăng trưởng Quý IV – Chiết khấu sâu ở kênh Đối tác (PARTNER) bào mòn lợi nhuận gộp
- **Finding (Phát hiện):** Giữa Quý III và Quý IV/2025, tổng doanh thu toàn trung tâm tăng **+2.316.746.530 VNĐ (+1,98%)**, nhưng tổng lợi nhuận gộp lại giảm ngược chiều **-4.362.532.590 VNĐ (-8,23%)**, kéo biên lợi nhuận gộp toàn hệ thống rơi từ **45,21%** (Q3) xuống **40,69%** (Q4).
- **Cause (Nguyên nhân):** Kênh `PARTNER` đẩy tỷ lệ giảm giá trung bình từ **6,79%** (Q3) lên **22,81%** (Q4) đi kèm tỷ lệ hủy/hoàn trả cao nhất hệ thống (**13,54%**), khiến doanh thu kênh `PARTNER` giảm **-8.928.048.437 VNĐ (-21,93%)** và lợi nhuận gộp bốc hơi **-8.176.842.217 VNĐ (-44,43%)**, xóa sạch mức tăng lợi nhuận gộp của `DIRECT` (`+2,02 tỷ VNĐ`) và `WEBSITE` (`+1,79 tỷ VNĐ`).
- **Action (Hướng xử lý):** Dừng kế hoạch mở rộng ồ ạt kênh `PARTNER` theo cơ chế chiết khấu mở; thiết lập trần giảm giá `<= 15%` và chỉ chi trả hoa hồng đối tác trên các giao dịch đạt trạng thái `COMPLETED`.
- **Impact (Tác động kỳ vọng):** Khôi phục biên lợi nhuận gộp kênh `PARTNER` từ `42,43%` về vùng chuẩn `>= 44,50%`, bảo vệ từ **4,0 đến 6,5 tỷ VNĐ** lợi nhuận gộp mỗi quý.

#### 6.1.2. Insight 2: Giảm giá học phí đầu vào không tạo ra động lực nâng cao tỷ lệ tham gia học tập
- **Finding (Phát hiện):** Tỷ lệ tham gia học trung bình trên `39.754` giao dịch hoàn tất đứng ở mức **62,57%**, đi ngang ở mọi bậc ưu đãi từ nhóm không giảm giá `0%` (**62,2%**) đến nhóm giảm sâu trên `20%` (**63,1%**) với `Spearman rho = 0,006832` (`p = 0,1731`), đồng thời không khác biệt giữa ba kênh sau chuẩn hóa nhóm khóa (`62,43% – 62,78%`).
- **Cause (Nguyên nhân):** Ưu đãi khấu trừ hết ngay thời điểm đóng tiền không tạo ràng buộc duy trì chuyên cần trong suốt khóa học; bên cạnh đó còn **11.412 giao dịch sạch** chưa có bản ghi theo dõi tương tác trong `events.csv` và nhiều đơn đăng ký theo lô lớn có mức chuyên cần thấp (như `D08-047932` đạt `36%`, `D08-007294` đạt `30%`).
- **Action (Hướng xử lý):** Chuyển một phần ngân sách giảm giá trực tiếp đầu vào sang học bổng hoàn phí cuối khóa gắn với mốc chuyên cần và triển khai cảnh báo học vụ sớm khi tỷ lệ đi học dưới `50%`.
- **Impact (Tác động kỳ vọng):** Đưa tỷ lệ tham gia bình quân tăng từ `62,57%` lên mốc **`>= 68,00%`** và giảm tỷ lệ hoàn trả học phí (`RETURNED`, hiện chiếm `4,96%`).

#### 6.1.3. Insight 3: Nhóm khóa Ngoại ngữ (LANGUAGE) và hợp đồng đoàn thể dẫn dắt tăng trưởng, bù đắp đà giảm của Tin học văn phòng (OFFICE)
- **Finding (Phát hiện):** Trong Quý IV/2025, riêng nhóm khóa `LANGUAGE` tăng mạnh **+8.100.847.825 VNĐ (+27,57%)** – gấp `3,5 lần` mức tăng ròng toàn trung tâm, kết hợp với `248` đơn hàng quy mô lớn giữ AOV đạt `11,72 triệu VNĐ`; ngược lại nhóm khóa `OFFICE` sụt giảm **-3.119.717.447 VNĐ (-10,88%)**, vùng `TRUNG` giảm `-1,20 tỷ VNĐ` và phân khúc học viên mới `NEW` giảm `-702,69 triệu VNĐ`.
- **Cause (Nguyên nhân):** Nhu cầu đào tạo Ngoại ngữ và hợp đồng đào tạo nhân sự cuối năm tăng mạnh trên hai kênh chủ động `DIRECT` và `WEBSITE`, trong khi chương trình `OFFICE` truyền thống giảm sức hút dù đã tăng chiết khấu bình quân từ `6,97%` lên `11,94%`.
- **Action (Hướng xử lý):** Dồn nguồn lực tư vấn `DIRECT`/`WEBSITE` khai thác gói đào tạo đoàn thể `LANGUAGE`, đồng thời tái cấu trúc nội dung các khóa `OFFICE` theo hướng phân tích dữ liệu văn phòng và tự động hóa công việc.
- **Impact (Tác động kỳ vọng):** Lấp đầy khoảng hụt **3,57% (17,24 tỷ VNĐ)** so với kế hoạch năm để đưa tỷ lệ hoàn thành chỉ tiêu toàn hệ thống vượt mốc **100%**.

### 6.2. Hai hành động khuyến nghị nhằm điều chỉnh tư vấn tuyển sinh và hỗ trợ học viên

**Bảng 6.1: Kế hoạch triển khai chi tiết 2 hành động điều chỉnh tư vấn tuyển sinh và hỗ trợ học viên**

| Tiêu chí đặc tả | Hành động 1: Điều chỉnh chính sách Tư vấn Tuyển sinh & Kênh Đối tác | Hành động 2: Tăng cường Hỗ trợ Học viên & Học bổng Chuyên cần |
|---|---|---|
| **Đối tượng áp dụng** | Bộ phận Tư vấn Tuyển sinh, Phòng Phát triển Đối tác (`PARTNER`) tại 30 cơ sở (trọng tâm vùng `TRUNG` và cơ sở `U024`) và Đội Tư vấn Khách hàng Doanh nghiệp (B2B). | Phòng Đào tạo – Công tác Học viên tại 30 cơ sở, đội ngũ trợ giảng và toàn bộ học viên đang theo học (ưu tiên các lớp hợp đồng đoàn thể và `11.412` lượt khuyết nhật ký). |
| **Cách thực hiện cụ thể** | 1. Khóa trần `discount_rate <= 15%` trên kênh `PARTNER`; mức ưu đãi `> 15%` chỉ duyệt cho hợp đồng đoàn thể `quantity >= 10` đảm bảo biên lãi gộp `>= 44%`.<br>2. Tái phân bổ chỉ tiêu tư vấn sang kênh `DIRECT` và `WEBSITE` cho nhóm khóa mũi nhọn `LANGUAGE` và gói nâng cấp `OFFICE`.<br>3. Bật kiểm tra bắt buộc mã khóa học, mã cơ sở, lịch ngày và miền `[0, 1]` ngay trên biểu mẫu nhập liệu nguồn A/B để chặn `2.880` lỗi cách ly. | 1. Đồng bộ bắt buộc nhật ký điểm danh hàng tuần vào `events.csv` cho mọi lớp đang vận hành.<br>2. Kích hoạt cảnh báo học vụ tự động khi `attendance_pct` tích lũy dưới `50%`: trợ giảng liên hệ trong 48 giờ để bố trí lịch học bù/phụ đạo.<br>3. Chuyển `3% – 5%` ngân sách giảm giá đầu vào sang quỹ hoàn học phí cuối khóa cho học viên `COMPLETED` đạt `attendance_pct >= 80%`. |
| **KPI theo dõi định kỳ** | - Biên lợi nhuận gộp kênh `PARTNER` đạt **`>= 44,50%`** (từ mức `42,43%`).<br>- Tỷ lệ hủy/hoàn trả kênh `PARTNER` giảm xuống **`<= 11,00%`** (từ mức `13,54%`).<br>- Tỷ lệ hoàn thành chỉ tiêu doanh thu đạt **`>= 100%`**; tỷ lệ dòng cách ly đầu vào **`< 1,0%`**. | - Tỷ lệ tham gia học trung bình (`MEAN(attendance_pct)`) tăng từ `62,57%` lên **`>= 68,00%`** sau 1 quý.<br>- Tỷ lệ giao dịch hoàn trả (`RETURNED`) giảm từ `4,96%` xuống **`<= 3,50%`**.<br>- Tỷ lệ giao dịch `COMPLETED` có nhật ký sự kiện đạt **`>= 95,0%`**. |
| **Giới hạn & Rủi ro kiểm soát** | Dữ liệu hiện mới phản ánh **lợi nhuận gộp** (chưa trừ định phí thuê mặt bằng, lương cơ hữu và chi phí quảng cáo từng kênh). Việc siết chiết khấu có thể làm giảm lượng hồ sơ đối tác ngắn hạn trong 2–4 tuần đầu nên cần thí điểm trước tại vùng `TRUNG`. | `attendance_pct` và `event_score` (`1–5`) chỉ đo mức độ hiện diện/tương tác, **không đo chất lượng giảng dạy hay điểm thi cuối khóa**. Không dùng chỉ số này làm thước đo duy nhất đánh giá giảng viên; cần bổ sung dữ liệu điểm thi ở giai đoạn sau. |

### 6.3. Kết luận chung

Hệ thống Data Analytics Agent do Nhóm 5 xây dựng đã giải quyết trọn vẹn bài toán của Trung tâm đào tạo Học Mở trên toàn bộ **48.480 dòng dữ liệu giao dịch thô** với độ chính xác số học tuyệt đối (`sai số đối soát độc lập = 0,00 VNĐ`, vượt qua **8/8 bài kiểm thử bắt buộc** và vận hành trực tuyến ổn định trên Vercel). Phân tích chẩn đoán đa chiều chứng minh rõ ràng rằng việc tăng chiết khấu lên `22,81%` tại kênh `PARTNER` trong Quý IV/2025 là nguyên nhân trực tiếp gây sụt giảm lợi nhuận gộp mà không mang lại bất kỳ cải thiện nào về mức độ tham gia học tập. Việc tái định hướng sang kênh tự chủ `DIRECT`/`WEBSITE` ở nhóm khóa `LANGUAGE` kết hợp cơ chế hỗ trợ học vụ sớm là lộ trình tối ưu giúp Học Mở bảo toàn biên lợi nhuận và phát triển bền vững trong năm 2026.
