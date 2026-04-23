"""
chapter4.py  —  Chương 4: Thiết kế hệ cơ sở dữ liệu
"""
from report_helpers import (heading1, heading2, heading3,
                             body, body2, bullet, numbered,
                             add_table, para, spacer, code_block, caption)

def write_chapter4(doc):
    heading1(doc, "CHƯƠNG 4. THIẾT KẾ HỆ CƠ SỞ DỮ LIỆU")

    # ── 4.1 ──────────────────────────────────────────────────────────────────
    heading2(doc, "4.1. Lựa chọn hệ quản trị CSDL")

    body(doc,
        "Trong thiết kế hệ thống, việc lựa chọn hệ quản trị cơ sở dữ liệu (HQTCSDL) "
        "phù hợp ảnh hưởng lớn đến hiệu năng, tính mở rộng và độ tin cậy. Đề tài "
        "đã xem xét ba lựa chọn phổ biến:")

    add_table(doc,
        ["Tiêu chí", "SQLite", "MySQL 8.0", "PostgreSQL"],
        [
            ["Kiểu triển khai",       "File-based, serverless", "Client-server", "Client-server"],
            ["Cài đặt",               "Không cần",              "Cần MySQL Server", "Cần PG Server"],
            ["Kiểu DOUBLE",           "Hỗ trợ (REAL)",          "Hỗ trợ chính xác",  "Hỗ trợ chính xác"],
            ["Đa kết nối đồng thời",  "Hạn chế",                "Tốt (InnoDB)",      "Rất tốt"],
            ["Tốc độ ghi",            "Chậm hơn",               "Nhanh",             "Nhanh"],
            ["Kích thước dataset",    "< 1 triệu record",       "Hàng triệu record", "Hàng triệu record"],
            ["Phù hợp dự án này",     "Đủ dùng",                "Khuyến nghị",       "Dư thừa"],
        ],
        col_widths=[4.5, 3.5, 3.5, 4.5]
    )
    caption(doc, "Bảng 4.1. So sánh các hệ quản trị CSDL được xem xét")

    body(doc,
        "Đề tài chọn MySQL 8.0 với các lý do chính: (1) Đây là HQTCSDL phổ biến nhất "
        "trong môi trường phát triển web, phù hợp cho đề tài môn học; (2) MySQL đã có "
        "sẵn và được cấu hình trên máy phát triển; (3) Hỗ trợ đầy đủ kiểu DOUBLE và "
        "các phép toán tổng hợp cần thiết; (4) Khả năng mở rộng tốt khi dataset tăng "
        "lên hàng nghìn file trong tương lai.")

    # ── 4.2 ──────────────────────────────────────────────────────────────────
    heading2(doc, "4.2. Mô hình dữ liệu")

    body(doc,
        "Do tính chất đơn giản của hệ thống (một loại thực thể chính — file âm thanh "
        "kèm đặc trưng), thiết kế chỉ cần một bảng duy nhất. Mô hình ER (Entity-Relationship) "
        "như sau:")

    code_block(doc,
        "ENTITY: AudioFile\n"
        "─────────────────────────────────────────────────────────────\n"
        "Khóa chính   : id              (INT, AUTO_INCREMENT)\n"
        "Siêu dữ liệu : filename        (VARCHAR 255)\n"
        "               brand           (VARCHAR 100)  → AlphaRomeo, BMW, ...\n"
        "               model           (VARCHAR 100)  → 116, Giulietta, ...\n"
        "               rpm             (INT)          → 1000, 1500, 2000\n"
        "               file_path       (VARCHAR 512, UNIQUE)\n"
        "Đặc trưng gốc: zcr             (DOUBLE)\n"
        "               rmse            (DOUBLE)\n"
        "               centroid        (DOUBLE)\n"
        "               bandwidth       (DOUBLE)\n"
        "Đặc trưng norm: zcr_norm       (DOUBLE)\n"
        "                rmse_norm      (DOUBLE)\n"
        "                centroid_norm  (DOUBLE)\n"
        "                bandwidth_norm (DOUBLE)\n"
        "─────────────────────────────────────────────────────────────\n"
        "Không có relationship (1 bảng) — tìm kiếm tuyến tính O(n)"
    )

    body(doc,
        "Thiết kế 1 bảng được chọn vì: (1) Không có quan hệ phức tạp giữa các thực "
        "thể — mỗi file âm thanh là độc lập; (2) Tối giản số lượng JOIN khi tìm kiếm, "
        "tăng tốc độ truy vấn; (3) Dễ hiểu và dễ bảo trì. Nếu sau này cần mở rộng "
        "(thêm bảng user, session, comment), có thể thêm mà không ảnh hưởng bảng này.")

    # ── 4.3 ──────────────────────────────────────────────────────────────────
    heading2(doc, "4.3. Schema chi tiết bảng dữ liệu")

    code_block(doc,
        "CREATE DATABASE IF NOT EXISTS engine_sound_db\n"
        "    DEFAULT CHARACTER SET utf8mb4\n"
        "    DEFAULT COLLATE utf8mb4_unicode_ci;\n\n"
        "USE engine_sound_db;\n\n"
        "CREATE TABLE IF NOT EXISTS audio_files (\n"
        "    id             INT          NOT NULL AUTO_INCREMENT,\n"
        "    filename       VARCHAR(255) NOT NULL,\n"
        "    brand          VARCHAR(100) NOT NULL,\n"
        "    model          VARCHAR(100) NOT NULL,\n"
        "    rpm            INT          NOT NULL,\n"
        "    file_path      VARCHAR(512) NOT NULL,\n"
        "    zcr            DOUBLE       DEFAULT NULL,\n"
        "    rmse           DOUBLE       DEFAULT NULL,\n"
        "    centroid       DOUBLE       DEFAULT NULL,\n"
        "    bandwidth      DOUBLE       DEFAULT NULL,\n"
        "    zcr_norm       DOUBLE       DEFAULT NULL,\n"
        "    rmse_norm      DOUBLE       DEFAULT NULL,\n"
        "    centroid_norm  DOUBLE       DEFAULT NULL,\n"
        "    bandwidth_norm DOUBLE       DEFAULT NULL,\n"
        "    PRIMARY KEY (id),\n"
        "    UNIQUE KEY uq_file_path (file_path),\n"
        "    INDEX idx_brand  (brand),\n"
        "    INDEX idx_rpm    (rpm),\n"
        "    INDEX idx_brand_model (brand, model)\n"
        ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;"
    )
    caption(doc, "Hình 4.1. SQL tạo schema database engine_sound_db")

    add_table(doc,
        ["Tên cột", "Kiểu dữ liệu", "Ràng buộc", "Mô tả"],
        [
            ["id",             "INT",         "PK, AUTO_INCREMENT", "Khóa chính tự tăng"],
            ["filename",       "VARCHAR(255)", "NOT NULL",           "Tên file (VD: 0001.wav)"],
            ["brand",          "VARCHAR(100)", "NOT NULL, INDEX",    "Hãng xe (VD: BMW)"],
            ["model",          "VARCHAR(100)", "NOT NULL",           "Model xe (VD: 116)"],
            ["rpm",            "INT",          "NOT NULL, INDEX",    "Mức vòng tua (1000/1500/2000)"],
            ["file_path",      "VARCHAR(512)", "UNIQUE",             "Đường dẫn file trên disk"],
            ["zcr",            "DOUBLE",       "DEFAULT NULL",       "ZCR giá trị gốc"],
            ["rmse",           "DOUBLE",       "DEFAULT NULL",       "RMSE giá trị gốc"],
            ["centroid",       "DOUBLE",       "DEFAULT NULL",       "Spectral Centroid (Hz)"],
            ["bandwidth",      "DOUBLE",       "DEFAULT NULL",       "Spectral Bandwidth (Hz)"],
            ["zcr_norm",       "DOUBLE",       "DEFAULT NULL",       "ZCR chuẩn hóa [0,1]"],
            ["rmse_norm",      "DOUBLE",       "DEFAULT NULL",       "RMSE chuẩn hóa [0,1]"],
            ["centroid_norm",  "DOUBLE",       "DEFAULT NULL",       "Centroid chuẩn hóa [0,1]"],
            ["bandwidth_norm", "DOUBLE",       "DEFAULT NULL",       "Bandwidth chuẩn hóa [0,1]"],
        ],
        col_widths=[3.5, 3, 3.5, 6]
    )
    caption(doc, "Bảng 4.2. Mô tả chi tiết các cột trong bảng audio_files")

    # ── 4.4 ──────────────────────────────────────────────────────────────────
    heading2(doc, "4.4. Cơ chế lưu trữ và truy vấn")

    heading3(doc, "Lưu trữ bản ghi")
    body(doc,
        "Mỗi file âm thanh được lưu bằng câu lệnh REPLACE INTO (MySQL), tương đương "
        "INSERT OR REPLACE trong SQLite. Điều này cho phép chạy lại init-db nhiều lần "
        "mà không bị lỗi duplicate key — file đã tồn tại sẽ được cập nhật thay vì "
        "báo lỗi. Đây là thiết kế \"idempotent\" quan trọng khi quản lý dataset.")

    code_block(doc,
        "# Lưu file mới vào DB (idempotent)\n"
        "sql = \"\"\"\n"
        "    REPLACE INTO audio_files\n"
        "        (filename, brand, model, rpm, file_path,\n"
        "         zcr, rmse, centroid, bandwidth)\n"
        "    VALUES\n"
        "        (%(filename)s, %(brand)s, %(model)s, %(rpm)s, %(file_path)s,\n"
        "         %(zcr)s, %(rmse)s, %(centroid)s, %(bandwidth)s)\n"
        "\"\"\"\n"
        "cursor.execute(sql, record_dict)")

    heading3(doc, "Cập nhật giá trị chuẩn hóa")
    body(doc,
        "Sau khi toàn bộ 152 file đã được insert, hệ thống tính min/max của từng "
        "đặc trưng trên toàn bộ DB, rồi UPDATE tất cả các cột _norm:")

    code_block(doc,
        "# Tính min/max toàn cục\n"
        "SELECT MIN(zcr), MAX(zcr), MIN(rmse), MAX(rmse),\n"
        "       MIN(centroid), MAX(centroid), MIN(bandwidth), MAX(bandwidth)\n"
        "FROM audio_files;\n\n"
        "# Cập nhật chuẩn hóa cho từng file\n"
        "UPDATE audio_files SET\n"
        "    zcr_norm       = (zcr - %s)       / (%s - %s),\n"
        "    rmse_norm      = (rmse - %s)      / (%s - %s),\n"
        "    centroid_norm  = (centroid - %s)  / (%s - %s),\n"
        "    bandwidth_norm = (bandwidth - %s) / (%s - %s)\n"
        "WHERE id = %s;")

    heading3(doc, "Các truy vấn thường dùng")
    add_table(doc,
        ["Mục đích", "SQL tóm tắt"],
        [
            ["Lấy thống kê tổng quan",
             "SELECT COUNT(*), COUNT(DISTINCT brand), COUNT(DISTINCT CONCAT(brand,'_',model)) ..."],
            ["Lọc theo hãng và RPM",
             "SELECT * FROM audio_files WHERE brand=? AND rpm=?"],
            ["Lấy tất cả vector norm",
             "SELECT id, brand, model, rpm, zcr_norm, rmse_norm, centroid_norm, bandwidth_norm FROM audio_files"],
            ["Tìm kiếm top-5",
             "Tải toàn bộ → tính Cosine trong Python → sort → lấy 5 đầu"],
            ["Stream audio",
             "SELECT file_path FROM audio_files WHERE id=?"],
        ],
        col_widths=[4, 12]
    )
    caption(doc, "Bảng 4.3. Các truy vấn SQL thường dùng trong hệ thống")

    # ── 4.5 ──────────────────────────────────────────────────────────────────
    heading2(doc, "4.5. Cơ chế tìm kiếm tiếng động cơ tương đồng")

    heading3(doc, "Thuật toán Cosine Similarity")
    body(doc,
        "Hệ thống sử dụng Cosine Similarity (độ đo tương đồng góc) kết hợp với "
        "K-Nearest Neighbor (KNN) tìm kiếm tuyến tính để xếp hạng các file trong CSDL "
        "theo mức độ giống với file query.")

    body(doc,
        "Cosine Similarity đo góc giữa hai vector trong không gian đặc trưng. Không "
        "giống Euclidean Distance (đo khoảng cách tuyệt đối), Cosine Similarity chỉ "
        "quan tâm đến hướng của vector — tức là tỷ lệ tương đối giữa các đặc trưng, "
        "không bị ảnh hưởng bởi độ lớn (âm lượng):")

    code_block(doc,
        "              A · B         Σ(Aᵢ × Bᵢ)\n"
        "sim(A,B) = ─────────── = ──────────────────────\n"
        "            ‖A‖ × ‖B‖    √(ΣAᵢ²) × √(ΣBᵢ²)\n\n"
        "Trong đó:\n"
        "  A = [zcr_norm, rmse_norm, centroid_norm, bandwidth_norm]  (vector query)\n"
        "  B = vector đặc trưng chuẩn hóa của 1 record trong DB\n"
        "  sim(A,B) ∈ [0, 1]  →  sim = 1: giống 100%, sim = 0: không liên quan\n\n"
        "Ví dụ:\n"
        "  A = [0.3, 0.5, 0.6, 0.4]  (query)\n"
        "  B = [0.3, 0.5, 0.6, 0.4]  (giống hệt)  → sim = 1.0000\n"
        "  C = [0.8, 0.1, 0.2, 0.9]  (rất khác)   → sim ≈ 0.52")

    heading3(doc, "Lý do chọn Cosine thay vì Euclidean")
    body(doc,
        "Euclidean Distance đo khoảng cách tuyệt đối giữa các điểm trong không gian "
        "đặc trưng. Khi các đặc trưng đã được chuẩn hóa Min-Max về [0,1], Euclidean "
        "và Cosine cho kết quả tương tự nhau. Tuy nhiên, Cosine Similarity có các "
        "ưu điểm:")
    bullet(doc,
        "Trả về giá trị [0,1] dễ giải thích hơn (100% = giống hoàn toàn).")
    bullet(doc,
        "Robustness với biến thể âm lượng: hai bản ghi cùng xe nhưng micro ở khoảng "
        "cách khác nhau sẽ vẫn có Cosine cao, trong khi Euclidean sẽ cho khoảng cách lớn.")
    bullet(doc,
        "Tính toán hiệu quả với numpy dot product tối ưu hóa.")

    # ── 4.6 ──────────────────────────────────────────────────────────────────
    heading2(doc, "4.6. Quản lý kết nối và bảo mật")

    body(doc,
        "Thông tin kết nối MySQL (host, port, user, password, database) được lưu trong "
        "file .env tại thư mục backend/. Module python-dotenv tự động tải các biến môi "
        "trường này khi khởi động backend, tránh hardcode credentials trong source code.")

    code_block(doc,
        "# backend/.env (KHÔNG commit lên git)\n"
        "DB_HOST=localhost\n"
        "DB_PORT=3306\n"
        "DB_USER=root\n"
        "DB_PASSWORD=<password_của_bạn>\n"
        "DB_NAME=engine_sound_db\n\n"
        "# database.py — đọc từ .env\n"
        "from dotenv import load_dotenv\n"
        "import os\n\n"
        "load_dotenv()  # tải .env\n"
        "DB_CONFIG = {\n"
        "    'host':     os.getenv('DB_HOST', 'localhost'),\n"
        "    'port':     int(os.getenv('DB_PORT', 3306)),\n"
        "    'user':     os.getenv('DB_USER', 'root'),\n"
        "    'password': os.getenv('DB_PASSWORD', ''),\n"
        "    'database': os.getenv('DB_NAME', 'engine_sound_db'),\n"
        "    'charset':  'utf8mb4',\n"
        "}")

    body(doc,
        "File .gitignore tại thư mục gốc đảm bảo backend/.env không bao giờ được "
        "commit lên git, bảo vệ thông tin xác thực MySQL. Khi chuyển project sang "
        "máy mới, người dùng cần tạo file .env mới theo template .env.example.")

    body(doc,
        "Mỗi thao tác với DB (select, insert, update) sử dụng connection pool thông "
        "qua context manager — kết nối được mở, sử dụng và đóng lại ngay sau mỗi "
        "transaction, tránh tình trạng connection leak khi nhiều request đồng thời.")

    doc.add_page_break()
