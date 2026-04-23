"""
chapter1.py  —  Chương 1: Giới thiệu đề tài
"""
from docx.enum.text import WD_ALIGN_PARAGRAPH
from report_helpers import (heading1, heading2, heading3,
                             body, body2, bullet, numbered,
                             add_table, para, spacer, code_block)

def write_chapter1(doc):
    heading1(doc, "CHƯƠNG 1. GIỚI THIỆU ĐỀ TÀI")

    # ── 1.1 ──────────────────────────────────────────────────────────────────
    heading2(doc, "1.1. Đặt vấn đề")

    body(doc,
        "Trong thập kỷ qua, lượng dữ liệu đa phương tiện được sản sinh ra trên toàn cầu "
        "tăng trưởng theo cấp số nhân. Không chỉ hình ảnh và video, dữ liệu âm thanh ngày "
        "càng đóng vai trò quan trọng trong nhiều lĩnh vực: y tế (chẩn đoán qua âm thanh "
        "nhịp tim, phổi), công nghiệp (giám sát máy móc), giao thông (nhận dạng âm thanh "
        "phương tiện), và giải trí (nhận dạng nhạc, tìm kiếm âm thanh). Điều này đặt ra "
        "nhu cầu cấp thiết về các hệ thống cơ sở dữ liệu đa phương tiện có khả năng lưu "
        "trữ, tổ chức và tìm kiếm dữ liệu âm thanh một cách hiệu quả.")

    body(doc,
        "Động cơ là bộ phận cốt lõi của phương tiện giao thông và thiết bị công nghiệp. "
        "Tiếng kêu của động cơ phản ánh trực tiếp trạng thái vận hành — từ chế độ hoạt "
        "động bình thường cho đến các dấu hiệu hư hỏng tiềm ẩn. Một kỹ thuật viên giàu "
        "kinh nghiệm có thể chẩn đoán tình trạng động cơ chỉ bằng cách lắng nghe. Tuy "
        "nhiên, khả năng này đòi hỏi nhiều năm kinh nghiệm và không thể tự động hóa hay "
        "mở rộng quy mô với các phương pháp truyền thống.")

    body(doc,
        "Các hệ thống lưu trữ âm thanh truyền thống chỉ dựa vào siêu dữ liệu văn bản "
        "(tên file, mô tả, thời gian ghi âm, tên thiết bị) không thể nắm bắt được bản "
        "chất âm học thực sự của tiếng động cơ. Khi người dùng muốn tìm kiếm \"tiếng "
        "động cơ giống với file âm thanh này\", không có hệ thống truyền thống nào đáp "
        "ứng được yêu cầu đó. Khoảng trống này chính là lý do cốt lõi để xây dựng hệ "
        "thống tìm kiếm dựa trên nội dung âm thanh (Content-Based Audio Retrieval).")

    body(doc,
        "Đề tài này xây dựng một hệ cơ sở dữ liệu đa phương tiện hoàn chỉnh, có khả "
        "năng trích xuất đặc trưng âm học từ tiếng động cơ ô tô, lưu trữ vào MySQL, và "
        "thực hiện tìm kiếm nội dung với giao diện web trực quan. Hệ thống không chỉ "
        "đáp ứng các yêu cầu kỹ thuật của môn học mà còn có tiềm năng ứng dụng thực tế "
        "trong lĩnh vực giám sát và bảo trì động cơ.")

    # ── 1.2 ──────────────────────────────────────────────────────────────────
    heading2(doc, "1.2. Mục tiêu đề tài")

    body2(doc,
        "Đề tài đặt ra các mục tiêu cụ thể sau:")

    bullet(doc,
        "Xây dựng bộ dữ liệu âm thanh động cơ ô tô bao gồm nhiều hãng xe, nhiều model "
        "và nhiều mức vòng tua (RPM) khác nhau, đảm bảo tính đa dạng và đại diện.")
    bullet(doc,
        "Nghiên cứu và lựa chọn bộ đặc trưng âm học phù hợp, có khả năng phân biệt "
        "và mô tả đặc tính của tiếng động cơ một cách toàn diện.")
    bullet(doc,
        "Thiết kế và triển khai cơ sở dữ liệu MySQL để quản lý siêu dữ liệu và "
        "vector đặc trưng âm học của toàn bộ bộ dữ liệu.")
    bullet(doc,
        "Cài đặt thuật toán tìm kiếm tiếng động cơ tương đồng dựa trên độ đo "
        "Cosine Similarity, trả về top-5 kết quả có xếp hạng.")
    bullet(doc,
        "Xây dựng giao diện web đầy đủ với các tính năng: duyệt dữ liệu, tìm kiếm "
        "âm thanh, trực quan hóa đặc trưng và so sánh đa file.")
    bullet(doc,
        "Kiểm thử, đánh giá hệ thống và báo cáo toàn diện kết quả đạt được.")

    # ── 1.3 ──────────────────────────────────────────────────────────────────
    heading2(doc, "1.3. Phạm vi và giới hạn")

    body(doc,
        "Đề tài tập trung vào âm thanh động cơ đốt trong (xăng và diesel) của xe ô tô "
        "con ở trạng thái vận hành ổn định (không tăng tốc đột ngột, không phanh). "
        "Các giới hạn cụ thể:")

    bullet(doc,
        "Loại âm thanh: Chỉ xử lý file định dạng WAV (PCM không nén). Các định dạng "
        "nén như MP3, AAC cần chuyển đổi trước.")
    bullet(doc,
        "Bộ dữ liệu: 152 file từ 16 hãng xe châu Âu và Nhật Bản, ở 3 mức RPM. "
        "Chưa bao gồm xe tải, xe máy, động cơ điện.")
    bullet(doc,
        "Thuật toán tìm kiếm: Sử dụng tìm kiếm tuyến tính O(n) với Cosine Similarity. "
        "Phù hợp với dataset nhỏ dưới 1000 file.")
    bullet(doc,
        "Đặc trưng: 4 đặc trưng miền thời gian và tần số (chưa dùng MFCC, Chroma).")
    bullet(doc,
        "Triển khai: Hệ thống chạy local trên máy tính cá nhân, chưa deploy cloud.")

    # ── 1.4 ──────────────────────────────────────────────────────────────────
    heading2(doc, "1.4. Các yêu cầu theo đề bài")

    body2(doc,
        "Đề bài môn Cơ sở dữ liệu đa phương tiện yêu cầu thực hiện 5 nhiệm vụ chính:")

    numbered(doc,
        "Xây dựng/sưu tầm bộ dữ liệu gồm ít nhất 500 file âm thanh về tiếng kêu của "
        "các động cơ khác nhau. Các file có cùng độ dài, chỉ gồm tiếng của một loại "
        "động cơ trong mỗi file.")
    numbered(doc,
        "Xây dựng bộ thuộc tính để so sánh tiếng động cơ giữa các file âm thanh, "
        "bao gồm các đặc trưng thể hiện sự tương đồng và đặc trưng thể hiện sự khác "
        "nhau. Trình bày lý do lựa chọn và ý nghĩa thông tin của từng thuộc tính.")
    numbered(doc,
        "Xây dựng hệ CSDL để quản lý các siêu dữ liệu đã chọn, trình bày cơ chế "
        "tìm kiếm tiếng động cơ tương đồng từ bộ siêu dữ liệu nói trên.")
    numbered(doc,
        "Xây dựng hệ thống tìm kiếm tiếng động cơ với đầu vào là một file âm thanh "
        "mới, đầu ra là 5 file giống nhất xếp thứ tự giảm dần về độ tương đồng. "
        "Bao gồm: (a) sơ đồ khối hệ thống và quy trình thực hiện; (b) các kết quả "
        "trung gian của quá trình tìm kiếm.")
    numbered(doc,
        "Demo hệ thống và đánh giá kết quả đã đạt được.")

    add_table(doc,
        ["Yêu cầu", "Trạng thái", "Ghi chú"],
        [
            ["Bộ dữ liệu ≥ 500 file",               "Đạt một phần", "152/500 file, cùng độ dài 10s"],
            ["Bộ thuộc tính có ý nghĩa",             "Đạt đầy đủ",   "4 đặc trưng với lý do rõ ràng"],
            ["Hệ CSDL quản lý siêu dữ liệu",        "Đạt đầy đủ",   "MySQL 8.0, schema chuẩn"],
            ["Cơ chế tìm kiếm tương đồng",          "Đạt đầy đủ",   "Cosine Similarity + KNN"],
            ["Đầu vào file, đầu ra top-5",           "Đạt đầy đủ",   "Upload .wav → 5 kết quả"],
            ["Sơ đồ khối + quy trình",               "Đạt đầy đủ",   "Trang About + tài liệu"],
            ["Kết quả trung gian",                   "Đạt đầy đủ",   "152 điểm similarity, waveform"],
            ["Demo + đánh giá",                      "Đạt đầy đủ",   "Web app, kết quả kiểm thử"],
        ],
        col_widths=[6, 3.5, 6.5]
    )

    # ── 1.5 ──────────────────────────────────────────────────────────────────
    heading2(doc, "1.5. Tổng quan tài liệu tham khảo")

    body(doc,
        "Hướng tiếp cận Content-Based Audio Retrieval (CBAR) đã được nghiên cứu rộng rãi "
        "từ những năm 1990. Các công trình nền tảng bao gồm hệ thống Query By Humming "
        "(Ghias et al., 1995) và hệ thống nhận dạng âm nhạc Shazam (Wang, 2003). Đối với "
        "âm thanh máy móc, tác giả Guo và Bhanu (2000) đã chứng minh hiệu quả của Spectral "
        "Centroid và RMSE trong phân loại tiếng máy công nghiệp.")

    body(doc,
        "Thư viện librosa (McFee et al., 2015) là công cụ chuẩn trong cộng đồng nghiên "
        "cứu âm thanh Python, cung cấp các hàm trích xuất đặc trưng đã được kiểm chứng "
        "khoa học. Đề tài sử dụng librosa v0.9.2 cho tất cả các phép tính đặc trưng.")

    body(doc,
        "Bộ dữ liệu IDMT-ISA-Electric-Engine (Plinge et al., 2014) và Engine Sound Dataset "
        "từ Freesound.org là các nguồn tham khảo cho việc xây dựng bộ dữ liệu. "
        "Cách tổ chức Brand/Model/RPM trong đề tài này được lấy cảm hứng từ cách phân loại "
        "của bộ dữ liệu IDMT.")

    doc.add_page_break()
