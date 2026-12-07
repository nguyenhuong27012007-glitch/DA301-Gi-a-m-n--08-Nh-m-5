# BÁO CÁO BÀI THI THỰC HÀNH GIỮA MÔN DA301 – ĐỀ SỐ 08
## Xây dựng Data Analytics Agent chẩn đoán doanh thu khóa học và tương tác học viên tại Trung tâm Đào tạo Học Mở

- Giảng viên hướng dẫn: Nguyễn Ngọc Vân Khanh
- Nhóm sinh viên thực hiện: Nhóm 5 (Lớp QTKD 2 – Khóa K25)
- Web trực tuyến: https://da-301-gi-a-m-n-08-nh-m-5.vercel.app/
- Kho mã nguồn GitHub: https://github.com/nguyenhuong27012007-glitch/DA301-Gi-a-m-n--08-Nh-m-5

---

## LỜI MỞ ĐẦU

Trong bối cảnh chuyển đổi số ngành giáo dục và đào tạo kỹ năng nghề nghiệp diễn ra mạnh mẽ, năng lực quản trị dựa trên dữ liệu chính xác đã trở thành yếu tố sống còn đối với các hệ thống đào tạo đa cơ sở. Khi quy mô vận hành mở rộng lên hàng chục điểm đào tạo trên toàn quốc cùng đa kênh tuyển sinh, các phương pháp tổng hợp bảng tính thủ công hoặc hỏi đáp trực tiếp trên mô hình ngôn ngữ lớn dễ dẫn đến sai số làm tròn, nhân bản chỉ tiêu kế hoạch khi ghép nối nhiều bảng và thiếu khả năng truy vết nguồn gốc dữ liệu lỗi.

Xuất phát từ yêu cầu thực tiễn của bài thi thực hành giữa môn DA301 (Đề số 08), Nhóm 5 thực hiện đề tài: "Xây dựng Data Analytics Agent chẩn đoán doanh thu khóa học và tương tác học viên tại Trung tâm đào tạo Học Mở". Hệ thống được thiết kế theo kiến trúc tự chủ 5 tầng tất định 100%, xử lý trực tiếp toàn bộ 48.480 lượt đăng ký từ hai nguồn giao dịch cùng 71.824 lượt nhật ký điểm danh mà không đưa dữ liệu thô vào prompt cho AI tự nhẩm tính. Đồng thời, toàn bộ quy trình 4 kỹ năng chuyên biệt được triển khai đồng bộ trên cả môi trường Python kiểm chứng độc lập và ứng dụng Web Analytics Agent trực tuyến tại địa chỉ https://da-301-gi-a-m-n-08-nh-m-5.vercel.app/.

Mục tiêu cốt lõi của báo cáo là làm sạch lịch sử giao dịch có đối soát bảo toàn tuyệt đối, đo lường chuẩn xác hệ thống 6 chỉ số KPI năm 2025, giải mã nghịch lý biến động doanh thu và lợi nhuận gộp giữa Quý III và Quý IV năm 2025 trên 5 chiều phân tích độc lập, kiểm định mối liên hệ giữa chính sách chiết khấu với mức độ chuyên cần của học viên, từ đó đề xuất các quyết sách quản trị thực thi có dẫn chứng định lượng rõ ràng cho Ban Giám đốc và Phòng Đào tạo.


## PHẦN 1: TỔNG QUAN BÀI TOÁN VÀ KIẾN TRÚC AGENT


### 1.1. Bối cảnh vận hành và bài toán kinh doanh tại Học Mở

Trung tâm đào tạo Học Mở vận hành mạng lưới 30 cơ sở đào tạo (mã U001 đến U030) trải rộng trên ba miền Bắc, Trung, Nam với danh mục 120 khóa học thuộc bốn nhóm chuyên môn: Ngoại ngữ (LANGUAGE), Tin học văn phòng (OFFICE), Thiết kế (DESIGN) và Kinh doanh (BUSINESS). Hoạt động tuyển sinh được triển khai qua ba kênh gồm Trực tiếp tại cơ sở (DIRECT), Website chính thức (WEBSITE) và Đối tác liên kết (PARTNER), phục vụ ba phân khúc học viên gồm Học viên mới (NEW), Học viên thường xuyên (REGULAR) và Học viên ưu tiên/đoàn thể (PRIORITY).

Bài toán kinh doanh đặt ra khi Ban Giám đốc muốn đẩy mạnh kênh Đối tác để mở rộng quy mô doanh thu, trong khi Phòng Đào tạo yêu cầu kiểm chứng mức độ tham gia học tập thực tế (attendance_pct) trước khi phê duyệt ngân sách đầu tư. Điểm nghẽn lớn nhất nằm ở chỗ tập dữ liệu lịch sử năm 2025 gồm 48.480 lượt đăng ký từ hai hệ thống nguồn (source_A.csv và source_B.csv) cùng 71.824 lượt sự kiện điểm danh (events.csv) đang lẫn lộn bản ghi xuất lặp, dị bản định dạng và 6 nhóm lỗi nhập liệu, đồng thời chưa lý giải được nguyên nhân khiến doanh thu Quý IV tăng nhẹ nhưng lợi nhuận gộp lại suy giảm mạnh so với Quý III.

Để giải quyết triệt để bài toán trên, hệ thống Data Analytics Agent của Nhóm 5 hướng tới 4 mục tiêu cụ thể:

- Thiết lập luồng làm sạch và hợp nhất dữ liệu tự động có đối soát bảo toàn dòng 100%, giữ nguyên chế độ chỉ đọc đối với 12 tệp dữ liệu gốc.

- Tính toán chính xác hệ thống thống kê mô tả, kiểm định tương quan và 6 chỉ số KPI năm 2025 bằng số học thập phân chuẩn ROUND_HALF_UP.

- Phân rã độc lập biến động doanh thu Quý III – Quý IV năm 2025 theo 5 chiều và kiểm định định lượng 2 giả thuyết quản trị trọng tâm.

- Vận hành trực tuyến bảng điều khiển Web Agent 5 Tab tích hợp cổng phê duyệt con người (HITL) và hồ sơ 8 kịch bản kiểm thử tự động.


### 1.2. Kiến trúc 5 tầng hệ thống tự chủ và 3 cơ chế kiểm soát an toàn bắt buộc

Kiến trúc của hệ thống Data Analytics Agent được tổ chức thành 5 tầng chức năng tách biệt, kết nối khép kín từ khâu tiếp nhận dữ liệu gốc ở chế độ chỉ đọc đến khâu tính toán trong Sandbox số học cô lập và xuất bản báo cáo (Bảng 1).


*Bảng 1: Đặc tả kiến trúc 5 tầng của hệ thống Data Analytics Agent*

| Tầng kiến trúc | Đầu vào (Input) | Công cụ xử lý | Đầu ra (Output) |
| --- | --- | --- | --- |
| Tầng 1: Tiếp nhận & Kết nối | 12 tập dữ liệu gốc trong Du_lieu/De_08 ở chế độ chỉ đọc | Python csv (utf-8-sig), hashlib SHA-256, PapaParse | Bản ghi thô gắn dấu vết nguồn source_file và source_row |
| Tầng 2: Lập kế hoạch & Điều phối | Trạng thái 4 chốt chất lượng, ngưỡng lỗi cách ly 5,00% | run_pipeline.py (CLI) và React State Machine | Luồng điều khiển tuần tự và tín hiệu GO / STOP / HITL |
| Tầng 3: 4 Kỹ năng chuyên biệt | Dữ liệu đạt khế ước cột, bảng danh mục, events, targets | data_prep, eda_analysis, kpi_engine, diagnostic | Chuỗi xử lý: Làm sạch -> Khám phá -> Tính KPI -> Chẩn đoán |
| Tầng 4: Sandbox số học cô lập | Số lượng, đơn giá, chiết khấu, giá vốn, chỉ tiêu tháng | decimal.Decimal, decimal.js (ROUND_HALF_UP), scipy.stats | Kết quả tài chính và thống kê chính xác đến từng đồng VNĐ |
| Tầng 5: Kiểm soát & Phê duyệt | Tệp kết quả trong outputs/ và phiên tương tác trình duyệt | Cổng HITL, run_all_tests.py, verify_kpi_independent.py | Web Agent 5 Tab trên Vercel, hồ sơ 8/8 test PASS, Báo cáo |

Xuyên suốt quá trình vận hành 5 tầng trên, hệ thống thực thi nghiêm ngặt 3 cơ chế kiểm soát an toàn bắt buộc nhằm loại bỏ rủi ro làm hỏng dữ liệu nguồn hoặc sai lệch số học:

- Cơ chế 01 – Chỉ đọc dữ liệu gốc (Read-only Data Guard): Bảo vệ nguyên vẹn 12 tệp nguồn trong thư mục Du_lieu/De_08 (đối chiếu khớp mã băm SHA-256 trong manifest.json), tuyệt đối không ghi đè tệp gốc hay tự ý lấy giá chuẩn điền bù dữ liệu lỗi.

- Cơ chế 02 – Bắt buộc gọi công cụ tính toán (Deterministic Tool Enforcement): Toàn bộ phép tính doanh thu, giá vốn, lợi nhuận gộp và kiểm định thống kê đều chạy bằng mã lệnh tất định trong Sandbox cô lập, nghiêm cấm mô hình ngôn ngữ tự ước lượng số liệu.

