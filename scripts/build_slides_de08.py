"""Generate 14-Slide Bright-Tone SmartArt PowerPoint Deck for DA301 - De 08 (Nhom 5).

Visual style modeled directly after the user's two template decks:
- Bright Cyan / Sky / Aqua / Ocean Blue palette on crisp white canvas
- Varied SmartArt infographic layouts (4 Circle Pillars, 5 Connected Chevrons, 2+3 Bento Chevron Grid,
  Chart + Full-Sentence Callout Cards, 6 KPI Infographic Grid, 5 Stacked Arrow Ribbons, Sky Wave Closing)
- Complete, natural full Vietnamese sentences on every slide for effortless live presentation + Speaker Notes.
"""

from __future__ import annotations

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
CHARTS_DIR = ROOT / "outputs" / "charts"
OUT_PPTX = ROOT / "DA301_De_08_Nhom_5_Slide_Thuyet_Trinh.pptx"

FONT_MAIN = "Segoe UI"

# Bright Palette (matching Sample Deck 2 & Sample Deck 1 SmartArt)
C_WHITE = RGBColor(255, 255, 255)
C_BG_LIGHT = RGBColor(248, 252, 255)
C_ICE = RGBColor(232, 246, 254)
C_SKY_SOFT = RGBColor(186, 228, 253)

C_CYAN_HEADER = RGBColor(34, 180, 232)     # #22B4E8 Signature top banner
C_HERO_BLUE = RGBColor(27, 130, 198)       # #1B82C6 Cover hero blue
C_CIRCLE_BLUE = RGBColor(41, 182, 246)     # #29B6F6 Pillar circles

# 5-Step Aqua -> Royal Blue Progression (from Sample Deck 2 Pages 4, 10, 11)
C_STEP_1 = RGBColor(126, 230, 226)         # Mint Aqua (dark text)
C_STEP_2 = RGBColor(54, 209, 206)          # Turquoise (dark text)
C_STEP_3 = RGBColor(46, 180, 236)          # Sky Blue (white text)
C_STEP_4 = RGBColor(35, 132, 206)          # Ocean Blue (white text)
C_STEP_5 = RGBColor(19, 78, 134)           # Royal Navy (white text)

# Bright Accent Colors (from Sample Deck 1 SmartArt)
C_EMERALD = RGBColor(16, 185, 129)
C_EMERALD_SOFT = RGBColor(236, 253, 245)
C_AMBER = RGBColor(245, 158, 11)
C_AMBER_SOFT = RGBColor(255, 251, 235)
C_ROSE = RGBColor(225, 29, 72)
C_ROSE_SOFT = RGBColor(255, 241, 242)
C_VIOLET = RGBColor(124, 58, 237)
C_VIOLET_SOFT = RGBColor(245, 243, 255)

# Typography Colors
C_INK = RGBColor(15, 23, 42)
C_SLATE = RGBColor(51, 65, 85)
C_MUTED = RGBColor(100, 116, 139)
C_BORDER = RGBColor(203, 213, 225)


