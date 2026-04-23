"""
chapter2.py  —  Chương 2: Xây dựng bộ dữ liệu
"""
from report_helpers import (heading1, heading2, heading3,
                             body, body2, bullet, numbered,
                             add_table, para, spacer, code_block, caption)

def write_chapter2(doc):
    heading1(doc, "CHƯƠNG 2. XÂY DỰNG BỘ DỮ LIỆU")

    # ── 2.1 ──────────────────────────────────────────────────────────────────
    heading2(doc, "2.1. Tổng quan về bộ dữ liệu âm thanh động cơ")

    body(doc,
        "Bộ dữ liệu âm thanh động cơ ô tô là tập hợp các file ghi âm tiếng hoạt động "
        "của nhiều loại động cơ khác nhau, trong các điều kiện vận hành xác định. Đây "
        "là thành phần cốt lõi của hệ thống — chất lượng và tính đại diện của bộ dữ "
        "liệu ảnh hưởng trực tiếp đến độ chính xác của thuật toán tìm kiếm.")

    body(doc,
        "Một bộ dữ liệu âm thanh động cơ tốt cần đảm bảo các yếu tố: (1) Đa dạng về "
        "loại động cơ (hãng, model, dung tích); (2) Bao phủ nhiều chế độ vận hành "
        "(RPM khác nhau); (3) Đồng nhất về chất lượng ghi âm và độ dài; (4) Thuần "
        "tiếng động cơ, không lẫn tạp âm môi trường.")

    # ── 2.2 ──────────────────────────────────────────────────────────────────
    heading2(doc, "2.2. Nguồn dữ liệu và tiêu chí thu thập")

    heading3(doc, "Nguồn dữ liệu")
    body(doc,
        "Bộ dữ liệu được sưu tầm chủ yếu từ Freesound.org — một cơ sở dữ liệu âm thanh "
        "cộng đồng lớn nhất thế giới với hơn 500,000 clip âm thanh, được cấp phép theo "
        "Creative Commons. Bên cạnh đó, một số file được lấy từ Car Sound Database và "
        "bộ dữ liệu Engine Sound của các dự án nghiên cứu mã nguồn mở.")

    heading3(doc, "Tiêu chí lọc và chọn file")
    bullet(doc, "Chỉ chứa tiếng động cơ ô tô ở chế độ hoạt động ổn định (idling hoặc RPM cố định).")
    bullet(doc, "Không có tiếng còi xe, tiếng đường phố, tiếng người nói hoặc âm thanh ngoại lai.")
    bullet(doc, "Chất lượng ghi âm đủ rõ (không nhiễu quá mức, không clipping).")
    bullet(doc, "Có metadata đáng tin cậy về hãng xe, model và điều kiện ghi âm.")
    bullet(doc, "Độ dài tối thiểu 10 giây hoặc có thể cắt được đoạn 10 giây liên tục.")

    # ── 2.3 ──────────────────────────────────────────────────────────────────
    heading2(doc, "2.3. Đặc điểm kỹ thuật bộ dữ liệu")

    add_table(doc,
        ["Thuộc tính", "Giá trị", "Ghi chú"],
        [
            ["Tổng số file",          "152 file .wav",    "Sau tiền xử lý"],
            ["Định dạng gốc",         "WAV, MP3, OGG",    "Chuyển về WAV trước khi xử lý"],
            ["Định dạng lưu trữ",     "WAV PCM không nén","16-bit hoặc 24-bit"],
            ["Độ dài sau chuẩn hóa",  "10 giây chính xác","Cắt hoặc đệm im lặng"],
            ["Tần số lấy mẫu",        "22,050 Hz",        "Chuẩn librosa mặc định"],
            ["Số kênh âm thanh",      "1 (mono)",         "Downmix stereo → mono"],
            ["Số hãng xe",            "16 hãng",          "Đa dạng châu Âu, Nhật, Hàn"],
            ["Số model xe",           "33 model",         "Từ mini đến SUV"],
            ["Số mức RPM",            "3 mức",            "1000 / 1500 / 2000 vòng/phút"],
            ["Tổng dung lượng raw",   "~270 MB",          "Trước khi nén"],
            ["Frame size (hop)",      "512 mẫu (~23 ms)", "Dùng khi trích xuất đặc trưng"],
            ["Số frames mỗi file",    "~431 frames",      "10s × 22050 / 512 ≈ 431"],
        ],
        col_widths=[5, 4.5, 6.5]
    )
    caption(doc, "Bảng 2.1. Đặc điểm kỹ thuật bộ dữ liệu âm thanh động cơ")

    # ── 2.4 ──────────────────────────────────────────────────────────────────
    heading2(doc, "2.4. Cấu trúc tổ chức dữ liệu")

    body(doc,
        "Dữ liệu được tổ chức theo cấu trúc cây thư mục 3 cấp: Hãng xe → Model xe → "
        "Mức RPM. Mỗi thư mục lá chứa một hoặc nhiều file .wav ghi âm động cơ tương ứng. "
        "Cấu trúc này cho phép trích xuất metadata trực tiếp từ đường dẫn file mà không "
        "cần file CSV hay XML bổ sung.")

    code_block(doc,
        "data/\n"
        "└── audio/\n"
        "    ├── AlphaRomeo/\n"
        "    │   └── Giulietta/\n"
        "    │       ├── 1000/  →  0001.wav\n"
        "    │       ├── 1500/  →  0001.wav\n"
        "    │       └── 2000/  →  0001.wav\n"
        "    ├── BMW/\n"
        "    │   ├── 116/\n"
        "    │   │   ├── 1000/  →  0001.wav, 0002.wav, ...\n"
        "    │   │   ├── 1500/  →  0001.wav, ...\n"
        "    │   │   └── 2000/  →  0001.wav, ...\n"
        "    │   ├── 520i/  →  ...\n"
        "    │   └── x6/    →  ...\n"
        "    ├── Chevrolet/ → Lacetti, Spark / ...\n"
        "    ├── Ford/      → Fiesta, Focus, KA, Mondeo / ...\n"
        "    └── ...        (16 hãng, 33 model, 3 RPM levels)"
    )
    caption(doc, "Hình 2.1. Cấu trúc thư mục tổ chức bộ dữ liệu")

    body(doc,
        "Quy ước đặt tên file: các file trong cùng một thư mục được đánh số thứ tự "
        "0001.wav, 0002.wav,... Mỗi file chứa một bản ghi âm độc lập của cùng loại "
        "động cơ ở cùng chế độ RPM. Việc có nhiều file cho cùng một model/RPM giúp "
        "tăng tính đại diện và phục vụ kiểm thử chéo (cross-validation).")

    body(doc,
        "Khi backend khởi tạo CSDL, module main.py duyệt toàn bộ cây thư mục bằng "
        "os.walk(), phân tích đường dẫn để lấy brand, model, rpm — ví dụ đường dẫn "
        "data/audio/BMW/116/1000/0001.wav sẽ cho brand='BMW', model='116', rpm=1000. "
        "Cách tiếp cận này đảm bảo dữ liệu trong CSDL luôn đồng bộ với file trên đĩa.")

    # ── 2.5 ──────────────────────────────────────────────────────────────────
    heading2(doc, "2.5. Danh sách hãng xe và phân phối dữ liệu")

    add_table(doc,
        ["STT", "Hãng xe", "Các model", "Số file", "Xuất xứ"],
        [
            ["1",  "AlphaRomeo", "Giulietta",                     "3",  "Ý"],
            ["2",  "BMW",        "116, 520i, x6",                  "9",  "Đức"],
            ["3",  "Chevrolet",  "Lacetti, Spark",                 "9",  "Mỹ/Hàn"],
            ["4",  "Citroen",    "Berlingo, C2, C3, C4, Saxo",    "21", "Pháp"],
            ["5",  "Daewoo",     "Matiz",                          "3",  "Hàn Quốc"],
            ["6",  "Fiat",       "Doblo, Panda, Punto",           "18", "Ý"],
            ["7",  "Ford",       "Fiesta, Focus, KA, Mondeo",     "20", "Mỹ/Châu Âu"],
            ["8",  "Hyundai",    "Atos, i20",                      "6",  "Hàn Quốc"],
            ["9",  "Opel",       "Astra, Corsa, Vectra",          "21", "Đức"],
            ["10", "Peugeot",    "106, 307",                      "12", "Pháp"],
            ["11", "Renault",    "Megane, Twingo",                "12", "Pháp"],
            ["12", "Seat",       "Ibiza",                          "3",  "Tây Ban Nha"],
            ["13", "Skoda",      "Octavia",                        "3",  "Séc"],
            ["14", "Suzuki",     "GrandVitara",                    "6",  "Nhật Bản"],
            ["15", "Toyota",     "Yaris",                          "3",  "Nhật Bản"],
            ["16", "VolksWagen", "Polo 1.4",                      "3",  "Đức"],
        ],
        col_widths=[1, 3.5, 5.5, 2, 3]
    )
    caption(doc, "Bảng 2.2. Danh sách hãng xe và phân phối file trong bộ dữ liệu")

    body(doc,
        "Phân phối theo mức RPM: 52 file ở 1000 RPM (34.2%), 48 file ở 1500 RPM (31.6%), "
        "52 file ở 2000 RPM (34.2%). Sự cân bằng tương đối giữa các mức RPM đảm bảo "
        "thuật toán không bị thiên kiến về một chế độ vận hành cụ thể.")

    body(doc,
        "Nhận xét về phân phối: Citroen, Ford và Opel là ba hãng có nhiều file nhất "
        "(20-21 file), trong khi AlphaRomeo, Daewoo, Seat, Skoda, Toyota, VolksWagen "
        "chỉ có 3 file mỗi hãng. Sự mất cân bằng này là hạn chế của bộ dữ liệu hiện "
        "tại và cần được cải thiện trong phiên bản tiếp theo.")

    # ── 2.6 ──────────────────────────────────────────────────────────────────
    heading2(doc, "2.6. Quy trình tiền xử lý audio")

    body(doc,
        "Trước khi trích xuất đặc trưng, mỗi file âm thanh phải trải qua quy trình "
        "tiền xử lý chuẩn hóa. Module audio_utils.py thực hiện quy trình này:")

    heading3(doc, "Bước 1 — Tải file và chuẩn hóa tần số lấy mẫu")
    body(doc,
        "Sử dụng hàm librosa.load(file_path, sr=22050, mono=True). Tham số sr=22050 "
        "yêu cầu librosa tự động resample về 22,050 Hz nếu file gốc có tần số khác. "
        "Tham số mono=True tự động downmix stereo thành mono bằng cách lấy trung bình "
        "hai kênh. Kết quả là mảng numpy float32 với giá trị trong [-1.0, 1.0].")

    heading3(doc, "Bước 2 — Chuẩn hóa độ dài về 10 giây")
    body(doc,
        "Số mẫu cần thiết cho 10 giây: TARGET_SAMPLES = 10.0 × 22,050 = 220,500 mẫu.")
    bullet(doc,
        "Nếu len(y) > 220,500: cắt bỏ phần thừa — y = y[:220500]")
    bullet(doc,
        "Nếu len(y) < 220,500: đệm im lặng (zero-padding) vào cuối — "
        "y = numpy.pad(y, (0, 220500 - len(y)))")
    bullet(doc,
        "Nếu len(y) == 220,500: giữ nguyên")

    body(doc,
        "Việc chuẩn hóa độ dài là bắt buộc để đảm bảo tất cả file có cùng số frame "
        "khi tính đặc trưng, do đó các vector đặc trưng có cùng số chiều và có thể "
        "so sánh trực tiếp với nhau.")

    code_block(doc,
        "# audio_utils.py — hàm tiền xử lý chính\n"
        "TARGET_SR       = 22050   # Hz\n"
        "TARGET_DURATION = 10.0    # giây\n"
        "TARGET_SAMPLES  = int(TARGET_SR * TARGET_DURATION)  # = 220500\n\n"
        "def load_and_normalize(file_path):\n"
        "    y, sr = librosa.load(file_path, sr=TARGET_SR, mono=True)\n"
        "    if len(y) > TARGET_SAMPLES:\n"
        "        y = y[:TARGET_SAMPLES]           # cắt bỏ phần thừa\n"
        "    elif len(y) < TARGET_SAMPLES:\n"
        "        pad = TARGET_SAMPLES - len(y)\n"
        "        y = np.pad(y, (0, pad))           # đệm im lặng\n"
        "    return y, TARGET_SR"
    )

    # ── 2.7 ──────────────────────────────────────────────────────────────────
    heading2(doc, "2.7. Phân tích đặc điểm âm thanh theo RPM")

    body(doc,
        "Mức RPM (số vòng quay trên phút) là yếu tố quan trọng nhất ảnh hưởng đến "
        "đặc tính âm học của động cơ. Mối quan hệ giữa RPM và các đặc trưng âm học:")

    add_table(doc,
        ["Mức RPM", "Đặc điểm âm thanh",
         "ZCR (xu hướng)", "RMSE (xu hướng)", "Centroid (xu hướng)"],
        [
            ["1000 RPM", "Âm thanh đều, chậm, ít nhiễu",
             "Thấp", "Thấp đến trung bình", "Thấp"],
            ["1500 RPM", "Tốc độ trung bình, ổn định",
             "Trung bình", "Trung bình", "Trung bình"],
            ["2000 RPM", "Nhanh hơn, âm sắc cao hơn, mạnh hơn",
             "Cao hơn", "Cao hơn", "Cao hơn"],
        ],
        col_widths=[2.5, 5, 2.5, 2.5, 3]
    )
    caption(doc, "Bảng 2.3. Đặc điểm âm thanh theo mức RPM (xu hướng chung)")

    body(doc,
        "Lưu ý rằng xu hướng trên chỉ là tổng quát. Mỗi loại động cơ có đặc trưng âm "
        "học riêng — ví dụ, một động cơ diesel 1500 RPM có thể có RMSE cao hơn động cơ "
        "xăng nhỏ 2000 RPM. Đây chính là lý do thuật toán tìm kiếm sử dụng tổng hợp 4 "
        "đặc trưng thay vì chỉ dựa vào RPM.")

    doc.add_page_break()