- Cơ chế 03 – Cổng phê duyệt con người (Human-in-the-loop Gate): Khi tỷ lệ bản ghi cách ly vượt ngưỡng an toàn 5,00%, hệ thống tự động tạm dừng sau bước làm sạch để chuyên viên kiểm tra bảng phân rã lỗi trước khi quyết định phê duyệt chạy các bước tiếp theo.


### 1.3. Quy chế 4 chốt kiểm tra chất lượng và cổng phê duyệt con người

Để phân định minh bạch khi nào hệ thống tự động đi tiếp (GO) và khi nào bắt buộc dừng lại chờ con người kiểm tra (STOP / HITL), quy trình thiết lập 4 chốt kiểm tra chất lượng tuần tự giữa các chặng xử lý như trình bày tại Bảng 2.


*Bảng 2: Quy chế vận hành 4 chốt kiểm tra chất lượng hệ thống*

| Chốt kiểm tra | Điều kiện đi tiếp (GO) | Điều kiện dừng (STOP / HITL) | Cơ chế bảo vệ dữ liệu |
| --- | --- | --- | --- |
| Chốt 1: Kiểm tra đầu vào (Input Schema Check) | Đủ 12 trường bắt buộc sau ánh xạ; khóa danh mục units (30), items (120), parties (6.000), events (71.824) duy nhất. | Thiếu cột bắt buộc ([SCHEMA_ERROR]) hoặc bảng danh mục bị trùng khóa chính. | Tự ngắt an toàn ngay lập tức và giữ nguyên 100% kết quả hợp lệ trước đó. |
| Chốt 2: Ngưỡng lỗi & phê duyệt (HITL Gate) | Khớp phương trình bảo toàn dòng; 0 mã xung đột nội dung; tỷ lệ lỗi <= 5,00% hoặc đã được phê duyệt. | Trùng mã khác nội dung (Hard Stop) hoặc tỷ lệ lỗi vượt trần 5% (thực tế Đề 08 là 5,94%). | Cách ly toàn bộ mã xung đột; vượt trần 5% sẽ tạm dừng để chuyên viên thẩm định. |
| Chốt 3: Đối soát tổng kiểm tra (Control Total) | Số giao dịch (45.120), doanh thu (465,72 tỷ) và chỉ tiêu (482,96 tỷ) trước – sau nối khớp 100%. | Phép nối làm tăng số dòng giao dịch, nhân bản chỉ tiêu tháng hoặc hồi sinh dòng cách ly. | Hủy phiên xuất hiện tại, báo lỗi kiểm soát tại bước tiền tổng hợp. |
| Chốt 4: Hợp lý & nghiệm thu (Sanity Check) | Phân rã 5 chiều khớp +2,32 tỷ VNĐ; đối soát độc lập lệch 0 đồng; đạt 8/8 kịch bản kiểm thử. | Tổng thành phần lệch biến động chung Q4 – Q3, nạp lặp bị cộng dồn hoặc lệch KPI độc lập. | Chặn xuất bản báo cáo cuối cùng, đánh dấu FAIL trong hồ sơ kiểm thử. |


### 1.4. Đặc tả kỹ thuật 4 kỹ năng chuyên biệt và phân công nhiệm vụ Nhóm 5

Tầng thực thi nghiệp vụ được mô-đun hóa thành 4 kỹ năng (Skills) độc lập nhưng liên thông chặt chẽ qua hợp đồng dữ liệu 30 cột của tệp clean.csv (Bảng 3). Mọi chỉ số kết xuất từ 4 kỹ năng trên Python và TypeScript đều được kiểm chứng tự động qua công cụ verify_vs_python.ts đạt 68/68 chỉ số khớp tuyệt đối.


*Bảng 3: Đặc tả đầu vào, đầu ra và điều kiện nghiệm thu của 4 kỹ năng chuyên biệt*

| Kỹ năng (Skill) | Đầu vào (Input) | Đầu ra (Output) & Lệnh gọi | Điều kiện kiểm tra nghiệm thu |
| --- | --- | --- | --- |
| Skill 1: Chuẩn bị dữ liệu (data_prep) | source_A.csv, source_B.csv, schema_mapping.json, units, items, parties, events | clean.csv, quarantine.csv, duplicates.csv, quality_report.json (skills/data_prep.py) | Khớp 48.480 = 45.120 + 2.880 + 480; cấm bù standard_price; không sự kiện giữ NA. |
| Skill 2: Khám phá dữ liệu (eda_analysis) | outputs/clean.csv, Du_lieu/De_08/targets.csv | eda_summary.json, top10_outliers.csv, 4 biểu đồ PNG 300 DPI (skills/eda_analysis.py) | Đơn hủy/trả có r=c=g=0; thống kê COMPLETED nêu rõ ddof=1; đủ Pearson và Spearman. |
| Skill 3: Động cơ tính KPI (kpi_engine) | clean.csv, targets.csv, context.csv, units.csv | kpi_summary.json, kpi_monthly_campus.csv 360 dòng (skills/kpi_engine.py) | Tính đúng tỷ số của tổng; không nhân bản chỉ tiêu 482,96 tỷ; mẫu số 0 trả về NA. |
| Skill 4: Chẩn đoán đa chiều (diagnostic) | clean.csv, targets.csv, units.csv | diagnostic_report.json và 6 bảng CSV phân rã Q3-Q4 (skills/diagnostic.py) | Cùng 30 cơ sở Q3-Q4; 5 chiều khớp +2.316.746.530 VNĐ; chuẩn hóa cơ cấu khóa học. |

Khối lượng công việc của dự án được phân công cụ thể cho 5 thành viên Nhóm 5 theo đúng năng lực phụ trách thực tế, đạt mức độ hoàn thành 100% ở tất cả các hạng mục bàn giao (Bảng 4).


*Bảng 4: Phân công nhiệm vụ và mức độ hoàn thành của 5 thành viên Nhóm 5*

| STT | Thành viên | Mảng phụ trách | Hạng mục thực hiện và nội dung giải trình | Hoàn thành |
| --- | --- | --- | --- | --- |
| 1 | Nguyễn Thu Hương (Trưởng nhóm) | Thiết lập Skill, Xây dựng Web | Lập trình 4 Skills tất định, bộ 8 kịch bản kiểm thử độc lập, xây dựng và triển khai Web Agent trên Vercel. | 100% |
| 2 | La Thị Ngọc Anh | Thiết kế Slide | Thiết kế bộ Slide thuyết trình 17 trang, trực quan hóa sơ đồ kiến trúc 5 tầng, 3 cơ chế an toàn và khung F-C-A-I. | 100% |
| 3 | Nguyễn Phương Linh | Soạn báo cáo | Biên soạn Lời mở đầu, Phần 1 (Kiến trúc Agent, 3 cơ chế an toàn, 4 chốt) và Phần 2 (Làm sạch, đối soát dữ liệu). | 100% |
| 4 | Đào Thị Ánh Tuyết | Soạn báo cáo | Biên soạn Phần 3 (Thống kê mô tả EDA, 4 biểu đồ, tương quan Spearman) và Phần 4 (6 KPI, chẩn đoán Q3-Q4). | 100% |
| 5 | Vũ Anh Thư | Soạn báo cáo | Biên soạn Phần 5 (Hồ sơ 8 kịch bản kiểm thử, thực nghiệm Replay, 3 Insight F-C-A-I, 2 Hành động) và Kết luận. | 100% |


## PHẦN 2: CHUẨN BỊ, LÀM SẠCH VÀ HỢP NHẤT DỮ LIỆU


### 2.1. Khảo sát nguồn dữ liệu thô và quy tắc chuẩn hóa định dạng

Dữ liệu giao dịch đầu vào được thu thập từ hai tệp độc lập gồm source_A.csv (24.000 dòng sử dụng tên trường chuẩn) và source_B.csv (24.480 dòng sử dụng hệ tên trường có tiền tố src_ như src_record_id, src_date, src_campus, src_course, src_price), tạo thành tổng cộng 48.480 dòng giao dịch thô. Ngay tại bước đọc tệp, Skill 1 áp dụng tệp cấu hình schema_mapping.json để đồng nhất về đúng 12 trường bắt buộc theo Từ điển dữ liệu, đồng thời gắn nhãn truy vết dòng gốc gồm tên tệp nguồn (source_file) và số thứ tự dòng dữ liệu (source_row, đánh số từ 1 ngay sau dòng tiêu đề).

Qua khảo sát toàn diện 48.480 bản ghi thô, hệ thống phát hiện và chuẩn hóa tự động bốn nhóm dị bản định dạng phổ biến:

- Chuẩn hóa khoảng trắng dư thừa: Cắt bỏ khoảng trắng đầu và cuối chuỗi trên 480 trường mã định danh (ví dụ bản ghi D08-000007 có campus_id từ ' u002 ' chuyển về 'U002').

- Chuẩn hóa chữ in hoa đồng nhất: Chuyển 960 trường mã định danh, kênh tuyển sinh và trạng thái viết thường hoặc hỗn hợp sang chữ in hoa chuẩn (ví dụ D08-000008 từ 'completed' về 'COMPLETED').

