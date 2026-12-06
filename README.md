# HỒ SƠ NỘP BÀI GIỮA MÔN DA301 – ĐỀ 08 (NHÓM 5)
## Hệ thống Phân tích Tất định (Data Analytics Agent) cho Trung tâm Đào tạo Học Mở

---

## 1. Thông tin Truy cập Agent Trực tuyến & Phân công Nhóm 5

- **URL Web Analytics Agent đã triển khai (Vercel):** https://da-301-gi-a-m-n-08-nh-m-5.vercel.app/
- **Kho mã nguồn GitHub:** https://github.com/nguyenhuong27012007-glitch/DA301-Gi-a-m-n--08-Nh-m-5
- **Quyền truy cập & Tài khoản thử:** **Truy cập công khai trực tiếp (Public Access – Không yêu cầu tài khoản đăng nhập)**. Giảng viên mở URL trên là có thể chọn dữ liệu (bộ Đề 08 hoặc tải tệp CSV từ máy), kích hoạt Agent xử lý qua chốt kiểm tra Human-in-the-loop và xem/tải toàn bộ kết quả ngay trên trình duyệt.

### Bảng phân công 5 thành viên Nhóm 5

| STT | Họ và tên | Vai trò & Phần việc chịu trách nhiệm |
|---:|---|---|
| 1 | **Nguyễn Thu Hương** *(Trưởng nhóm)* | Thiết kế kiến trúc 5 tầng DA301, điều phối 4 Chốt kiểm tra GO/STOP/HITL (`run_pipeline.py`, `web-agent/src/app/page.tsx`), Test 8 & tổng hợp 3 Insight (F-C-A-I) + 2 Hành động |
| 2 | **La Thị Ngọc Anh** | Kỹ thuật dữ liệu – Skill 1 (`skills/data_prep.py`, `web-agent/src/lib/dataPrep.ts`), chuẩn hóa, khử trùng, cách ly, tiền tổng hợp `events.csv` trước khi nối & Test 1, 2, 3, 5 |
| 3 | **Nguyễn Phương Linh** | Phân tích khám phá – Skill 2 (`skills/eda_analysis.py`, `Tab2EdaCharts.tsx`), thống kê `COMPLETED` (`ddof=1`), tương quan Spearman, ngoại lai IQR, 4 biểu đồ 300 DPI & Test 4 |
| 4 | **Đào Thị Ánh Tuyết** | Động cơ KPI & Chẩn đoán – Skill 3 (`skills/kpi_engine.py`), Skill 4 (`skills/diagnostic.py`), gộp `(month, campus_id)` trước khi nối `targets.csv`, phân rã 5 chiều Q3–Q4, kiểm định 2 giả thuyết & Test 6 |
| 5 | **Vũ Anh Thư** | Kiểm thử độc lập 8 Test Cases (`tests/run_all_tests.py`, `tests/verify_kpi_independent.py`), đối soát chéo Web vs Python (`verify_vs_python.ts`), Replay Idempotent (Test 7), nhật ký chạy & triển khai Vercel |

---

## 2. Bảng Đối chiếu Danh mục Sản phẩm Nộp theo Đề thi DA301 – Đề 08

