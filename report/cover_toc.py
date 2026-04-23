"""
cover_toc.py  —  Trang bìa + Nhận xét giảng viên + Mục lục
"""
from docx.enum.text import WD_ALIGN_PARAGRAPH
from report_helpers import para, spacer, heading1, body, set_font
from docx.shared import Pt, Cm
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def write_cover(doc):
    # ── Trang bìa ──────────────────────────────────────────────────────────
    para(doc,
         "HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True, space_before=30)
    para(doc,
         "KHOA CÔNG NGHỆ THÔNG TIN 1",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True, space_after=4)
    para(doc, "─" * 45,
         align=WD_ALIGN_PARAGRAPH.CENTER, size=11, space_after=30)

    para(doc, "BÁO CÁO BÀI TẬP LỚN",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=16, bold=True,
         color=(31, 78, 121), space_after=4)
    para(doc, "MÔN: CƠ SỞ DỮ LIỆU ĐA PHƯƠNG TIỆN",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True, space_after=30)

    para(doc, "ĐỀ TÀI:",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=13, space_after=4)
    para(doc, "XÂY DỰNG HỆ CƠ SỞ DỮ LIỆU LƯU TRỮ",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=17, bold=True,
         color=(68, 114, 196), space_after=4)
    para(doc, "VÀ TÌM KIẾM TIẾNG ĐỘNG CƠ Ô TÔ",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=17, bold=True,
         color=(68, 114, 196), space_after=40)

    para(doc, "Giảng viên hướng dẫn:  Nguyễn Đình Hóa",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=13, space_after=14)
    para(doc, "Nhóm sinh viên thực hiện:",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True, space_after=4)
    para(doc, "Trần Sỹ Tiến   —   B21DCCN709",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=13, space_after=4)
    para(doc, "La Thảo Vân    —   B21DCCN126",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=13, space_after=40)

    para(doc, "Hà Nội — 2024",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True)
    doc.add_page_break()

    # ── Trang nhận xét giảng viên ──────────────────────────────────────────
    para(doc, "NHẬN XÉT CỦA GIẢNG VIÊN HƯỚNG DẪN",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=14, bold=True,
         color=(31, 78, 121), space_before=10, space_after=20)
    para(doc,
         "Họ tên sinh viên: Trần Sỹ Tiến — MSSV: B21DCCN709",
         size=12, space_after=4)
    para(doc,
         "Họ tên sinh viên: La Thảo Vân   — MSSV: B21DCCN126",
         size=12, space_after=4)
    para(doc,
         "Tên đề tài: Xây dựng hệ cơ sở dữ liệu lưu trữ và tìm kiếm tiếng động cơ ô tô",
         size=12, space_after=16)
    para(doc, "Nhận xét:", size=12, bold=True, space_after=4)
    for _ in range(12):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run("." * 90)
        run.font.size = Pt(12)
    para(doc, "", space_after=20)
    para(doc, "Điểm: ____________________",
         size=12, space_after=6)
    para(doc, "Hà Nội, ngày ____ tháng ____ năm 2024",
         align=WD_ALIGN_PARAGRAPH.RIGHT, size=12, space_before=16, space_after=6)
    para(doc, "Giảng viên hướng dẫn",
         align=WD_ALIGN_PARAGRAPH.RIGHT, size=12, bold=True, space_after=60)
    para(doc, "Nguyễn Đình Hóa",
         align=WD_ALIGN_PARAGRAPH.RIGHT, size=12, space_after=4)
    doc.add_page_break()

    # ── Mục lục ────────────────────────────────────────────────────────────
    para(doc, "MỤC LỤC",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=14, bold=True,
         color=(31, 78, 121), space_before=6, space_after=16)

    toc_items = [
        ("CHƯƠNG 1. GIỚI THIỆU ĐỀ TÀI", 1),
        ("1.1. Đặt vấn đề", 2),
        ("1.2. Mục tiêu đề tài", 2),
        ("1.3. Phạm vi và giới hạn", 2),
        ("1.4. Các yêu cầu theo đề bài", 2),
        ("1.5. Tổng quan tài liệu tham khảo", 2),
        ("CHƯƠNG 2. XÂY DỰNG BỘ DỮ LIỆU", 1),
        ("2.1. Tổng quan về bộ dữ liệu âm thanh động cơ", 2),
        ("2.2. Nguồn dữ liệu và tiêu chí thu thập", 2),
        ("2.3. Đặc điểm kỹ thuật bộ dữ liệu", 2),
        ("2.4. Cấu trúc tổ chức dữ liệu", 2),
        ("2.5. Danh sách hãng xe và phân phối dữ liệu", 2),
        ("2.6. Quy trình tiền xử lý audio", 2),
        ("2.7. Phân tích đặc điểm âm thanh theo RPM", 2),
        ("CHƯƠNG 3. BỘ THUỘC TÍNH ĐẶC TRƯNG ÂM THANH", 1),
        ("3.1. Cơ sở lý thuyết xử lý tín hiệu số", 2),
        ("3.2. Nguyên tắc lựa chọn đặc trưng", 2),
        ("3.3. Zero-Crossing Rate (ZCR)", 2),
        ("3.4. Root Mean Square Energy (RMSE)", 2),
        ("3.5. Spectral Centroid (SC)", 2),
        ("3.6. Spectral Bandwidth (SBW)", 2),
        ("3.7. So sánh tổng hợp 4 đặc trưng", 2),
        ("3.8. Quy trình trích xuất và chuẩn hóa đặc trưng", 2),
        ("CHƯƠNG 4. THIẾT KẾ HỆ CƠ SỞ DỮ LIỆU", 1),
        ("4.1. Lựa chọn hệ quản trị CSDL", 2),
        ("4.2. Mô hình dữ liệu", 2),
        ("4.3. Schema chi tiết bảng dữ liệu", 2),
        ("4.4. Cơ chế lưu trữ và truy vấn", 2),
        ("4.5. Cơ chế tìm kiếm tiếng động cơ tương đồng", 2),
        ("4.6. Quản lý kết nối và bảo mật", 2),
        ("CHƯƠNG 5. HỆ THỐNG TÌM KIẾM TIẾNG ĐỘNG CƠ", 1),
        ("5.1. Kiến trúc hệ thống tổng thể", 2),
        ("5.2. Sơ đồ khối quá trình tìm kiếm", 2),
        ("5.3. Chi tiết từng bước xử lý", 2),
        ("5.4. Kết quả trung gian quá trình tìm kiếm", 2),
        ("5.5. Phân tích độ phức tạp thuật toán", 2),
        ("5.6. Ví dụ kết quả tìm kiếm thực tế", 2),
        ("CHƯƠNG 6. XÂY DỰNG HỆ THỐNG", 1),
        ("6.1. Kiến trúc kỹ thuật tổng thể", 2),
        ("6.2. Backend — Python + FastAPI", 2),
        ("6.3. Xử lý âm thanh và trích xuất đặc trưng", 2),
        ("6.4. Module tìm kiếm và chuẩn hóa", 2),
        ("6.5. Frontend — React + TypeScript + Vite", 2),
        ("6.6. Mô tả chi tiết từng trang giao diện", 2),
        ("6.7. Kết nối Frontend-Backend", 2),
        ("CHƯƠNG 7. ĐÁNH GIÁ KẾT QUẢ", 1),
        ("7.1. Kết quả khởi tạo cơ sở dữ liệu", 2),
        ("7.2. Kiểm thử API Backend", 2),
        ("7.3. Kiểm thử thuật toán tìm kiếm", 2),
        ("7.4. Kiểm thử giao diện Frontend", 2),
        ("7.5. Đánh giá theo yêu cầu đề bài", 2),
        ("7.6. Hạn chế và tồn tại", 2),
        ("CHƯƠNG 8. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN", 1),
        ("8.1. Tổng kết kết quả đạt được", 2),
        ("8.2. Hướng phát triển tiếp theo", 2),
        ("TÀI LIỆU THAM KHẢO", 1),
    ]

    for text, level in toc_items:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after  = Pt(3 if level == 1 else 1)
        p.paragraph_format.left_indent  = Cm((level - 1) * 1.0)
        run = p.add_run(text)
        set_font(run, size=12, bold=(level == 1))
        if level == 1:
            run.font.color.rgb = __import__('docx').shared.RGBColor(31, 78, 121)

    doc.add_page_break()