- Chuẩn hóa chuỗi số có dấu phẩy: Loại bỏ dấu phẩy phân cách hàng nghìn trên 480 trường đơn giá hợp lệ (ví dụ D08-000009 từ '4,588,500' về '4588500') trước khi chuyển sang kiểu Decimal.

- Chuẩn hóa định dạng ngày tháng: Chuyển đổi 480 bản ghi ngày dạng DD/MM/YYYY hợp lệ trên lịch Dương lịch sang chuẩn ISO YYYY-MM-DD (ví dụ D08-000006 từ '09/09/2025' về '2025-09-09').


### 2.2. Đối soát dòng dữ liệu, khử trùng lặp và cách ly 6 nhóm lỗi vi phạm

Sau bước chuẩn hóa hình thức, hệ thống tiến hành phân loại rạch ròi từng bản ghi theo nguyên tắc bảo toàn tổng số dòng đầu vào và tuyệt đối không tự ý suy diễn hay điền bù giá trị bị thiếu hoặc sai miền hợp lệ. Đối với 480 cặp mã record_id xuất lặp giữa hai nguồn có toàn bộ nội dung nghiệp vụ tương đương 100%, hệ thống giữ lại bản ghi xuất hiện đầu tiên và tách 480 bản dư sang tệp duplicates.csv kèm tham chiếu rõ dòng được giữ (kept_source_file, kept_source_row). Trường hợp phát sinh mã trùng nhưng xung đột nội dung sẽ bị cách ly toàn bộ nhóm mã và kích hoạt cờ dừng khẩn cấp.

Đối với kiểm tra miền giá trị và khóa ngoại, hệ thống phát hiện 2.880 bản ghi vi phạm (chiếm 5,94% tổng số dòng đầu vào, vượt ngưỡng 5,00% nên tự động kích hoạt Cổng phê duyệt con người tại Chốt 2). Toàn bộ 2.880 dòng lỗi phân bổ vào 6 nhóm nguyên nhân (mỗi nhóm 480 dòng) và mỗi bản ghi vi phạm nhiều quy tắc chỉ được đếm đúng một lần duy nhất trong phương trình đối soát (Bảng 5). Đặc biệt, với 480 dòng có đơn giá không phải số như D08-000003 (unit_price = not_available), hệ thống cách ly hoàn toàn và không lấy giá niêm yết standard_price trong bảng items.csv để điền thay thế.


*Bảng 5: Đối soát bảo toàn dòng dữ liệu và phân rã 6 nhóm nguyên nhân cách ly*

| Phân nhóm đối soát / Mã lý do lỗi | Số dòng | Tỷ lệ (%) | Bản ghi minh họa & Quy tắc xử lý tất định |
| --- | --- | --- | --- |
| Tổng số dòng giao dịch thô đầu vào (source_A + source_B) | 48.480 | 100,00% | 24.000 dòng source_A.csv + 24.480 dòng source_B.csv |
| 1. Tập bản ghi sạch hợp lệ (outputs/clean.csv) | 45.120 | 93,07% | 39.754 COMPLETED + 3.127 CANCELLED + 2.239 RETURNED |
| 2. Tập bản dư xuất lặp tương đương (outputs/duplicates.csv) | 480 | 0,99% | Giữ bản đầu tiên, lưu dấu vết dòng gốc của bản dư |
| 3. Tập bản ghi cách ly vi phạm (outputs/quarantine.csv) | 2.880 | 5,94% | Vượt ngưỡng 5,00% -> kích hoạt Chốt 2 chờ phê duyệt |
|    - INVALID_FK_COURSE_ID (Sai mã khóa học) | 480 | 0,99% | VD: D08-000001 (course_id = UNKNOWN ngoài items.csv) |
|    - NON_POSITIVE_QUANTITY (Số lượng <= 0) | 480 | 0,99% | VD: D08-000002 (quantity = 0, không coi là hoàn trả) |
|    - INVALID_UNIT_PRICE_NUMBER (Đơn giá dạng chữ) | 480 | 0,99% | VD: D08-000003 (not_available, cấm bù standard_price) |
|    - INVALID_RECORD_DATE (Ngày sai lịch Dương lịch) | 480 | 0,99% | VD: D08-000004 (2025-02-30 không tồn tại trên lịch) |
|    - OUT_OF_RANGE_DISCOUNT_RATE (Giảm giá ngoài [0, 1]) | 480 | 0,99% | VD: D08-000005 (discount_rate = 1.2 vượt 100%) |
|    - MISSING_CAMPUS_ID (Khuyết mã cơ sở đào tạo) | 480 | 0,99% | VD: D08-000100 (trường campus_id để trống) |


### 2.3. Xử lý ngoại lai hợp lệ theo IQR và kỷ luật tiền tổng hợp khi ghép nối

Trên tập 45.120 bản ghi sạch, hệ thống bảo toàn nguyên vẹn cả ba trạng thái giao dịch hợp lệ gồm Hoàn tất (COMPLETED: 39.754 dòng), Đã hủy (CANCELLED: 3.127 dòng) và Hoàn trả (RETURNED: 2.239 dòng). Khi quét quy tắc khoảng tứ phân vị Q3 + 1,5 x IQR (số lượng đăng ký trên 7 suất hoặc doanh thu đơn hoàn tất vượt 29.569.375 VNĐ), hệ thống phát hiện 257 bản ghi ngoại lai hợp lệ (gồm 248 đơn COMPLETED). Đây là các hợp đồng đào tạo đoàn thể doanh nghiệp có đầy đủ khóa ngoại hợp lệ nên được gắn cờ is_outlier = True và giữ nguyên 100% trong bảng sạch mà không tự ý cắt bỏ.

Trong khâu hợp nhất dữ liệu đa bảng, thách thức kỹ thuật trọng tâm là tệp nhật ký sự kiện events.csv chứa 71.824 dòng (quan hệ nhiều sự kiện trên một record_id) và bao gồm cả sự kiện của 2.189 mã giao dịch đã bị cách ly. Hệ thống thực hiện tiền tổng hợp (pre-aggregation) bảng events.csv theo record_id về 35.897 dòng duy nhất trước khi nối trái (LEFT JOIN) vào bảng sạch clean.csv. Nhờ đó, 11.412 giao dịch sạch chưa phát sinh điểm danh được ghi nhận event_count = 0 và giữ nguyên event_score_mean = NA (tuyệt đối không gán điểm 0 làm méo trung bình), đồng thời 2.189 mã giao dịch lỗi không bị kéo ngược trở lại tập sạch (Bảng 6).


*Bảng 6: Kiểm chứng toàn vẹn số dòng và doanh thu trước và sau khi ghép nối*

| Hạng mục kiểm định ghép nối | Trước ghép nối | Sau ghép nối | Trạng thái đối soát |
| --- | --- | --- | --- |
| Khóa chính danh mục (units / items / parties / events) | 30 / 120 / 6.000 / 71.824 | 100% khóa duy nhất | Không trùng khóa chính |
| Tổng số dòng giao dịch sạch trong clean.csv | 45.120 dòng | 45.120 dòng | Khớp 100% (không nhân dòng) |
| Tổng doanh thu học phí ghi nhận năm 2025 | 465.720.850.973 VNĐ | 465.720.850.973 VNĐ | Sai lệch 0 VNĐ |
| Đơn sạch chưa có nhật ký tương tác events.csv | 11.412 giao dịch | event_score_mean = NA | Bảo toàn NA (không gán 0) |
| Mã giao dịch cách ly xuất hiện trong events.csv | 2.189 mã giao dịch | 0 mã lọt vào clean.csv | Chặn 100% dòng cách ly |
| Tổng chỉ tiêu kế hoạch nối từ targets.csv (360 dòng) | 482.961.788.443 VNĐ | 482.961.788.443 VNĐ | Không nhân bội chỉ tiêu |


## PHẦN 3: PHÂN TÍCH KHÁM PHÁ DỮ LIỆU VÀ TƯƠNG QUAN


### 3.1. Thống kê mô tả doanh thu hoàn tất và giải thích chỉ số

Theo quy ước hạch toán của Trung tâm Học Mở, chỉ các giao dịch có trạng thái COMPLETED mới phát sinh doanh thu thực thu r = round_half_up(quantity x unit_price x (1 - discount_rate)), trong khi các đơn CANCELLED và RETURNED có doanh thu, giá vốn và lợi nhuận gộp bằng 0. Phân tích thống kê mô tả trên toàn bộ 39.754 giao dịch hoàn tất năm 2025 với quy ước độ lệch chuẩn mẫu hiệu chỉnh bậc tự do ddof = 1 (chia cho n - 1) được tổng hợp chi tiết tại Bảng 7.


*Bảng 7: Thống kê mô tả doanh thu giao dịch hoàn tất năm 2025 theo quy ước ddof = 1*