| Hạng mục theo Đề bài | Thành phần chi tiết trong kho lưu trữ |
|---|---|
| **Mục 1 – URL Agent, 4 Skills, Hướng dẫn, Thư viện, Nhật ký chạy & Dữ liệu gốc nằm riêng** | - **URL Agent trực tuyến:** https://da-301-gi-a-m-n-08-nh-m-5.vercel.app/<br>- **Hướng dẫn truy cập, chạy & triển khai:** [`README.md`](README.md)<br>- **Thiết kế kiến trúc Task 1 & đặc tả 4 Skills:** [`docs/01_THIET_KE_KIEN_TRUC_VA_4_SKILLS.md`](docs/01_THIET_KE_KIEN_TRUC_VA_4_SKILLS.md)<br>- **Mã/cấu hình Agent:** [`run_pipeline.py`](run_pipeline.py) (CLI) và [`web-agent/`](web-agent/) (ứng dụng Next.js triển khai Vercel)<br>- **4 Skills chuyên biệt:** [`skills/data_prep.py`](skills/data_prep.py), [`skills/eda_analysis.py`](skills/eda_analysis.py), [`skills/kpi_engine.py`](skills/kpi_engine.py), [`skills/diagnostic.py`](skills/diagnostic.py) (cùng [`skills/__init__.py`](skills/__init__.py))<br>- **Thư viện:** [`requirements.txt`](requirements.txt) (Python) và [`web-agent/package.json`](web-agent/package.json), [`web-agent/package-lock.json`](web-agent/package-lock.json) (Web Agent)<br>- **Nhật ký chạy & sửa lỗi:** [`outputs/run_logs.json`](outputs/run_logs.json) (2 lần chạy liên tiếp), [`outputs/bugfix_log.md`](outputs/bugfix_log.md)<br>- **Dữ liệu gốc giữ nguyên (Read-Only, tách rời hoàn toàn khỏi `outputs/`):** [`Du_lieu/De_08/`](Du_lieu/De_08/) (12 tệp khớp 100% SHA-256 theo `manifest.json`) |
| **Mục 2 – Hồ sơ Dữ liệu, Phân tích, Bảng KPI, Bảng đóng góp, Biểu đồ & Hồ sơ Kiểm thử** | - **Bảng sạch, cách ly, bản dư:** [`outputs/clean.csv`](outputs/clean.csv) (`45,120` dòng), [`outputs/quarantine.csv`](outputs/quarantine.csv) (`2,880` dòng), [`outputs/duplicates.csv`](outputs/duplicates.csv) (`480` dòng)<br>- **Báo cáo chất lượng trước/sau:** [`outputs/quality_report.json`](outputs/quality_report.json)<br>- **EDA & Ngoại lai hợp lệ:** [`outputs/eda_summary.json`](outputs/eda_summary.json), [`outputs/top10_outliers.csv`](outputs/top10_outliers.csv)<br>- **4 Biểu đồ phân tích (300 DPI):** [`outputs/charts/01_revenue_distribution.png`](outputs/charts/01_revenue_distribution.png), [`02_monthly_revenue_trend.png`](outputs/charts/02_monthly_revenue_trend.png), [`03_channel_category_comparison.png`](outputs/charts/03_channel_category_comparison.png), [`04_discount_vs_attendance.png`](outputs/charts/04_discount_vs_attendance.png)<br>- **Bảng KPI:** [`outputs/kpi_summary.json`](outputs/kpi_summary.json), [`outputs/kpi_monthly_campus.csv`](outputs/kpi_monthly_campus.csv)<br>- **Chẩn đoán Q3–Q4 & Bảng đóng góp 5 chiều + Bảng chéo kênh:** [`outputs/diagnostic_report.json`](outputs/diagnostic_report.json), [`outputs/diagnostic_q3_q4_campus_id.csv`](outputs/diagnostic_q3_q4_campus_id.csv), [`_channel.csv`](outputs/diagnostic_q3_q4_channel.csv), [`_category.csv`](outputs/diagnostic_q3_q4_category.csv), [`_region.csv`](outputs/diagnostic_q3_q4_region.csv), [`_segment.csv`](outputs/diagnostic_q3_q4_segment.csv), [`outputs/diagnostic_channel_category_attendance.csv`](outputs/diagnostic_channel_category_attendance.csv)<br>- **Hồ sơ kiểm thử có bằng chứng & mã đối soát độc lập:** [`outputs/test_report.md`](outputs/test_report.md), [`outputs/test_report.json`](outputs/test_report.json) (`8/8 PASS`), [`tests/run_all_tests.py`](tests/run_all_tests.py), [`tests/verify_kpi_independent.py`](tests/verify_kpi_independent.py) |
| **Mục 3 – Báo cáo 3 Insight + 2 Hành động, Giải thích Chỉ số, Slide & Bảng phân việc** | - **Báo cáo phân tích chính thức (đủ giải thích chỉ số, 3 Insight F-C-A-I, 2 Hành động đủ 4 mục & Bảng phân việc 5 thành viên):** [`DA301_De_08_Nhom_5_Bao_Cao_Chinh_Thuc.pdf`](DA301_De_08_Nhom_5_Bao_Cao_Chinh_Thuc.pdf) và [`DA301_De_08_Nhom_5_Bao_Cao_Chinh_Thuc.docx`](DA301_De_08_Nhom_5_Bao_Cao_Chinh_Thuc.docx)<br>- **Slide thuyết trình chính thức (14 trang tone sáng, câu đầy đủ, kèm Speaker Notes & Bảng phân việc ở trang 3):** [`DA301_De_08_Nhom_5_Slide_Thuyet_Trinh.pptx`](DA301_De_08_Nhom_5_Slide_Thuyet_Trinh.pptx) và [`DA301_De_08_Nhom_5_Slide_Thuyet_Trinh.pdf`](DA301_De_08_Nhom_5_Slide_Thuyet_Trinh.pdf) |

---

## 3. Tóm tắt Số liệu Đối soát Chuẩn (Bộ dữ liệu Đề 08)

| Hạng mục | Kết quả kiểm chứng (sai số giữa Python & Web Agent = `0.00` VNĐ) |
|---|---|
| Đối soát tổng dòng đầu vào | `48,480 = 45,120 sạch + 2,880 cách ly + 480 bản dư` (tỷ lệ cách ly `5.94%` > `5%` → kích hoạt Chốt 2 HITL) |
| Tổng doanh thu ghi nhận năm 2025 `SUM(r)` | `465,720,850,973` VNĐ |
| Tổng lợi nhuận gộp năm 2025 `SUM(g)` | `205,306,047,493` VNĐ |
| Biên lợi nhuận gộp `SUM(g)/SUM(r)` | `44.08%` (`0.440835`) |
| Giá trị giao dịch hoàn tất bình quân (AOV) | `11,715,068.95` VNĐ (`39,754` giao dịch `COMPLETED`) |
| Tỷ lệ hoàn thành chỉ tiêu năm 2025 | `96.43%` (`0.964302` trên tổng chỉ tiêu `482,961,788,443` VNĐ) |
| Tỷ lệ tham gia học trung bình (`COMPLETED`) | `62.57%` |
| Biến động Quý IV so với Quý III/2025 | Doanh thu `+2,316,746,530` VNĐ (`+1.98%`); Lợi nhuận gộp `-4,362,532,590` VNĐ (`-8.23%`) |
| Nạp thử `replay_batch.csv` lần 1 & lần 2 | Cả hai lần đều giữ đúng `46,120` dòng sạch, tổng doanh thu `476,037,987,009` VNĐ; kỳ `2026-01` trả về `revenue_target = NA` |

