# NHẬT KÝ RÀ SOÁT & HIỆU CHỈNH MÃ NGUỒN (BUGFIX LOG) – ĐỀ 08

## Bugfix 01: Chuẩn hóa chuỗi định dạng bậc thập phân trong `skills/diagnostic.py`
- **Mô tả lỗi trước khi sửa:** Trong `skills/diagnostic.py`, một số lời gọi hàm làm tròn `_q_dec(..., "0.02")` và `_mean_decimal(..., "0.02")` truyền chuỗi `"0.02"` thay vì `"0.01"` khi cần làm tròn đến 2 chữ số thập phân.
- **Nguyên nhân:** Trong thư viện chuẩn `decimal.Decimal.quantize(Decimal(exp))`, Python chỉ lấy số mũ bậc 10 (`exponent = -2`, tức 2 chữ số thập phân) nên `Decimal("0.02")` và `Decimal("0.01")` cho ra kết quả số học hoàn toàn giống nhau; tuy nhiên cách viết `"0.02"` dễ gây hiểu nhầm khi đọc code là làm tròn theo bội số `0.02`.
- **Cách sửa:** Đổi toàn bộ 15 vị trí tham số `"0.02"` trong `skills/diagnostic.py` thành `"0.01"` chuẩn mực và kiểm tra toàn bộ thư mục `skills/` không còn bất kỳ chuỗi `"0.02"` nào.
- **Kết quả sau khi sửa & xác nhận không làm lệch KPI:** Toàn bộ kết quả trong `outputs/diagnostic_report.json` và 6 bảng CSV chẩn đoán giữ nguyên chính xác 100%, mã nguồn rõ nghĩa tuyệt đối.

---

## Bugfix 02: Tinh chỉnh vị trí nhãn dữ liệu trên biểu đồ `02_monthly_revenue_trend.png`
- **Mô tả lỗi trước khi sửa:** Trên tệp `outputs/charts/02_monthly_revenue_trend.png`, ở biểu đồ cột phía dưới (`Hoàn thành chỉ tiêu (%)`), các nhãn `97.5%`, `97.2%`, `97.6%` đặt phía trên đỉnh cột nên bị đường nét đứt màu đỏ `100%` cắt ngang qua chữ; đồng thời ở biểu đồ đường phía trên, một vài nhãn doanh thu màu xanh dương (`39.27`, `40.97`) nằm hơi sát đường biểu diễn tại các đỉnh gấp khúc.
- **Nguyên nhân:** Ở biểu đồ dưới, `y = bar.get_height() + 1.2` đẩy hộp chữ của các cột đạt `~97.5%` vươn lên vùng `y ≈ 99%–101%`, trùng đúng cao độ `axhline(100.0)`. Ở biểu đồ trên, độ lệch dọc cố định chưa có đệm nền trắng và căn lề dọc tách biệt rõ tại điểm cực đại cục bộ.
- **Cách sửa:** Trong hàm `_plot_02_monthly_revenue_trend` (`skills/eda_analysis.py`):
  1. Đưa toàn bộ nhãn phần trăm ở biểu đồ dưới vào nằm gọn bên trong phần đỉnh cột (`bar.get_height() - 1.3`, `va="top"`, chữ trắng in đậm tương phản cao trên nền cột cam đậm `#C2410C`).
  2. Nới khoảng cách nhãn số và bổ sung đệm nền trắng mờ (`alpha=0.82`) cho các nhãn trên đường doanh thu xanh dương và đường chỉ tiêu đỏ ở biểu đồ trên.
- **Kết quả sau khi sửa & xác nhận không làm lệch KPI:** Biểu đồ `02_monthly_revenue_trend.png` (300 DPI) hiển thị thoáng, sắc nét, không còn bất kỳ nhãn nào chạm đường ngưỡng `100%` hay chồng lấn đường xu hướng.

---

## Xác nhận Kiểm thử Tổng thể & Bảo toàn 100% KPI
- **Bộ kiểm thử tự động (`python tests/run_all_tests.py`):** Đạt **`8/8 PASS` (100%)**, 2 lần chạy liên tiếp tái lập khớp 100% mã băm SHA-256 (`Run 1: 22.46s`, `Run 2: 16.81s`).
- **Đối soát độc lập (`python tests/verify_kpi_independent.py`):** Sai số tuyệt đối = **`0.00`** trên cả 6/6 KPI, xác nhận các hiệu chỉnh hoàn toàn **không làm thay đổi bất kỳ con số KPI nào**:
  - Tổng doanh thu `SUM(r)`: **`465,720,850,973` VNĐ** (sai số `0.00`)
  - Tổng lợi nhuận gộp `SUM(g)`: **`205,306,047,493` VNĐ** (sai số `0.00`)
  - Biên lợi nhuận gộp: **`0.440835` (`44.08%`)** (sai số `0.00`)
  - Giá trị giao dịch hoàn tất TB: **`11,715,068.95` VNĐ** (sai số `0.00`)
  - Tỷ lệ hoàn thành chỉ tiêu: **`0.964302` (`96.43%`)** (sai số `0.00`)
  - Tỷ lệ tham gia bình quân (`COMPLETED`): **`62.57%`** (sai số `0.00`)
