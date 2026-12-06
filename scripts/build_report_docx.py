"""Build Official Formatted Word (.docx) Report for DA301 - De 08 (Nhom 5).

Converts `docs/02_BAO_CAO_PHAN_TICH_CHINH_THUC_DE_08.md` + the 5-member work allocation table
from `docs/01_THIET_KE_KIEN_TRUC_VA_4_SKILLS.md` and embeds all 4 high-resolution 300-DPI charts
from `outputs/charts/` into `DA301_De_08_Nhom_5_Bao_Cao_Chinh_Thuc.docx`.
"""

from __future__ import annotations

import re
from pathlib import Path
import docx
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
CHARTS_DIR = ROOT / "outputs" / "charts"
MD_REPORT = ROOT / "docs" / "02_BAO_CAO_PHAN_TICH_CHINH_THUC_DE_08.md"
OUT_DOCX = ROOT / "DA301_De_08_Nhom_5_Bao_Cao_Chinh_Thuc.docx"

C_NAVY = RGBColor(20, 78, 134)
C_CYAN_DARK = RGBColor(14, 116, 178)
C_INK = RGBColor(15, 23, 42)
C_MUTED = RGBColor(71, 85, 105)


def set_cell_shading(cell, hex_color: str) -> None:
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), hex_color)
    cell._tc.get_or_add_tcPr().append(shading)


def set_table_borders(table, hex_color: str = "CBD5E1") -> None:
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        elem = OxmlElement(f"w:{edge}")
        elem.set(qn("w:val"), "single")
        elem.set(qn("w:sz"), "4")
        elem.set(qn("w:space"), "0")
        elem.set(qn("w:color"), hex_color)
        borders.append(elem)
    tbl_pr.append(borders)


def add_formatted_runs(paragraph, text: str, base_size: float = 10.5, base_color: RGBColor = C_INK) -> None:
    # Replace <br> with newline
    clean_txt = text.replace("<br>", "\n")
    tokens = re.split(r"(\*\*.*?\*\*|`.*?`)", clean_txt)
    for tok in tokens:
        if not tok:
            continue
        run = paragraph.add_run()
        run.font.name = "Segoe UI"
        run.font.size = Pt(base_size)
        if tok.startswith("**") and tok.endswith("**"):
            run.text = tok[2:-2]
            run.bold = True
            run.font.color.rgb = base_color
        elif tok.startswith("`") and tok.endswith("`"):
            run.text = tok[1:-1]
            run.font.name = "Consolas"
            run.font.size = Pt(base_size - 0.5)
            run.font.color.rgb = C_NAVY
        else:
            run.text = tok
            run.font.color.rgb = base_color


def add_md_table(doc: Document, table_lines: list[str]) -> None:
    rows_parsed: list[list[str]] = []
    for idx, line in enumerate(table_lines):
        stripped = line.strip().strip("|")
        cells = [c.strip() for c in stripped.split("|")]
        if idx == 1 and all(re.fullmatch(r":?-+:?", c.replace(" ", "")) for c in cells):
            continue
        rows_parsed.append(cells)

    if not rows_parsed:
        return

    n_cols = max(len(r) for r in rows_parsed)
    tbl = doc.add_table(rows=len(rows_parsed), cols=n_cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)

    for r_i, row_data in enumerate(rows_parsed):
        for c_i in range(n_cols):
            val = row_data[c_i] if c_i < len(row_data) else ""
            cell = tbl.cell(r_i, c_i)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            if r_i == 0:
                set_cell_shading(cell, "1B82C6")
                r = p.add_run(val.replace("**", "").replace("`", ""))
                r.font.name = "Segoe UI"
                r.font.size = Pt(9.5)
                r.bold = True
                r.font.color.rgb = RGBColor(255, 255, 255)
            else:
                if r_i % 2 == 0:
                    set_cell_shading(cell, "F8FAFC")
                add_formatted_runs(p, val, base_size=9.2)
    doc.add_paragraph()