def set_slide_bg(slide, color: RGBColor = C_WHITE) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor | None = None,
    line_color: RGBColor | None = None,
    line_pt: float = 1.0,
    shape_type=MSO_SHAPE.RECTANGLE,
):
    shp = slide.shapes.add_shape(
        shape_type, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    if shape_type == MSO_SHAPE.ROUNDED_RECTANGLE and len(shp.adjustments) > 0:
        # Subtle modern corner radius independent of aspect ratio
        min_dim = min(width, height)
        shp.adjustments[0] = min(0.12, 0.09 / max(min_dim, 0.2))
    if fill_color is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill_color
    else:
        shp.fill.background()

    if line_color is not None:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(line_pt)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_textbox(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    font_size: float = 12,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = C_INK,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    line_spacing: float = 1.18,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)

    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = line
        run.font.name = FONT_MAIN
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
    return tb


def add_rich_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    body: str,
    bg_color: RGBColor = C_WHITE,
    border_color: RGBColor = C_BORDER,
    accent_bar_color: RGBColor | None = None,
    title_color: RGBColor = C_INK,
    body_color: RGBColor = C_SLATE,
    title_size: float = 12.5,
    body_size: float = 10.8,
):
    add_rect(
        slide,
        left,
        top,
        width,
        height,
        fill_color=bg_color,
        line_color=border_color,
        line_pt=1.0,
        shape_type=MSO_SHAPE.ROUNDED_RECTANGLE,
    )
    pad_left = 0.16
    if accent_bar_color is not None:
        add_rect(
            slide,
            left + 0.02,
            top + 0.10,
            0.08,
            height - 0.20,
            fill_color=accent_bar_color,
            shape_type=MSO_SHAPE.ROUNDED_RECTANGLE,
        )
        pad_left = 0.20

    tb = slide.shapes.add_textbox(
        Inches(left + pad_left),
        Inches(top + 0.08),
        Inches(width - pad_left - 0.12),
        Inches(height - 0.14),
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.space_after = Pt(4)
    r0 = p0.add_run()
    r0.text = title
    r0.font.name = FONT_MAIN
    r0.font.size = Pt(title_size)
    r0.font.bold = True
    r0.font.color.rgb = title_color

    for line in body.split("\n"):
        p = tf.add_paragraph()
        p.line_spacing = 1.18
        p.space_after = Pt(3)
        r = p.add_run()
        r.text = line
        r.font.name = FONT_MAIN
        r.font.size = Pt(body_size)
        r.font.color.rgb = body_color


def add_cyan_header(
    slide,
    title: str,
    subtitle: str,
    slide_num: int,
    presenter: str,
) -> None:
    set_slide_bg(slide, C_WHITE)
    # Top bright cyan banner matching Sample Deck 2
    add_rect(slide, 0, 0, 13.333, 1.38, fill_color=C_CYAN_HEADER)
    # Right vertical thin bright cyan strip (like Sample Deck 2 Pages 2, 5)
    add_rect(slide, 13.18, 1.38, 0.153, 6.12, fill_color=C_CYAN_HEADER)

    title_pt = 20.5 if len(title) > 52 else 23.5
    add_textbox(
        slide,
        0.45,
        0.16,
        12.2,
        0.62,
        title,
        font_size=title_pt,
        bold=True,
        color=C_WHITE,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(
        slide,
        0.55,
        0.78,
        11.8,
        0.48,
        subtitle,
        font_size=13,
        bold=False,
        color=RGBColor(240, 250, 255),
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )
    # Subtle footer with presenter cue & slide number
    add_textbox(
        slide,
        0.45,
        7.14,
        12.4,
        0.30,
        f"DA301 Giữa môn • Đề 08: Trung tâm Học Mở  |  Người trình bày: {presenter}  |  Trang {slide_num}/14",
        font_size=9.2,
        color=C_MUTED,
        align=PP_ALIGN.RIGHT,
    )


def add_speaker_notes(slide, notes: str) -> None:
    ns = slide.notes_slide
    ns.notes_text_frame.text = notes


def add_pill_number(slide, left: float, top: float, num_str: str, num_color: RGBColor) -> None:
    pill = add_rect(
        slide,
        left,
        top,
        0.52,
        0.68,
        fill_color=C_WHITE,
        shape_type=MSO_SHAPE.ROUNDED_RECTANGLE,
    )
    tf = pill.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = num_str
    r.font.name = FONT_MAIN
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = num_color


def build_presentation() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: COVER SLIDE (Split Bright Hero Style like Sample Deck 2 Page 1)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s1, C_ICE)
    # Left Bright Infographic Panel (0 .. 4.45")
    add_rect(s1, 0, 0, 4.45, 7.5, fill_color=RGBColor(235, 248, 255))
    add_rect(s1, 0.38, 0.55, 3.68, 1.35, fill_color=C_WHITE, line_color=C_SKY_SOFT, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
    add_textbox(s1, 0.52, 0.65, 3.4, 0.40, "48,480 DÒNG GIAO DỊCH GỐC", font_size=13.5, bold=True, color=C_HERO_BLUE)
    add_textbox(
        s1,
        0.52,
        1.05,
        3.4,
        0.75,
        "Xử lý tất định 100% toàn bộ lịch sử năm 2025 của 30 cơ sở và 71,824 nhật ký điểm danh.",
        font_size=10.2,
        color=C_SLATE,
    )

    add_rect(s1, 0.38, 2.12, 3.68, 1.35, fill_color=C_WHITE, line_color=C_SKY_SOFT, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
    add_textbox(s1, 0.52, 2.22, 3.4, 0.40, "465.72 TỶ VNĐ DOANH THU", font_size=13.5, bold=True, color=C_EMERALD)
    add_textbox(
        s1,
        0.52,
        2.62,
        3.4,
        0.75,
        "Tính chính xác từng đồng bằng Decimal ROUND_HALF_UP, đối soát độc lập sai số 0.00 VNĐ.",
        font_size=10.2,
        color=C_SLATE,
    )

    add_rect(s1, 0.38, 3.69, 3.68, 1.35, fill_color=C_WHITE, line_color=C_SKY_SOFT, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
    add_textbox(s1, 0.52, 3.79, 3.4, 0.40, "4 CHỐT KIỂM TRA & HITL", font_size=13.5, bold=True, color=C_AMBER)
    add_textbox(
        s1,
        0.52,
        4.19,
        3.4,
        0.75,
        "Tự động tạm dừng chờ con người phê duyệt khi tỷ lệ cách ly vượt ngưỡng an toàn 5.00%.",
        font_size=10.2,
        color=C_SLATE,
    )

    add_rect(s1, 0.38, 5.26, 3.68, 1.65, fill_color=C_WHITE, line_color=C_SKY_SOFT, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
    add_textbox(s1, 0.52, 5.36, 3.4, 0.40, "WEB AGENT TRỰC TUYẾN VERCEL", font_size=13.5, bold=True, color=C_VIOLET)
    add_textbox(
        s1,
        0.52,
        5.76,
        3.4,
        1.05,
        "Cho phép giảng viên chọn dữ liệu gốc, tải CSV mới và kiểm thử trực tiếp 8/8 kịch bản ngay trên trình duyệt.",
        font_size=10.2,
        color=C_SLATE,
    )

    # Right Hero Blue Panel (4.45 .. 13.333")
    add_rect(s1, 4.45, 0, 8.883, 7.5, fill_color=C_HERO_BLUE)
    add_textbox(
        s1,
        4.95,
        0.65,
        7.9,
        0.45,
        "BÁO CÁO ĐỀ THI THỰC HÀNH GIỮA MÔN DA301 – ĐỀ SỐ 08",
        font_size=13,
        bold=True,
        color=C_STEP_1,
        align=PP_ALIGN.CENTER,
    )
    add_textbox(
        s1,
        4.85,
        1.20,
        8.1,
        2.55,
        "XÂY DỰNG DATA ANALYTICS AGENT\nCHẨN ĐOÁN DOANH THU KHÓA HỌC\n& TƯƠNG TÁC HỌC VIÊN\nTRUNG TÂM ĐÀO TẠO HỌC MỞ",
        font_size=26.5,
        bold=True,
        color=C_WHITE,
        align=PP_ALIGN.CENTER,
        line_spacing=1.22,
    )
    # Thin white horizontal divider
    add_rect(s1, 5.55, 4.00, 6.7, 0.03, fill_color=RGBColor(186, 230, 253))

    add_textbox(
        s1,
        4.95,
        4.22,
        7.9,
        0.42,
        "THÀNH VIÊN THỰC HIỆN – NHÓM 5",
        font_size=13.5,
        bold=True,
        color=C_WHITE,
        align=PP_ALIGN.CENTER,
    )

    members_cover = [
        "1. Nguyễn Thu Hương (Trưởng nhóm) – Kiến trúc 5 tầng, Chốt HITL & Báo cáo Chiến lược",
        "2. La Thị Ngọc Anh – Kỹ thuật Dữ liệu (Skill 1: Làm sạch, Khử trùng, Cách ly & Nối bảng)",
        "3. Nguyễn Phương Linh – Phân tích Khám phá (Skill 2: Thống kê EDA, Tương quan & Biểu đồ)",
        "4. Đào Thị Ánh Tuyết – Động cơ KPI & Chẩn đoán 5 chiều Q3–Q4 (Skill 3 & Skill 4)",
        "5. Vũ Anh Thư – Kiểm thử Độc lập 8 Test Cases, Replay Idempotent & Triển khai Vercel",
    ]
    add_textbox(
        s1,
        5.10,
        4.72,
        7.65,
        2.35,
        "\n".join(members_cover),
        font_size=11.5,
        color=RGBColor(240, 249, 255),
        align=PP_ALIGN.LEFT,
        line_spacing=1.35,
    )
    add_speaker_notes(
        s1,
        "Xin chào thầy/cô và hội đồng chấm thi. Nhóm 5 xin trình bày sản phẩm Data Analytics Agent tất định giải quyết bài toán Đề 08 của Trung tâm Đào tạo Học Mở.",
    )

    # =========================================================================
    # SLIDE 2: BỐI CẢNH & VẤN ĐỀ QUẢN TRỊ (4 Circle Pillars like Sample Deck 2 Page 2)
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_cyan_header(
        s2,
        "BỐI CẢNH VÀ BÀI TOÁN QUẢN TRỊ TẠI HỌC MỞ",
        "Kiểm chứng đề xuất mở rộng kênh Đối tác (PARTNER) bằng dữ liệu doanh thu và mức tham gia học tập",
        slide_num=2,
        presenter="Nguyễn Thu Hương",
    )

    pillars_s2 = [
        (
            "01",
            "Đề xuất của Giám đốc",
            "Mở rộng kênh PARTNER",
            "Giám đốc Trung tâm Học Mở muốn đẩy mạnh tuyển sinh qua kênh đối tác với kỳ vọng gia tăng nhanh quy mô doanh thu học phí trong giai đoạn cuối năm.",
        ),
        (
            "02",
            "Yêu cầu Phòng Đào tạo",
            "Kiểm tra attendance_pct",
            "Trưởng phòng Đào tạo yêu cầu phải đối chiếu chặt chẽ tỷ lệ tham gia học thực tế của học viên ở từng kênh trước khi đưa ra khuyến nghị mở rộng.",
        ),
        (
            "03",
            "Thách thức Dữ liệu Thô",
            "48,480 giao dịch & 71,824 log",
            "Hai nguồn giao dịch có tên cột khác nhau, lẫn bản ghi lặp và lỗi bẩn; bảng điểm danh có nhiều dòng trên một lượt đăng ký dễ làm nhân bản doanh thu khi nối.",
        ),
        (
            "04",
            "Câu hỏi Trọng tâm Q3–Q4",
            "Truy vết động lực biến động",
            "Agent phải tính toán tất định 100% trên toàn bộ lịch sử để chỉ rõ cơ sở, kênh tuyển sinh và nhóm khóa học nào đóng góp vào chênh lệch doanh thu Quý III – Quý IV.",
        ),
    ]

    for idx, (num, badge, heading, desc) in enumerate(pillars_s2):
        cx = 0.55 + idx * 3.12
        # Bright cyan circle icon matching Sample Deck 2 Page 2
        circ = add_rect(
            s2, cx + 0.88, 1.78, 1.15, 1.15, fill_color=C_CIRCLE_BLUE, shape_type=MSO_SHAPE.OVAL
        )
        tf = circ.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = num
        r.font.name = FONT_MAIN
        r.font.size = Pt(22)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

        add_textbox(
            s2, cx, 3.12, 2.90, 0.36, badge, font_size=13.5, bold=True, color=C_HERO_BLUE, align=PP_ALIGN.CENTER
        )
        add_textbox(
            s2, cx, 3.48, 2.90, 0.36, heading, font_size=12, bold=True, color=C_INK, align=PP_ALIGN.CENTER
        )
        add_rect(
            s2, cx + 0.05, 3.92, 2.80, 2.85, fill_color=C_BG_LIGHT, line_color=C_SKY_SOFT, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE
        )
        add_textbox(
            s2,
            cx + 0.16,
            4.06,
            2.58,
            2.60,
            desc,
            font_size=11.2,
            color=C_SLATE,
            align=PP_ALIGN.LEFT,
            line_spacing=1.28,
        )

    add_speaker_notes(
        s2,
        "Slide 2 trình bày rõ bối cảnh quản trị từ trang 1 đề thi: mâu thuẫn góc nhìn giữa Giám đốc và Trưởng phòng Đào tạo, cùng lý do nhóm phải thiết kế hệ thống phân tích tất định thay vì dùng LLM cộng số.",
    )

    # =========================================================================
    # SLIDE 3: KIẾN TRÚC 5 TẦNG & PHÂN CÔNG 5 THÀNH VIÊN (5 Connected Chevrons)
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_cyan_header(
        s3,
        "KIẾN TRÚC 5 TẦNG DA301 & PHÂN CÔNG NHÓM 5",
        "Tổ chức luồng xử lý một chiều từ dữ liệu gốc Read-Only đến hệ thống 4 Skills và phân vai rõ ràng cho 5 thành viên",
        slide_num=3,
        presenter="Nguyễn Thu Hương",
    )

    layers = [
        ("TẦNG 1\nTiếp nhận Read-Only", C_STEP_1, C_INK, "Đọc nguyên trạng 12 tệp dữ liệu gốc, gắn dấu vết tệp/dòng nguồn và bảo vệ mã băm SHA-256."),
        ("TẦNG 2\nBộ Điều phối", C_STEP_2, C_INK, "Kiểm soát luồng chạy tuần tự qua 4 Chốt kiểm tra, tự động dừng lại khi phát hiện lỗi hoặc vượt ngưỡng."),
        ("TẦNG 3\n4 Skills Chuyên biệt", C_STEP_3, C_WHITE, "Thực thi độc lập 4 mô-đun: Làm sạch dữ liệu, Khám phá EDA, Tính toán 6 KPI và Chẩn đoán 5 chiều."),
        ("TẦNG 4\nSandbox Tính toán", C_STEP_4, C_WHITE, "Tính tiền chính xác bằng Decimal ROUND_HALF_UP trên cả Python và trình duyệt Web với sai số 0 VNĐ."),
        ("TẦNG 5\nKiểm soát & HITL", C_STEP_5, C_WHITE, "Con người phê duyệt các ca cảnh báo cách ly, kết xuất báo cáo F-C-A-I và vận hành trực tuyến trên Vercel."),
    ]

    for idx, (l_title, col, txt_col, l_desc) in enumerate(layers):
        lx = 0.45 + idx * 2.48
        add_rect(
            s3, lx, 1.65, 2.38, 1.05, fill_color=col, shape_type=MSO_SHAPE.CHEVRON
        )
        add_textbox(
            s3,
            lx + 0.22,
            1.73,
            1.92,
            0.88,
            l_title,
            font_size=10.5,
            bold=True,
            color=txt_col,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
            line_spacing=1.15,
        )

        add_rect(
            s3, lx, 2.82, 2.38, 1.65, fill_color=C_BG_LIGHT, line_color=col, line_pt=1.2, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE
        )
        add_textbox(s3, lx + 0.10, 2.92, 2.18, 1.48, l_desc, font_size=10.2, color=C_SLATE, line_spacing=1.20)

    # Bottom Section: 5 Team Member Cards
    add_textbox(
        s3,
        0.45,
        4.60,
        12.4,
        0.35,
        "PHÂN CÔNG PHẦN VIỆC CỤ THỂ CHO 5 THÀNH VIÊN TRONG NHÓM (MỖI THÀNH VIÊN CHỊU TRÁCH NHIỆM RÕ SKILL, KPI & TEST CASE):",
        font_size=11,
        bold=True,
        color=C_HERO_BLUE,
    )

    team_cards = [
        ("1. Nguyễn Thu Hương", "Trưởng nhóm • Task 1", "Thiết kế kiến trúc 5 tầng, điều phối Chốt 2 HITL, kiểm soát Test 8 (thiếu cột) và tổng hợp 3 Insight F-C-A-I."),
        ("2. La Thị Ngọc Anh", "Data Prep • Skill 1", "Chuẩn hóa, khử trùng 480 dòng, cách ly 2,880 dòng, gộp events trước khi nối và bảo vệ Test 1, 2, 3, 5."),
        ("3. Nguyễn Phương Linh", "EDA & Charts • Skill 2", "Tính thống kê mô tả ddof=1, kiểm định Spearman, rà soát ngoại lai hợp lệ, vẽ 4 biểu đồ và bảo vệ Test 4."),
        ("4. Đào Thị Ánh Tuyết", "KPI & Chẩn đoán • Skill 3–4", "Xây dựng 6 KPI chống nhân chỉ tiêu, phân rã 5 chiều Q3–Q4, kiểm định 2 giả thuyết và bảo vệ Test 6."),
        ("5. Vũ Anh Thư", "QA & Deploy • Task 5", "Viết kiểm chứng KPI độc lập thuần stdlib, kiểm thử nạp lặp replay 2 lần (Test 7) và triển khai Web lên Vercel."),
    ]
    for idx, (m_name, m_role, m_desc) in enumerate(team_cards):
        mx = 0.45 + idx * 2.48
        add_rich_card(
            s3,
            mx,
            4.98,
            2.38,
            2.05,
            f"{m_name}\n({m_role})",
            m_desc,
            bg_color=C_WHITE,
            border_color=C_SKY_SOFT,
            accent_bar_color=C_HERO_BLUE,
            title_color=C_HERO_BLUE,
            title_size=10.5,
            body_size=9.7,
        )

    add_speaker_notes(
        s3,
        "Slide 3 giúp hội đồng thấy ngay kiến trúc 5 tầng khớp lý thuyết môn DA301 và bảng phân việc thực tế cho cả 5 bạn trong nhóm.",
    )

    # =========================================================================
    # SLIDE 4: QUY CHẾ 4 CHỐT KIỂM TRA GO / STOP / HITL (4 Horizontal SmartArt Bars)
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_cyan_header(
        s4,
        "QUY CHẾ 4 CHỐT KIỂM TRA TỰ ĐỘNG & CON NGƯỜI (HITL)",
        "Xác định tường minh điều kiện để Agent được chạy tiếp (GO) và khi nào bắt buộc dừng lại (STOP)",
        slide_num=4,
        presenter="Nguyễn Thu Hương",
    )

    checkpoints = [
        (
            "CHỐT 1",
            "Kiểm định Khế ước Schema & Khóa chính Danh mục (Trước Skill 1)",
            "• ĐI TIẾP (GO): Tệp giao dịch sau ánh xạ có đủ 12 cột bắt buộc và 4 bảng danh mục có khóa chính duy nhất 100%.\n• DỪNG CỨNG (STOP): Phát hiện thiếu cột bắt buộc → báo lỗi [SCHEMA_ERROR] ngay lập tức và giữ nguyên vẹn kết quả hợp lệ cũ.",
            C_STEP_2,
            C_INK,
        ),
        (
            "CHỐT 2",
            "Đối soát Tổng dòng, Xung đột Khóa & Ngưỡng Cách ly 5% (Sau Skill 1 – HITL)",
            "• DỪNG CỨNG: Nếu gặp mã record_id trùng nhau nhưng khác nội dung nghiệp vụ → cách ly toàn bộ nhóm mã xung đột.\n• TẠM DỪNG CHỜ NGƯỜI DUYỆT (HITL): Bộ Đề 08 có tỷ lệ cách ly 5.94% (> ngưỡng 5%), Agent dừng lại để con người kiểm tra 6 nhóm lỗi rồi mới bấm duyệt.",
            C_AMBER,
            C_WHITE,
        ),
        (
            "CHỐT 3",
            "Toàn vẹn Phép Nối Danh mục, Nhật ký Events & Chỉ tiêu Tháng (Skill 1 & Skill 3)",
            "• ĐI TIẾP (GO): Số dòng sạch giữ nguyên 45,120 dòng và tổng chỉ tiêu sau nối khớp đúng 482,961,788,443 VNĐ.\n• DỪNG CỨNG (STOP): Số giao dịch hoặc doanh thu bị phình to sau phép nối, hoặc chỉ tiêu tháng bị nhân bội theo số lượng giao dịch.",
            C_STEP_3,
            C_WHITE,
        ),
        (
            "CHỐT 4",
            "Đối soát Phân rã 5 Chiều & Kiểm chứng KPI Độc lập (Sau Skill 4 & Task 5)",
            "• ĐI TIẾP (GO): Cả 5 chiều phân rã đều khớp tổng chênh lệch Q4–Q3 (+2,316,746,530 VNĐ) và đối soát độc lập đạt sai số 0.00 VNĐ.\n• DỪNG CỨNG (STOP): Sai lệch tổng đóng góp các nhóm hoặc thất bại ở bất kỳ bài kiểm thử nào trong 8 bài kiểm thử bắt buộc.",
            C_STEP_5,
            C_WHITE,
        ),
    ]

    for idx, (cp_code, cp_title, cp_body, badge_col, badge_txt) in enumerate(checkpoints):
        cy = 1.62 + idx * 1.34
        add_rect(
            s4, 0.55, cy, 1.75, 1.18, fill_color=badge_col, shape_type=MSO_SHAPE.CHEVRON
        )
        add_textbox(
            s4,
            0.82,
            cy + 0.28,
            1.35,
            0.62,
            cp_code,
            font_size=14,
            bold=True,
            color=badge_txt,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )

        add_rich_card(
            s4,
            2.42,
            cy,
            10.45,
            1.18,
            cp_title,
            cp_body,
            bg_color=C_AMBER_SOFT if idx == 1 else C_BG_LIGHT,
            border_color=badge_col,
            title_color=C_HERO_BLUE if idx != 1 else RGBColor(180, 83, 9),
            title_size=12,
            body_size=10.5,
        )

    add_speaker_notes(
        s4,
        "Slide 4 trả lời trực diện yêu cầu Task 1 trang 1: ít nhất 3 chốt kiểm tra (nhóm xây dựng đủ 4 chốt), chỉ rõ điều kiện tự động đi tiếp và khi nào dừng chờ người duyệt.",
    )

    # =========================================================================
    # SLIDE 5: SKILL 1 - LÀM SẠCH & ĐỐI SOÁT (2+3 Bento Chevron Grid like Deck 2 Page 4)
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_cyan_header(
        s5,
        "KẾT QUẢ LÀM SẠCH & ĐỐI SOÁT DỮ LIỆU (TASK 2)",
        "Phương trình đối soát khớp tuyệt đối: 48,480 dòng gốc = 45,120 dòng sạch + 2,880 dòng cách ly (5.94%) + 480 dòng trùng",
        slide_num=5,
        presenter="La Thị Ngọc Anh",
    )

    # Top row: 2 wide blocks (01, 02)
    add_rect(s5, 0.45, 1.62, 6.15, 2.55, fill_color=C_STEP_1)
    add_pill_number(s5, 0.72, 2.52, "01", C_HERO_BLUE)
    add_textbox(
        s5, 1.42, 1.82, 4.95, 0.42, "CHUẨN HÓA & KHỬ TRÙNG TƯƠNG ĐƯƠNG", font_size=14, bold=True, color=C_INK
    )
    add_textbox(
        s5,
        1.42,
        2.28,
        4.98,
        1.75,
        "Hệ thống đổi tên cột source_B theo schema_mapping.json, cắt khoảng trắng 480 mã, viết hoa 960 trường, gỡ dấu phẩy 480 số tiền và chuẩn hóa 480 ngày DD/MM/YYYY về ISO. Sau chuẩn hóa, 480 bản ghi xuất lặp tương đương được đẩy sang duplicates.csv kèm đủ dấu vết dòng nguồn.",
        font_size=11,
        color=C_INK,
        line_spacing=1.24,
    )

    add_rect(s5, 6.68, 1.62, 6.20, 2.55, fill_color=C_STEP_2)
    add_pill_number(s5, 6.95, 2.52, "02", C_HERO_BLUE)
    add_textbox(
        s5, 7.65, 1.82, 5.00, 0.42, "CÁCH LY 2,880 DÒNG LỖI (KHÔNG BÙ GIÁ CHUẨN)", font_size=14, bold=True, color=C_INK
    )
    add_textbox(
        s5,
        7.65,
        2.28,
        5.02,
        1.75,
        "Phát hiện 6 nhóm lỗi độc lập (mỗi nhóm đúng 480 dòng): sai khóa ngoại course_id (UNKNOWN), thiếu campus_id, ngày sai lịch (2025-02-30), giá chữ (not_available), số lượng <= 0 và giảm giá > 1. Tuyệt đối không lấy standard_price điền thay giá giao dịch bị khuyết.",
        font_size=11,
        color=C_INK,
        line_spacing=1.24,
    )

    # Bottom row: 3 progressive blocks (03, 04, 05)
    bottom_blocks_s5 = [
        (
            "03",
            "BẢO TOÀN 3 TRẠNG THÁI",
            "Bảng sạch 45,120 dòng giữ đủ cả 39,754 đơn COMPLETED, 3,127 đơn CANCELLED và 2,239 đơn RETURNED đúng quy ước nghiệp vụ.",
            C_STEP_3,
        ),
        (
            "04",
            "GẮN CỜ NGOẠI LAI IQR",
            "Đánh dấu 257 giao dịch hợp lệ vượt ngưỡng IQR (87 đơn số lượng lớn, 248 đơn doanh thu lớn) nhưng giữ nguyên, không tự ý xóa.",
            C_STEP_4,
        ),
        (
            "05",
            "NỐI EVENTS AN TOÀN",
            "Gộp trước 71,824 sự kiện theo record_id: 11,412 dòng không sự kiện để trống NA (không gán 0), chặn 2,189 dòng cách ly quay lại.",
            C_STEP_5,
        ),
    ]
    for idx, (b_num, b_title, b_desc, b_col) in enumerate(bottom_blocks_s5):
        bx = 0.45 + idx * 4.16
        bw = 4.08 if idx < 2 else 4.11
        add_rect(s5, bx, 4.28, bw, 2.72, fill_color=b_col)
        add_pill_number(s5, bx + 0.22, 5.26, b_num, b_col)
        add_textbox(
            s5, bx + 0.90, 4.50, bw - 1.05, 0.42, b_title, font_size=13.5, bold=True, color=C_WHITE
        )
        add_textbox(
            s5, bx + 0.90, 4.98, bw - 1.05, 1.90, b_desc, font_size=11, color=C_WHITE, line_spacing=1.25
        )

    add_speaker_notes(
        s5,
        "Slide 5 tổng hợp trọn vẹn kết quả Task 2 của Ngọc Anh: đối soát tổng dòng, 6 lỗi cách ly, giữ ngoại lai IQR và tiền tổng hợp events.csv trước khi nối.",
    )

    # =========================================================================
    # SLIDE 6: SKILL 2 - PHÂN PHỐI DOANH THU & NGOẠI LAI (Left Cards + Chart 01)
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_cyan_header(
        s6,
        "PHÂN PHỐI DOANH THU & NGOẠI LAI HỢP LỆ (TASK 3)",
        "Lý giải bằng số liệu thực tế trên 39,754 giao dịch hoàn tất (COMPLETED) với quy ước độ lệch chuẩn mẫu ddof = 1",
        slide_num=6,
        presenter="Nguyễn Phương Linh",
    )

    cards_s6 = [
        (
            "1. Vì sao Mean (11.72 tr) cao hơn Median (10.09 tr)?",
            "Đa số học viên đăng ký lẻ 1–4 suất tạo nên vùng lõi P25–P75 từ 5.57 đến 15.17 triệu VNĐ (IQR = 9.60 triệu). Tuy nhiên, 248 hợp đồng đoàn thể kéo đuôi phải lên tới 721.51 triệu VNĐ (skewness = 23.29), kéo số trung bình vượt trung vị +1.62 triệu VNĐ.",
            C_HERO_BLUE,
        ),
        (
            "2. Độ lệch chuẩn 16.73 triệu VNĐ (CV = 142.78%) nói lên điều gì?",
            "Độ lệch chuẩn vượt cả trung bình cho thấy doanh thu từng đơn phân hóa thành 2 tệp khách hàng tách biệt (cá nhân B2C vs hợp đồng lô B2B). Do đó khi đánh giá mức thu điển hình cần dùng kèm trung vị (10.09 triệu) thay vì chỉ nhìn trung bình.",
            C_EMERALD,
        ),
        (
            "3. Kiểm tra thực tế các ngoại lai lớn hợp lệ (Giữ nguyên):",
            "Bản ghi D08-047932 (cơ sở U028, khóa Ngoại ngữ P021, 210 học viên, thu 721.51 triệu VNĐ) và D08-007294 (cơ sở U009, khóa Thiết kế P051, 150 học viên, thu 681.72 triệu VNĐ) đều đúng khóa danh mục và số lượng nguyên dương nên bắt buộc giữ lại.",
            C_AMBER,
        ),
    ]
    for idx, (ct, cb, acc) in enumerate(cards_s6):
        add_rich_card(
            s6,
            0.45,
            1.60 + idx * 1.82,
            5.35,
            1.70,
            ct,
            cb,
            bg_color=C_BG_LIGHT,
            border_color=C_SKY_SOFT,
            accent_bar_color=acc,
            title_color=C_INK,
            title_size=11.5,
            body_size=10.1,
        )

    # Chart 01 frame on the right
    add_rect(s6, 5.95, 1.60, 7.05, 5.34, fill_color=C_WHITE, line_color=C_BORDER, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
    c1_path = CHARTS_DIR / "01_revenue_distribution.png"
    if c1_path.exists():
        s6.shapes.add_picture(str(c1_path), Inches(6.05), Inches(1.72), width=Inches(6.85))

    add_speaker_notes(
        s6,
        "Slide 6 đáp ứng trọn vẹn yêu cầu trang 3 đề thi: không chép định nghĩa sách giáo khoa mà dùng chính số liệu bài làm để giải thích Mean vs Median, Std và kiểm chứng 2 ngoại lai cụ thể.",
    )

    # =========================================================================
    # SLIDE 7: XU HƯỚNG 12 THÁNG & TƯƠNG QUAN GIẢM GIÁ - CHUYÊN CẦN (Charts 02 & 04)
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_cyan_header(
        s7,
        "XU HƯỚNG 12 THÁNG & QUAN HỆ GIẢM GIÁ – CHUYÊN CẦN",
        "Đối chiếu tiến độ chỉ tiêu năm 2025 và kiểm định tương quan hạng Spearman trên 39,754 cặp quan sát hợp lệ",
        slide_num=7,
        presenter="Nguyễn Phương Linh",
    )

    # Left panel: Chart 02 + Full sentence explanation
    add_rect(s7, 0.45, 1.58, 6.12, 3.78, fill_color=C_WHITE, line_color=C_BORDER, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
    c2_path = CHARTS_DIR / "02_monthly_revenue_trend.png"
    if c2_path.exists():
        s7.shapes.add_picture(str(c2_path), Inches(0.55), Inches(1.66), width=Inches(5.92))

    add_rich_card(
        s7,
        0.45,
        5.46,
        6.12,
        1.56,
        "Diễn giải Xu hướng Doanh thu & Chỉ tiêu 12 Tháng:",
        "Cả 12 tháng trong năm 2025 đều đạt từ 94.3% (tháng 7) đến 97.6% (tháng 10) so với chỉ tiêu được giao. Tổng doanh thu Quý IV đạt 119.61 tỷ VNĐ, nhỉnh hơn Quý III (117.29 tỷ VNĐ) nhờ sự phục hồi mạnh vào tháng 10 và tháng 12.",
        bg_color=C_ICE,
        border_color=C_SKY_SOFT,
        accent_bar_color=C_HERO_BLUE,
        title_color=C_HERO_BLUE,
        title_size=11.5,
        body_size=10.3,
    )

    # Right panel: Chart 04 + Full sentence Spearman explanation & limitations
    add_rect(s7, 6.72, 1.58, 6.28, 3.78, fill_color=C_WHITE, line_color=C_BORDER, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
    c4_path = CHARTS_DIR / "04_discount_vs_attendance.png"
    if c4_path.exists():
        s7.shapes.add_picture(str(c4_path), Inches(6.82), Inches(1.82), width=Inches(6.08))

    add_rich_card(
        s7,
        6.72,
        5.46,
        6.28,
        1.56,
        "Lựa chọn Spearman (rho = 0.0068, p = 0.1731) & Giới hạn:",
        "Do discount_rate phân bố rời rạc 12 bậc và lệch phải (skew = 1.03), nhóm chọn Spearman làm thước đo chính (n = 39,754). Hệ số xấp xỉ 0 chứng tỏ giảm giá sâu trên 20% không làm tăng chuyên cần (~62.5%); giới hạn là chỉ phản ánh đơn COMPLETED, không hàm ý nhân quả.",
        bg_color=C_AMBER_SOFT,
        border_color=C_AMBER,
        accent_bar_color=C_AMBER,
        title_color=RGBColor(180, 83, 9),
        title_size=11.5,
        body_size=10.1,
    )

    add_speaker_notes(
        s7,
        "Slide 7 trình bày biểu đồ xu hướng tháng và biểu đồ phân tán giảm giá vs chuyên cần, nêu rõ lý do chọn Spearman, số cặp hợp lệ n=39,754 và giới hạn của hệ số.",
    )

    # =========================================================================
    # SLIDE 8: HỆ THỐNG 6 KPI NĂM 2025 (3x2 Bright Infographic Grid like Deck 1 Slide 5)
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    add_cyan_header(
        s8,
        "BỨC TRANH 6 KPI TÀI CHÍNH & ĐÀO TẠO NĂM 2025 (TASK 4)",
        "Tính toán chính xác bằng Decimal(ROUND_HALF_UP), gộp trước theo tháng–cơ sở và xử lý mẫu số bằng 0 trả về NA",
        slide_num=8,
        presenter="Đào Thị Ánh Tuyết",
    )

    kpis_s8 = [
        (
            "1. TỔNG DOANH THU GHI NHẬN",
            "465,720,850,973 VNĐ",
            "Công thức: SUM(r) trên COMPLETED (hủy/trả = 0).\nÝ nghĩa: Phản ánh quy mô học phí thực thu cả năm của 30 cơ sở sau khi đã trừ chiết khấu trên từng lượt đăng ký thành công.",
            C_HERO_BLUE,
            C_ICE,
        ),
        (
            "2. TỔNG LỢI NHUẬN GỘP",
            "205,306,047,493 VNĐ",
            "Công thức: SUM(g) = SUM(r - c), giá vốn 260.41 tỷ.\nÝ nghĩa: Nguồn thặng dư trực tiếp sau chi phí giảng dạy biến đổi để bù đắp chi phí vận hành cố định tại các cơ sở.",
            C_EMERALD,
            C_EMERALD_SOFT,
        ),
        (
            "3. BIÊN LỢI NHUẬN GỘP",
            "44.08%  (0.440835)",
            "Công thức: SUM(g) / SUM(r); nếu SUM(r)=0 trả về NA.\nÝ nghĩa: Mỗi 100 đồng doanh thu giữ lại được 44.08 đồng lãi gộp; chỉ số này bị kéo giảm mạnh khi tăng chiết khấu kênh đối tác.",
            RGBColor(13, 148, 136),
            RGBColor(240, 253, 250),
        ),
        (
            "4. GIÁ TRỊ ĐƠN HOÀN TẤT TB (AOV)",
            "11,715,068.95 VNĐ",
            "Công thức: SUM(r) / COUNT(COMPLETED = 39,754).\nÝ nghĩa: Quy mô thu trung bình mỗi giao dịch thành công, đạt mức cao nhờ đóng góp của các hợp đồng đào tạo theo đoàn.",
            C_STEP_4,
            C_BG_LIGHT,
        ),
        (
            "5. TỶ LỆ HOÀN THÀNH CHỈ TIÊU",
            "96.43%  (0.964302)",
            "Công thức: SUM(r) / SUM(target = 482.96 tỷ VNĐ).\nÝ nghĩa: Gộp trước trên 360 ô (month, campus_id) để không nhân chỉ tiêu; toàn hệ thống còn hụt 3.57% (17.24 tỷ) so với kế hoạch.",
            C_AMBER,
            C_AMBER_SOFT,
        ),
        (
            "6. KPI RIÊNG: TỶ LỆ THAM GIA TB",
            "62.57%  (COMPLETED)",
            "Công thức: MEAN(attendance_pct) trên COMPLETED.\nÝ nghĩa: Học viên hoàn tất khóa học mới tham gia trung bình gần 2/3 thời lượng, đòi hỏi giải pháp đồng hành học vụ sát sao hơn.",
            C_VIOLET,
            C_VIOLET_SOFT,
        ),
    ]

    for idx, (k_name, k_val, k_desc, h_col, bg_col) in enumerate(kpis_s8):
        col_i = idx % 3
        row_i = idx // 3
        kx = 0.45 + col_i * 4.20
        ky = 1.60 + row_i * 2.75

        add_rect(s8, kx, ky, 4.02, 2.55, fill_color=bg_col, line_color=h_col, line_pt=1.2, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
        add_rect(s8, kx, ky, 4.02, 0.48, fill_color=h_col, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
        add_textbox(
            s8, kx + 0.12, ky + 0.06, 3.78, 0.36, k_name, font_size=11.2, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER
        )
        add_textbox(
            s8, kx + 0.12, ky + 0.56, 3.78, 0.44, k_val, font_size=16, bold=True, color=h_col, align=PP_ALIGN.CENTER
        )
        add_textbox(
            s8, kx + 0.14, ky + 1.02, 3.74, 1.45, k_desc, font_size=10.1, color=C_INK, line_spacing=1.20
        )

    add_speaker_notes(
        s8,
        "Slide 8 trình bày đủ 6 KPI theo đúng yêu cầu Task 4 trang 4: công thức, đơn vị, cấp dữ liệu, xử lý mẫu số bằng 0 và ý nghĩa kinh doanh.",
    )

    # =========================================================================
    # SLIDE 9: PHÂN RÃ 5 CHIỀU Q3-Q4 & NGHỊCH LÝ LỢI NHUẬN (Chart 03 + 5D Cards)
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    add_cyan_header(
        s9,
        "PHÂN RÃ 5 CHIỀU BIẾN ĐỘNG DOANH THU QUÝ III – QUÝ IV",
        "Nghịch lý Q3→Q4 trên cùng 30 cơ sở: Doanh thu tăng +2,316,746,530 VNĐ (+1.98%) nhưng Lợi nhuận gộp giảm -4,362,532,590 VNĐ (-8.23%)",
        slide_num=9,
        presenter="Đào Thị Ánh Tuyết",
    )

    # Left: Chart 03
    add_rect(s9, 0.45, 1.58, 5.75, 5.42, fill_color=C_WHITE, line_color=C_BORDER, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
    c3_path = CHARTS_DIR / "03_channel_category_comparison.png"
    if c3_path.exists():
        s9.shapes.add_picture(str(c3_path), Inches(0.55), Inches(1.92), width=Inches(5.55))
    add_textbox(
        s9,
        0.58,
        1.64,
        5.50,
        0.30,
        "So sánh quy mô Doanh thu & Chuyên cần cả năm theo Kênh & Nhóm khóa",
        font_size=10.5,
        bold=True,
        color=C_HERO_BLUE,
        align=PP_ALIGN.CENTER,
    )

    # Right: 5 Independent Reconciled Dimension Cards
    dims_s9 = [
        (
            "1. Chiều Kênh (channel) – Nguyên nhân gốc của nghịch lý lợi nhuận:",
            "Kênh DIRECT tăng +5.84 tỷ (+14.96%) và WEBSITE tăng +5.40 tỷ (+14.40%), nhưng riêng PARTNER sụt giảm -8.93 tỷ VNĐ (-21.93%) do đẩy mức giảm giá bình quân từ 6.79% (Q3) vọt lên 22.81% (Q4), làm bốc hơi -8.18 tỷ lợi nhuận gộp.",
            C_ROSE,
            C_ROSE_SOFT,
        ),
        (
            "2. Chiều Nhóm khóa học (category) – Ngoại ngữ gánh toàn trung tâm:",
            "Nhóm LANGUAGE bứt phá +8.10 tỷ VNĐ (+27.57%, bằng 349.66% mức tăng ròng), bù đắp toàn bộ đà suy giảm của ba nhóm còn lại là OFFICE (-3.12 tỷ, -10.88%), DESIGN (-1.90 tỷ) và BUSINESS (-0.76 tỷ).",
            C_HERO_BLUE,
            C_ICE,
        ),
        (
            "3. Chiều Vùng (region), Phân khúc (segment) & Cơ sở (30 campus_id):",
            "Vùng NAM tăng +2.97 tỷ, BAC tăng +0.55 tỷ trong khi TRUNG giảm -1.20 tỷ. Học viên REGULAR (+1.71 tỷ) và PRIORITY (+1.31 tỷ) tăng tốt nhưng học viên mới NEW giảm -0.70 tỷ. Cơ sở U014 tăng mạnh nhất (+1.23 tỷ), U024 giảm sâu nhất (-0.86 tỷ).",
            C_EMERALD,
            C_EMERALD_SOFT,
        ),
        (
            "4. Đối soát Toán học Độc lập trên cả 5 Chiều:",
            "Mỗi chiều phân rã đều có tổng chênh lệch các nhóm khớp chính xác 100% với biến động tổng (+2,316,746,530 VNĐ); tuyệt đối không cộng gộp đóng góp của hai chiều khác nhau.",
            C_STEP_5,
            C_BG_LIGHT,
        ),
    ]

    heights_s9 = [1.42, 1.32, 1.44, 1.00]
    curr_y = 1.58
    for (dt, db, dcol, dbg), dh in zip(dims_s9, heights_s9):
        add_rich_card(
            s9,
            6.35,
            curr_y,
            6.62,
            dh,
            dt,
            db,
            bg_color=dbg,
            border_color=dcol,
            accent_bar_color=dcol,
            title_color=dcol if dcol != C_STEP_5 else C_INK,
            title_size=11.0,
            body_size=9.9,
        )
        curr_y += dh + 0.08

    add_speaker_notes(
        s9,
        "Slide 9 giải quyết trọn vẹn câu hỏi lớn nhất của Ban Giám đốc: chỉ rõ kênh PARTNER và nhóm OFFICE kéo lùi kết quả Q4, trong khi DIRECT, WEBSITE và LANGUAGE là động lực tăng trưởng.",
    )

    # =========================================================================
    # SLIDE 10: ĐỐI CHIẾU CHUYÊN CẦN GIỮA CÁC KÊNH & 2 GIẢ THUYẾT + GIỚI HẠN
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    add_cyan_header(
        s10,
        "SO SÁNH MỨC THAM GIA THEO KÊNH & KIỂM ĐỊNH 2 GIẢ THUYẾT",
        "Kiểm soát cơ cấu nhóm khóa học (category) khi đối chiếu giữa 3 kênh và tuân thủ nghiêm ngặt giới hạn diễn giải",
        slide_num=10,
        presenter="Đào Thị Ánh Tuyết",
    )

    ch_cards = [
        ("KÊNH DIRECT (Tự chủ)", "Tham gia TB: 62.78%  |  Chuẩn hóa: 62.78%", "Giảm giá TB cả năm 6.83%, tỷ lệ hủy/hoàn trả thấp nhất (10.89%), biên lợi nhuận gộp đạt 44.86% trên tổng thu 161.11 tỷ VNĐ.", C_HERO_BLUE),
        ("KÊNH WEBSITE (Trực tuyến)", "Tham gia TB: 62.52%  |  Chuẩn hóa: 62.52%", "Giảm giá TB cả năm 6.81%, tỷ lệ hủy/hoàn trả 11.17%, biên lợi nhuận gộp đạt 44.86% trên tổng thu 155.77 tỷ VNĐ.", C_STEP_2),
        ("KÊNH PARTNER (Đối tác)", "Tham gia TB: 62.43%  |  Chuẩn hóa: 62.43%", "Giảm giá TB cả năm cao nhất (10.62%, riêng Q4 lên 22.81%), hủy/hoàn trả cao nhất (13.54%), kéo biên lợi nhuận tụt xuống 42.43%.", C_ROSE),
    ]
    for idx, (c_head, c_stat, c_txt, c_col) in enumerate(ch_cards):
        cx = 0.45 + idx * 4.20
        add_rich_card(
            s10,
            cx,
            1.58,
            4.02,
            2.05,
            f"{c_head}\n{c_stat}",
            c_txt,
            bg_color=C_BG_LIGHT,
            border_color=c_col,
            accent_bar_color=c_col,
            title_color=c_col if c_col != C_STEP_2 else C_INK,
            title_size=11.0,
            body_size=10.0,
        )

    # 2 Hypothesis Verdict Cards
    add_rich_card(
        s10,
        0.45,
        3.80,
        6.15,
        1.95,
        "Kết luận Giả thuyết H1 (Ưu đãi & Kênh PARTNER) → XÁC NHẬN MỘT PHẦN:",
        "Kiểm định định lượng xác nhận chiết khấu cao làm xói mòn mạnh biên lợi nhuận gộp (Spearman rho = -0.8591, p < 1e-16) và khiến doanh thu Q4 kênh PARTNER giảm -21.93%. Ngược lại, bác bỏ giả định ưu đãi giúp tăng chuyên cần vì mức tham gia 3 kênh ngang nhau (Kruskal-Wallis p = 0.4018).",
        bg_color=C_ICE,
        border_color=C_HERO_BLUE,
        accent_bar_color=C_HERO_BLUE,
        title_color=C_HERO_BLUE,
        title_size=11.5,
        body_size=10.3,
    )
    add_rich_card(
        s10,
        6.78,
        3.80,
        6.18,
        1.95,
        "Kết luận Giả thuyết H2 (Cơ cấu Nhóm khóa học) → XÁC NHẬN MỘT PHẦN:",
        "Cơ cấu nhóm khóa học tác động rất rõ đến biến động doanh thu Q3–Q4 khi riêng nhóm LANGUAGE tăng +8.10 tỷ VNĐ (+27.57%) trong khi OFFICE giảm -3.12 tỷ VNĐ. Tuy nhiên, cơ cấu môn học không tạo khác biệt có ý nghĩa thống kê về tỷ lệ tham gia lớp (62.34%–62.77%, Kruskal-Wallis p = 0.4690).",
        bg_color=C_VIOLET_SOFT,
        border_color=C_VIOLET,
        accent_bar_color=C_VIOLET,
        title_color=C_VIOLET,
        title_size=11.5,
        body_size=10.3,
    )

    # Bottom Mandatory Guardrail Banner
    add_rich_card(
        s10,
        0.45,
        5.90,
        12.51,
        1.10,
        "GIỚI HẠN DIỄN GIẢI BẮT BUỘC (TUÂN THỦ QUY TẮC NGHIỆP VỤ ĐỀ 08):",
        "Nhóm tuyệt đối không kết luận về chất lượng giảng dạy của giảng viên hoặc kết quả học tập đầu ra của học viên giữa các kênh hay cơ sở, bởi vì bộ dữ liệu không có điểm thi đánh giá học lực (trường event_score 1–5 trong events.csv chỉ là điểm mã hóa nhật ký tương tác).",
        bg_color=C_AMBER_SOFT,
        border_color=C_AMBER,
        accent_bar_color=C_AMBER,
        title_color=RGBColor(180, 83, 9),
        title_size=11.2,
        body_size=10.4,
    )

    add_speaker_notes(
        s10,
        "Slide 10 nhấn mạnh bảng chéo kiểm soát cơ cấu khóa học và tuyên bố giới hạn diễn giải bắt buộc ở trang 4 đề thi.",
    )

    # =========================================================================
    # SLIDE 11: KIỂM THỬ 8/8 PASS & TRIỂN KHAI VERCEL (Stacked Ribbons like Deck 2 Page 10)
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    add_cyan_header(
        s11,
        "HỒ SƠ KIỂM THỬ 8/8 PASS & TRIỂN KHAI WEB AGENT VERCEL",
        "Đảm bảo tính tái lập tất định, đối soát độc lập sai số 0.00 VNĐ và vận hành thực tế trực tuyến (Task 5)",
        slide_num=11,
        presenter="Vũ Anh Thư",
    )

    add_textbox(
        s11,
        0.45,
        2.65,
        3.25,
        2.50,
        "KIỂM CHỨNG\nTẤT ĐỊNH\n8/8 TEST\n&\nWEB VERCEL",
        font_size=24,
        bold=True,
        color=C_HERO_BLUE,
        align=PP_ALIGN.LEFT,
        line_spacing=1.18,
    )

    ribbons_s11 = [
        (
            "01",
            "VƯỢT QUA 8/8 TEST BẮT BUỘC",
            "Kiểm tra tự động đủ 8 kịch bản: chuẩn hóa, bản lặp & xung đột, cách ly, ngoại lai IQR, nối bảng, chia 0, replay và thiếu cột.",
            C_STEP_1,
            RGBColor(232, 250, 249),
            C_INK,
        ),
        (
            "02",
            "ĐỐI SOÁT ĐỘC LẬP SAI SỐ 0.00",
            "Tệp verify_kpi_independent.py chỉ dùng thư viện chuẩn Python (0 import từ skills/) tính lại cả 6 KPI khớp tuyệt đối 0.00 VNĐ.",
            C_STEP_2,
            RGBColor(225, 248, 248),
            C_INK,
        ),
        (
            "03",
            "REPLAY IDEMPOTENT 2 LẦN LIÊN TIẾP",
            "Nạp replay_batch.csv lần 1 & lần 2 trên bản sao đều giữ đúng 46,120 dòng sạch, thu 476,037,987,009 VNĐ; kỳ 01/2026 trả về NA.",
            C_STEP_3,
            RGBColor(228, 244, 253),
            C_WHITE,
        ),
        (
            "04",
            "NHẬT KÝ SỬA LỖI & CHẠY LẶP 2 LẦN",
            "Ghi nhận bugfix_log.md rõ trước/sau; chạy pipeline 2 lần liên tiếp (22.46s & 16.81s) cho mã băm SHA-256 kết quả giống hệt 100%.",
            C_STEP_4,
            RGBColor(224, 238, 251),
            C_WHITE,
        ),
        (
            "05",
            "WEB AGENT TRỰC TUYẾN TRÊN VERCEL",
            "Tính toán thật trên trình duyệt bằng PapaParse + decimal.js (khớp 68/68 chỉ số Python), hỗ trợ upload CSV và dừng duyệt Chốt 2.",
            C_STEP_5,
            RGBColor(222, 231, 245),
            C_WHITE,
        ),
    ]

    for idx, (r_num, r_head, r_desc, l_col, r_bg, l_txt) in enumerate(ribbons_s11):
        ry = 1.58 + idx * 1.08
        add_rect(s11, 3.85, ry, 9.05, 0.98, fill_color=r_bg)
        chev = add_rect(s11, 3.85, ry, 3.95, 0.98, fill_color=l_col, shape_type=MSO_SHAPE.CHEVRON)
        add_pill_number(s11, 4.02, ry + 0.15, r_num, C_HERO_BLUE)
        add_textbox(
            s11, 4.66, ry + 0.14, 2.85, 0.70, r_head, font_size=11.0, bold=True, color=l_txt, valign=MSO_ANCHOR.MIDDLE
        )
        add_textbox(
            s11, 7.92, ry + 0.10, 4.88, 0.80, r_desc, font_size=10.3, color=C_INK, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.18
        )

    add_speaker_notes(
        s11,
        "Slide 11 giúp Vũ Anh Thư trình bày gãy gọn toàn bộ bằng chứng Task 5 và sản phẩm Web Agent đã triển khai trên Vercel.",
    )

    # =========================================================================
    # SLIDE 12: BA INSIGHT CỐT LÕI KHUNG F - C - A - I (3 Vertical Pillar Cards)
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    add_cyan_header(
        s12,
        "BA INSIGHT CỐT LÕI THEO KHUNG F – C – A – I",
        "Tổng hợp nhận định quản trị độ tin cậy cao (High Confidence) dẫn chứng trực tiếp từ số liệu tất định",
        slide_num=12,
        presenter="Nguyễn Thu Hương",
    )

    insights_s12 = [
        (
            "INSIGHT 01 • HIGH CONFIDENCE",
            "Chiết khấu sâu kênh PARTNER Q4 bào mòn lợi nhuận toàn hệ thống",
            "• Finding: Quý IV doanh thu tăng +2.32 tỷ (+1.98%) nhưng lợi nhuận gộp lại sụt giảm mạnh -4.36 tỷ VNĐ (-8.23%).\n• Cause: Kênh PARTNER đẩy giảm giá từ 6.79% lên 22.81% kèm hủy/trả 13.54%, làm mất -8.18 tỷ lãi gộp ở riêng kênh này.\n• Action: Dừng mở rộng ồ ạt PARTNER theo cơ chế cũ; khóa trần giảm giá <= 15% gắn với hoàn tất khóa học.\n• Impact: Đưa biên lợi nhuận PARTNER từ 42.43% về vùng ~44.5%, bảo vệ 4.0–6.5 tỷ VNĐ lợi nhuận gộp mỗi quý.",
            C_HERO_BLUE,
            C_ICE,
        ),
        (
            "INSIGHT 02 • HIGH CONFIDENCE",
            "Giảm giá học phí đầu vào không làm tăng mức tham gia lớp học",
            "• Finding: Tỷ lệ tham gia TB đạt 62.57% trên 39,754 đơn hoàn tất, đi ngang ở mọi bậc ưu đãi (Spearman rho = 0.0068, p = 0.1731).\n• Cause: Chiết khấu lúc ghi danh không tạo ràng buộc duy trì học tập; ngoài ra còn 11,412 đơn sạch chưa có log điểm danh.\n• Action: Chuyển một phần ngân sách giảm giá đầu vào sang học bổng hoàn phí cuối khóa khi học viên đạt chuyên cần >= 80%.\n• Impact: Nâng tỷ lệ tham gia bình quân hướng tới mốc >= 68%–70% và kéo giảm lượng đơn hoàn trả RETURNED.",
            C_EMERALD,
            C_EMERALD_SOFT,
        ),
        (
            "INSIGHT 03 • HIGH CONFIDENCE",
            "Nhóm khóa Ngoại ngữ & đơn đoàn thể dẫn dắt tăng trưởng cuối năm",
            "• Finding: Khóa LANGUAGE tăng +8.10 tỷ VNĐ (+27.57% trong Q4) cùng 248 đơn đoàn thể lớn bù đắp cho đà giảm -3.12 tỷ của OFFICE.\n• Cause: Nhu cầu đào tạo Ngoại ngữ theo hợp đồng doanh nghiệp tăng mạnh, trong khi chương trình OFFICE cơ bản đã bão hòa.\n• Action: Tập trung đội ngũ tư vấn kênh DIRECT/WEBSITE khai thác gói B2B LANGUAGE và nâng cấp giáo trình OFFICE ứng dụng AI.\n• Impact: Thu hẹp khoảng hụt 3.57% (17.24 tỷ VNĐ) để đưa tỷ lệ hoàn thành chỉ tiêu toàn trung tâm vượt 100%.",
            C_VIOLET,
            C_VIOLET_SOFT,
        ),
    ]

    for idx, (i_badge, i_title, i_body, i_col, i_bg) in enumerate(insights_s12):
        ix = 0.45 + idx * 4.20
        add_rect(s12, ix, 1.58, 4.02, 5.42, fill_color=i_bg, line_color=i_col, line_pt=1.3, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
        add_rect(s12, ix, 1.58, 4.02, 0.48, fill_color=i_col, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
        add_textbox(
            s12, ix + 0.12, 1.64, 3.78, 0.36, i_badge, font_size=11, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER
        )
        add_textbox(
            s12, ix + 0.16, 2.16, 3.70, 0.72, i_title, font_size=12.2, bold=True, color=C_INK, line_spacing=1.15
        )
        add_textbox(
            s12, ix + 0.16, 2.94, 3.70, 3.95, i_body, font_size=10.2, color=C_SLATE, line_spacing=1.24
        )

    add_speaker_notes(
        s12,
        "Slide 12 trình bày đủ 3 Insight theo khung F-C-A-I với câu chữ đầy đủ để người thuyết trình đọc diễn cảm và thuyết phục.",
    )

    # =========================================================================
    # SLIDE 13: HAI HÀNH ĐỘNG ĐỀ XUẤT CỤ THỂ (Đối tượng, Cách làm, KPI, Giới hạn)
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    add_cyan_header(
        s13,
        "HAI KHUYẾN NGHỊ HÀNH ĐỘNG ĐIỀU CHỈNH TUYỂN SINH & HỖ TRỢ HỌC VIÊN",
        "Xác định rõ đối tượng áp dụng, cách thực hiện, chỉ số KPI theo dõi và giới hạn kiểm soát rủi ro",
        slide_num=13,
        presenter="Nguyễn Thu Hương",
    )

    actions_s13 = [
        (
            "HÀNH ĐỘNG 01: ĐIỀU CHỈNH TƯ VẤN TUYỂN SINH & CHÍNH SÁCH ĐỐI TÁC",
            C_HERO_BLUE,
            [
                ("1. Đối tượng áp dụng:", "Bộ phận Tư vấn Tuyển sinh, Phòng Phát triển Đối tác (kênh PARTNER tại 30 cơ sở, trọng tâm vùng TRUNG và cơ sở U024) và Đội ngũ Kinh doanh B2B."),
                ("2. Cách thực hiện:", "Khóa trần giảm giá kênh PARTNER <= 15% trên hệ thống ghi danh (chỉ duyệt ưu đãi cao hơn cho đơn đoàn thể >= 10 suất); dồn chỉ tiêu tư vấn kênh DIRECT/WEBSITE vào khóa LANGUAGE và gói OFFICE nâng cấp; chặn lỗi nhập liệu ngay tại biểu mẫu nguồn."),
                ("3. KPI theo dõi:", "Biên lợi nhuận gộp kênh PARTNER tăng từ 42.43% lên >= 44.50%; tỷ lệ hủy/hoàn trả kênh PARTNER giảm xuống <= 11.00%; hoàn thành chỉ tiêu tháng toàn trung tâm đạt >= 100%."),
                ("4. Giới hạn & Rủi ro:", "Dữ liệu hiện mới tính lợi nhuận gộp (chưa trừ định phí mặt bằng và chi phí marketing); cần thí điểm trước tại 10 cơ sở trong 1 tháng để tránh sụt giảm lượng hồ sơ đối tác đột ngột."),
            ],
        ),
        (
            "HÀNH ĐỘNG 02: ĐỒNG HÀNH HỌC VỤ & CẢNH BÁO SỚM HỖ TRỢ HỌC VIÊN",
            C_EMERALD,
            [
                ("1. Đối tượng áp dụng:", "Phòng Đào tạo – Công tác Học viên tại 30 cơ sở, đội ngũ trợ giảng và học viên đang theo học (ưu tiên các lớp đoàn thể chuyên cần thấp và 11,412 hồ sơ chưa đồng bộ nhật ký)."),
                ("2. Cách thực hiện:", "Đồng bộ tự động dữ liệu điểm danh hàng tuần vào events.csv; kích hoạt cảnh báo để trợ giảng liên hệ xếp lịch học bù trong 48 giờ khi học viên có attendance_pct < 50%; áp dụng quỹ thưởng hoàn phí 3%–5% cho học viên hoàn tất đạt chuyên cần >= 80%."),
                ("3. KPI theo dõi:", "Tỷ lệ tham gia bình quân (MEAN attendance_pct trên COMPLETED) tăng từ 62.57% lên >= 68.00%; tỷ lệ hoàn trả RETURNED giảm từ 4.96% xuống <= 3.50%; tỷ lệ lớp có log điểm danh đạt >= 95%."),
                ("4. Giới hạn & Rủi ro:", "Chỉ số attendance_pct và event_score (1–5) chỉ phản ánh mức độ tương tác điểm danh chứ không đo chất lượng giảng dạy hay điểm thi; trung tâm cần bổ sung dữ liệu điểm kiểm tra đầu ra ở kỳ tới."),
            ],
        ),
    ]

    for idx, (a_head, a_col, a_rows) in enumerate(actions_s13):
        ax = 0.45 + idx * 6.32
        add_rect(s13, ax, 1.58, 6.12, 5.44, fill_color=C_WHITE, line_color=a_col, line_pt=1.4, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
        add_rect(s13, ax, 1.58, 6.12, 0.52, fill_color=a_col, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
        add_textbox(
            s13, ax + 0.14, 1.65, 5.84, 0.38, a_head, font_size=11.0, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER
        )

        ry = 2.20
        row_heights = [0.95, 1.48, 1.08, 1.12]
        for (r_lbl, r_txt), rh in zip(a_rows, row_heights):
            is_limit = r_lbl.startswith("4.")
            add_rich_card(
                s13,
                ax + 0.16,
                ry,
                5.80,
                rh,
                r_lbl,
                r_txt,
                bg_color=C_AMBER_SOFT if is_limit else C_BG_LIGHT,
                border_color=C_AMBER if is_limit else C_SKY_SOFT,
                title_color=RGBColor(180, 83, 9) if is_limit else a_col,
                title_size=10.5,
                body_size=9.7,
            )
            ry += rh + 0.06

    add_speaker_notes(
        s13,
        "Slide 13 đáp ứng đủ 4 yếu tố bắt buộc cho mỗi hành động ở trang 5 đề thi: Đối tượng, Cách thực hiện, KPI theo dõi và Giới hạn.",
    )

    # =========================================================================
    # SLIDE 14: LỜI CẢM ƠN & DEMO TRỰC TUYẾN (Bright Sky Wave Style like Deck 2 Page 14)
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s14, C_WHITE)

    # Decorative soft sky-blue corner shapes inspired by Sample Deck 2 Page 14
    add_rect(s14, -0.8, -0.8, 4.2, 4.2, fill_color=C_SKY_SOFT, shape_type=MSO_SHAPE.OVAL)
    add_rect(s14, -0.5, 4.2, 4.8, 4.2, fill_color=RGBColor(214, 239, 255), shape_type=MSO_SHAPE.OVAL)
    add_rect(s14, 9.6, -1.0, 4.6, 3.8, fill_color=C_SKY_SOFT, shape_type=MSO_SHAPE.OVAL)
    add_rect(s14, 9.8, 4.6, 4.4, 3.8, fill_color=RGBColor(214, 239, 255), shape_type=MSO_SHAPE.OVAL)

    add_textbox(
        s14,
        1.5,
        1.75,
        10.333,
        1.25,
        "Thank you! • Trân trọng cảm ơn!",
        font_size=42,
        bold=True,
        color=C_HERO_BLUE,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(
        s14,
        1.8,
        3.15,
        9.733,
        1.20,
        "Nhóm 5 xin chân thành cảm ơn Giảng viên và Hội đồng chấm thi đã theo dõi.\nChúng em sẵn sàng thực hiện Demo trực tiếp trên URL Web Agent Vercel và giải trình câu hỏi vấn đáp!",
        font_size=14.5,
        color=C_SLATE,
        align=PP_ALIGN.CENTER,
        line_spacing=1.35,
    )

    add_rect(
        s14, 1.65, 4.65, 10.033, 1.50, fill_color=C_ICE, line_color=C_CYAN_HEADER, line_pt=1.5, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE
    )
    add_textbox(
        s14,
        1.80,
        4.78,
        9.733,
        1.25,
        "ĐỘI NGŨ THỰC HIỆN – NHÓM 5 (DA301 – ĐỀ 08: TRUNG TÂM ĐÀO TẠO HỌC MỞ)\nNguyễn Thu Hương (Trưởng nhóm)  •  La Thị Ngọc Anh  •  Nguyễn Phương Linh  •  Đào Thị Ánh Tuyết  •  Vũ Anh Thư\nGitHub: github.com/nguyenhuong27012007-glitch/DA301-Gi-a-m-n--08-Nh-m-5",
        font_size=11.5,
        bold=True,
        color=C_HERO_BLUE,
        align=PP_ALIGN.CENTER,
        line_spacing=1.38,
    )

    prs.save(str(OUT_PPTX))
    return OUT_PPTX


if __name__ == "__main__":
    out = build_presentation()
    print(f"Generated presentation successfully: {out}")