| Chỉ số thống kê mô tả | Giá trị tính toán | Đơn vị | Ý nghĩa phản ánh thực tế vận hành tại Học Mở |
| --- | --- | --- | --- |
| Số lượng giao dịch hoàn tất (count) | 39.754 | Giao dịch | Quy mô lượt đăng ký hoàn thành khóa học trong năm 2025 |
| Trung bình cộng (mean) | 11.715.068,95 | VNĐ | Doanh thu bình quân mỗi đơn hoàn tất (465,72 tỷ / 39.754) |
| Trung vị (median / P50) | 10.094.700,00 | VNĐ | Mốc giữa phân phối: 50% đơn hoàn tất thu từ 10,09 triệu trở xuống |
| Độ lệch chuẩn mẫu (std, ddof = 1) | 16.726.674,96 | VNĐ | Mức phân tán rộng (CV = 142,78%), lớn hơn cả số trung bình |
| Giá trị nhỏ nhất (min) | 1.507.650 | VNĐ | Đơn lẻ 1 học viên có học phí gốc thấp và mức giảm giá 31% |
| Giá trị lớn nhất (max) | 721.505.400 | VNĐ | Hợp đồng đoàn thể lớn nhất D08-047932 (210 học viên Ngoại ngữ) |
| Tứ phân vị thứ nhất (P25 / Q1) | 5.571.750,00 | VNĐ | 25% giao dịch đầu phân phối có mức thu dưới 5,57 triệu VNĐ |
| Tứ phân vị thứ ba (P75 / Q3) | 15.170.800,00 | VNĐ | 75% giao dịch có mức thu không vượt quá 15,17 triệu VNĐ |
| Khoảng tứ phân vị (IQR = Q3 - Q1) | 9.599.050,00 | VNĐ | 50% giao dịch cốt lõi tập trung trong dải 5,57 - 15,17 triệu VNĐ |
| Hệ số bất đối xứng (skewness) | 23,2880 | Hệ số | Phân phối lệch phải rất mạnh do đuôi hợp đồng đào tạo theo lô |

Giải thích sự chênh lệch giữa trung bình (mean) với trung vị (median) và ý nghĩa của độ lệch chuẩn (std): Số liệu thực tế cho thấy giá trị trung bình (11.715.068,95 VNĐ) cao hơn trung vị (10.094.700,00 VNĐ) tới 1.620.368,95 VNĐ, tương ứng mức chênh +16,05%. Nguyên nhân trực tiếp là cấu trúc doanh thu của Học Mở gồm hai phân khúc khác biệt: đại đa số giao dịch bán lẻ cá nhân chỉ đăng ký từ 1 đến 4 học viên (nằm gọn quanh trung vị 10,09 triệu VNĐ), nhưng toàn hệ thống có 248 đơn hoàn tất vượt ngưỡng ngoại lai trên IQR (29.569.375 VNĐ), trong đó các hợp đồng doanh nghiệp đăng ký từ 8 đến 210 học viên đạt giá trị tới 721,51 triệu VNĐ. Chính nhóm đơn quy mô lớn hợp lệ này đã kéo tâm trọng lực số học (mean) dịch chuyển mạnh về phía đuôi phải.

Đồng thời, độ lệch chuẩn mẫu std đạt 16.726.674,96 VNĐ (tương ứng hệ số biến thiên CV = 142,78%) vượt xa giá trị trung bình, phản ánh độ phân tán rất cao của quy mô thu học phí trên mỗi giao dịch (Biểu đồ 1). Do đó, trong công tác điều hành thực tiễn, Ban Giám đốc không nên dùng chung con số AOV 11,72 triệu VNĐ làm định mức áp cho tư vấn viên bán lẻ cá nhân mà cần tách riêng chỉ tiêu mảng học viên lẻ (tham chiếu theo median 10,09 triệu VNĐ) và mảng hợp đồng đào tạo đoàn thể B2B.


![Biểu đồ 1: Phân phối doanh thu giao dịch hoàn tất năm 2025 trên vùng trọng tâm và thang Log10](outputs/charts/01_revenue_distribution.png)
*Biểu đồ 1: Phân phối doanh thu giao dịch hoàn tất năm 2025 trên vùng trọng tâm và thang Log10*


### 3.2. Xu hướng doanh thu và hoàn thành chỉ tiêu 12 tháng năm 2025

Quan sát diễn biến theo thời gian qua 12 tháng năm 2025 trên Biểu đồ 2, doanh thu học phí ghi nhận hằng tháng duy trì sự ổn định trong biên độ từ 36,16 tỷ VNĐ (tháng 02/2025) đến đỉnh cao nhất 40,97 tỷ VNĐ (tháng 10/2025). Tuy nhiên, đường doanh thu thực hiện luôn nằm thấp hơn nhẹ so với đường chỉ tiêu kế hoạch tháng ở cả 12 kỳ, khiến tỷ lệ hoàn thành chỉ tiêu dao động trong khoảng 94,3% (tháng 07/2025) đến 97,6% (tháng 10/2025), tính chung cả năm đạt 96,43%.


![Biểu đồ 2: Xu hướng doanh thu thực hiện, chỉ tiêu kế hoạch và tỷ lệ hoàn thành 12 tháng năm 2025](outputs/charts/02_monthly_revenue_trend.png)
*Biểu đồ 2: Xu hướng doanh thu thực hiện, chỉ tiêu kế hoạch và tỷ lệ hoàn thành 12 tháng năm 2025*

Đáng chú ý, giai đoạn chuyển tiếp từ Quý III (tháng 07–09/2025, tổng thu 117,29 tỷ VNĐ) sang Quý IV (tháng 10–12/2025, tổng thu 119,61 tỷ VNĐ) ghi nhận nhịp phục hồi về quy mô doanh thu ở tháng 10 và tháng 12 (+1,98%), nhưng ẩn chứa sự đảo chiều mạnh về biên lợi nhuận giữa các kênh tuyển sinh cần được giải phẫu sâu tại Phần 4.


### 3.3. Đối sánh doanh thu và chuyên cần theo kênh và nhóm khóa học

Biểu đồ 3 đặt cạnh nhau quy mô doanh thu cả năm 2025 và tỷ lệ tham gia học trung bình trên hai chiều Kênh tuyển sinh và Nhóm khóa học. Xét theo kênh, kênh Trực tiếp (DIRECT) dẫn đầu với 161,11 tỷ VNĐ (34,59% tổng thu), theo sau là kênh Website với 155,77 tỷ VNĐ (33,45%) và xếp cuối là kênh Đối tác (PARTNER) với 148,84 tỷ VNĐ (31,96%). Xét theo nhóm chuyên môn, nhóm Ngoại ngữ (LANGUAGE) tạo doanh thu lớn nhất đạt 122,07 tỷ VNĐ, kế đến là Thiết kế (118,57 tỷ VNĐ), Kinh doanh (115,05 tỷ VNĐ) và thấp nhất là Tin học văn phòng (110,03 tỷ VNĐ).


![Biểu đồ 3: So sánh doanh thu ghi nhận và tỷ lệ tham gia học trung bình theo kênh và nhóm khóa học](outputs/charts/03_channel_category_comparison.png)
*Biểu đồ 3: So sánh doanh thu ghi nhận và tỷ lệ tham gia học trung bình theo kênh và nhóm khóa học*

Trái ngược với sự phân hóa rõ rệt về quy mô doanh thu, đường biểu diễn tỷ lệ tham gia học trung bình (attendance_pct) lại đi ngang gần như tuyệt đối quanh ngưỡng 62,34% đến 62,78% ở cả ba kênh tuyển sinh lẫn bốn nhóm khóa học. Phát hiện trực quan này bác bỏ nhận định cảm tính rằng học viên đến từ kênh Đối tác hay một nhóm khóa học đặc thù có mức độ chuyên cần vượt trội hơn phần còn lại.


### 3.4. Kiểm định tương quan ưu đãi – chuyên cần và ngoại lai lớn nhất

