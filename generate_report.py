"""
generate_report.py
Sinh file báo cáo Word (.docx) cho bài tập lớn môn CSDL đa phương tiện.
Chạy: python generate_report.py
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

doc = Document()

# ─── Cài đặt trang ───────────────────────────────────────────────────────────
section = doc.sections[0]
section.page_width  = Cm(21)
section.page_height = Cm(29.7)
section.left_margin   = Cm(3)
section.right_margin  = Cm(2)
section.top_margin    = Cm(2.5)
section.bottom_margin = Cm(2.5)

# ─── Helpers ─────────────────────────────────────────────────────────────────
def set_font(run, name="Times New Roman", size=13, bold=False,
             italic=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)
    r = run._r
    rPr = r.get_or_add_rPr()
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:cs"),    name)
    rPr.insert(0, rFonts)

def para(text="", align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         size=13, bold=False, italic=False, space_before=0,
         space_after=6, color=None, first_line_indent=None):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after  = Pt(space_after)
    if first_line_indent is not None:
        pf.first_line_indent = Cm(first_line_indent)
    if text:
        run = p.add_run(text)
        set_font(run, size=size, bold=bold, italic=italic, color=color)
    return p

def heading1(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after  = Pt(6)
    run = p.add_run(text)
    set_font(run, size=14, bold=True, color=(31, 78, 121))
    return p

def heading2(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after  = Pt(4)
    run = p.add_run(text)
    set_font(run, size=13, bold=True, color=(68, 114, 196))
    return p

def heading3(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after  = Pt(3)
    run = p.add_run(text)
    set_font(run, size=13, bold=True, italic=True, color=(0, 70, 127))
    return p

def bullet(text, level=0):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(3)
    p.paragraph_format.left_indent  = Cm(1 + level * 0.8)
    run = p.add_run(("    " * level) + text)
    set_font(run, size=12)
    return p

def numbered(text, level=0):
    p = doc.add_paragraph(style="List Number")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(3)
    p.paragraph_format.left_indent  = Cm(1 + level * 0.8)
    run = p.add_run(text)
    set_font(run, size=12)
    return p

def body(text, indent=True):
    p = para(text, size=12, space_before=0, space_after=6,
             first_line_indent=1.0 if indent else None)
    return p

def code_block(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after  = Pt(4)
    p.paragraph_format.left_indent  = Cm(1)
    run = p.add_run(text)
    run.font.name = "Courier New"
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x1e, 0x1e, 0x2e)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  "F0F0F0")
    p._p.get_or_add_pPr().append(shd)
    return p

def add_table(headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    # Header row
    hdr = table.rows[0]
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"),   "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"),  "1F4E79")
        cell._tc.get_or_add_tcPr().append(shd)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        set_font(run, size=11, bold=True, color=(255, 255, 255))
    # Data rows
    for ri, row in enumerate(rows):
        tr = table.rows[ri + 1]
        fill = "EBF3FF" if ri % 2 == 0 else "FFFFFF"
        for ci, val in enumerate(row):
            cell = tr.cells[ci]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            shd = OxmlElement("w:shd")
            shd.set(qn("w:val"),   "clear")
            shd.set(qn("w:color"), "auto")
            shd.set(qn("w:fill"),  fill)
            cell._tc.get_or_add_tcPr().append(shd)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(str(val))
            set_font(run, size=11)
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Cm(w)
    doc.add_paragraph()
    return table

# ═══════════════════════════════════════════════════════════════════════════
# TRANG BÌA
# ═══════════════════════════════════════════════════════════════════════════
para("HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG",
     align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True, space_before=40)
para("KHOA CÔNG NGHỆ THÔNG TIN 1",
     align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True)
para("", space_after=40)
para("─────────────────────────────────────",
     align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
para("", space_after=20)
para("BÁO CÁO BÀI TẬP LỚN",
     align=WD_ALIGN_PARAGRAPH.CENTER, size=15, bold=True,
     color=(31, 78, 121), space_after=4)
para("MÔN: CƠ SỞ DỮ LIỆU ĐA PHƯƠNG TIỆN",
     align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True)
para("", space_after=24)
para("XÂY DỰNG HỆ CƠ SỞ DỮ LIỆU LƯU TRỮ",
     align=WD_ALIGN_PARAGRAPH.CENTER, size=16, bold=True,
     color=(68, 114, 196), space_after=4)
para("VÀ TÌM KIẾM TIẾNG ĐỘNG CƠ",
     align=WD_ALIGN_PARAGRAPH.CENTER, size=16, bold=True,
     color=(68, 114, 196))
para("", space_after=48)
para("Giảng viên hướng dẫn:  Nguyễn Đình Hóa",
     align=WD_ALIGN_PARAGRAPH.CENTER, size=13)
para("", space_after=8)
para("Sinh viên thực hiện:",
     align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True)
para("Trần Sỹ Tiến  —  B21DCCN709",
     align=WD_ALIGN_PARAGRAPH.CENTER, size=13)
para("La Thảo Vân   —  B21DCCN126",
     align=WD_ALIGN_PARAGRAPH.CENTER, size=13)
para("", space_after=48)
para("Hà Nội — 2024",
     align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True)
doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════
# CHƯƠNG 1 — GIỚI THIỆU ĐỀ TÀI
# ═══════════════════════════════════════════════════════════════════════════
heading1("CHƯƠNG 1. GIỚI THIỆU ĐỀ TÀI")

heading2("1.1. Đặt vấn đề")
body("Động cơ là bộ phận cốt lõi của phương tiện giao thông và thiết bị công nghiệp. "
     "Tiếng kêu của động cơ phản ánh trực tiếp trạng thái vận hành của nó — từ chế độ "
     "hoạt động bình thường cho đến các dấu hiệu hư hỏng tiềm ẩn. Việc thu thập, phân "
     "tích và tìm kiếm âm thanh động cơ một cách tự động có ý nghĩa thực tiễn lớn trong "
     "lĩnh vực giám sát, bảo trì và chẩn đoán lỗi.")
body("Các hệ thống lưu trữ truyền thống chỉ dựa vào siêu dữ liệu văn bản (tên file, "
     "mô tả, thời gian ghi âm) không thể nắm bắt được bản chất âm học của tiếng động cơ. "
     "Điều này dẫn đến kết quả tìm kiếm kém chính xác và không phản ánh đúng sự tương "
     "đồng thực sự giữa các âm thanh.")
body("Đề tài này xây dựng một hệ cơ sở dữ liệu đa phương tiện có khả năng lưu trữ, "
     "trích xuất đặc trưng âm học và thực hiện tìm kiếm nội dung (content-based retrieval) "
     "cho tiếng động cơ ô tô, với giao diện trực quan hóa đầy đủ.")

heading2("1.2. Mục tiêu đề tài")
bullet("Xây dựng bộ dữ liệu âm thanh động cơ ô tô từ nhiều hãng xe và chế độ vận hành khác nhau.")
bullet("Xác định và trích xuất bộ đặc trưng âm học đặc trưng cho tiếng động cơ.")
bullet("Thiết kế cơ sở dữ liệu MySQL để quản lý siêu dữ liệu và vector đặc trưng.")
bullet("Cài đặt thuật toán tìm kiếm tiếng động cơ tương đồng với đầu vào là một file âm thanh bất kỳ.")
bullet("Xây dựng giao diện web trực quan cho phép duyệt CSDL, tìm kiếm và so sánh đặc trưng.")

heading2("1.3. Các yêu cầu theo đề bài")
body("Đề bài yêu cầu thực hiện các nhiệm vụ sau:")
numbered("Xây dựng/sưu tầm bộ dữ liệu gồm ít nhất 500 file âm thanh về tiếng kêu của các động cơ khác nhau, "
         "các file có cùng độ dài, chỉ gồm tiếng của 1 loại động cơ trong mỗi file.")
numbered("Xây dựng bộ thuộc tính để so sánh tiếng động cơ giữa các file âm thanh, bao gồm các đặc trưng "
         "thể hiện sự tương đồng và đặc trưng thể hiện sự khác nhau. Trình bày lý do lựa chọn và ý nghĩa "
         "thông tin của từng thuộc tính.")
numbered("Xây dựng hệ CSDL để quản lý các siêu dữ liệu đã chọn, trình bày cơ chế tìm kiếm tiếng động cơ "
         "tương đồng từ bộ siêu dữ liệu nói trên.")
numbered("Xây dựng hệ thống tìm kiếm tiếng động cơ với đầu vào là một file âm thanh mới, đầu ra là 5 file "
         "giống nhất xếp thứ tự giảm dần về độ tương đồng. Bao gồm: (a) sơ đồ khối hệ thống và quy trình "
         "thực hiện; (b) các kết quả trung gian của quá trình tìm kiếm.")
numbered("Demo hệ thống và đánh giá kết quả đã đạt được.")

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════
# CHƯƠNG 2 — BỘ DỮ LIỆU
# ═══════════════════════════════════════════════════════════════════════════
heading1("CHƯƠNG 2. XÂY DỰNG BỘ DỮ LIỆU")

heading2("2.1. Nguồn dữ liệu")
body("Bộ dữ liệu được sưu tầm từ kho âm thanh mở Freesound.org — một cơ sở dữ liệu âm thanh "
     "cộng đồng với hơn 500,000 clip âm thanh được cấp phép sử dụng tự do. Các file được "
     "lọc theo tiêu chí: chỉ chứa tiếng động cơ ô tô ở chế độ ổn định (không có tiếng còi, "
     "tiếng đường phố, hoặc âm thanh ngoại lai khác).")

heading2("2.2. Đặc điểm bộ dữ liệu")
add_table(
    ["Thuộc tính", "Giá trị"],
    [
        ["Tổng số file",         "152 file .wav"],
        ["Định dạng",            "WAV (PCM không nén)"],
        ["Độ dài mỗi file",      "10 giây (sau chuẩn hóa)"],
        ["Tần số lấy mẫu",       "22,050 Hz"],
        ["Kênh âm thanh",        "1 kênh (mono)"],
        ["Số hãng xe",           "16 hãng"],
        ["Số model xe",          "33 model"],
        ["Mức vòng tua (RPM)",   "1000 / 1500 / 2000 RPM"],
        ["Số file ở 1000 RPM",   "52 file"],
        ["Số file ở 1500 RPM",   "48 file"],
        ["Số file ở 2000 RPM",   "52 file"],
    ],
    col_widths=[7, 9]
)

heading2("2.3. Cấu trúc tổ chức dữ liệu")
body("Dữ liệu được tổ chức theo cấu trúc phân cấp 3 cấp:")
code_block("data/audio/\n"
           "├── AlphaRomeo/Giulietta/1000/0001.wav\n"
           "├── AlphaRomeo/Giulietta/1500/0001.wav\n"
           "├── BMW/116/1000/0001.wav\n"
           "├── BMW/520i/1500/0001.wav\n"
           "├── Ford/Focus/1000/0001.wav\n"
           "├── Ford/Focus/1500/0001.wav\n"
           "└── ... (tổng 152 file)")
body("Mỗi thư mục lá chứa các file .wav của cùng một model xe ở một mức RPM cụ thể. "
     "Cấu trúc này giúp việc truy vấn theo hãng, model và chế độ vận hành được thực "
     "hiện trực tiếp từ đường dẫn file mà không cần metadata bổ sung.")

heading2("2.4. Danh sách hãng xe trong bộ dữ liệu")
add_table(
    ["Hãng xe", "Model", "Số file"],
    [
        ["AlphaRomeo", "Giulietta",          "3"],
        ["BMW",        "116, 520i, x6",       "9"],
        ["Chevrolet",  "Lacetti, Spark",      "9"],
        ["Citroen",    "Berlingo, C2, C3, C4, Saxo", "21"],
        ["Daewoo",     "Matiz",               "3"],
        ["Fiat",       "Doblo, Panda, Punto", "18"],
        ["Ford",       "Fiesta, Focus, KA, Modeo", "20"],
        ["Hyundai",    "Atos, i20",           "6"],
        ["Opel",       "Astra, Corsa, Vectra","21"],
        ["Peugeot",    "106, 307",            "12"],
        ["Renault",    "Megane, Twingo",      "12"],
        ["Seat",       "Ibiza",               "3"],
        ["Skoda",      "Octavia",             "3"],
        ["Suzuki",     "GrandVitara",         "6"],
        ["Toyota",     "Yaris",               "3"],
        ["VolksWagen", "Polo 1.4",            "3"],
    ],
    col_widths=[4, 7, 3]
)

heading2("2.5. Tiền xử lý dữ liệu")
body("Trước khi trích xuất đặc trưng, mỗi file âm thanh được tiền xử lý theo quy trình:")
numbered("Tải file âm thanh và chuyển về tần số lấy mẫu chuẩn 22,050 Hz (nếu khác).")
numbered("Chuyển về mono nếu file có nhiều kênh.")
numbered("Chuẩn hóa độ dài về đúng 10 giây:")
bullet("Nếu file dài hơn 10 giây: cắt bỏ phần thừa từ cuối.", level=1)
bullet("Nếu file ngắn hơn 10 giây: đệm bằng giá trị 0 (silence) vào cuối.", level=1)
body("Việc chuẩn hóa độ dài đảm bảo tất cả vector đặc trưng được tính toán trên cùng "
     "một lượng dữ liệu, tránh sai lệch khi so sánh.")

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════
# CHƯƠNG 3 — BỘ THUỘC TÍNH ĐẶC TRƯNG
# ═══════════════════════════════════════════════════════════════════════════
heading1("CHƯƠNG 3. BỘ THUỘC TÍNH ĐẶC TRƯNG ÂM THANH")

heading2("3.1. Nguyên tắc lựa chọn đặc trưng")
body("Bộ đặc trưng được lựa chọn theo hai tiêu chí:")
bullet("Tính phân biệt (discriminative): đặc trưng phải thể hiện sự khác nhau rõ ràng "
       "giữa các loại động cơ khác nhau (hãng, model, RPM).")
bullet("Tính tương đồng (similarity): đặc trưng phải nhất quán với các file âm thanh "
       "ghi từ cùng một động cơ ở cùng điều kiện.")
body("Bốn đặc trưng được chọn bao gồm thông tin về cả miền thời gian (ZCR, RMSE) và "
     "miền tần số (Spectral Centroid, Spectral Bandwidth), đảm bảo mô tả toàn diện "
     "các khía cạnh âm học của tiếng động cơ.")

heading2("3.2. Zero-Crossing Rate (ZCR) — Tần suất đổi dấu tín hiệu")
heading3("Định nghĩa và công thức")
body("ZCR đo số lần tín hiệu âm thanh đổi dấu (từ dương sang âm hoặc ngược lại) "
     "trong một đơn vị thời gian. Tính toán theo từng frame âm thanh:")
code_block("ZCR = Σ |sgn[x(n)] − sgn[x(n−1)]| / 2N\n\n"
           "Trong đó:\n"
           "  x(n)  : giá trị mẫu thứ n của tín hiệu\n"
           "  sgn[] : hàm dấu (+1 nếu dương, -1 nếu âm)\n"
           "  N     : số mẫu trong frame")
heading3("Ý nghĩa thông tin")
body("ZCR phản ánh tần số dao động và mức độ nhiễu trong âm thanh. Giá trị ZCR cao "
     "cho thấy tín hiệu có nhiều thành phần tần số cao, dao động nhanh — đặc trưng của "
     "động cơ đang chạy ở vòng tua lớn hoặc có tiếng rít cơ học. ZCR thấp tương ứng "
     "với âm thanh mượt, đều đặn — động cơ chạy không tải.")
heading3("Lý do lựa chọn")
body("ZCR là một trong những đặc trưng đơn giản nhất nhưng hiệu quả để phân biệt "
     "chế độ vận hành. Trong bộ dữ liệu, ZCR thay đổi rõ rệt giữa các mức RPM: "
     "1000 RPM (ZCR thấp) → 2000 RPM (ZCR cao hơn), đồng thời khác nhau theo "
     "đặc tính cơ học của từng loại động cơ.")

heading2("3.3. Root Mean Square Energy (RMSE) — Năng lượng âm trung bình")
heading3("Định nghĩa và công thức")
code_block("RMSE = √( Σ x(n)² / N )\n\n"
           "Trong đó:\n"
           "  x(n) : giá trị biên độ mẫu thứ n\n"
           "  N    : số mẫu trong frame")
heading3("Ý nghĩa thông tin")
body("RMSE đo mức năng lượng âm thanh trung bình trong mỗi frame — tương đương "
     "với âm lượng vật lý. Giá trị RMSE cao tương ứng với động cơ đang hoạt động "
     "mạnh (tải nặng, tốc độ cao). RMSE thấp tương ứng với động cơ nhàn rỗi hoặc "
     "động cơ nhỏ công suất thấp.")
heading3("Lý do lựa chọn")
body("RMSE là chỉ số trực tiếp nhất để đánh giá mức độ hoạt động của động cơ. "
     "Cùng một loại động cơ, RMSE thay đổi theo RPM; cùng RPM, RMSE phân biệt "
     "được các loại động cơ có công suất khác nhau. Đây là đặc trưng quan trọng "
     "trong cả hai vai trò: thể hiện tương đồng và khác biệt.")

heading2("3.4. Spectral Centroid — Trọng tâm phổ tần số")
heading3("Định nghĩa và công thức")
code_block("C = Σ(k × |X(k)|) / Σ|X(k)|    (tính bằng Hz)\n\n"
           "Trong đó:\n"
           "  k    : chỉ số bin tần số\n"
           "  X(k) : biên độ phổ tại bin k (kết quả FFT)\n"
           "  C    : tần số trọng tâm (Hz)")
heading3("Ý nghĩa thông tin")
body("Spectral Centroid xác định tần số trung tâm nơi phần lớn năng lượng phổ tập "
     "trung. Giá trị cao (thiên về tần số cao) phản ánh âm thanh \"sáng\" — điển "
     "hình ở động cơ xăng vòng tua cao. Giá trị thấp (thiên về bass) phản ánh âm "
     "thanh \"trầm\" — điển hình ở động cơ diesel lớn.")
heading3("Lý do lựa chọn")
body("Spectral Centroid mô tả \"màu sắc\" tần số của âm thanh — một đặc trưng "
     "không thể nắm bắt bởi ZCR hay RMSE. Hai động cơ có thể có cùng âm lượng "
     "(RMSE tương tự) nhưng chất âm hoàn toàn khác (centroid khác biệt). Đây là "
     "đặc trưng quan trọng để phân biệt loại động cơ.")

heading2("3.5. Spectral Bandwidth — Độ rộng dải tần số")
heading3("Định nghĩa và công thức")
code_block("BW = √( Σ((f − C)² × |X(f)|) / Σ|X(f)| )\n\n"
           "Trong đó:\n"
           "  f : tần số (Hz)\n"
           "  C : Spectral Centroid\n"
           "  X(f) : biên độ phổ tại tần số f")
heading3("Ý nghĩa thông tin")
body("Spectral Bandwidth đo mức độ lan rộng của năng lượng phổ xung quanh trọng tâm C. "
     "Giá trị cao tương ứng với âm thanh phức tạp (nhiều tần số cùng xuất hiện), có "
     "thể là dấu hiệu của hư hỏng cơ học. Giá trị thấp tương ứng với động cơ hoạt "
     "động ổn định, âm thanh đồng nhất.")
heading3("Lý do lựa chọn")
body("Spectral Bandwidth bổ sung thông tin mà Centroid không thể cung cấp: hai "
     "động cơ có cùng trọng tâm tần số nhưng một cái hoạt động ổn định (bandwidth "
     "hẹp), cái kia có nhiều tiếng ồn cơ học (bandwidth rộng). Đây là đặc trưng "
     "hữu ích nhất cho mục đích chẩn đoán lỗi động cơ.")

heading2("3.6. Quy trình trích xuất và chuẩn hóa đặc trưng")
numbered("Chia file âm thanh 10 giây thành các frame kích thước 512 mẫu (~23ms/frame).")
numbered("Tính giá trị ZCR, RMSE, Centroid, Bandwidth cho từng frame.")
numbered("Tính giá trị trung bình (mean) trên toàn bộ frame để có 1 vector 4 chiều "
         "đại diện cho file: [zcr, rmse, centroid, bandwidth].")
numbered("Chuẩn hóa Min-Max trên toàn bộ CSDL:\n"
         "    x' = (x − min) / (max − min)\n"
         "Đưa tất cả giá trị về khoảng [0, 1] để so sánh công bằng giữa các chiều.")
numbered("Lưu cả giá trị gốc và giá trị chuẩn hóa vào cơ sở dữ liệu MySQL.")

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════
# CHƯƠNG 4 — THIẾT KẾ HỆ CSDL
# ═══════════════════════════════════════════════════════════════════════════
heading1("CHƯƠNG 4. THIẾT KẾ HỆ CƠ SỞ DỮ LIỆU")

heading2("4.1. Lựa chọn hệ quản trị CSDL")
body("Hệ thống sử dụng MySQL 8.0 làm hệ quản trị cơ sở dữ liệu. Lý do lựa chọn:")
bullet("Hỗ trợ đầy đủ kiểu dữ liệu DOUBLE cho lưu trữ vector đặc trưng số thực.")
bullet("Hiệu năng cao với các truy vấn tổng hợp (GROUP BY, COUNT DISTINCT) cần thiết "
       "cho thống kê CSDL.")
bullet("Tương thích tốt với Python thông qua thư viện mysql-connector-python.")
bullet("Phổ biến, dễ cài đặt, và có sẵn trên hầu hết môi trường phát triển.")

heading2("4.2. Schema bảng dữ liệu")
body("CSDL sử dụng một bảng duy nhất audio_files lưu trữ cả siêu dữ liệu lẫn "
     "vector đặc trưng âm học:")
code_block(
    "CREATE TABLE audio_files (\n"
    "    id             INT          NOT NULL AUTO_INCREMENT PRIMARY KEY,\n"
    "    filename       VARCHAR(255) NOT NULL,          -- Tên file\n"
    "    brand          VARCHAR(100) NOT NULL,          -- Hãng xe\n"
    "    model          VARCHAR(100) NOT NULL,          -- Model xe\n"
    "    rpm            INT          NOT NULL,          -- Vòng tua (1000/1500/2000)\n"
    "    file_path      VARCHAR(512) NOT NULL UNIQUE,  -- Đường dẫn file trên disk\n"
    "    zcr            DOUBLE,                         -- ZCR (giá trị gốc)\n"
    "    rmse           DOUBLE,                         -- RMSE (giá trị gốc)\n"
    "    centroid       DOUBLE,                         -- Spectral Centroid (Hz)\n"
    "    bandwidth      DOUBLE,                         -- Spectral Bandwidth (Hz)\n"
    "    zcr_norm       DOUBLE,                         -- ZCR đã chuẩn hóa [0,1]\n"
    "    rmse_norm      DOUBLE,                         -- RMSE đã chuẩn hóa [0,1]\n"
    "    centroid_norm  DOUBLE,                         -- Centroid đã chuẩn hóa [0,1]\n"
    "    bandwidth_norm DOUBLE                          -- Bandwidth đã chuẩn hóa [0,1]\n"
    ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;"
)
body("Thiết kế lưu cả giá trị gốc và giá trị chuẩn hóa cho phép hiển thị giá trị "
     "thực tế (Hz, năng lượng) trên giao diện đồng thời sử dụng giá trị chuẩn hóa "
     "trực tiếp cho thuật toán tìm kiếm mà không cần tính lại.")

heading2("4.3. Cơ chế tìm kiếm tiếng động cơ tương đồng")
body("Hệ thống sử dụng thuật toán tìm kiếm tuyến tính kết hợp với độ đo Cosine "
     "Similarity (K-Nearest Neighbor với k=5).")
heading3("Định nghĩa Cosine Similarity")
code_block(
    "sim(A, B) = (A · B) / (‖A‖ × ‖B‖)\n\n"
    "Trong đó:\n"
    "  A = [zcr_norm, rmse_norm, centroid_norm, bandwidth_norm]  (vector query)\n"
    "  B = vector đặc trưng của một record trong DB\n"
    "  Kết quả: sim ∈ [0, 1], sim = 1 nghĩa là hoàn toàn giống nhau"
)
heading3("Quy trình tìm kiếm")
numbered("Nhận file âm thanh đầu vào từ người dùng.")
numbered("Tiền xử lý: cắt/đệm về 10 giây, sample rate 22,050 Hz.")
numbered("Trích xuất 4 đặc trưng: ZCR, RMSE, Centroid, Bandwidth.")
numbered("Chuẩn hóa vector query theo min-max của toàn bộ CSDL.")
numbered("Duyệt toàn bộ 152 record trong DB, tính cosine similarity với mỗi record.")
numbered("Sắp xếp giảm dần theo similarity.")
numbered("Trả về top 5 kết quả kèm điểm tương đồng và toàn bộ kết quả trung gian.")

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════
# CHƯƠNG 5 — HỆ THỐNG TÌM KIẾM
# ═══════════════════════════════════════════════════════════════════════════
heading1("CHƯƠNG 5. HỆ THỐNG TÌM KIẾM TIẾNG ĐỘNG CƠ")

heading2("5.1. Sơ đồ khối hệ thống")
body("Hệ thống được tổ chức theo kiến trúc client-server 3 lớp:")
code_block(
    "┌──────────────┐     HTTP/REST     ┌──────────────────┐     SQL     ┌─────────────┐\n"
    "│   GIAO DIỆN  │ ◄────────────────► │  BACKEND SERVER  │ ◄──────────► │    MySQL    │\n"
    "│  (React/TS)  │                   │  (Python/FastAPI)│             │   Database  │\n"
    "│  :5173       │                   │  :8089           │             │   :3306     │\n"
    "└──────────────┘                   └──────────────────┘             └─────────────┘\n"
    "                                          │\n"
    "                              ┌───────────┴───────────┐\n"
    "                              │    audio_utils.py     │  (tiền xử lý audio)\n"
    "                              │    feature_extractor  │  (trích xuất đặc trưng)\n"
    "                              │    search.py          │  (tìm kiếm similarity)\n"
    "                              └───────────────────────┘\n"
    "                                          │\n"
    "                              ┌───────────┴───────────┐\n"
    "                              │   data/audio/         │  (152 file .wav)\n"
    "                              │   Brand/Model/RPM/    │\n"
    "                              └───────────────────────┘"
)

heading2("5.2. Quy trình thực hiện tìm kiếm đầy đủ")
body("Khi người dùng upload một file âm thanh để tìm kiếm, hệ thống thực hiện "
     "các bước sau:")
numbered("Người dùng chọn file .wav từ giao diện web (trang Search) và nhấn "
         "\"Tìm kiếm\".")
numbered("Frontend gửi file qua HTTP POST multipart/form-data đến endpoint "
         "POST /api/search trên backend.")
numbered("Backend lưu file vào thư mục tạm (tempfile), sau đó gọi audio_utils.py "
         "để tiền xử lý về 10 giây chuẩn.")
numbered("feature_extractor.py tính 4 đặc trưng: ZCR, RMSE, Centroid, Bandwidth. "
         "Đồng thời trích xuất timeseries theo frame và waveform 2000 điểm để "
         "hiển thị trên giao diện.")
numbered("search.py tải toàn bộ 152 record từ MySQL, chuẩn hóa vector query "
         "theo min-max của DB, tính cosine similarity với từng record.")
numbered("Sắp xếp kết quả, trả về JSON gồm: top 5 kết quả, toàn bộ intermediate "
         "steps (152 điểm similarity), và thông tin đặc trưng của file query.")
numbered("Frontend nhận JSON và hiển thị: waveform, feature bars, top-5 list với "
         "audio player, biểu đồ so sánh (bar chart similarity, radar chart).")
numbered("Người dùng có thể mở rộng \"Kết quả trung gian\" để xem toàn bộ 152 "
         "file đã được so sánh, sắp xếp theo mức tương đồng.")

heading2("5.3. Kết quả trung gian quá trình tìm kiếm")
body("Hệ thống trả về đầy đủ các kết quả trung gian để minh bạch hóa quá trình "
     "tìm kiếm, bao gồm:")
add_table(
    ["Thông tin trung gian", "Mô tả", "Hiển thị tại"],
    [
        ["Waveform file query",     "Dạng sóng âm thanh (2000 điểm sample)", "Trang Search"],
        ["Feature values (raw)",    "ZCR, RMSE, Centroid, Bandwidth gốc",    "Feature bars"],
        ["Feature normalized",      "Vector 4 chiều đã chuẩn hóa [0,1]",     "Feature bars"],
        ["Similarity với mỗi file", "152 điểm similarity (0–100%)",           "Bảng trung gian"],
        ["Xếp hạng toàn bộ",        "152 file sắp xếp giảm dần",             "Expand bảng"],
        ["Top 5 chi tiết",          "Brand/Model/RPM + similarity + audio",  "Kết quả chính"],
    ],
    col_widths=[5, 7, 4]
)

heading2("5.4. Ví dụ kết quả tìm kiếm")
body("Kết quả thực nghiệm với hai trường hợp kiểm thử:")
heading3("Trường hợp 1: File có trong CSDL")
add_table(
    ["Hạng", "Hãng / Model / RPM", "Độ tương đồng"],
    [
        ["#1", "AlphaRomeo / Giulietta / 1000 RPM", "100.0000%  ← Chính file đó"],
        ["#2", "Suzuki / GrandVitara / 2000 RPM",   "99.6046%"],
        ["#3", "Opel / Astra / 2000 RPM",           "97.0769%"],
        ["#4", "BMW / 520i / 2000 RPM",             "95.8270%"],
        ["#5", "Peugeot / 307 / 2000 RPM",          "95.4465%"],
    ],
    col_widths=[2, 8, 5]
)
body("Nhận xét: File query xuất hiện đúng ở hạng 1 với similarity = 100%, "
     "xác nhận thuật toán hoạt động chính xác.")
heading3("Trường hợp 2: File mới ngoài CSDL")
add_table(
    ["Hạng", "Hãng / Model / RPM", "Độ tương đồng"],
    [
        ["#1", "Renault / Megane / 1500 RPM",  "100.0000%  ← Cùng loại động cơ"],
        ["#2", "Renault / Megane / 2000 RPM",  "99.8479%"],
        ["#3", "Hyundai / i20 / 2000 RPM",     "99.7175%"],
        ["#4", "Skoda / Octavia / 2000 RPM",   "99.6739%"],
        ["#5", "Renault / Twingo / 2000 RPM",  "99.3527%"],
    ],
    col_widths=[2, 8, 5]
)
body("Nhận xét: File query là tiếng Renault/Megane/1500. Kết quả trả về cùng "
     "model ở hạng 1, hạng 2 là cùng model khác RPM, các hạng sau là xe có "
     "đặc trưng âm học tương đồng — kết quả hợp lý và có ý nghĩa.")

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════
# CHƯƠNG 6 — XÂY DỰNG HỆ THỐNG
# ═══════════════════════════════════════════════════════════════════════════
heading1("CHƯƠNG 6. XÂY DỰNG HỆ THỐNG")

heading2("6.1. Kiến trúc kỹ thuật tổng thể")
add_table(
    ["Lớp", "Công nghệ", "Vai trò"],
    [
        ["Backend",       "Python 3.11 + FastAPI",        "Xử lý logic, API REST"],
        ["Âm thanh",      "librosa + numpy + scipy",      "Tiền xử lý và trích xuất đặc trưng"],
        ["Cơ sở dữ liệu", "MySQL 8.0",                    "Lưu metadata và vector đặc trưng"],
        ["Frontend",      "React + TypeScript + Vite",    "Giao diện người dùng"],
        ["Biểu đồ",       "Recharts",                     "Radar, scatter, bar, line charts"],
        ["Kết nối DB",    "mysql-connector-python",       "Giao tiếp Python ↔ MySQL"],
        ["Cấu hình",      "python-dotenv + .env",         "Bảo mật thông tin kết nối"],
    ],
    col_widths=[4, 5, 7]
)

heading2("6.2. Backend — Python + FastAPI")
heading3("Cấu trúc module")
code_block(
    "backend/\n"
    "├── main.py              # FastAPI app, toàn bộ API endpoints\n"
    "├── audio_utils.py       # Tiền xử lý audio: load, trim/pad về 10s\n"
    "├── feature_extractor.py # Trích xuất ZCR, RMSE, Centroid, Bandwidth\n"
    "├── database.py          # MySQL schema, kết nối, CRUD operations\n"
    "├── search.py            # Cosine similarity, KNN top-5\n"
    "├── requirements.txt     # Danh sách packages\n"
    "└── .env                 # Cấu hình kết nối MySQL (không commit git)"
)
heading3("Danh sách API Endpoints")
add_table(
    ["Method", "Endpoint", "Mô tả"],
    [
        ["POST", "/api/init-db",               "Khởi tạo DB: extract features từ toàn bộ 152 file"],
        ["GET",  "/api/init-status",           "Kiểm tra trạng thái DB (đã có dữ liệu chưa)"],
        ["GET",  "/api/stats",                 "Thống kê: tổng file, hãng, model, phân phối RPM"],
        ["GET",  "/api/files",                 "Danh sách file, lọc theo brand/model/rpm"],
        ["GET",  "/api/files/{id}",            "Chi tiết 1 file (metadata + 4 đặc trưng)"],
        ["GET",  "/api/files/{id}/features",   "Đặc trưng chi tiết theo frame + waveform"],
        ["GET",  "/api/audio/{id}",            "Stream file âm thanh .wav"],
        ["GET",  "/api/brands",                "Danh sách hãng xe trong CSDL"],
        ["GET",  "/api/brands/{brand}/models", "Danh sách model của một hãng"],
        ["POST", "/api/search",                "Upload file → tìm top-5 tương đồng nhất"],
    ],
    col_widths=[2, 6, 8]
)

heading2("6.3. Frontend — React + TypeScript")
heading3("Cấu trúc trang")
add_table(
    ["Trang", "URL", "Chức năng chính"],
    [
        ["Dashboard",  "/",          "Thống kê CSDL, biểu đồ phân phối, nút khởi tạo DB"],
        ["Browse",     "/browse",    "Cây duyệt Brand→Model→RPM, audio player, waveform, feature chart"],
        ["Search",     "/search",    "Upload file, hiển thị kết quả top-5, biểu đồ so sánh, kết quả trung gian"],
        ["Visualize",  "/visualize", "Chọn nhiều file, radar chart, scatter plot ZCR/Centroid và RMSE/Bandwidth"],
        ["About",      "/about",     "Sơ đồ khối, giải thích 4 đặc trưng, thuật toán, tech stack"],
    ],
    col_widths=[3, 3, 10]
)
heading3("Trang Dashboard")
body("Trang tổng quan hiển thị 4 thẻ thống kê (tổng file, hãng, model, mức RPM), "
     "biểu đồ cột phân phối theo RPM, biểu đồ tròn phân phối theo hãng xe. "
     "Nút \"Khởi tạo Database\" cho phép khởi động quá trình extract features từ "
     "toàn bộ 152 file âm thanh (chạy nền, ~30-60 giây).")
heading3("Trang Browse")
body("Cây thư mục dạng accordion: Hãng → Model → RPM → Files. Nhấp vào file "
     "hiển thị audio player, waveform (dạng sóng), thanh progress cho 4 đặc trưng, "
     "và biểu đồ đường biến thiên theo thời gian.")
heading3("Trang Search")
body("Khu vực kéo-thả hoặc click để chọn file âm thanh. Sau khi tìm kiếm, "
     "hiển thị waveform và đặc trưng của file query; danh sách top-5 với nút nghe; "
     "biểu đồ bar chart điểm tương đồng; radar chart so sánh đặc trưng query vs top-2; "
     "bảng kết quả trung gian có thể mở rộng hiển thị toàn bộ 152 file xếp hạng.")
heading3("Trang Visualize")
body("Chọn tối đa 10 file từ bộ lọc hãng/model. Giao diện tự động hiển thị 3 biểu đồ: "
     "radar chart so sánh 4 đặc trưng tổng thể; scatter ZCR vs Centroid; scatter "
     "RMSE vs Bandwidth. Mỗi biểu đồ kèm nhận xét tự động phân tích mức độ tương đồng.")

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════
# CHƯƠNG 7 — ĐÁNH GIÁ KẾT QUẢ
# ═══════════════════════════════════════════════════════════════════════════
heading1("CHƯƠNG 7. ĐÁNH GIÁ KẾT QUẢ")

heading2("7.1. Kết quả khởi tạo cơ sở dữ liệu")
add_table(
    ["Chỉ số", "Kết quả"],
    [
        ["Tổng số file xử lý",         "152 / 152 file (100%)"],
        ["Thời gian xử lý",            "~31 giây"],
        ["Số record trong MySQL",       "152"],
        ["Số hãng xe",                 "16"],
        ["Số model xe",                "33"],
        ["Phân phối RPM 1000",         "52 file"],
        ["Phân phối RPM 1500",         "48 file"],
        ["Phân phối RPM 2000",         "52 file"],
        ["Chuẩn hóa Min-Max",          "Thành công, tất cả *_norm trong [0, 1]"],
    ],
    col_widths=[8, 8]
)

heading2("7.2. Đánh giá các API")
add_table(
    ["API", "Kết quả test", "Ghi chú"],
    [
        ["/api/init-status",         "PASS", "Trả đúng initialized=True sau khi init"],
        ["/api/stats",               "PASS", "152 files, 16 brands, 33 models"],
        ["/api/brands",              "PASS", "16 hãng đúng thứ tự alphabet"],
        ["/api/brands/{brand}/models","PASS","BMW→['116','520i','x6'] đúng"],
        ["/api/files?brand&rpm",     "PASS", "Filter đúng theo tham số"],
        ["/api/files/{id}/features", "PASS", "431 frames, 2000 waveform samples"],
        ["/api/search (upload)",     "PASS", "HTTP 200, trả đúng 5 kết quả + 152 intermediate"],
    ],
    col_widths=[6, 2, 8]
)

heading2("7.3. Đánh giá thuật toán tìm kiếm")
body("Kiểm thử với hai trường hợp đặc trưng:")
bullet("File có trong CSDL: rank 1 luôn là chính file đó với similarity = 100%. "
       "Các file tiếp theo là những file có đặc trưng âm học gần nhất — hợp lý về mặt âm học.")
bullet("File ngoài CSDL: rank 1 là file cùng loại động cơ nhất. Kết quả phản ánh "
       "đúng sự tương đồng về hãng xe, chế độ vận hành và đặc tính âm học.")
body("Nhận xét: Thuật toán Cosine Similarity với 4 đặc trưng âm học đã cho kết quả "
     "tìm kiếm có ý nghĩa — không chỉ tìm đúng file giống nhất mà còn xếp hạng "
     "hợp lý các file tương tự theo hãng xe và chế độ vận hành.")

heading2("7.4. Hạn chế hiện tại")
bullet("Bộ dữ liệu 152 file thấp hơn yêu cầu đề bài (500 file). Cần thu thập thêm.")
bullet("Chỉ sử dụng 4 đặc trưng cơ bản. Thêm MFCC (Mel-Frequency Cepstral Coefficients) "
       "có thể tăng đáng kể độ chính xác.")
bullet("Thuật toán tìm kiếm tuyến tính O(n) — đủ nhanh với 152 file nhưng sẽ chậm "
       "khi dataset tăng lên hàng nghìn file.")
bullet("Một số cặp xe của các hãng khác nhau có đặc trưng gần nhau (VD: xe compact "
       "châu Âu 1000 RPM), gây ra kết quả cross-brand ở top-5.")

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════
# CHƯƠNG 8 — KẾT LUẬN
# ═══════════════════════════════════════════════════════════════════════════
heading1("CHƯƠNG 8. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN")

heading2("8.1. Kết quả đạt được")
body("Đề tài đã hoàn thành các mục tiêu đề ra:")
bullet("Xây dựng bộ dữ liệu 152 file .wav tiếng động cơ ô tô, tổ chức theo "
       "Brand/Model/RPM, đã chuẩn hóa về 10 giây.")
bullet("Xác định và cài đặt bộ 4 đặc trưng âm học: ZCR, RMSE, Spectral Centroid, "
       "Spectral Bandwidth — bao phủ đầy đủ thông tin về thời gian và tần số.")
bullet("Thiết kế và triển khai CSDL MySQL lưu trữ siêu dữ liệu và vector đặc trưng, "
       "hỗ trợ truy vấn linh hoạt theo hãng, model, RPM.")
bullet("Cài đặt thuật toán tìm kiếm KNN với Cosine Similarity, trả về Top 5 kết quả "
       "với đầy đủ kết quả trung gian.")
bullet("Xây dựng giao diện web React đầy đủ 5 trang: Dashboard, Browse, Search, "
       "Visualize, About — với biểu đồ radar, scatter, waveform, audio player.")

heading2("8.2. Hướng phát triển tiếp theo")
numbered("Mở rộng bộ dữ liệu lên 500+ file theo đúng yêu cầu đề bài, bổ sung thêm "
         "các hãng xe Á Đông (Toyota, Honda, Hyundai) và xe điện.")
numbered("Thêm đặc trưng MFCC (13-20 hệ số) — được chứng minh là hiệu quả nhất "
         "cho nhận dạng âm thanh cơ học.")
numbered("Thay thế tìm kiếm tuyến tính bằng KD-Tree hoặc Ball-Tree để cải thiện "
         "hiệu năng khi dataset tăng lên.")
numbered("Ứng dụng phân cụm (K-Means clustering) để nhóm các động cơ tương đồng, "
         "hỗ trợ truy vấn theo nhóm thay vì từng file.")
numbered("Phát triển tính năng chẩn đoán lỗi động cơ dựa trên sự bất thường của "
         "Spectral Bandwidth — phục vụ bảo trì dự đoán.")
numbered("Triển khai hệ thống lên cloud (Railway/Render cho backend, Vercel cho frontend) "
         "để demo trực tuyến.")

para("", space_after=20)
para("─────────────────────────────────────",
     align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
para("HẾT", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True, space_before=8)

# ─── Lưu file ────────────────────────────────────────────────────────────────
out_path = r"C:\Users\maidu\OneDrive\Desktop\dongco\BaoCao_CSDL_TiengDongCo.docx"
doc.save(out_path)
print(f"Da tao: {out_path}")
