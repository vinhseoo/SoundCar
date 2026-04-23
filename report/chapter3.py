"""
chapter3.py  —  Chương 3: Bộ thuộc tính đặc trưng âm thanh
"""
from report_helpers import (heading1, heading2, heading3,
                             body, body2, bullet, numbered,
                             add_table, para, spacer, code_block, caption)

def write_chapter3(doc):
    heading1(doc, "CHƯƠNG 3. BỘ THUỘC TÍNH ĐẶC TRƯNG ÂM THANH")

    # ── 3.1 ──────────────────────────────────────────────────────────────────
    heading2(doc, "3.1. Cơ sở lý thuyết xử lý tín hiệu số")

    body(doc,
        "Âm thanh là tín hiệu analog liên tục theo thời gian. Để máy tính xử lý được, "
        "âm thanh được số hóa qua quá trình lấy mẫu (sampling) với tần số fs = 22,050 Hz, "
        "nghĩa là mỗi giây có 22,050 giá trị biên độ được ghi lại. File âm thanh 10 giây "
        "do đó chứa 220,500 mẫu số liệu.")

    body(doc,
        "Để phân tích đặc trưng theo thời gian, tín hiệu được chia thành các cửa sổ "
        "(frame) ngắn, mỗi frame có kích thước 512 mẫu (~23ms). Các frame liên tiếp "
        "nhau với bước nhảy (hop_length) = 512 mẫu (không chồng lấp — non-overlapping). "
        "Kết quả là mỗi file 10 giây được phân tích thành ~431 frame.")

    body(doc,
        "Với mỗi frame, các đặc trưng âm học được tính toán độc lập, tạo ra chuỗi "
        "thời gian (timeseries) của từng đặc trưng. Để có một vector đặc trưng đại diện "
        "cho toàn bộ file, ta tính giá trị trung bình (mean) trên tất cả frame. "
        "Kết quả là mỗi file được biểu diễn bởi một vector 4 chiều.")

    add_table(doc,
        ["Thông số", "Giá trị", "Ý nghĩa"],
        [
            ["Tần số lấy mẫu (fs)",   "22,050 Hz",  "Số mẫu ghi lại mỗi giây"],
            ["Độ dài file",           "10 giây",    "220,500 mẫu mỗi file"],
            ["Frame size (n_fft)",    "2048 mẫu",   "Cửa sổ FFT cho phân tích tần số"],
            ["Hop length",            "512 mẫu",    "Bước nhảy giữa các frame (~23ms)"],
            ["Số frame mỗi file",     "~431 frame", "220500 / 512 ≈ 431"],
            ["Kích thước vector",     "4 chiều",    "[ZCR, RMSE, Centroid, Bandwidth]"],
        ],
        col_widths=[5, 3, 8]
    )
    caption(doc, "Bảng 3.1. Các thông số kỹ thuật xử lý tín hiệu")

    # ── 3.2 ──────────────────────────────────────────────────────────────────
    heading2(doc, "3.2. Nguyên tắc lựa chọn đặc trưng")

    body(doc,
        "Việc lựa chọn đặc trưng phù hợp là bước quyết định đến chất lượng tìm kiếm. "
        "Bộ đặc trưng lý tưởng cần đáp ứng hai tiêu chí đối lập:")

    bullet(doc,
        "Tính phân biệt (discriminative power): Đặc trưng phải tạo ra khoảng cách "
        "đủ lớn giữa các file âm thanh từ các loại động cơ khác nhau (hãng, model, RPM). "
        "Nếu mọi file đều cho ra giá trị đặc trưng gần nhau, thuật toán không thể phân biệt.")
    bullet(doc,
        "Tính ổn định (robustness): Đặc trưng phải nhất quán giữa các lần ghi âm "
        "của cùng một động cơ trong cùng điều kiện. Nếu đặc trưng thay đổi quá nhiều "
        "theo nhiễu ghi âm, kết quả tìm kiếm sẽ không đáng tin cậy.")

    body(doc,
        "Bổ sung thêm hai tiêu chí thực tiễn:")
    bullet(doc,
        "Tính hiệu quả tính toán: Đặc trưng phải tính được nhanh chóng (< 1 giây mỗi file) "
        "để hệ thống phản hồi kịp thời khi người dùng tìm kiếm.")
    bullet(doc,
        "Tính bổ sung (complementarity): Các đặc trưng trong bộ nên cung cấp thông tin "
        "không trùng lặp nhau, mỗi đặc trưng bắt được một khía cạnh khác nhau của âm thanh.")

    body(doc,
        "Dựa trên các tiêu chí trên, bốn đặc trưng được chọn bao phủ cả hai miền: "
        "miền thời gian (ZCR — tần suất dao động, RMSE — năng lượng) và miền tần số "
        "(Spectral Centroid — phân bố tần số, Spectral Bandwidth — độ rộng phổ). "
        "Sự kết hợp này đảm bảo mô tả toàn diện đặc tính âm học của tiếng động cơ.")

    # ── 3.3 ──────────────────────────────────────────────────────────────────
    heading2(doc, "3.3. Đặc trưng 1: Zero-Crossing Rate (ZCR) — Tần suất đổi dấu tín hiệu")

    heading3(doc, "Định nghĩa và công thức toán học")
    body(doc,
        "Zero-Crossing Rate (ZCR) đo số lần tín hiệu âm thanh đổi dấu — tức là đi qua "
        "giá trị 0 — trong một frame thời gian. Đây là một trong những đặc trưng đơn giản "
        "nhất của tín hiệu, tính toán thuần túy trong miền thời gian:")

    code_block(doc,
        "             N-1\n"
        "ZCR(frame) = Σ  |sgn[x(n)] - sgn[x(n-1)]| / (2N)\n"
        "             n=1\n\n"
        "Trong đó:\n"
        "  x(n)    : giá trị mẫu âm thanh tại vị trí n trong frame\n"
        "  sgn(x)  : hàm dấu — trả về +1 nếu x > 0, -1 nếu x < 0, 0 nếu x = 0\n"
        "  N       : số mẫu trong một frame (= 512 mẫu)\n"
        "  ZCR ∈ [0, 1] — tỷ lệ số lần đổi dấu / số mẫu"
    )

    heading3(doc, "Ý nghĩa vật lý và âm học")
    body(doc,
        "ZCR phản ánh tần số dao động chủ đạo và mức độ tạp âm (noisiness) của tín hiệu. "
        "Cụ thể:")
    bullet(doc,
        "ZCR cao: Tín hiệu dao động nhanh, có nhiều thành phần tần số cao (treble). "
        "Điều này xảy ra khi động cơ chạy ở vòng tua lớn (2000+ RPM), có tiếng rít "
        "cơ học, hoặc tiếng van xupap hoạt động mạnh.")
    bullet(doc,
        "ZCR thấp: Tín hiệu dao động chậm, chủ yếu là tần số thấp (bass). Điển hình "
        "ở động cơ diesel lớn chạy không tải, hoặc xe chạy ở số thấp (1000 RPM).")
    bullet(doc,
        "ZCR trung bình: Đặc trưng của phần lớn xe con ở tốc độ bình thường, âm "
        "thanh có sự pha trộn cân bằng giữa tần số thấp và trung bình.")

    heading3(doc, "Lý do lựa chọn cho đề tài này")
    body(doc,
        "ZCR là đặc trưng đơn giản nhưng rất hiệu quả để phân biệt chế độ RPM. Trong "
        "thực nghiệm với bộ dữ liệu 152 file, ZCR thay đổi rõ rệt giữa 1000 RPM và "
        "2000 RPM (chênh lệch trung bình ~15-30%), đồng thời khác nhau đáng kể giữa "
        "các loại động cơ (xăng vs diesel, xe nhỏ vs xe lớn).")

    code_block(doc,
        "# Trích xuất ZCR bằng librosa\n"
        "zcr_frames = librosa.feature.zero_crossing_rate(y, hop_length=512)[0]\n"
        "zcr_mean   = float(np.mean(zcr_frames))   # scalar đại diện file")

    # ── 3.4 ──────────────────────────────────────────────────────────────────
    heading2(doc, "3.4. Đặc trưng 2: Root Mean Square Energy (RMSE) — Năng lượng âm trung bình")

    heading3(doc, "Định nghĩa và công thức toán học")
    body(doc,
        "Root Mean Square Energy (RMSE) — hay còn gọi là RMS — đo mức năng lượng âm "
        "thanh trung bình trong mỗi frame. Nó tương đương với \"âm lượng\" vật lý của "
        "tín hiệu, đo trên thang đo tuyến tính (không phải decibel):")

    code_block(doc,
        "             _______________\n"
        "            /   N-1\n"
        "RMSE(frame)= \\  / Σ x(n)²  /  N\n"
        "              \\/  n=0\n\n"
        "Trong đó:\n"
        "  x(n) : giá trị biên độ mẫu thứ n (trong khoảng [-1.0, +1.0])\n"
        "  N    : số mẫu trong frame (= 512 mẫu)\n"
        "  RMSE ∈ [0, 1] với dữ liệu audio chuẩn hóa"
    )

    heading3(doc, "Ý nghĩa vật lý và âm học")
    body(doc, "RMSE trực tiếp đo mức hoạt động cơ học của động cơ:")
    bullet(doc,
        "RMSE cao: Động cơ hoạt động mạnh — tải nặng, tốc độ cao, hoặc động cơ lớn "
        "công suất cao (xe tải, SUV). Âm thanh to và mạnh mẽ.")
    bullet(doc,
        "RMSE thấp: Động cơ nhàn rỗi (idling), tải nhẹ, hoặc xe nhỏ công suất thấp "
        "(city car, xe mini). Âm thanh nhỏ và đều.")
    bullet(doc,
        "RMSE là đặc trưng nhạy cảm với khoảng cách micro khi ghi âm. Hai file ghi "
        "cùng xe nhưng khoảng cách micro khác nhau sẽ cho RMSE khác nhau. Đây là "
        "hạn chế cần lưu ý.")

    heading3(doc, "Lý do lựa chọn cho đề tài này")
    body(doc,
        "RMSE là chỉ số quan trọng nhất để đánh giá mức độ hoạt động của động cơ. "
        "Cùng một loại xe, RMSE tăng rõ rệt từ 1000 → 1500 → 2000 RPM. Cùng RPM, "
        "RMSE phân biệt được xe nhỏ (Daewoo Matiz) với xe lớn (BMW 520i). Kết hợp "
        "với ZCR, hai đặc trưng này đã có thể phân loại khá tốt chế độ vận hành.")

    code_block(doc,
        "# Trích xuất RMSE bằng librosa\n"
        "rms_frames = librosa.feature.rms(y=y, hop_length=512)[0]\n"
        "rmse_mean  = float(np.mean(rms_frames))   # scalar đại diện file")

    # ── 3.5 ──────────────────────────────────────────────────────────────────
    heading2(doc, "3.5. Đặc trưng 3: Spectral Centroid (SC) — Trọng tâm phổ tần số")

    heading3(doc, "Định nghĩa và công thức toán học")
    body(doc,
        "Spectral Centroid xác định tần số trung tâm — tức \"trọng tâm\" — nơi phần lớn "
        "năng lượng phổ tần số tập trung. Tính toán qua phép biến đổi Fourier (FFT):")

    code_block(doc,
        "              K-1\n"
        "              Σ  f(k) × |X(k)|\n"
        "              k=0\n"
        "Centroid = ──────────────────────  (đơn vị: Hz)\n"
        "              K-1\n"
        "              Σ  |X(k)|\n"
        "              k=0\n\n"
        "Trong đó:\n"
        "  k    : chỉ số bin tần số (0 đến K-1, với K = n_fft/2 + 1 = 1025)\n"
        "  f(k) : tần số tương ứng bin k = k × fs / n_fft  (Hz)\n"
        "  X(k) : biên độ phổ tại bin k — kết quả FFT của frame\n"
        "  Centroid ∈ [0, fs/2] = [0, 11025] Hz với bộ dữ liệu này"
    )

    heading3(doc, "Ý nghĩa vật lý và âm học")
    body(doc,
        "Spectral Centroid mô tả \"màu sắc\" hay \"âm sắc\" (timbre) của âm thanh. "
        "Người ta thường so sánh nó với \"độ sáng\" của âm thanh:")
    bullet(doc,
        "Centroid cao (> 3000 Hz): Âm thanh \"sáng\", thiên về tần số cao. Điển hình "
        "ở động cơ xăng vòng tua cao (2000+ RPM), xe thể thao, hoặc động cơ có tiếng "
        "van và kim phun nhiên liệu rõ nét.")
    bullet(doc,
        "Centroid thấp (< 1500 Hz): Âm thanh \"trầm\", thiên về tần số thấp (bass). "
        "Điển hình ở động cơ diesel lớn, xe tải, hoặc động cơ đang chạy không tải.")
    bullet(doc,
        "Centroid là đặc trưng độc lập với âm lượng — hai file có thể có cùng RMSE "
        "(cùng âm lượng) nhưng Centroid hoàn toàn khác nhau (một \"sáng\", một \"trầm\").")

    heading3(doc, "Lý do lựa chọn cho đề tài này")
    body(doc,
        "Spectral Centroid là đặc trưng quan trọng nhất để phân biệt loại động cơ. "
        "Động cơ xăng và diesel có Centroid khác nhau rõ rệt (diesel thường thấp hơn). "
        "Cùng hãng, các model khác nhau (nhỏ vs lớn) cũng cho Centroid khác biệt. "
        "Đây là thông tin mà ZCR và RMSE không thể cung cấp.")

    code_block(doc,
        "# Trích xuất Spectral Centroid bằng librosa\n"
        "centroid_frames = librosa.feature.spectral_centroid(y=y, sr=sr,\n"
        "                      n_fft=2048, hop_length=512)[0]\n"
        "centroid_mean   = float(np.mean(centroid_frames))  # đơn vị Hz")

    # ── 3.6 ──────────────────────────────────────────────────────────────────
    heading2(doc, "3.6. Đặc trưng 4: Spectral Bandwidth (SBW) — Độ rộng dải tần số")

    heading3(doc, "Định nghĩa và công thức toán học")
    body(doc,
        "Spectral Bandwidth đo mức độ \"lan rộng\" của năng lượng phổ xung quanh "
        "trọng tâm C. Đây là độ lệch chuẩn của phân phối tần số, tương tự khái niệm "
        "độ lệch chuẩn trong thống kê:")

    code_block(doc,
        "              K-1\n"
        "              Σ  (f(k) - C)² × |X(k)|\n"
        "              k=0\n"
        "Bandwidth = √ ─────────────────────────────  (đơn vị: Hz)\n"
        "                    K-1\n"
        "                    Σ  |X(k)|\n"
        "                    k=0\n\n"
        "Trong đó:\n"
        "  C    : Spectral Centroid của frame hiện tại (Hz)\n"
        "  f(k) : tần số bin k (Hz)\n"
        "  X(k) : biên độ phổ tại bin k\n"
        "  Bandwidth ∈ [0, fs/2] Hz — thường dao động 1000-5000 Hz"
    )

    heading3(doc, "Ý nghĩa vật lý và âm học")
    body(doc,
        "Spectral Bandwidth mô tả sự phức tạp của phổ tần số — bộ lọc này có phổ hẹp "
        "(chỉ vài tần số mạnh) hay rộng (nhiều tần số cùng xuất hiện):")
    bullet(doc,
        "Bandwidth rộng (> 3000 Hz): Âm thanh phức tạp, nhiều thành phần tần số cùng "
        "xuất hiện. Có thể là dấu hiệu hư hỏng (tiếng rung, tiếng cọ xát cơ học) hoặc "
        "động cơ đang ở chế độ không ổn định.")
    bullet(doc,
        "Bandwidth hẹp (< 1500 Hz): Âm thanh đơn sắc, tập trung tại ít tần số. "
        "Điển hình của động cơ hoạt động ổn định, đồng đều, không có tiếng ồn cơ học.")
    bullet(doc,
        "Kết hợp Centroid + Bandwidth: Hai động cơ có thể có cùng Centroid nhưng khác "
        "Bandwidth — một ổn định (hẹp), một có vấn đề cơ học (rộng). Đây là thông "
        "tin không thể có từ Centroid đơn lẻ.")

    heading3(doc, "Lý do lựa chọn cho đề tài này")
    body(doc,
        "Spectral Bandwidth bổ sung thông tin quan trọng mà ba đặc trưng kia không cung "
        "cấp được: thông tin về mức độ \"phức tạp\" và tính \"ổn định\" của âm thanh. "
        "Trong lĩnh vực chẩn đoán lỗi động cơ, Bandwidth bất thường tăng cao là dấu "
        "hiệu cảnh báo quan trọng. Ngoài ra, Bandwidth giúp phân biệt xe nhỏ (phổ hẹp) "
        "với xe lớn nhiều xi-lanh (phổ rộng hơn do hài âm phức tạp hơn).")

    code_block(doc,
        "# Trích xuất Spectral Bandwidth bằng librosa\n"
        "bandwidth_frames = librosa.feature.spectral_bandwidth(y=y, sr=sr,\n"
        "                       n_fft=2048, hop_length=512)[0]\n"
        "bandwidth_mean   = float(np.mean(bandwidth_frames))  # đơn vị Hz")

    # ── 3.7 ──────────────────────────────────────────────────────────────────
    heading2(doc, "3.7. So sánh tổng hợp 4 đặc trưng")

    add_table(doc,
        ["Đặc trưng", "Miền phân tích", "Đo lường", "Giá trị điển hình", "Ưu điểm chính"],
        [
            ["ZCR",
             "Thời gian",
             "Tần suất đổi dấu / giây",
             "0.02 – 0.12",
             "Phân biệt chế độ RPM, tiếng nhiễu"],
            ["RMSE",
             "Thời gian",
             "Năng lượng trung bình",
             "0.001 – 0.08",
             "Phân biệt công suất, mức tải động cơ"],
            ["Spectral Centroid",
             "Tần số",
             "Tần số trọng tâm (Hz)",
             "800 – 4000 Hz",
             "Phân biệt loại động cơ, âm sắc"],
            ["Spectral Bandwidth",
             "Tần số",
             "Độ rộng phổ (Hz)",
             "1000 – 5000 Hz",
             "Phân biệt độ phức tạp, tiếng ồn cơ"],
        ],
        col_widths=[3.5, 2.5, 3.5, 3, 3.5]
    )
    caption(doc, "Bảng 3.2. So sánh 4 đặc trưng âm học được sử dụng")

    body(doc,
        "Bốn đặc trưng cung cấp thông tin bổ sung lẫn nhau: ZCR và RMSE phản ánh "
        "đặc tính thời gian (tần số dao động và năng lượng), trong khi Centroid và "
        "Bandwidth phản ánh đặc tính tần số (phân bố và độ rộng phổ). Tính bổ sung "
        "này đảm bảo không có thông tin quan trọng nào bị bỏ qua khi biểu diễn âm "
        "thanh bằng vector 4 chiều.")

    # ── 3.8 ──────────────────────────────────────────────────────────────────
    heading2(doc, "3.8. Quy trình trích xuất và chuẩn hóa đặc trưng")

    heading3(doc, "Quy trình trích xuất")
    numbered(doc, "Tải file âm thanh đã tiền xử lý (10 giây, 22050 Hz, mono).")
    numbered(doc, "Chia thành ~431 frame với hop_length = 512 mẫu.")
    numbered(doc,
        "Tính 4 đặc trưng cho từng frame — tổng cộng 4 × 431 = 1724 giá trị.")
    numbered(doc,
        "Tính giá trị trung bình trên tất cả frame → vector đặc trưng 4 chiều: "
        "[zcr_mean, rmse_mean, centroid_mean, bandwidth_mean].")
    numbered(doc, "Lưu vector gốc vào MySQL (cột zcr, rmse, centroid, bandwidth).")

    heading3(doc, "Chuẩn hóa Min-Max")
    body(doc,
        "Sau khi toàn bộ 152 file đã được trích xuất, hệ thống thực hiện chuẩn hóa "
        "Min-Max toàn cục để đưa tất cả đặc trưng về cùng thang đo [0, 1]. Điều này "
        "cần thiết vì các đặc trưng có đơn vị và phạm vi giá trị rất khác nhau: "
        "ZCR dao động 0.02-0.12, trong khi Centroid dao động 800-4000 Hz.")

    code_block(doc,
        "# Công thức Min-Max normalization\n"
        "x' = (x - x_min) / (x_max - x_min)\n\n"
        "Ví dụ:\n"
        "  centroid_min = 800 Hz,  centroid_max = 4000 Hz\n"
        "  centroid gốc = 2400 Hz\n"
        "  centroid_norm = (2400 - 800) / (4000 - 800) = 1600/3200 = 0.500\n\n"
        "Kết quả: x'_min = 0.0, x'_max = 1.0 cho mỗi đặc trưng"
    )

    body(doc,
        "Sau chuẩn hóa, 4 cột mới (zcr_norm, rmse_norm, centroid_norm, bandwidth_norm) "
        "được cập nhật vào MySQL. Khi có file query mới, vector của nó được chuẩn hóa "
        "theo đúng min/max của CSDL hiện tại (không dùng min/max của chính file query) "
        "để đảm bảo so sánh trên cùng một hệ quy chiếu.")

    add_table(doc,
        ["Bước", "Thao tác", "Input", "Output"],
        [
            ["1", "Load audio",           "File .wav trên disk",          "Mảng numpy float32"],
            ["2", "Tiền xử lý",           "Mảng numpy bất kỳ độ dài",    "Mảng 220500 mẫu"],
            ["3", "Trích xuất frame",      "Mảng 220500 mẫu",             "~431 frame"],
            ["4", "Tính 4 đặc trưng",      "431 frame",                   "4 × 431 giá trị"],
            ["5", "Tính mean",             "4 × 431 giá trị",             "Vector [4] gốc"],
            ["6", "Lưu DB (giá trị gốc)", "Vector [4]",                   "4 cột MySQL"],
            ["7", "Chuẩn hóa Min-Max",    "152 × [4] trong DB",          "152 × [4] norm"],
            ["8", "Lưu DB (norm)",        "152 × [4] norm",               "4 cột _norm MySQL"],
        ],
        col_widths=[1.2, 4, 4.5, 6.3]
    )
    caption(doc, "Bảng 3.3. Quy trình trích xuất và chuẩn hóa đặc trưng")

    doc.add_page_break()
