# Engine Sound Database System — Progress Tracker

> Project: Xây dựng hệ CSDL lưu trữ và tìm kiếm tiếng động cơ  
> Môn: Cơ sở dữ liệu đa phương tiện — PTIT  
> Last updated: 2026-05-10  
> Status: **HOÀN THÀNH** — Sẵn sàng chạy (500 file)

---

## Tổng quan kiến trúc

```
Backend  : Python 3 + FastAPI + MySQL 8.0 + librosa
Frontend : React + TypeScript + Vite + Tailwind CSS + Recharts
Data     : 500 file .wav, tổ chức theo Brand/Model/RPM (152 gốc + 348 augmented)
Config   : backend/.env (DB credentials, không commit git)
```

---

## Checklist tiến độ

### Backend (`/backend`)

- [x] `requirements.txt` — dependencies Python
- [x] `audio_utils.py` — trim/normalize audio về 10 giây
- [x] `feature_extractor.py` — trích xuất 4 đặc trưng: ZCR, RMSE, Spectral Centroid, Spectral Bandwidth
- [x] `database.py` — MySQL schema + CRUD operations (chuyển từ SQLite)
- [x] `search.py` — Cosine similarity, KNN top-5
- [x] `main.py` — FastAPI app, toàn bộ API routes

### Frontend (`/frontend`)

- [x] Khởi tạo Vite + React + TypeScript + Tailwind CSS
- [x] Cấu hình routing (React Router v6)
- [x] Layout chung: Sidebar navigation
- [x] `Dashboard.tsx` — Tổng quan CSDL, biểu đồ phân phối, nút khởi tạo DB
- [x] `Browse.tsx` — Tree-view Brand/Model/RPM, audio player, waveform, feature chart
- [x] `Search.tsx` — Upload .wav, top-5 kết quả, so sánh đặc trưng
- [x] `Visualize.tsx` — Radar chart, scatter plot so sánh đa file
- [x] `About.tsx` — Sơ đồ khối hệ thống, quy trình xử lý

---

## API Endpoints

| Method | Endpoint | Mô tả |
|--------|----------|-------|
| POST | `/api/init-db` | Khởi tạo DB: extract features từ toàn bộ file âm thanh |
| GET | `/api/stats` | Thống kê tổng quan (số file, hãng, model, RPM) |
| GET | `/api/files` | Danh sách toàn bộ file trong DB |
| GET | `/api/files/{id}` | Chi tiết 1 file (features + metadata) |
| GET | `/api/audio/{id}` | Stream file âm thanh |
| POST | `/api/search` | Tìm kiếm: upload file → trả về top-5 |
| GET | `/api/brands` | Danh sách hãng xe |
| GET | `/api/brands/{brand}/models` | Danh sách model của hãng |

---

## Đặc trưng âm thanh sử dụng

| Đặc trưng | Ý nghĩa | Phân biệt |
|-----------|---------|-----------|
| ZCR (Zero-Crossing Rate) | Tần suất đổi dấu tín hiệu | Phân biệt âm nhọn vs mượt |
| RMSE (Root Mean Square Energy) | Năng lượng âm thanh trung bình | Phân biệt mạnh vs yếu |
| Spectral Centroid | Trọng tâm phổ tần số | Phân biệt âm cao vs trầm |
| Spectral Bandwidth | Độ rộng phổ tần số | Phân biệt phức tạp vs đơn giản |

---

## Dữ liệu

- **Tổng số file**: 500 file .wav (152 gốc + 348 augmented)
- **Hãng xe**: AlphaRomeo, BMW, Chevrolet, Citroen, Daewoo, Fiat, Ford, Hyundai, Opel, Peugeot, Renault, Seat, Skoda, Suzuki, Toyota, VolksWagen (16 hãng)
- **RPM levels**: 1000, 1500, 2000
- **Augmentation**: Pitch Shifting (±1, ±2 semitone), Time Stretching, Gaussian Noise
- **Thư mục**: `data/audio/`

---

## Hướng phát triển tiếp theo

- [ ] Thêm đặc trưng MFCC (Mel-Frequency Cepstral Coefficients) để tăng độ chính xác
- [ ] Thêm đặc trưng Chroma Features (nhận diện tông âm)
- [ ] Thử nghiệm thuật toán tìm kiếm: Euclidean, Manhattan thay vì chỉ Cosine
- [ ] Tăng dataset lên 500+ file (theo yêu cầu đề bài gốc)
- [ ] Implement Spectral Rolloff, Spectral Contrast
- [ ] Thêm tính năng export kết quả tìm kiếm ra CSV/PDF
- [ ] Deploy lên web (Render / Railway cho backend, Vercel cho frontend)
- [ ] Thêm tính năng so sánh trực tiếp 2 file âm thanh bất kỳ
- [ ] Implement clustering (K-Means) để nhóm các động cơ tương đồng
- [ ] Thêm login/auth nếu muốn deploy production

---

## Kết quả test (2026-04-23)

| Test | Kết quả | Chi tiết |
|------|---------|---------|
| Cài đặt môi trường | PASS | Python 3.11.7 (msys64), packages cài qua pacman |
| Khởi tạo DB | PASS | 152/152 files extracted trong 31.2s |
| API `/stats` | PASS | 152 files, 16 brands, 33 models |
| API `/brands` | PASS | 16 hãng trả về đúng |
| API `/files?brand=BMW` | PASS | Filter đúng theo brand/rpm |
| API `/files/{id}/features` | PASS | 431 frames timeseries, 2000 waveform samples |
| Tìm kiếm file CÓ trong DB | PASS | Rank 1 = chính nó, similarity = 100.0000% |
| Tìm kiếm file NGOÀI DB (cross-brand) | PASS | Top-5 hợp lý, cùng brand/RPM được xếp cao |
| API `/search` HTTP upload | PASS | HTTP 200, trả đúng 5 kết quả + intermediate steps |
| Frontend TypeScript check | PASS | 0 lỗi sau khi fix 4 warning imports |
| Frontend build | PASS | Vite 5.4.21, bundle 755KB, build trong 11.17s |

**Ví dụ kết quả tìm kiếm:**
- Query: `Renault/Megane/1500` → #1 Renault/Megane/1500 (100%), #2 Renault/Megane/2000 (99.85%), #3 Hyundai/i20/2000 (99.72%)
- Query: `Ford/Focus/1000` → #1 Ford/Focus/1000 (100%), #2 Ford/Focus/1500 (99.84%), #3 Renault/Twingo/1000 (99.75%)

---

## Ghi chú kỹ thuật

- File âm thanh được chuẩn hóa về **10 giây** trước khi extract features
- Tất cả features được **normalize min-max** trước khi tính similarity
- Thuật toán tìm kiếm: **Cosine Similarity** (linear scan, O(n))
- Database: **MySQL 8.0**, tên DB `engine_sound_db` (tự tạo khi init)
- Credentials MySQL: lưu tại `backend/.env` (không commit git)
- Backend chạy tại: `http://localhost:8089`
- Frontend chạy tại: `http://localhost:5173`
- Node.js tối thiểu: **20.15.x** (dùng Vite 5, không dùng Vite 9+)
- Python: **3.11** từ msys64 — cài packages qua `pacman`, không dùng `pip install numpy`
- `mysql-connector-python` và `python-dotenv` cài được qua `pip` bình thường