def build_docx_report() -> Path:
    doc = Document()

    for sec in doc.sections:
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.0)
        sec.right_margin = Cm(2.0)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Segoe UI"
    normal_style.font.size = Pt(10.5)

    # Cover Header Banner
    p_badge = doc.add_paragraph()
    p_badge.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rb = p_badge.add_run("RIKKEIEDU • BÁO CÁO ĐỀ THI THỰC HÀNH GIỮA MÔN DA301 – ĐỀ SỐ 08")
    rb.font.name = "Segoe UI"
    rb.font.size = Pt(11)
    rb.bold = True
    rb.font.color.rgb = C_CYAN_DARK

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rt = p_title.add_run(
        "HỆ THỐNG DATA ANALYTICS AGENT TẤT ĐỊNH:\nCHẨN ĐOÁN DOANH THU KHÓA HỌC & TƯƠNG TÁC HỌC VIÊN\nTRUNG TÂM ĐÀO TẠO HỌC MỞ"
    )
    rt.font.name = "Segoe UI"
    rt.font.size = Pt(17)
    rt.bold = True
    rt.font.color.rgb = C_NAVY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rs = p_sub.add_run(
        "Nhóm 5: Nguyễn Thu Hương (Trưởng nhóm) • La Thị Ngọc Anh • Nguyễn Phương Linh • Đào Thị Ánh Tuyết • Vũ Anh Thư\n"
        "Kho mã nguồn GitHub: https://github.com/nguyenhuong27012007-glitch/DA301-Gi-a-m-n--08-Nh-m-5"
    )
    rs.font.name = "Segoe UI"
    rs.font.size = Pt(10)
    rs.font.color.rgb = C_MUTED

    lines = MD_REPORT.read_text(encoding="utf-8").splitlines()
    i = 0
    # Skip top 6 header lines already formatted on cover banner
    while i < len(lines) and not lines[i].startswith("## TÓM TẮT ĐIỀU HÀNH"):
        i += 1

    chart_files = [
        ("01_revenue_distribution.png", "Hình 1: Phân phối doanh thu mỗi giao dịch hoàn tất (COMPLETED) năm 2025"),
        ("02_monthly_revenue_trend.png", "Hình 2: Xu hướng doanh thu thực hiện và chỉ tiêu qua 12 tháng năm 2025"),
        ("03_channel_category_comparison.png", "Hình 3: So sánh doanh thu và mức tham gia bình quân theo Kênh và Nhóm khóa học"),
        ("04_discount_vs_attendance.png", "Hình 4: Quan hệ giữa tỷ lệ giảm giá học phí và mức tham gia khóa học"),
    ]

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        if stripped.startswith("$$") and stripped.endswith("$$"):
            p_eq = doc.add_paragraph()
            p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r_eq = p_eq.add_run("raw_rows (48,480) = clean_rows (45,120) + quarantine_rows (2,880) + duplicate_rows (480)")
            r_eq.font.name = "Consolas"
            r_eq.font.size = Pt(11)
            r_eq.bold = True
            r_eq.font.color.rgb = C_NAVY
            i += 1
            continue

        if stripped.startswith("|"):
            tbl_buf: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_buf.append(lines[i])
                i += 1
            add_md_table(doc, tbl_buf)
            continue

        if stripped.startswith("## "):
            h_txt = stripped[3:].strip()
            p_h1 = doc.add_paragraph()
            p_h1.paragraph_format.space_before = Pt(14)
            p_h1.paragraph_format.space_after = Pt(4)
            rh1 = p_h1.add_run(h_txt)
            rh1.font.name = "Segoe UI"
            rh1.font.size = Pt(13.5)
            rh1.bold = True
            rh1.font.color.rgb = C_NAVY
            i += 1
            continue

        if stripped.startswith("### ") or stripped.startswith("#### "):
            lvl = 4 if stripped.startswith("### ") else 5
            h_txt = stripped[lvl:].strip()
            p_h2 = doc.add_paragraph()
            p_h2.paragraph_format.space_before = Pt(10)
            p_h2.paragraph_format.space_after = Pt(3)
            rh2 = p_h2.add_run(h_txt)
            rh2.font.name = "Segoe UI"
            rh2.font.size = Pt(11.5 if lvl == 4 else 10.8)
            rh2.bold = True
            rh2.font.color.rgb = C_CYAN_DARK
            i += 1

            # Embed all 4 300-DPI charts right inside Section 2.2!
            if "2.2. Hệ thống 4 biểu đồ khám phá" in h_txt:
                for c_fname, c_cap in chart_files:
                    cp = CHARTS_DIR / c_fname
                    if cp.exists():
                        pic_p = doc.add_paragraph()
                        pic_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        pic_p.add_run().add_picture(str(cp), width=Inches(6.2))
                        cap_p = doc.add_paragraph()
                        cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        cap_p.paragraph_format.space_after = Pt(8)
                        rc = cap_p.add_run(c_cap)
                        rc.font.name = "Segoe UI"
                        rc.font.size = Pt(9.5)
                        rc.italic = True
                        rc.font.color.rgb = C_MUTED
            continue

        if stripped.startswith("> "):
            quote_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            pq = doc.add_paragraph()
            pq.paragraph_format.left_indent = Cm(0.8)
            pq.paragraph_format.space_before = Pt(4)
            pq.paragraph_format.space_after = Pt(6)
            add_formatted_runs(pq, " ".join(quote_lines), base_size=10.0, base_color=C_NAVY)
            continue

        # Bullet / numbered list / normal paragraph
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.22
        if line.startswith("  - ") or line.startswith("   - ") or re.match(r"^\s+\d+\.\s", line):
            p.paragraph_format.left_indent = Cm(0.85)
            add_formatted_runs(p, "• " + re.sub(r"^(\s*-\s+|\s*\d+\.\s+)", "", line))
        elif stripped.startswith("- "):
            p.paragraph_format.left_indent = Cm(0.35)
            add_formatted_runs(p, "• " + stripped[2:])
        else:
            add_formatted_runs(p, stripped)
        i += 1

    # Append Section 6: Bảng Phân Việc 5 Thành Viên Nhóm 5 (required on Page 5 of Exam PDF!)
    p_sec6 = doc.add_paragraph()
    p_sec6.paragraph_format.space_before = Pt(14)
    r6 = p_sec6.add_run("PHẦN 6: BẢNG PHÂN CÔNG CÔNG VIỆC CỦA CÁC THÀNH VIÊN NHÓM 5")
    r6.font.name = "Segoe UI"
    r6.font.size = Pt(13.5)
    r6.bold = True
    r6.font.color.rgb = C_NAVY

    team_table_md = [
        "| STT | Họ và tên | Vai trò chính | Phần việc & Skills phụ trách | Chỉ số & Bài kiểm thử giải trình |",
        "|---:|---|---|---|---|",
        "| 1 | **Nguyễn Thu Hương** (Trưởng nhóm) | System Architect & Orchestrator | Thiết kế kiến trúc 5 tầng DA301, điều phối 4 Chốt HITL (`run_pipeline.py`, `page.tsx`), tổng hợp 3 Insight F-C-A-I & 2 Hành động | Ngưỡng dừng Chốt 2 (`5.94% > 5%`), Test 8 (Thiếu cột bắt buộc & Bảo toàn kết quả cũ) |",
        "| 2 | **La Thị Ngọc Anh** | Data Engineering Lead (Skill 1) | Ánh xạ `schema_mapping.json`, chuẩn hóa, khử trùng `480` dòng, cách ly `2,880` dòng, gắn cờ IQR & tiền tổng hợp `events.csv` | Đối soát `48,480 = 45,120 + 2,880 + 480`, xử lý `11,412` dòng không sự kiện (`NA`), Test 1, 2, 3, 5 |",
        "| 3 | **Nguyễn Phương Linh** | Exploratory Analytics Lead (Skill 2) | Thống kê mô tả `COMPLETED` (`ddof=1`), kiểm định Spearman (`n=39,754`), kiểm tra ngoại lai hợp lệ & vẽ 4 biểu đồ 300 DPI | `mean` vs `median`, `std` (`CV=142.78%`), `Spearman rho=0.0068`, ngoại lai `D08-047932`, Test 4 |",
        "| 4 | **Đào Thị Ánh Tuyết** | KPI & Diagnostic Lead (Skill 3 & 4) | Xây dựng 6 KPI chuẩn `ROUND_HALF_UP` chống nhân chỉ tiêu, phân rã 5 chiều Q3–Q4, bảng chéo `channel × category` & 2 giả thuyết | 6 KPI năm 2025 (`465.72 tỷ` DT, đạt chỉ tiêu `96.43%`), nghịch lý Q3–Q4, Test 6 (Làm tròn `10.5→11` & Chia 0) |",
        "| 5 | **Vũ Anh Thư** | QA Verification & Deployment Lead (Task 5) | Bộ 8 test tự động, kiểm chứng độc lập thuần stdlib (`verify_kpi_independent.py`), Replay 2 lần, ghi `bugfix_log.md` & deploy Vercel | Đối soát độc lập 6/6 KPI sai số `0.00`, Test 7 (Nạp `replay_batch.csv` 2 lần giữ `46,120` dòng, `01/2026 = NA`) |",
    ]
    add_md_table(doc, team_table_md)

    doc.save(str(OUT_DOCX))
    return OUT_DOCX


if __name__ == "__main__":
    out_p = build_docx_report()
    print(f"Generated Word report successfully: {out_p}")