Nhằm trả lời câu hỏi liệu việc giảm giá học phí sâu có khích lệ học viên tham gia lớp học đầy đủ hơn hay không, hệ thống kiểm định trên toàn bộ n = 39.754 cặp quan sát hợp lệ thuộc tập COMPLETED (Biểu đồ 4 và Bảng 8). Do biến tỷ lệ giảm giá (discount_rate) chỉ nhận 12 mức rời rạc theo chính sách ưu đãi (từ 0% đến 31%) và bác bỏ giả thuyết phân phối chuẩn (kiểm định D'Agostino-Pearson p < 10^-16, skewness = 1,0317), hệ số tương quan hạng Spearman được lựa chọn làm thước đo chính thức thay vì chỉ dựa vào tương quan tuyến tính Pearson.


![Biểu đồ 4: Mối quan hệ giữa tỷ lệ giảm giá học phí và mức độ tham gia học tập của học viên](outputs/charts/04_discount_vs_attendance.png)
*Biểu đồ 4: Mối quan hệ giữa tỷ lệ giảm giá học phí và mức độ tham gia học tập của học viên*


*Bảng 8: Mức độ chuyên cần theo 5 bậc ưu đãi học phí và kết quả kiểm định tương quan*

| Bậc ưu đãi / Phép kiểm định | Số đơn hoàn tất | Chuyên cần TB (%) | Trung vị (%) | Kết quả kiểm định & Diễn giải |
| --- | --- | --- | --- | --- |
| Bậc 1: 0% (Không giảm giá) | 6.663 | 62,21% | 62,00% | Nền tham chiếu không áp dụng chiết khấu |
| Bậc 2: 1% - 5% (Ưu đãi nhẹ) | 11.018 | 62,64% | 63,00% | Dao động ngẫu nhiên quanh mức trung bình chung |
| Bậc 3: 6% - 10% (Ưu đãi vừa) | 11.069 | 62,68% | 63,00% | Không xuất hiện xu hướng tăng chuyên cần |
| Bậc 4: 11% - 20% (Ưu đãi cao) | 7.721 | 62,53% | 63,00% | Đi ngang bất chấp biên lợi nhuận giảm mạnh |
| Bậc 5: Trên 20% (Ưu đãi sâu 21% - 31%) | 3.283 | 62,79% | 63,00% | Tập trung ở kênh Đối tác Q4, chuyên cần giữ ~62,8% |
| Tương quan tuyến tính Pearson (r) | 39.754 | r = +0,007110 | p = 0,1563 | Tham chiếu đối chứng: không có ý nghĩa thống kê |
| Tương quan hạng Spearman (rho) | 39.754 | rho = +0,006832 | p = 0,1731 | Thước đo chính: độc lập thống kê (p > 0,05) |

Kết quả Spearman rho = +0,006832 với trị số p = 0,1731 (> 0,05) chứng minh không tồn tại mối liên hệ đơn điệu có ý nghĩa thống kê giữa mức ưu đãi học phí đầu vào và tỷ lệ tham gia lớp học. Khi diễn giải kết quả này, báo cáo tuân thủ 4 giới hạn phương pháp luận: (1) Tương quan bằng không chỉ phản ánh sự độc lập thống kê, không thay thế thí nghiệm nhân quả có đối chứng; (2) Phép đo thực hiện trên tập COMPLETED nên chưa bao hàm hành vi bỏ học hoàn toàn của nhóm CANCELLED và RETURNED; (3) Cần kiểm soát thêm biến nhiễu kênh và nhóm khóa học qua bảng chéo ở Phần 4; (4) Biến attendance_pct chỉ đo tỷ lệ điểm danh, không phản ánh năng lực tiếp thu hay chất lượng giảng dạy.

Bên cạnh đó, để kiểm chứng bản chất của đuôi phân phối lệch phải, Bảng 9 trích xuất 5 giao dịch ngoại lai hợp lệ lớn nhất trong tổng số 248 đơn COMPLETED vượt rào trên IQR (danh sách đầy đủ 10 đơn được lưu tại outputs/top10_outliers.csv). Toàn bộ các giao dịch này đều là hợp đồng đào tạo đoàn thể từ 150 đến 210 học viên, đầy đủ khóa ngoại hợp lệ nên bắt buộc giữ nguyên để phản ánh đúng doanh thu B2B.


*Bảng 9: Năm giao dịch ngoại lai hợp lệ có giá trị doanh thu lớn nhất năm 2025*

| Hạng | Mã đơn | Cơ sở & Nhóm khóa | Kênh & Nhóm | Quy mô & Đơn giá | Doanh thu (VNĐ) |
| --- | --- | --- | --- | --- | --- |
| 1 | D08-047932 | U028 - LANGUAGE (P021) | DIRECT - REGULAR | 210 suất x 3.542.000 (-3%) | 721.505.400 |
| 2 | D08-007294 | U009 - DESIGN (P051) | DIRECT - NEW | 150 suất x 4.784.000 (-5%) | 681.720.000 |
| 3 | D08-044806 | U008 - LANGUAGE (P033) | DIRECT - PRIORITY | 150 suất x 4.784.000 (-8%) | 660.192.000 |
| 4 | D08-021105 | U014 - BUSINESS (P092) | WEBSITE - REGULAR | 140 suất x 4.922.000 (-5%) | 654.626.000 |
| 5 | D08-039418 | U028 - LANGUAGE (P019) | DIRECT - REGULAR | 150 suất x 4.554.000 (-8%) | 628.452.000 |

Từ kết quả khám phá dữ liệu trên, Nhóm 5 xác lập hai giả thuyết nghiệp vụ để đưa vào kiểm định chẩn đoán tại Phần 4:

- Giả thuyết H1 (Kênh Đối tác bào mòn lợi nhuận): Chính sách tăng mạnh tỷ lệ chiết khấu tại kênh Đối tác (PARTNER) trong Quý IV/2025 làm suy giảm nghiêm trọng lợi nhuận gộp và doanh thu thực thu, nhưng không tạo ra sự cải thiện nào về mức độ chuyên cần của học viên.

- Giả thuyết H2 (Nhóm khóa học Ngoại ngữ dẫn dắt): Sự dịch chuyển nhu cầu sang nhóm khóa Ngoại ngữ (LANGUAGE) là động lực chính giúp doanh thu Quý IV giữ đà tăng dương để bù đắp suy giảm của nhóm Tin học văn phòng (OFFICE), song mức độ chuyên cần không khác biệt giữa 4 nhóm khóa.


## PHẦN 4: HỆ THỐNG CHỈ SỐ KPI VÀ CHẨN ĐOÁN ĐA CHIỀU Q3–Q4


### 4.1. Hệ thống 6 chỉ số KPI năm 2025 và kỷ luật chống nhân bản

Skill 3 (kpi_engine) thực hiện tính toán 5 chỉ số KPI tài chính chung và 1 chỉ số KPI học vụ riêng trên phạm vi toàn hệ thống, theo từng tháng và theo từng cặp tháng – cơ sở (360 dòng tại outputs/kpi_monthly_campus.csv). Để ngăn chặn triệt để sai lầm nhân bội chỉ tiêu kế hoạch khi ghép bảng giao dịch với bảng targets.csv, hệ thống bắt buộc gom nhóm tổng doanh thu, giá vốn và lợi nhuận gộp về đúng hạt độ (month, campus_id) trước khi nối với chỉ tiêu doanh thu tháng (482.961.788.443 VNĐ). Đồng thời, mọi chỉ số tỷ lệ đều được tính bằng tỷ số của tổng (SUM / SUM) thay vì trung bình cộng giản đơn của các tỷ lệ thành phần (Bảng 10).


*Bảng 10: Tổng hợp 6 chỉ số KPI toàn hệ thống năm 2025 và quy tắc xử lý biên*

| Chỉ số KPI | Công thức chuẩn xác | Kết quả năm 2025 | Quy tắc mẫu số = 0 | Giải thích ý nghĩa quản trị |
| --- | --- | --- | --- | --- |
| 1. Tổng doanh thu (VNĐ) | SUM(r) trên đơn COMPLETED | 465.720.850.973 | Không có đơn -> 0 VNĐ | Quy mô học phí thực thu toàn mạng lưới 30 cơ sở năm 2025 |
| 2. Tổng LN gộp (VNĐ) | SUM(g) = SUM(r - c) | 205.306.047.493 | Không có đơn -> 0 VNĐ | Thặng dư trực tiếp sau giá vốn 260,41 tỷ (chưa trừ định phí) |
| 3. Biên lợi nhuận gộp | SUM(g) / SUM(r) | 44,08% (0,440835) | SUM(r) = 0 -> trả về NA | Mỗi 100 đồng doanh thu giữ lại 44,08 đồng lợi nhuận gộp |
| 4. Đơn hoàn tất TB (VNĐ) | SUM(r) / COUNT(39.754) | 11.715.068,95 | COUNT = 0 -> trả về NA | Sức mua trung bình một lượt hoàn tất, nâng bởi đơn đoàn thể |
| 5. Hoàn thành chỉ tiêu | SUM(r) / SUM(target 482,96 tỷ) | 96,43% (0,964302) | Chưa giao -> trả về NA | Còn hụt 3,57% (17,24 tỷ VNĐ) so với kế hoạch năm 2025 |
| 6. Tham gia học TB | MEAN(attendance_pct) | 62,57% | COUNT = 0 -> trả về NA | Học viên hoàn tất tham dự trung bình gần 2/3 thời lượng |


### 4.2. Nghịch lý doanh thu và lợi nhuận gộp giữa Quý III và Quý IV năm 2025

Trước khi so sánh hai quý cuối năm, Skill 4 xác minh phạm vi hoạt động giữa Quý III (tháng 07–09/2025) và Quý IV (tháng 10–12/2025) đồng nhất tuyệt đối trên cả 30/30 cơ sở đào tạo (U001..U030). Số liệu đối chiếu tại Bảng 11 phơi bày nghịch lý cốt lõi: mặc dù tổng doanh thu Quý IV tăng nhẹ +2.316.746.530 VNĐ (+1,98%), tổng chi phí trực tiếp lại phình thêm +6.679.279.120 VNĐ (+10,39%) do khối lượng suất học bán dưới mức chiết khấu sâu tăng mạnh, làm tổng lợi nhuận gộp sụt giảm ngược chiều -4.362.532.590 VNĐ (-8,23%) và kéo biên lợi nhuận gộp toàn hệ thống rơi 4,52 điểm phần trăm từ 45,21% xuống chỉ còn 40,69%.


*Bảng 11: Đối chiếu các chỉ tiêu tài chính và chuyên cần giữa Quý III và Quý IV năm 2025*

| Chỉ tiêu đối chiếu (30 cơ sở) | Quý III/2025 | Quý IV/2025 | Chênh lệch (Q4 - Q3) | Tỷ lệ biến động |
| --- | --- | --- | --- | --- |
| Tổng doanh thu học phí ghi nhận (VNĐ) | 117.288.398.340 | 119.605.144.870 | +2.316.746.530 | +1,98% |
| Tổng chi phí trực tiếp giảng dạy (VNĐ) | 64.262.546.940 | 70.941.826.060 | +6.679.279.120 | +10,39% |
| Tổng lợi nhuận gộp (VNĐ) | 53.025.851.400 | 48.663.318.810 | -4.362.532.590 | -8,23% |
| Biên lợi nhuận gộp (%) | 45,21% | 40,69% | -4,52 điểm % | Suy giảm mạnh |
| Chỉ tiêu doanh thu kế hoạch quý (VNĐ) | 122.419.167.211 | 123.516.782.190 | +1.097.614.979 | +0,90% |
| Tỷ lệ hoàn thành chỉ tiêu quý (%) | 95,81% | 96,83% | +1,02 điểm % | Cải thiện nhẹ |
| Số lượt giao dịch hoàn tất (COMPLETED) | 10.118 | 9.789 | -329 lượt | -3,25% |
| Tỷ lệ giảm giá học phí trung bình (%) | 6,83% | 11,64% | +4,81 điểm % | Tăng đột biến |
| Tỷ lệ tham gia học trung bình (%) | 62,52% | 62,62% | +0,10 điểm % | Đi ngang |


### 4.3. Phân rã độc lập biến động doanh thu Q3 – Q4 theo 5 chiều

Để chỉ đích danh đơn vị, kênh và nhóm sản phẩm tạo ra biến động giữa hai quý, hệ thống thực hiện phân rã độc lập trên từng chiều trong 5 chiều phân tích (channel, category, region, segment và campus_id). Nguyên tắc bất di bất dịch là tổng biến động của các phần tử trong mỗi chiều đều đối soát khớp tuyệt đối +2.316.746.530 VNĐ doanh thu và -4.362.532.590 VNĐ lợi nhuận gộp, tuyệt đối không cộng gộp đóng góp xuyên chiều (Bảng 12).


*Bảng 12: Tổng hợp phân rã biến động doanh thu và lợi nhuận gộp Q4 so với Q3 theo 5 chiều độc lập*

| Chiều | Thành phần phân tích | DT Quý III (VNĐ) | DT Quý IV (VNĐ) | Chênh lệch DT (VNĐ) | Chênh lệch LN (VNĐ) |
| --- | --- | --- | --- | --- | --- |
| 1. Kênh | DIRECT (Trực tiếp +14,96%) | 39.065.884.169 | 44.910.575.974 | +5.844.691.805 | +2.021.300.145 |
| 1. Kênh | WEBSITE (Trực tuyến +14,40%) | 37.503.277.072 | 42.903.380.234 | +5.400.103.162 | +1.793.009.482 |
| 1. Kênh | PARTNER (-21,93%, CK 22,81%) | 40.719.237.099 | 31.791.188.662 | -8.928.048.437 | -8.176.842.217 |
| 2. Khóa | LANGUAGE (+27,57%, 349,7% ròng) | 29.382.206.336 | 37.483.054.161 | +8.100.847.825 | +1.930.876.105 |
| 2. Khóa | BUSINESS (Kinh doanh -2,67%) | 28.527.656.010 | 27.766.734.337 | -760.921.673 | -1.555.601.573 |
| 2. Khóa | DESIGN (Thiết kế -6,20%) | 30.695.892.943 | 28.792.430.768 | -1.903.462.175 | -2.153.778.075 |
| 2. Khóa | OFFICE (-10,88%, CK 11,94%) | 28.682.643.051 | 25.562.925.604 | -3.119.717.447 | -2.584.029.047 |
| 3. Vùng | Miền Nam (NAM +7,82%) | 37.982.332.319 | 40.952.998.059 | +2.970.665.740 | -1.578.351.540 |
| 3. Vùng | Miền Bắc (BAC +1,39%) | 39.340.279.758 | 39.888.059.787 | +547.780.029 | -1.123.346.151 |
| 3. Vùng | Miền Trung (TRUNG -3,01%) | 39.965.786.263 | 38.764.087.024 | -1.201.699.239 | -1.660.834.899 |
| 4. Nhóm | REGULAR (Học viên quen +4,38%) | 39.037.766.048 | 40.747.285.875 | +1.709.519.827 | -982.015.613 |
| 4. Nhóm | PRIORITY (Đoàn thể +3,44%) | 38.032.142.108 | 39.342.054.208 | +1.309.912.100 | -1.208.993.620 |
| 4. Nhóm | NEW (Học viên mới -1,75%) | 40.218.490.184 | 39.515.804.787 | -702.685.397 | -2.171.523.357 |
| 5. Cơ sở | Top tăng 1: U014 (NAM, +36,09%) | 3.396.680.089 | 4.622.701.690 | +1.226.021.601 | +195.578.361 |
| 5. Cơ sở | Top tăng 2: U017 (NAM, +18,46%) | 3.881.032.282 | 4.597.336.554 | +716.304.272 | +30.662.312 |
| 5. Cơ sở | Top giảm 1: U024 (BAC, -18,95%) | 4.554.738.208 | 3.691.810.431 | -862.927.777 | -480.177.877 |
| 5. Cơ sở | Top giảm 2: U018 (BAC, -16,32%) | 4.345.893.355 | 3.636.640.768 | -709.252.587 | -388.319.787 |
| Đối soát | Tổng 1 chiều (30 cơ sở, +1,98%) | 117.288.398.340 | 119.605.144.870 | +2.316.746.530 | -4.362.532.590 |

Kết quả phân rã 5 chiều làm sáng tỏ toàn bộ bức tranh vận hành cuối năm: Hai kênh tự chủ Trực tiếp (+5,84 tỷ VNĐ) và Website (+5,40 tỷ VNĐ) cùng nhóm khóa Ngoại ngữ (+8,10 tỷ VNĐ, tương đương 349,7% mức tăng ròng) và hai cơ sở miền Nam dẫn đầu là U014 (+1,23 tỷ VNĐ) và U017 (+716,3 triệu VNĐ) đã tăng trưởng rất tích cực; tổng cộng 18/30 cơ sở tăng doanh thu và 12/30 cơ sở suy giảm. Tuy nhiên, kênh Đối tác lại đẩy mức giảm giá trung bình từ 6,79% ở Quý III vọt lên 22,81% ở Quý IV nhưng sản lượng không bù đắp nổi phần học phí cắt giảm, gây sụt giảm -8,93 tỷ VNĐ doanh thu và cuốn trôi -8,18 tỷ VNĐ lợi nhuận gộp. Cùng lúc đó, nhóm Tin học văn phòng giảm -3,12 tỷ VNĐ (-10,88%) dù vẫn giảm giá trung bình tới 11,94%, còn cơ sở U024 tại miền Bắc (BAC) là điểm nóng suy giảm sâu nhất (-862,9 triệu VNĐ), tiếp theo là U018 cũng thuộc miền Bắc (-709,3 triệu VNĐ).


### 4.4. Kiểm soát cơ cấu khóa học theo kênh và kiểm định 2 giả thuyết

Để đáp ứng yêu cầu kiểm chứng chặt chẽ của Phòng Đào tạo khi so sánh mức độ chuyên cần giữa ba kênh tuyển sinh, hệ thống kiểm soát thêm cơ cấu nhóm khóa học (category mix) bằng phương pháp chuẩn hóa trực tiếp theo trọng số toàn trung tâm (Bảng 13).


*Bảng 13: Đối chiếu hiệu quả tài chính và mức tham gia chuẩn hóa cơ cấu khóa học theo kênh năm 2025*

| Kênh tuyển sinh | Doanh thu năm (VNĐ) | Biên LN gộp | Tỷ lệ hủy & trả | Chuyên cần TB thô | Chuyên cần chuẩn hóa |
| --- | --- | --- | --- | --- | --- |
| DIRECT (Trực tiếp) | 161.113.791.948 | 44,86% | 10,89% | 62,78% | 62,78% |
| WEBSITE (Trực tuyến) | 155.771.075.856 | 44,86% | 11,22% | 62,52% | 62,52% |
| PARTNER (Đối tác) | 148.835.983.169 | 42,43% | 13,54% | 62,43% | 62,43% |
| Toàn hệ thống (30 cơ sở) | 465.720.850.973 | 44,08% | 11,89% | 62,57% | Kruskal-Wallis p = 0,4018 |

Từ bảng chéo kiểm soát cơ cấu khóa học và các phép kiểm định phi tham số, báo cáo đưa ra kết luận chính thức cho 2 giả thuyết:

- Kết luận Giả thuyết H1 (Được xác nhận hoàn toàn về cơ chế xói mòn tài chính và đi ngang chuyên cần): Kênh Đối tác có biên lợi nhuận gộp cả năm thấp nhất (42,43%), tỷ lệ đơn hủy và hoàn trả cao nhất hệ thống (13,54%) và làm mất -8,18 tỷ VNĐ lợi nhuận gộp trong Quý IV do chiết khấu vọt lên 22,81% (tương quan giữa giảm giá và biên lợi nhuận đạt Spearman rho = -0,8591, p < 10^-16). Trong khi đó, tỷ lệ chuyên cần sau khi chuẩn hóa cơ cấu khóa học giữa ba kênh hoàn toàn không khác biệt (62,43% so với 62,52% và 62,78%, p = 0,4018).

- Kết luận Giả thuyết H2 (Xác nhận vai trò dẫn dắt doanh thu của Ngoại ngữ và tính đồng đều chuyên cần): Nhóm khóa Ngoại ngữ tăng trưởng +8,10 tỷ VNĐ (+27,57%) đóng vai trò trụ cột giữ nhịp tăng trưởng Quý IV và bù đắp mức giảm -3,12 tỷ VNĐ của Tin học văn phòng; đồng thời kiểm định Kruskal-Wallis giữa 4 nhóm khóa học cho p = 0,4690 > 0,40, khẳng định chuyên cần không bị phân hóa theo lĩnh vực môn học.

Lưu ý giới hạn diễn giải học vụ bắt buộc: Trường event_score (thang 1–5) và attendance_pct chỉ phản ánh nhật ký tương tác và tần suất điểm danh buổi học; bộ dữ liệu không chứa điểm thi cuối khóa hay khảo sát sư phạm nên tuyệt đối không dùng để đánh giá chất lượng giảng dạy của giảng viên hay năng lực tiếp thu thực tế của học viên.


## PHẦN 5: KIỂM THỬ HỆ THỐNG, INSIGHT F-C-A-I VÀ HÀNH ĐỘNG


### 5.1. Hồ sơ nghiệm thu 8 kịch bản kiểm thử và thực nghiệm nạp lặp

Nhằm bảo đảm độ tin cậy tuyệt đối trước khi đưa kết quả vào quyết sách quản trị, hệ thống đã vượt qua 8/8 kịch bản kiểm thử tự động (tests/run_all_tests.py) và đối soát độc lập 6/6 chỉ số KPI bằng thư viện chuẩn Python (tests/verify_kpi_independent.py) với sai số bằng đúng 0,00 VNĐ (Bảng 14). Toàn bộ pipeline cũng được chạy lặp hai lần liên tiếp ghi nhận tại outputs/run_logs.json (lần 1 hoàn tất trong 22,46 giây; lần 2 trong 16,81 giây; trên trình duyệt Web Agent đạt 0,45–0,90 giây) cho mã băm đầu ra trùng khớp 100%.


*Bảng 14: Kết quả nghiệm thu 8 kịch bản kiểm thử bắt buộc của hệ thống Data Analytics Agent*

| Mã kịch bản kiểm thử | Tình huống & Dữ liệu thử nghiệm | Bằng chứng định lượng nghiệm thu thực tế | Kết quả |
| --- | --- | --- | --- |
| Test 1: Chuẩn hóa định dạng | D08-000006..000009 và 4 mốc ngày sai lịch | Trim/Upper/Bỏ phẩy chuẩn xác; chặn 100% ngày 2025-02-30 | PASS |
| Test 2: Khử trùng & Xung đột | 480 cặp lặp lịch sử + cặp xung đột D08-CONF01 | 480 dòng vào duplicates; cách ly cả cụm xung đột & báo lỗi | PASS |
| Test 3: Cách ly & Cấm điền bù | D08-000003 lỗi giá + D08-MULTI01 11 lỗi | Khớp 48.480 = 45.120 + 2.880 + 480; không bù standard_price | PASS |
| Test 4: Ngoại lai hợp lệ IQR | 248 đơn COMPLETED vượt rào IQR (tới 721,5 tr) | Giữ nguyên D08-047932 (is_outlier=True) và đủ 3 trạng thái | PASS |
| Test 5: Toàn vẹn ghép nối | Tiền tổng hợp 71.824 events & nối 360 targets | Giữ 45.120 dòng; 11.412 đơn giữ NA; chặn 2.189 mã cách ly | PASS |
| Test 6: Làm tròn & Mẫu số = 0 | Ca biên 10,5 VNĐ; tập hủy 100%; đối soát độc lập | 10,5 -> 11 VNĐ; chia 0 trả về NA; 6/6 KPI lệch 0,00 VNĐ | PASS |
| Test 7: Nạp lặp Replay 2 lần | Nạp replay_batch.csv (1.050 dòng) 2 lần liên tiếp | Cả 2 lần giữ đúng 46.120 dòng, thu 476.037.987.009 VNĐ; T1/2026 NA | PASS |
| Test 8: Thiếu cột bắt buộc | Nạp tệp thiếu discount_rate và attendance_pct | Ngắt ngay tại Chốt 1 ([SCHEMA_ERROR]), bảo toàn 100% kết quả cũ | PASS |

Trong thực nghiệm nạp bổ sung tệp replay_batch.csv (gồm 1.000 giao dịch mới tháng 01/2026 và 50 giao dịch cũ năm 2025 gửi lặp), lần nạp thứ nhất nâng tổng dòng sạch từ 45.120 lên 46.120 dòng (tổng doanh thu đạt 476.037.987.009 VNĐ) và đẩy 50 dòng cũ sang duplicates.csv; khi nạp lặp lần thứ hai cùng tệp đó, toàn bộ 1.050 dòng đều được nhận diện trùng khóa, giữ nguyên 46.120 dòng sạch và không cộng dồn doanh thu. Riêng kỳ tháng 2026-01 chưa có trong targets.csv nên hệ thống trả về revenue_target = NA và target_achievement_rate = NA đúng quy ước. Ngoài ra, trong quá trình kiểm thử (ghi tại outputs/bugfix_log.md), nhóm đã phát hiện và khắc phục triệt để lỗi nhãn phần trăm chồng lên đường tham chiếu 100% ở Biểu đồ 2 cũng như chuẩn hóa tham số làm tròn 2 chữ số thập phân trong mô-đun chẩn đoán.


### 5.2. Tổng hợp 3 insight cốt lõi theo khung phân tích F – C – A – I


#### 5.2.1. Insight 01: Nghịch lý Quý III – Quý IV do chiết khấu sâu tại kênh Đối tác

- Phát hiện (Finding): Sang Quý IV/2025, doanh thu toàn hệ thống 30 cơ sở tăng +2,32 tỷ VNĐ (+1,98%, lên 119,61 tỷ VNĐ) nhưng lợi nhuận gộp lại giảm ngược chiều -4,36 tỷ VNĐ (-8,23%), kéo biên lợi nhuận gộp cả năm xuống 44,08% (riêng Quý IV giảm từ 45,21% xuống 40,69%).

- Nguyên nhân (Cause): Kênh Đối tác (PARTNER) đẩy mức giảm giá bình quân từ 6,79% (Quý III) vọt lên 22,81% (Quý IV) đi kèm tỷ lệ đơn hủy và hoàn trả cao nhất hệ thống (13,54%), khiến doanh thu Quý IV của kênh này sụt -8,93 tỷ VNĐ (-21,93%) và làm bốc hơi -8,18 tỷ VNĐ lợi nhuận gộp.

- Hành động (Action): Áp trần chiết khấu kênh Đối tác ở mức 12% – 15% và gắn chặt việc thanh toán hoa hồng với điều kiện học viên hoàn tất khóa học (COMPLETED), thực hiện thu hồi chiết khấu đối với các giao dịch hủy hoặc hoàn trả.

- Tác động (Impact): Đưa biên lợi nhuận gộp kênh Đối tác (hiện 42,43%) tiệm cận mặt bằng kênh tự chủ Trực tiếp và Website (44,86%), giúp bảo vệ từ 4,0 đến 6,5 tỷ VNĐ lợi nhuận gộp mỗi quý.


#### 5.2.2. Insight 02: Giảm giá sâu không làm tăng mức độ chuyên cần của học viên

- Phát hiện (Finding): Trên toàn bộ 39.754 giao dịch hoàn tất năm 2025, tỷ lệ tham gia học trung bình đạt 62,57% và giữ mức đi ngang ở mọi bậc ưu đãi học phí từ 0% đến trên 20% (kiểm định Spearman rho = 0,006832, p = 0,173 > 0,05).

- Nguyên nhân (Cause): Ưu đãi giảm giá đầu vào chỉ tác động đến quyết định chốt đăng ký ban đầu mà không tạo cam kết duy trì việc học; bên cạnh đó còn 11.412 lượt đăng ký sạch chưa phát sinh bản ghi theo dõi tương tác trong tệp events.csv.

- Hành động (Action): Chuyển dịch ngân sách giảm giá trực tiếp đầu vào sang chính sách học bổng hoàn 5% học phí khi học viên đạt chuyên cần từ 80% trở lên, kết hợp hệ thống cảnh báo sớm học vụ khi tỷ lệ điểm danh rơi xuống dưới 50%.

- Tác động (Impact): Nâng mức tham gia học trung bình từ 62,57% lên tối thiểu 70% và kéo giảm trực tiếp khối lượng giao dịch hoàn trả (hiện ghi nhận 2.239 đơn RETURNED trong năm 2025).


#### 5.2.3. Insight 03: Ngoại ngữ và hợp đồng đoàn thể dẫn dắt tăng trưởng, bù đắp Tin học văn phòng

- Phát hiện (Finding): Nhóm khóa Ngoại ngữ tăng trưởng bứt phá +8,10 tỷ VNĐ (+27,57%) trong Quý IV cùng 248 hợp đồng đoàn thể quy mô lớn (đỉnh cao đạt 721,5 triệu VNĐ với 210 học viên) kéo AOV toàn trung tâm lên 11,72 triệu VNĐ; ngược lại nhóm Tin học văn phòng sụt giảm -3,12 tỷ VNĐ (-10,88%).

- Nguyên nhân (Cause): Nhu cầu bồi dưỡng Ngoại ngữ và đào tạo doanh nghiệp theo lô (8–210 học viên) tăng mạnh dịp cuối năm, trong khi chương trình Tin học văn phòng cơ bản đã bão hòa dù vẫn phải chiết khấu trung bình tới 11,94% trong Quý IV.

- Hành động (Action): Tập trung chỉ tiêu và nguồn lực mở lớp Quý I cho nhóm Ngoại ngữ, tái cấu trúc gói Tin học văn phòng thành tổ hợp kỹ năng số ứng dụng AI, đồng thời thiết lập luồng chăm sóc B2B riêng cho các hợp đồng từ 10 học viên trở lên.

- Tác động (Impact): Đưa tỷ lệ hoàn thành chỉ tiêu doanh thu từ mức 96,43% vượt mốc 100%, thu hẹp trọn vẹn khoảng hụt 17,24 tỷ VNĐ của năm 2025.


### 5.3. Hai đề xuất hành động quản trị khả thi và rào chắn giới hạn dữ liệu

Đồng bộ 100% với Tab 5 trên ứng dụng Web Analytics Agent và nội dung thuyết trình, Nhóm 5 cụ thể hóa thành 2 chương trình hành động với đầy đủ 4 cấu phần quản trị thực thi:


#### 5.3.1. Hành động 01: Tái cấu trúc chiết khấu và chuẩn hóa kiểm soát dữ liệu đầu vào kênh Đối tác

- Đối tượng và phạm vi áp dụng: Phòng Kinh doanh Đối tác quản lý kênh PARTNER trên 30 cơ sở (ưu tiên kiểm soát trọng điểm hai cơ sở U024 và U018 thuộc miền Bắc) phối hợp cùng Bộ phận Quản trị Dữ liệu.

- Cơ chế triển khai cụ thể: Thiết lập trần giảm giá tự động discount_rate <= 15% trên phần mềm ghi danh đối tác; gắn điều kiện đối soát hoa hồng sau khi khóa học hoàn tất; đồng thời khóa cứng ràng buộc mã khóa học, mã cơ sở, lịch ngày hợp lệ và miền [0, 1] ngay tại biểu mẫu nhập liệu nguồn A/B nhằm triệt tiêu tận gốc 2.880 dòng lỗi cách ly (5,94%).

- Chỉ số KPI nghiệm thu: Biên lợi nhuận gộp kênh Đối tác phục hồi đạt tối thiểu 44,5%; tỷ lệ đơn hủy và hoàn trả kênh Đối tác giảm xuống dưới hoặc bằng 11%; tỷ lệ dòng dữ liệu cách ly đầu vào giảm xuống dưới 1,0%.

- Giới hạn dữ liệu và rào chắn rủi ro: Bộ dữ liệu hiện tại chưa bao gồm chi phí thuê mặt bằng cố định và chi phí hoa hồng chi trả ngoài hóa đơn học phí. Do đó, trung tâm cần thử nghiệm A/B chính sách trần chiết khấu mới tại 5 cơ sở trong 1 tháng trước khi áp dụng đại trà để tránh cú sốc sụt giảm lượng tuyển sinh ngắn hạn từ đối tác.


#### 5.3.2. Hành động 02: Tối ưu danh mục khóa học Quý I và kích hoạt cơ chế đồng hành chuyên cần

- Đối tượng và phạm vi áp dụng: Ban Đào tạo và Phòng Tuyển sinh B2B/Website phụ trách nhóm khóa Ngoại ngữ (LANGUAGE), Tin học văn phòng (OFFICE) và tệp học viên mới (NEW – phân khúc giảm -702,7 triệu VNĐ trong Quý IV).

- Cơ chế triển khai cụ thể: Ban hành biểu giá bậc thang minh bạch cho hợp đồng đoàn thể Ngoại ngữ và Thiết kế; nâng cấp chương trình Tin học văn phòng tích hợp tự động hóa dữ liệu và AI; đồng bộ tự động nhật ký điểm danh hàng tuần vào events.csv để nhắc lịch sớm các học viên có chuyên cần dưới 60% kết hợp hoàn 5% học phí cuối khóa cho học viên đạt chuyên cần từ 80% trở lên.

- Chỉ số KPI nghiệm thu: Tỷ lệ hoàn thành chỉ tiêu doanh thu tháng toàn hệ thống đạt từ 100% trở lên; doanh thu nhóm khóa Tin học văn phòng phục hồi tối thiểu +5%/quý; tỷ lệ tham gia học trung bình trên các đơn hoàn tất nâng từ 62,57% lên tối thiểu 68%.

- Giới hạn dữ liệu và rào chắn rủi ro: Điểm tương tác sự kiện (event_score từ 1 đến 5) và tỷ lệ điểm danh chỉ phản ánh mức độ hiện diện, hoàn toàn không thay thế bài thi đánh giá năng lực hay chất lượng sư phạm; hệ thống tuyệt đối không tự động xếp loại trượt học viên chỉ dựa trên số lượt tương tác nhật ký.


## KẾT LUẬN

Đề tài thực hành giữa môn DA301 (Đề số 08) của Nhóm 5 đã hoàn thành mục tiêu xây dựng một hệ thống Data Analytics Agent tự chủ, tất định 100% và vận hành xuyên suốt từ khâu tiếp nhận dữ liệu gốc chỉ đọc đến bảng điều khiển trực tuyến trên nền tảng Vercel. Bằng việc xử lý chính xác toàn bộ 48.480 dòng giao dịch thô (tách bạch 45.120 dòng sạch, 2.880 dòng cách ly và 480 bản dư) cùng 71.824 dòng sự kiện điểm danh, hệ thống đã loại bỏ hoàn toàn nguy cơ sai số làm tròn, nhân bội chỉ tiêu kế hoạch và vượt qua trọn vẹn 8/8 kịch bản kiểm thử nghiệm thu với độ lệch đối soát độc lập bằng 0,00 VNĐ.

Về mặt quản trị kinh doanh, kết quả chẩn đoán đa chiều đã cung cấp câu trả lời định lượng thuyết phục cho Ban Giám đốc và Phòng Đào tạo Trung tâm Học Mở: Chính sách đẩy chiết khấu kênh Đối tác lên 22,81% trong Quý IV/2025 là nguyên nhân trực tiếp kéo lùi lợi nhuận gộp toàn hệ thống (-8,23%) mà không mang lại bất kỳ lợi thế nào về mức độ chuyên cần của học viên (62,43% so với 62,78% ở kênh Trực tiếp; tương quan Spearman rho = 0,006832, p = 0,173 > 0,05). Ngược lại, nhóm khóa Ngoại ngữ (+8,10 tỷ VNĐ), hai kênh tự chủ Trực tiếp – Website và tệp hợp đồng đoàn thể doanh nghiệp mới là động lực tăng trưởng hiệu quả và bền vững nhất.

Việc triển khai đồng bộ hai khuyến nghị hành động gồm kiểm soát trần chiết khấu kênh Đối tác gắn với điều kiện hoàn tất khóa học, chuẩn hóa ràng buộc nhập liệu ngay tại nguồn và tái cơ cấu danh mục đào tạo Quý I kết hợp cảnh báo sớm chuyên cần sẽ giúp Trung tâm Đào tạo Học Mở bảo vệ vững chắc biên lợi nhuận gộp trên 44,5%, nâng cao trải nghiệm học tập của học viên và hoàn thành vượt mức chỉ tiêu tăng trưởng trong giai đoạn tiếp theo.


## TÀI LIỆU THAM KHẢO

1. Học viện Công nghệ Bưu chính Viễn thông & RikkeiEdu (2026), Đề cương và Tài liệu hướng dẫn học phần Thực hành Phân tích Dữ liệu (DA301), Hà Nội.

2. Bộ dữ liệu chuẩn Đề số 08 – Trung tâm Đào tạo Học Mở (2026), Từ điển dữ liệu DATA_DICTIONARY.md, cấu hình ánh xạ schema_mapping.json và tệp kiểm định toàn vẹn manifest.json.

3. Python Software Foundation (2025), Decimal fixed point and floating point arithmetic (decimal — IEEE 754 / ROUND_HALF_UP Standard Library Documentation).

4. Virtanen, P. et al. (2020), SciPy 1.0: Fundamental Algorithms for Scientific Computing in Python (scipy.stats.spearmanr & kruskal), Nature Methods, 17, 261–272.

5. McKinney, W. (2022), Python for Data Analysis: Data Wrangling with pandas, NumPy, and Jupyter (3rd Edition), O'Reilly Media.
