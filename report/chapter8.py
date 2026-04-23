"""
chapter8.py  —  Chương 8: Kết luận và hướng phát triển + Tài liệu tham khảo
"""
from docx.enum.text import WD_ALIGN_PARAGRAPH
from report_helpers import (heading1, heading2, heading3,
                             body, body2, bullet, numbered,
                             add_table, para, spacer, code_block, caption)

def write_chapter8(doc):
    heading1(doc, "CHƯƠNG 8. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN")

    # ── 8.1 ──────────────────────────────────────────────────────────────────
    heading2(doc, "8.1. Tổng kết kết quả đạt được")

    body(doc,
        "Sau quá trình nghiên cứu và xây dựng, đề tài đã hoàn thành một hệ thống cơ "
        "sở dữ liệu đa phương tiện hoàn chỉnh cho bài toán lưu trữ và tìm kiếm tiếng "
        "động cơ ô tô. Hệ thống bao gồm đầy đủ các thành phần: thu thập và tiền xử lý "
        "dữ liệu, trích xuất đặc trưng âm học, cơ sở dữ liệu MySQL, thuật toán tìm kiếm "
        "tương đồng, và giao diện web trực quan.")

    heading3(doc, "Về bộ dữ liệu")
    body(doc,
        "Đã xây dựng được bộ dữ liệu 152 file âm thanh WAV từ 16 hãng xe, 33 model, "
        "ở 3 mức RPM (1000/1500/2000). Tất cả file được chuẩn hóa về đúng 10 giây, "
        "22,050 Hz, mono — đảm bảo tính đồng nhất cho quá trình trích xuất đặc trưng. "
        "Cấu trúc thư mục Brand/Model/RPM giúp quản lý và mở rộng dữ liệu dễ dàng.")

    heading3(doc, "Về bộ đặc trưng âm học")
    body(doc,
        "Đã xác định và triển khai thành công bộ 4 đặc trưng âm học bổ sung lẫn nhau: "
        "ZCR (miền thời gian — tần suất dao động), RMSE (miền thời gian — năng lượng), "
        "Spectral Centroid (miền tần số — trọng tâm phổ), và Spectral Bandwidth (miền "
        "tần số — độ rộng phổ). Mỗi đặc trưng có công thức toán học, ý nghĩa âm học "
        "và lý do lựa chọn được trình bày rõ ràng.")

    heading3(doc, "Về hệ cơ sở dữ liệu")
    body(doc,
        "Đã thiết kế và triển khai CSDL MySQL 8.0 với schema lưu trữ cả siêu dữ liệu "
        "(hãng, model, RPM, đường dẫn) và vector đặc trưng (giá trị gốc lẫn giá trị "
        "chuẩn hóa). Việc lưu sẵn giá trị chuẩn hóa vào DB giúp tìm kiếm nhanh hơn "
        "vì không cần tính lại mỗi lần query. Thông tin kết nối được bảo mật qua file "
        ".env, không commit lên git.")

    heading3(doc, "Về hệ thống tìm kiếm")
    body(doc,
        "Đã cài đặt thuật toán tìm kiếm KNN với Cosine Similarity, trả về top-5 kết "
        "quả kèm đầy đủ kết quả trung gian (152 điểm similarity, waveform, timeseries). "
        "Kiểm thử với 8 file cho thấy rank 1 luôn là đúng file query (similarity = 100%) "
        "và top-5 có ý nghĩa âm học — ưu tiên file cùng model, cùng hãng, cùng RPM.")

    heading3(doc, "Về giao diện web")
    body(doc,
        "Đã xây dựng giao diện web React/TypeScript đầy đủ 5 trang với Recharts cho "
        "trực quan hóa: Dashboard (thống kê, khởi tạo DB), Browse (cây duyệt dữ liệu, "
        "audio player), Search (upload và tìm kiếm với kết quả trực quan), Visualize "
        "(radar chart, scatter plot so sánh đa file), About (giải thích kỹ thuật). "
        "Giao diện vượt qua kiểm thử trên Chrome, Edge, Firefox.")

    add_table(doc,
        ["Hạng mục", "Kết quả đạt được", "Đánh giá"],
        [
            ["Bộ dữ liệu",              "152 file, 16 hãng, 3 RPM, 10s/file", "Tốt (thiếu về số lượng)"],
            ["Bộ đặc trưng",            "4 đặc trưng, công thức + ý nghĩa rõ", "Tốt"],
            ["CSDL MySQL",              "Schema chuẩn, min-max norm, bảo mật", "Xuất sắc"],
            ["Thuật toán tìm kiếm",     "Cosine Sim, top-5, 100% rank-1 đúng", "Xuất sắc"],
            ["Kết quả trung gian",      "Waveform, 152 similarity, timeseries", "Xuất sắc"],
            ["Giao diện web",           "5 trang, Recharts, responsive",        "Tốt"],
            ["API backend",             "10 endpoints, 17/17 test PASS",         "Xuất sắc"],
            ["Tài liệu",                "PROGRESS.md, SETUP.md, báo cáo",       "Tốt"],
        ],
        col_widths=[4, 6.5, 5.5]
    )
    caption(doc, "Bảng 8.1. Tổng kết kết quả đạt được")

    # ── 8.2 ──────────────────────────────────────────────────────────────────
    heading2(doc, "8.2. Hướng phát triển tiếp theo")

    heading3(doc, "Ngắn hạn — Cải thiện chất lượng ngay")
    numbered(doc,
        "Mở rộng bộ dữ liệu lên 500+ file: Thu thập thêm ~350 file từ Freesound.org "
        "và các nguồn mở khác, tập trung vào các hãng hiện có ít file (AlphaRomeo, "
        "Daewoo, Toyota...) để cân bằng phân phối. Mục tiêu đạt đúng yêu cầu đề bài.")
    numbered(doc,
        "Thêm đặc trưng MFCC (Mel-Frequency Cepstral Coefficients): Trích xuất 13 hệ "
        "số MFCC thay vì chỉ dùng 4 đặc trưng cơ bản. MFCC được chứng minh là hiệu "
        "quả nhất cho nhận dạng âm thanh cơ học và có thể tăng đáng kể độ chính xác "
        "tìm kiếm (từ 4 chiều lên 17 chiều).")
    numbered(doc,
        "So sánh các độ đo tương đồng: Cài đặt thêm Euclidean Distance và Manhattan "
        "Distance, so sánh kết quả với Cosine Similarity trên cùng bộ dữ liệu để "
        "chọn độ đo tối ưu nhất cho bài toán này.")

    heading3(doc, "Trung hạn — Nâng cao chức năng")
    numbered(doc,
        "Clustering động cơ (K-Means): Phân nhóm tự động 152 (và hơn) file vào các "
        "cluster dựa trên đặc trưng âm học. Giao diện Visualize sẽ hiển thị màu sắc "
        "theo cluster thay vì theo hãng xe, giúp phát hiện các nhóm động cơ tương đồng "
        "vượt ranh giới hãng.")
    numbered(doc,
        "Tối ưu hóa tìm kiếm với KD-Tree: Khi dataset tăng lên 5,000+ file, thay thế "
        "tìm kiếm tuyến tính O(n) bằng KD-Tree O(log n) hoặc FAISS (Facebook AI "
        "Similarity Search) để duy trì thời gian phản hồi < 100ms.")
    numbered(doc,
        "Chẩn đoán lỗi động cơ: Phân tích sự bất thường (anomaly detection) dựa trên "
        "Spectral Bandwidth — giá trị tăng đột biến là dấu hiệu cảnh báo lỗi cơ học. "
        "Có thể xây dựng threshold dựa trên thống kê của bộ dữ liệu bình thường.")
    numbered(doc,
        "Thêm tính năng so sánh trực tiếp 2 file: Cho phép người dùng chọn 2 file bất "
        "kỳ và xem biểu đồ so sánh chi tiết overlay waveform + tất cả 4 timeseries.")

    heading3(doc, "Dài hạn — Mở rộng quy mô và ứng dụng")
    numbered(doc,
        "Deploy lên cloud: Backend lên Railway hoặc Render (free tier), Frontend lên "
        "Vercel. Tích hợp CI/CD với GitHub Actions để tự động deploy khi push code.")
    numbered(doc,
        "Xây dựng mobile app: React Native cho phép người dùng ghi âm trực tiếp từ "
        "điện thoại và tìm kiếm ngay lập tức — không cần file WAV sẵn có.")
    numbered(doc,
        "Tích hợp mô hình deep learning: Sử dụng CNN trên mel-spectrogram hoặc "
        "pre-trained model VGGish/PANNs để trích xuất embedding vector chất lượng cao "
        "hơn, thay thế việc tính thủ công 4 đặc trưng.")
    numbered(doc,
        "Hệ thống bảo trì dự đoán (Predictive Maintenance): Kết hợp với cảm biến IoT "
        "gắn trên xe, hệ thống thu thập âm thanh liên tục và so sánh với CSDL chuẩn. "
        "Khi độ tương đồng giảm dưới ngưỡng, hệ thống cảnh báo kỹ thuật viên.")

    # ── Tài liệu tham khảo ───────────────────────────────────────────────────
    doc.add_page_break()
    heading1(doc, "TÀI LIỆU THAM KHẢO")

    body2(doc,
        "[1] McFee, B., Raffel, C., Liang, D., et al. (2015). librosa: Audio and music "
        "signal analysis in Python. Proceedings of the 14th Python in Science Conference. "
        "https://librosa.org")

    body2(doc,
        "[2] Müller, M. (2015). Fundamentals of Music Processing: Audio, Analysis, Algorithms, "
        "Applications. Springer. ISBN 978-3-319-21945-5.")

    body2(doc,
        "[3] Tzanetakis, G., Cook, P. (2002). Musical genre classification of audio signals. "
        "IEEE Transactions on Speech and Audio Processing, 10(5), 293-302.")

    body2(doc,
        "[4] Guo, G., Li, S. Z. (2003). Content-based audio classification and retrieval by "
        "support vector machines. IEEE Transactions on Neural Networks, 14(1), 209-215.")

    body2(doc,
        "[5] Fastapi documentation. (2024). FastAPI — Modern, fast (high-performance), web "
        "framework for building APIs with Python. https://fastapi.tiangolo.com")

    body2(doc,
        "[6] React documentation. (2024). React — A JavaScript library for building user "
        "interfaces. https://react.dev")

    body2(doc,
        "[7] MySQL 8.0 Reference Manual. (2024). Oracle Corporation. "
        "https://dev.mysql.com/doc/refman/8.0/en/")

    body2(doc,
        "[8] Vite documentation. (2024). Vite — Next Generation Frontend Tooling. "
        "https://vitejs.dev")

    body2(doc,
        "[9] Recharts documentation. (2024). Recharts — Redefined chart library built with "
        "React and D3. https://recharts.org")

    body2(doc,
        "[10] Freesound.org. (2024). Collaborative database of Creative Commons licensed "
        "sound samples. https://freesound.org")

    body2(doc,
        "[11] Salamon, J., Bello, J. P. (2017). Deep convolutional neural networks and data "
        "augmentation for environmental sound classification. IEEE Signal Processing Letters, "
        "24(3), 279-283.")

    body2(doc,
        "[12] Piczak, K. J. (2015). Environmental sound classification with convolutional "
        "neural networks. 2015 IEEE 25th International Workshop on Machine Learning for "
        "Signal Processing (MLSP).")

    body2(doc,
        "[13] Nguyễn Đình Hóa. (2024). Bài giảng Cơ sở dữ liệu đa phương tiện. "
        "Học viện Công nghệ Bưu chính Viễn thông.")

    body2(doc,
        "[14] python-docx documentation. (2024). python-docx — Create and update Microsoft "
        "Word .docx files. https://python-docx.readthedocs.io")

    body2(doc,
        "[15] Tailwind CSS documentation. (2024). Tailwind CSS — A utility-first CSS "
        "framework. https://tailwindcss.com")

    # ── Kết thúc ─────────────────────────────────────────────────────────────
    doc.add_page_break()
    para(doc, "", space_after=60)
    para(doc, "─" * 50,
         align=WD_ALIGN_PARAGRAPH.CENTER, size=12, space_after=12)
    para(doc, "Hà Nội, ngày     tháng     năm 2024",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=12, space_after=20)
    para(doc, "NHÓM SINH VIÊN THỰC HIỆN",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True, space_after=60)
    para(doc, "Trần Sỹ Tiến                          La Thảo Vân",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=13, space_after=4)
    para(doc, "B21DCCN709                           B21DCCN126",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=12, space_after=4)
