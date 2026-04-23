# Hướng dẫn cài đặt & chạy project

> Engine Sound Database System  
> Môn: Cơ sở dữ liệu đa phương tiện — PTIT

---

## Mục lục

1. [Yêu cầu hệ thống](#1-yêu-cầu-hệ-thống)
2. [Cài đặt & cấu hình MySQL](#2-cài-đặt--cấu-hình-mysql)
3. [Cài đặt Python & packages (Backend)](#3-cài-đặt-python--packages-backend)
   - [Cách A — Python từ python.org (khuyến nghị)](#cách-a--python-từ-pythonorg-khuyến-nghị)
   - [Cách B — Python từ MSYS2/ucrt64 (nếu dùng MSYS2)](#cách-b--python-từ-msys2ucrt64-nếu-dùng-msys2)
4. [Cài đặt Node.js & packages (Frontend)](#4-cài-đặt-nodejs--packages-frontend)
5. [Lần đầu chạy project](#5-lần-đầu-chạy-project)
6. [Các lần chạy tiếp theo](#6-các-lần-chạy-tiếp-theo)
7. [Kiểm tra hệ thống hoạt động](#7-kiểm-tra-hệ-thống-hoạt-động)
8. [Troubleshooting](#8-troubleshooting)

---

## 1. Yêu cầu hệ thống

| Thành phần | Phiên bản tối thiểu | Ghi chú |
|---|---|---|
| OS | Windows 10/11 | macOS/Linux cũng được, điều chỉnh đường dẫn |
| Python | 3.10+ | Xem hướng dẫn cài ở mục 3 |
| Node.js | 18+ (khuyến nghị 20.x LTS) | Tránh dùng Vite 9 nếu Node < 20.19 |
| MySQL | 5.7+ hoặc 8.0+ | Database chính của project |
| RAM | 4 GB+ | librosa cần RAM khi xử lý audio |
| Disk | ~500 MB | Cho packages Python + node_modules |

---

## 2. Cài đặt & cấu hình MySQL

**Bước 1 — Cài MySQL** (nếu chưa có)

Tải MySQL Community Server tại: https://dev.mysql.com/downloads/mysql/  
Chọn phiên bản phù hợp hệ điều hành, cài theo wizard, đặt password cho user `root`.

Kiểm tra MySQL đang chạy:
```bash
mysql -u root -p
# Nhập password → thấy prompt mysql> là OK
```

**Bước 2 — Tạo file `.env`**

Copy file mẫu và điền thông tin kết nối của bạn:
```bash
cd đường/dẫn/đến/dongco/backend
cp .env.example .env
```

Mở `backend/.env` bằng bất kỳ text editor nào và điền:
```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=<password_của_bạn>
DB_NAME=engine_sound_db
```

> **Lưu ý:** Database `engine_sound_db` sẽ tự động được tạo khi project khởi động lần đầu. Không cần tạo trước.

> **Bảo mật:** File `.env` chứa password — **không commit lên git**. File này đã được thêm vào `.gitignore`.

**Bước 3 — Kiểm tra kết nối**

```bash
cd backend
python -c "from database import init_schema; init_schema(); print('MySQL OK')"
```

Kết quả mong đợi: `MySQL OK`

---

## 3. Cài đặt Python & packages (Backend)

> Chọn **một trong hai cách** tùy môi trường của bạn.

---

### Cách A — Python từ python.org (khuyến nghị)

Đây là cách đơn giản nhất, dùng cho máy mới không cài MSYS2.

**Bước 1 — Cài Python**

Tải Python 3.11 (hoặc 3.12) tại: https://www.python.org/downloads/

Khi cài đặt:
- Tick vào **"Add Python to PATH"**
- Chọn **"Install for all users"** (tùy chọn)

Kiểm tra:
```bash
python --version
# Kết quả mong đợi: Python 3.11.x hoặc 3.12.x
```

**Bước 2 — Tạo virtual environment (khuyến nghị)**

```bash
cd đường/dẫn/đến/dongco

python -m venv venv

# Kích hoạt venv:
# Windows CMD:
venv\Scripts\activate.bat

# Windows PowerShell:
venv\Scripts\Activate.ps1

# macOS / Linux:
source venv/bin/activate
```

> Sau khi kích hoạt, dấu nhắc lệnh sẽ hiển thị `(venv)` ở đầu.

**Bước 3 — Cài packages**

```bash
cd backend
pip install fastapi uvicorn[standard] python-multipart librosa numpy scipy pandas soundfile aiofiles
```

Kiểm tra:
```bash
python -c "import fastapi, librosa, numpy; print('OK')"
# Kết quả mong đợi: OK
```

---

### Cách B — Python từ MSYS2/ucrt64 (nếu dùng MSYS2)

Dùng cách này nếu Python của bạn đến từ MSYS2 (kiểm tra bằng `where python` — nếu kết quả có `msys64` thì bạn đang dùng MSYS2).

> **Lý do:** Python từ MSYS2 không cài được `numpy` qua `pip` thông thường (lỗi build cmake/ninja). Phải dùng `pacman` để cài các package nặng.

**Bước 1 — Mở terminal MSYS2 ucrt64** (hoặc bất kỳ terminal nào có `python` từ msys64 trong PATH)

**Bước 2 — Cài packages nặng qua pacman**

```bash
C:/msys64/usr/bin/pacman.exe -S --noconfirm \
  mingw-w64-ucrt-x86_64-python-numpy \
  mingw-w64-ucrt-x86_64-python-scipy \
  mingw-w64-ucrt-x86_64-python-pandas \
  mingw-w64-ucrt-x86_64-python-scikit-learn \
  mingw-w64-ucrt-x86_64-python-librosa \
  mingw-w64-ucrt-x86_64-python-soundfile \
  mingw-w64-ucrt-x86_64-python-fastapi \
  mingw-w64-ucrt-x86_64-python-pydantic \
  mingw-w64-ucrt-x86_64-uvicorn
```

**Bước 3 — Cài packages nhẹ còn lại qua pip**

```bash
pip install python-multipart aiofiles
```

**Bước 4 — Kiểm tra**

```bash
python -c "import fastapi, librosa, numpy, uvicorn; print('OK')"
# Kết quả mong đợi: OK
```

---

## 3. Cài đặt Node.js & packages (Frontend)

**Bước 1 — Cài Node.js**

Tải Node.js LTS tại: https://nodejs.org/

Kiểm tra:
```bash
node --version
# Kết quả mong đợi: v20.x.x hoặc v22.x.x

npm --version
# Kết quả mong đợi: 10.x.x
```

> ⚠️ Nếu Node.js < 20.19, project đã được cấu hình dùng **Vite 5** (tương thích từ Node 18+). Không cần nâng cấp Node.

**Bước 2 — Cài node_modules**

```bash
cd đường/dẫn/đến/dongco/frontend
npm install
```

Kiểm tra:
```bash
npm list vite
# Kết quả mong đợi: frontend@0.0.0 ... vite@5.x.x
```

---

## 4. Lần đầu chạy project

Thực hiện **đúng thứ tự** sau khi đã cài đặt xong.

### Bước 1 — Khởi động Backend

```bash
cd đường/dẫn/đến/dongco/backend
uvicorn main:app --reload --port 8089
```

Giữ terminal này mở. Khi thấy:
```
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8089
```
→ Backend đã sẵn sàng.

### Bước 2 — Khởi động Frontend

Mở **terminal mới** (giữ terminal backend vẫn chạy):

```bash
cd đường/dẫn/đến/dongco/frontend
npm run dev
```

Khi thấy:
```
  VITE v5.x.x  ready in xxx ms
  ➜  Local:   http://localhost:5173/
```
→ Frontend đã sẵn sàng.

### Bước 3 — Khởi tạo Database (chỉ làm 1 lần)

1. Mở trình duyệt, vào: `http://localhost:5173`
2. Vào trang **Dashboard**
3. Nhấn nút **"Khởi tạo Database"** (màu vàng)
4. Chờ ~30-60 giây (extract features từ 152 file âm thanh)
5. Khi banner chuyển sang màu xanh "Database đã sẵn sàng" → xong

> File database `engine_features.db` sẽ được tạo tại thư mục gốc project. **Lần sau không cần làm lại bước này**, trừ khi xóa file `.db` hoặc thêm file âm thanh mới.

---

## 5. Các lần chạy tiếp theo

Chỉ cần 2 lệnh, mỗi lệnh trên 1 terminal riêng:

**Terminal 1 — Backend:**
```bash
cd đường/dẫn/đến/dongco/backend
uvicorn main:app --reload --port 8089
```

**Terminal 2 — Frontend:**
```bash
cd đường/dẫn/đến/dongco/frontend
npm run dev
```

Sau đó mở `http://localhost:5173` trên trình duyệt.

---

Hoặc dùng **script tự động** (Windows):

```bash
# Double-click file này ở thư mục gốc project:
start.bat
```

> Script sẽ tự mở 2 terminal riêng cho backend và frontend.

---

## 6. Kiểm tra hệ thống hoạt động

Sau khi cả backend và frontend đã chạy, kiểm tra từng trang:

| URL | Trang | Mô tả |
|---|---|---|
| `http://localhost:5173/` | Dashboard | Xem thống kê, khởi tạo DB |
| `http://localhost:5173/browse` | Browse | Duyệt cây Brand/Model/RPM |
| `http://localhost:5173/search` | Search | Upload file → top-5 kết quả |
| `http://localhost:5173/visualize` | Visualize | So sánh features radar/scatter |
| `http://localhost:5173/about` | About | Sơ đồ khối, giải thích |
| `http://localhost:8089/docs` | API Docs | Swagger UI tự động của FastAPI |

**Kiểm tra nhanh backend qua API:**
```bash
curl http://localhost:8089/api/init-status
# Kết quả mong đợi: {"initialized":true,"total_files":152,...}
```

---

## 7. Troubleshooting

### Lỗi: `ModuleNotFoundError: No module named 'numpy'`
→ Chưa cài packages. Thực hiện lại **Mục 2**.

---

### Lỗi: `pip install numpy` thất bại (lỗi cmake/SSL)
→ Python của bạn đến từ MSYS2. Dùng **Cách B** (pacman) thay vì pip.

---

### Lỗi: `address already in use` khi chạy uvicorn
→ Port 8089 đang bị chiếm. Chạy với port khác:
```bash
uvicorn main:app --reload --port 8080
```
Sau đó sửa file `frontend/vite.config.ts`, thay `'http://localhost:8089'` thành `'http://localhost:8080'`.

---

### Lỗi: Vite build thất bại với `Cannot find native binding`
→ Node.js của bạn < 20.19 và Vite đã bị upgrade lên v9. Chạy:
```bash
cd frontend
npm install vite@5 @vitejs/plugin-react@4
npm run build
```

---

### Lỗi: `Database is empty. Please initialize the database first.`
→ Chưa khởi tạo DB. Vào Dashboard → nhấn **"Khởi tạo Database"**.

---

### Lỗi: `No audio files found in data/audio/`
→ Thư mục `data/audio/` trống hoặc không đúng cấu trúc.  
Cấu trúc đúng: `data/audio/{Brand}/{Model}/{RPM}/{filename}.wav`  
Ví dụ: `data/audio/BMW/116/1000/0001.wav`

---

### Backend chạy nhưng frontend không kết nối được API
→ Kiểm tra `frontend/vite.config.ts` có dòng proxy:
```ts
server: {
  proxy: {
    '/api': 'http://localhost:8089',
  },
},
```
Nếu backend chạy port khác, sửa lại URL proxy cho khớp.

---

### Trang Browse không hiện file
→ DB chưa được khởi tạo. Vào Dashboard → khởi tạo DB trước.

---

## Cấu trúc project tham khảo

```
dongco/
├── SETUP.md              ← file này
├── PROGRESS.md           ← theo dõi tiến độ phát triển
├── start.bat             ← script khởi động Windows
├── engine_features.db    ← SQLite database (tự tạo khi init)
│
├── backend/
│   ├── main.py           ← FastAPI app, API routes
│   ├── feature_extractor.py  ← ZCR, RMSE, Centroid, Bandwidth
│   ├── database.py       ← SQLite schema + CRUD
│   ├── search.py         ← Cosine similarity, top-5
│   ├── audio_utils.py    ← trim/normalize audio về 10s
│   └── requirements.txt  ← danh sách packages cần cài
│
├── frontend/
│   ├── src/
│   │   ├── pages/        ← Dashboard, Browse, Search, Visualize, About
│   │   ├── components/   ← Layout, WaveformChart, FeatureBar
│   │   └── api/client.ts ← API calls + TypeScript types
│   ├── vite.config.ts
│   └── package.json
│
└── data/
    └── audio/
        └── {Brand}/{Model}/{RPM}/*.wav   ← 152 file âm thanh
```
