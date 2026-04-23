"""
chapter6.py  —  Chương 6: Xây dựng hệ thống
"""
from report_helpers import (heading1, heading2, heading3,
                             body, body2, bullet, numbered,
                             add_table, para, spacer, code_block, caption)

def write_chapter6(doc):
    heading1(doc, "CHƯƠNG 6. XÂY DỰNG HỆ THỐNG")

    # ── 6.1 ──────────────────────────────────────────────────────────────────
    heading2(doc, "6.1. Kiến trúc kỹ thuật tổng thể")

    add_table(doc,
        ["Lớp hệ thống", "Công nghệ & Version", "Vai trò trong hệ thống"],
        [
            ["Backend API",        "Python 3.11 + FastAPI 0.109",    "REST API, điều phối xử lý"],
            ["Xử lý âm thanh",     "librosa 0.9.2 + numpy + scipy",  "Load, resample, frame, FFT"],
            ["Cơ sở dữ liệu",      "MySQL 8.0 + mysql-connector-python 9.6", "Lưu trữ và truy vấn"],
            ["Bảo mật cấu hình",   "python-dotenv 1.0",              "Đọc .env, bảo vệ credentials"],
            ["Upload file",        "python-multipart",               "Nhận file upload HTTP"],
            ["Async file",         "aiofiles",                       "Đọc/ghi file bất đồng bộ"],
            ["Frontend SPA",       "React 18 + TypeScript 5",        "Giao diện người dùng"],
            ["Build tool",         "Vite 5.4 + @vitejs/plugin-react","Bundling, HMR dev server"],
            ["Styling",            "Tailwind CSS v4",                "Utility-first CSS"],
            ["Charts",             "Recharts 2.x",                   "Radar, Scatter, Bar, Line"],
            ["HTTP client",        "Fetch API",                      "Gọi REST API backend"],
        ],
        col_widths=[4, 5, 7]
    )
    caption(doc, "Bảng 6.1. Công nghệ sử dụng trong hệ thống")

    # ── 6.2 ──────────────────────────────────────────────────────────────────
    heading2(doc, "6.2. Backend — Python + FastAPI")

    heading3(doc, "Cấu trúc thư mục backend")
    code_block(doc,
        "backend/\n"
        "├── main.py              ← FastAPI app, tất cả API endpoints\n"
        "├── audio_utils.py       ← Tiền xử lý: load, trim/pad về 10s\n"
        "├── feature_extractor.py ← Trích xuất ZCR, RMSE, Centroid, Bandwidth\n"
        "├── database.py          ← MySQL schema, kết nối, CRUD operations\n"
        "├── search.py            ← Cosine similarity, KNN top-k\n"
        "├── requirements.txt     ← Danh sách packages cần cài\n"
        "├── .env                 ← MySQL credentials (KHÔNG commit git)\n"
        "└── .env.example         ← Template cho .env")

    heading3(doc, "FastAPI App — main.py")
    body(doc,
        "main.py là điểm vào của backend. File này khởi tạo FastAPI app, cấu hình "
        "CORS (Cross-Origin Resource Sharing) để frontend React ở port 5173 được phép "
        "gọi API backend ở port 8089, và định nghĩa tất cả API endpoints:")

    code_block(doc,
        "# Khởi tạo FastAPI và cấu hình CORS\n"
        "app = FastAPI(title='Engine Sound DB API')\n"
        "app.add_middleware(\n"
        "    CORSMiddleware,\n"
        "    allow_origins=['http://localhost:5173',\n"
        "                   'http://localhost:4173'],   # vite dev + preview\n"
        "    allow_methods=['*'],\n"
        "    allow_headers=['*'],\n"
        ")")

    body(doc,
        "Quá trình khởi tạo DB (extract features 152 file) chạy dưới dạng "
        "background task để không block HTTP response. Sau khi POST /api/init-db, "
        "server trả về ngay 'Processing started' trong khi tác vụ nền tiếp tục "
        "chạy. Frontend polling GET /api/init-status mỗi 2 giây để cập nhật "
        "tiến trình cho người dùng:")

    code_block(doc,
        "@app.post('/api/init-db')\n"
        "async def init_db(background_tasks: BackgroundTasks):\n"
        "    global _init_status\n"
        "    if _init_status.get('running'):\n"
        "        return {'message': 'Already running'}\n"
        "    background_tasks.add_task(_run_init_db)\n"
        "    return {'message': 'Processing started'}\n\n"
        "# Background task: extract và lưu 152 file\n"
        "async def _run_init_db():\n"
        "    _init_status['running'] = True\n"
        "    for wav_file in sorted(glob('data/audio/**/*.wav')):\n"
        "        # parse brand/model/rpm từ path\n"
        "        parts = Path(wav_file).parts\n"
        "        brand, model, rpm = parts[-4], parts[-3], int(parts[-2])\n"
        "        features = extract_features(wav_file)\n"
        "        insert_record({...features, 'brand': brand, ...})\n"
        "    normalize_all_features()  # chuẩn hóa Min-Max\n"
        "    _init_status['running'] = False")

    heading3(doc, "Danh sách đầy đủ API Endpoints")
    add_table(doc,
        ["Method", "Endpoint", "Request", "Response", "Mô tả"],
        [
            ["POST", "/api/init-db",
             "—", "{ message }",
             "Khởi tạo DB: extract features 152 file (background)"],
            ["GET",  "/api/init-status",
             "—", "{ initialized, total_files, running }",
             "Kiểm tra trạng thái khởi tạo DB"],
            ["GET",  "/api/stats",
             "—", "{ total, brands, models, rpm_dist }",
             "Thống kê tổng quan CSDL"],
            ["GET",  "/api/files",
             "?brand&model&rpm", "[ AudioFile ]",
             "Danh sách file, lọc tùy chọn"],
            ["GET",  "/api/files/{id}",
             "—", "AudioFile + features",
             "Chi tiết 1 file với 4 đặc trưng"],
            ["GET",  "/api/files/{id}/features",
             "—", "{ summary, timeseries, waveform }",
             "Đặc trưng chi tiết theo frame"],
            ["GET",  "/api/audio/{id}",
             "—", "audio/wav stream",
             "Stream file WAV để phát trực tiếp"],
            ["GET",  "/api/brands",
             "—", "[ string ]",
             "Danh sách hãng xe"],
            ["GET",  "/api/brands/{brand}/models",
             "—", "[ string ]",
             "Danh sách model của một hãng"],
            ["POST", "/api/search",
             "multipart file", "{ results, intermediate_steps, query_features }",
             "Upload WAV → Top-5 tương đồng"],
        ],
        col_widths=[1.5, 4.5, 3, 3, 4]
    )
    caption(doc, "Bảng 6.2. Tất cả API endpoints của backend")

    # ── 6.3 ──────────────────────────────────────────────────────────────────
    heading2(doc, "6.3. Xử lý âm thanh và trích xuất đặc trưng")

    heading3(doc, "Module audio_utils.py")
    body(doc,
        "Chức năng: chuẩn hóa mọi file âm thanh đầu vào về định dạng chuẩn trước "
        "khi trích xuất đặc trưng. Hàm load_and_normalize() là interface duy nhất "
        "của module này:")
    bullet(doc, "Đầu vào: đường dẫn file âm thanh bất kỳ (WAV, MP3, OGG, FLAC,...).")
    bullet(doc, "Đầu ra: mảng numpy (220500,) float32, sample rate 22050 Hz.")
    bullet(doc, "Xử lý: resample, mono downmix, trim/zero-pad về đúng 10 giây.")

    heading3(doc, "Module feature_extractor.py")
    body(doc,
        "Cung cấp hai hàm extract: extract_features() cho trường hợp init DB "
        "(chỉ cần mean), và extract_features_detailed() cho trường hợp search "
        "(cần thêm timeseries và waveform để hiển thị giao diện):")

    code_block(doc,
        "def extract_features(file_path):\n"
        "    y, sr = load_and_normalize(file_path)\n"
        "    zcr  = librosa.feature.zero_crossing_rate(y, hop_length=512)[0]\n"
        "    rms  = librosa.feature.rms(y=y, hop_length=512)[0]\n"
        "    cent = librosa.feature.spectral_centroid(y=y, sr=sr,\n"
        "               n_fft=2048, hop_length=512)[0]\n"
        "    bw   = librosa.feature.spectral_bandwidth(y=y, sr=sr,\n"
        "               n_fft=2048, hop_length=512)[0]\n"
        "    return {\n"
        "        'zcr':       float(np.mean(zcr)),\n"
        "        'rmse':      float(np.mean(rms)),\n"
        "        'centroid':  float(np.mean(cent)),\n"
        "        'bandwidth': float(np.mean(bw)),\n"
        "    }\n\n"
        "def extract_features_detailed(file_path):\n"
        "    summary = extract_features(file_path)\n"
        "    y, sr   = load_and_normalize(file_path)\n"
        "    # Timeseries (cho biểu đồ đường)\n"
        "    zcr_ts  = librosa.feature.zero_crossing_rate(y, hop_length=512)[0].tolist()\n"
        "    rms_ts  = librosa.feature.rms(y=y, hop_length=512)[0].tolist()\n"
        "    cent_ts = librosa.feature.spectral_centroid(y=y, sr=sr,\n"
        "                  n_fft=2048, hop_length=512)[0].tolist()\n"
        "    bw_ts   = librosa.feature.spectral_bandwidth(y=y, sr=sr,\n"
        "                  n_fft=2048, hop_length=512)[0].tolist()\n"
        "    # Waveform downsampled 2000 điểm (cho biểu đồ sóng)\n"
        "    step     = len(y) // 2000\n"
        "    waveform = y[::step][:2000].tolist()\n"
        "    return { **summary,\n"
        "        'zcr_ts': zcr_ts, 'rms_ts': rms_ts,\n"
        "        'cent_ts': cent_ts, 'bw_ts': bw_ts,\n"
        "        'waveform': waveform }")

    # ── 6.4 ──────────────────────────────────────────────────────────────────
    heading2(doc, "6.4. Module tìm kiếm và chuẩn hóa — search.py")

    body(doc,
        "search.py là module trung tâm xử lý tìm kiếm, gồm 3 hàm chính:")
    bullet(doc, "minmax_normalize(values): Min-Max chuẩn hóa một list số.")
    bullet(doc, "normalize_query_vector(query_raw, db_records): Chuẩn hóa vector query theo phân phối DB.")
    bullet(doc, "search_similar(query_features, top_k=5): Tìm top-k tương đồng, trả về intermediate steps.")

    code_block(doc,
        "def search_similar(query_features, top_k=5):\n"
        "    # Lấy tất cả record từ MySQL\n"
        "    records = get_all_features()   # 152 records\n\n"
        "    # Chuẩn hóa query theo phân phối DB\n"
        "    q_norm = normalize_query_vector(query_features, records)\n"
        "    q_vec  = [q_norm['zcr_norm'], q_norm['rmse_norm'],\n"
        "              q_norm['centroid_norm'], q_norm['bandwidth_norm']]\n\n"
        "    # Tính similarity với từng record\n"
        "    all_results = []\n"
        "    for rec in records:\n"
        "        db_vec = [rec['zcr_norm'], rec['rmse_norm'],\n"
        "                  rec['centroid_norm'], rec['bandwidth_norm']]\n"
        "        sim = cosine_similarity(q_vec, db_vec)\n"
        "        all_results.append({\n"
        "            'id': rec['id'], 'brand': rec['brand'],\n"
        "            'model': rec['model'], 'rpm': rec['rpm'],\n"
        "            'similarity': round(sim * 100, 4),\n"
        "            'features': { 'zcr': rec['zcr'], 'rmse': rec['rmse'],\n"
        "                          'centroid': rec['centroid'], 'bandwidth': rec['bandwidth'] }\n"
        "        })\n\n"
        "    # Sắp xếp và lấy top-k\n"
        "    all_results.sort(key=lambda x: x['similarity'], reverse=True)\n"
        "    return {\n"
        "        'results': all_results[:top_k],\n"
        "        'intermediate_steps': all_results,   # tất cả 152\n"
        "        'query_vector': q_norm,\n"
        "    }")

    # ── 6.5 ──────────────────────────────────────────────────────────────────
    heading2(doc, "6.5. Frontend — React + TypeScript + Vite")

    heading3(doc, "Cấu trúc thư mục frontend")
    code_block(doc,
        "frontend/\n"
        "├── src/\n"
        "│   ├── api/\n"
        "│   │   └── client.ts      ← Tất cả API calls + TypeScript types\n"
        "│   ├── components/\n"
        "│   │   ├── Layout.tsx     ← Sidebar navigation chung\n"
        "│   │   ├── WaveformChart.tsx  ← Biểu đồ dạng sóng\n"
        "│   │   └── FeatureBar.tsx ← Thanh đặc trưng có màu\n"
        "│   ├── pages/\n"
        "│   │   ├── Dashboard.tsx  ← Tổng quan, init DB\n"
        "│   │   ├── Browse.tsx     ← Duyệt cây Brand/Model/RPM\n"
        "│   │   ├── Search.tsx     ← Upload + tìm kiếm\n"
        "│   │   ├── Visualize.tsx  ← Radar + Scatter so sánh\n"
        "│   │   └── About.tsx      ← Giải thích hệ thống\n"
        "│   ├── App.tsx            ← Router setup\n"
        "│   └── main.tsx           ← Entry point\n"
        "├── index.html\n"
        "├── vite.config.ts         ← Proxy /api → localhost:8089\n"
        "├── tailwind.config.js\n"
        "└── package.json")

    heading3(doc, "API Client — client.ts")
    body(doc,
        "client.ts định nghĩa tất cả TypeScript interfaces và hàm gọi API. Tách biệt "
        "lớp này giúp các trang React không phụ thuộc trực tiếp vào URL và format JSON:")

    code_block(doc,
        "// TypeScript interfaces\n"
        "export interface AudioFile {\n"
        "    id: number; filename: string;\n"
        "    brand: string; model: string; rpm: number;\n"
        "    zcr: number; rmse: number;\n"
        "    centroid: number; bandwidth: number;\n"
        "}\n"
        "export interface SearchResult {\n"
        "    id: number; brand: string; model: string;\n"
        "    rpm: number; similarity: number;\n"
        "    features: { zcr: number; rmse: number;\n"
        "                centroid: number; bandwidth: number; };\n"
        "}\n\n"
        "// Hàm tìm kiếm\n"
        "export async function apiSearch(file: File): Promise<SearchResponse> {\n"
        "    const form = new FormData();\n"
        "    form.append('file', file);\n"
        "    const res = await fetch('/api/search', { method: 'POST', body: form });\n"
        "    return res.json();\n"
        "}")

    # ── 6.6 ──────────────────────────────────────────────────────────────────
    heading2(doc, "6.6. Mô tả chi tiết từng trang giao diện")

    heading3(doc, "Trang Dashboard (/)")
    body(doc,
        "Trang tổng quan là trang đầu tiên người dùng thấy khi vào hệ thống. Bố cục:")
    bullet(doc, "4 thẻ thống kê (KPI cards): Tổng số file, Số hãng xe, Số model, Mức RPM.")
    bullet(doc,
        "Nút 'Khởi tạo Database' (màu vàng): gọi POST /api/init-db, hiển thị "
        "loading spinner và tiến trình. Sau khi xong, thẻ chuyển xanh 'Database đã sẵn sàng'.")
    bullet(doc,
        "Biểu đồ cột (BarChart): Phân phối số file theo mức RPM (1000/1500/2000).")
    bullet(doc,
        "Biểu đồ tròn (PieChart): Phân phối số file theo hãng xe (top 8 hãng, còn lại gộp).")
    bullet(doc,
        "Bảng danh sách hãng xe: Tên hãng, số model, số file, tỷ lệ phần trăm.")

    heading3(doc, "Trang Browse (/browse)")
    body(doc,
        "Trang duyệt dữ liệu theo cây phân cấp. Bố cục 2 cột:")
    bullet(doc,
        "Cột trái (cây dữ liệu): Accordion 3 cấp — Hãng → Model → RPM → Files. "
        "Nhấp vào một file để chọn và xem chi tiết.")
    bullet(doc,
        "Cột phải (chi tiết file): Hiển thị khi đã chọn file —\n"
        "  • Audio player HTML5 để phát file âm thanh.\n"
        "  • WaveformChart: biểu đồ dạng sóng 2000 điểm (Recharts AreaChart).\n"
        "  • FeatureBar: 4 thanh màu biểu diễn giá trị chuẩn hóa ZCR/RMSE/Centroid/Bandwidth.\n"
        "  • Biểu đồ đường (LineChart): biến thiên từng đặc trưng theo 431 frame.")
    bullet(doc,
        "Bộ lọc: Dropdown chọn hãng và mức RPM để thu hẹp danh sách hiển thị.")

    heading3(doc, "Trang Search (/search)")
    body(doc,
        "Trang tìm kiếm là tính năng trung tâm của hệ thống. Bố cục:")
    bullet(doc,
        "Khu vực upload: Drag-and-drop hoặc click để chọn file .wav. "
        "Hiển thị tên file đã chọn và kích thước.")
    bullet(doc,
        "Nút 'Tìm kiếm': Gọi POST /api/search, hiển thị spinner trong khi chờ.")
    bullet(doc,
        "Panel 'File đang tìm kiếm': Waveform và 4 feature bars của file query.")
    bullet(doc,
        "Panel 'Kết quả tìm kiếm' (top-5): Mỗi kết quả hiển thị hãng/model/RPM, "
        "điểm similarity, audio player, và 4 feature bars so sánh với query.")
    bullet(doc,
        "BarChart điểm tương đồng: So sánh trực quan similarity của top-5.")
    bullet(doc,
        "RadarChart so sánh: Overlay đặc trưng của query vs top-1 và top-2.")
    bullet(doc,
        "Bảng kết quả trung gian: Có thể mở rộng, hiển thị toàn bộ 152 file "
        "đã được so sánh, sắp xếp theo mức similarity giảm dần.")

    heading3(doc, "Trang Visualize (/visualize)")
    body(doc,
        "Trang trực quan hóa cho phép so sánh đặc trưng của nhiều file đồng thời. Bố cục:")
    bullet(doc,
        "Bộ chọn file: Dropdown hãng → model → RPM, nút thêm file vào danh sách. "
        "Tối đa 10 file được chọn đồng thời.")
    bullet(doc,
        "RadarChart 4 trục: Mỗi file được vẽ một đa giác. 4 trục = 4 đặc trưng "
        "chuẩn hóa. Tooltip hiển thị giá trị chính xác khi hover.")
    bullet(doc,
        "ScatterChart ZCR vs Centroid: Mỗi điểm là một file. Phân cụm tự nhiên "
        "giúp thấy rõ các nhóm xe có đặc trưng giống nhau.")
    bullet(doc,
        "ScatterChart RMSE vs Bandwidth: Tương tự, trên cặp đặc trưng năng lượng/phổ.")
    bullet(doc,
        "Nhận xét tự động: Sau mỗi biểu đồ, hệ thống tự phân tích và đưa ra nhận "
        "xét về mức độ tương đồng, file nổi bật, và gợi ý đặc trưng khác biệt nhất.")

    heading3(doc, "Trang About (/about)")
    body(doc,
        "Trang giới thiệu hệ thống và giải thích kỹ thuật, gồm 4 section:")
    bullet(doc,
        "Sơ đồ khối hệ thống: Text-based diagram mô tả kiến trúc 3 lớp và luồng dữ liệu.")
    bullet(doc,
        "4 thẻ đặc trưng chi tiết: Mỗi thẻ có tên đầy đủ, badge viết tắt, công thức "
        "toán học, giải thích 'đo gì', ví dụ giá trị cao/thấp, lý do lựa chọn.")
    bullet(doc,
        "Quy trình xử lý: Step-by-step từ upload file đến kết quả tìm kiếm.")
    bullet(doc,
        "Tech stack: Danh sách công nghệ với mô tả vai trò của từng công nghệ.")

    # ── 6.7 ──────────────────────────────────────────────────────────────────
    heading2(doc, "6.7. Kết nối Frontend-Backend")

    body(doc,
        "Vite dev server được cấu hình proxy để chuyển tiếp tất cả request có prefix "
        "/api từ port 5173 (frontend) sang port 8089 (backend). Điều này cho phép "
        "frontend và backend chạy trên hai port khác nhau mà không bị CORS lỗi:")

    code_block(doc,
        "// vite.config.ts\n"
        "import { defineConfig } from 'vite'\n"
        "import react from '@vitejs/plugin-react'\n"
        "import tailwindcss from '@tailwindcss/vite'\n\n"
        "export default defineConfig({\n"
        "    plugins: [react(), tailwindcss()],\n"
        "    server: {\n"
        "        proxy: {\n"
        "            '/api': {\n"
        "                target: 'http://localhost:8089',\n"
        "                changeOrigin: true,\n"
        "            },\n"
        "        },\n"
        "    },\n"
        "})")

    body(doc,
        "Khi deploy production (không dùng Vite dev server), frontend cần được cấu "
        "hình lại để gọi trực tiếp URL backend (ví dụ: https://api.example.com). "
        "Biến môi trường VITE_API_BASE_URL trong .env.production phục vụ mục đích này.")

    add_table(doc,
        ["Môi trường", "Frontend", "Backend", "API calls"],
        [
            ["Development", "http://localhost:5173", "http://localhost:8089",
             "Via Vite proxy /api"],
            ["Preview build", "http://localhost:4173", "http://localhost:8089",
             "Via Vite preview proxy"],
            ["Production",   "https://frontend.com", "https://api.backend.com",
             "Direct HTTPS fetch"],
        ],
        col_widths=[3.5, 4, 4.5, 4]
    )
    caption(doc, "Bảng 6.3. Cấu hình kết nối Frontend-Backend theo môi trường")

    doc.add_page_break()