---

## 4. Hướng dẫn Thao tác cho Giảng viên trên URL Web Agent (Vercel / Localhost)

Truy cập trực tiếp: **https://da-301-gi-a-m-n-08-nh-m-5.vercel.app/**

### Chế độ 1 – Chạy Bộ dữ liệu Đề 08 trực tiếp trên trình duyệt
1. Mở URL Web Agent và bấm **"Kích hoạt Agent phân tích"**. Trình duyệt tự tải 12 tệp dữ liệu gốc và thực thi `Skill 1` bằng `PapaParse` + `decimal.js` (`ROUND_HALF_UP`).
2. Do tỷ lệ cách ly thực tế là `5.94%` (vượt ngưỡng an toàn `5.00%`), hệ thống chủ động tạm dừng tại **Chốt 2: STOP – CHỜ CON NGƯỜI PHÊ DUYỆT** và hiển thị bảng phân rã 6 nhóm nguyên nhân cách ly (`480` dòng/nhóm). Giảng viên có thể kiểm tra chi tiết từng dòng kèm `source_file`, `source_row`, `reason` ở **Tab 1**.
3. Bấm **"Phê duyệt & Tiếp tục chạy Skill 2–4"** để Agent hoàn tất tính toán và mở khóa toàn bộ **Tab 2 → Tab 5** (hoặc bật sẵn công tắc *"Tự động duyệt qua Chốt 2"* trước khi bấm chạy).

### Chế độ 2 – Tải lên Tệp CSV tùy chọn & Kiểm thử Tương tác (Tab 4)
- **Tải tệp CSV từ máy:** Chọn tệp `.csv` bất kỳ và bấm **"Chạy Phân tích Tệp Tải lên"** (kiểm tra khế ước 12 cột bắt buộc trước khi xử lý).
- **Nạp thử `replay_batch.csv`:** Bấm liên tiếp lần 1 và lần 2 để kiểm chứng tính lũy đẳng (Idempotency) — lần 2 không sinh thêm bất kỳ bản ghi trùng khóa nào (`1,050` dòng vào `duplicates`), tổng doanh thu giữ nguyên `476,037,987,009` VNĐ.
- **Thử tệp thiếu cột bắt buộc:** Hệ thống báo lỗi `[SCHEMA_ERROR]` ngay tại Chốt 1 và giữ nguyên toàn bộ kết quả hợp lệ trước đó trên màn hình.
- **Tải kết quả:** Giảng viên tải trực tiếp `clean.csv`, `quarantine.csv`, `duplicates.csv`, `run_log.json` tại Tab 1 và báo cáo tổng hợp tại Tab 5.

---

## 5. Hướng dẫn Chạy Pipeline Python, 8 Test Cases & Triển khai Local/Vercel

### A. Chạy Pipeline Python & Kiểm thử Độc lập (Yêu cầu: Python 3.10+)
```bash
# 1. Cài đặt thư viện
pip install -r requirements.txt

# 2. Chạy toàn bộ 4 Skills hai lần liên tiếp và ghi nhật ký thời gian vào outputs/run_logs.json
python run_pipeline.py

# 3. Chạy bộ 8 bài kiểm thử bắt buộc (xuất bằng chứng ra outputs/test_report.md & test_report.json)
python tests/run_all_tests.py

# 4. Đối soát độc lập 6 KPI chỉ dùng thư viện chuẩn Python (csv + decimal, sai số = 0.00)
python tests/verify_kpi_independent.py
```

### B. Chạy Web Analytics Agent tại máy Local & Đối soát Chéo (Yêu cầu: Node.js ≥ 18.18)
```bash
cd web-agent
npm install
npm run dev        # Mở http://localhost:3000
npm run build      # Kiểm tra build production Next.js
npm run verify     # Đối soát tự động 68 chỉ số TypeScript vs ../outputs/*.json (sai số 0 VNĐ)
```

### C. Cấu hình Triển khai lên Vercel
1. Kết nối kho GitHub vào **Vercel → Add New Project**.
2. Đặt **Root Directory = `web-agent`**, giữ mặc định Framework **Next.js** (`npm run build`), không cần biến môi trường.
3. Nhấn **Deploy** để xuất bản URL trực tuyến.
