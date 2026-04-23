"""
main.py
FastAPI application — Engine Sound Database System

Chạy: uvicorn main:app --reload --port 8089
"""
import os
import re
import tempfile
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import database as db
from feature_extractor import extract_features, extract_features_detailed
from search import search_similar

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data" / "audio"

app = FastAPI(title="Engine Sound DB", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:4173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Khởi tạo schema khi app start
db.init_schema()


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------
def _parse_path(file_path: str) -> tuple[str, str, int]:
    """
    Phân tích đường dẫn để lấy brand, model, rpm.
    Cấu trúc: .../Brand/Model/RPM/filename.wav
    """
    parts = Path(file_path).parts
    # Tìm index của thư mục audio
    try:
        audio_idx = next(i for i, p in enumerate(parts) if p == "audio")
        brand = parts[audio_idx + 1]
        model = parts[audio_idx + 2]
        rpm = int(parts[audio_idx + 3])
        return brand, model, rpm
    except (StopIteration, IndexError, ValueError):
        return "Unknown", "Unknown", 0


def _collect_audio_files() -> list[Path]:
    """Thu thập toàn bộ file .wav trong DATA_DIR."""
    return sorted(DATA_DIR.rglob("*.wav"))


# ---------------------------------------------------------------------------
# Routes — Database management
# ---------------------------------------------------------------------------
@app.post("/api/init-db")
async def init_database(background_tasks: BackgroundTasks):
    """
    Khởi tạo DB: quét toàn bộ file .wav, extract features, lưu vào SQLite.
    Trả về ngay, xử lý ở background.
    """
    audio_files = _collect_audio_files()
    if not audio_files:
        raise HTTPException(status_code=404, detail="No audio files found in data/audio/")

    background_tasks.add_task(_run_init_db, audio_files)
    return {"message": f"Initializing database with {len(audio_files)} files...", "total": len(audio_files)}


def _run_init_db(audio_files: list[Path]):
    """Background task: extract features và lưu DB."""
    db.clear_all()
    inserted = []
    for fp in audio_files:
        try:
            brand, model, rpm = _parse_path(str(fp))
            features = extract_features(str(fp))
            record_id = db.insert_file(
                filename=fp.name,
                brand=brand,
                model=model,
                rpm=rpm,
                file_path=str(fp),
                features=features,
            )
            inserted.append({"id": record_id, **features})
        except Exception as e:
            print(f"[WARN] Skipping {fp.name}: {e}")

    # Tính normalized features
    all_records = db.get_all_files()
    if not all_records:
        return

    from search import minmax_normalize
    keys = ["zcr", "rmse", "centroid", "bandwidth"]
    norm_data = {k: minmax_normalize([r[k] for r in all_records]) for k in keys}

    updates = [
        {
            "id": r["id"],
            "zcr_norm": norm_data["zcr"][i],
            "rmse_norm": norm_data["rmse"][i],
            "centroid_norm": norm_data["centroid"][i],
            "bandwidth_norm": norm_data["bandwidth"][i],
        }
        for i, r in enumerate(all_records)
    ]
    db.update_normalized_features(updates)
    print(f"[INFO] DB initialized: {len(all_records)} records.")


@app.get("/api/init-status")
def init_status():
    """Kiểm tra trạng thái DB (đã có data chưa)."""
    stats = db.get_stats()
    return {"initialized": stats["total_files"] > 0, **stats}


# ---------------------------------------------------------------------------
# Routes — Stats & Browse
# ---------------------------------------------------------------------------
@app.get("/api/stats")
def get_stats():
    return db.get_stats()


@app.get("/api/files")
def list_files(brand: str | None = None, model: str | None = None, rpm: int | None = None):
    return db.get_files_by_brand_model_rpm(brand, model, rpm)


@app.get("/api/files/{file_id}")
def get_file(file_id: int):
    record = db.get_file_by_id(file_id)
    if not record:
        raise HTTPException(status_code=404, detail="File not found")
    return record


@app.get("/api/files/{file_id}/features")
def get_file_features(file_id: int):
    """Trả về features chi tiết theo frame để vẽ biểu đồ."""
    record = db.get_file_by_id(file_id)
    if not record:
        raise HTTPException(status_code=404, detail="File not found")
    if not Path(record["file_path"]).exists():
        raise HTTPException(status_code=404, detail="Audio file not found on disk")
    return extract_features_detailed(record["file_path"])


@app.get("/api/audio/{file_id}")
def stream_audio(file_id: int):
    """Stream file âm thanh."""
    record = db.get_file_by_id(file_id)
    if not record:
        raise HTTPException(status_code=404, detail="File not found")
    fp = Path(record["file_path"])
    if not fp.exists():
        raise HTTPException(status_code=404, detail="Audio file not found on disk")
    return FileResponse(str(fp), media_type="audio/wav")


@app.get("/api/brands")
def get_brands():
    return db.get_brands()


@app.get("/api/brands/{brand}/models")
def get_models(brand: str):
    return db.get_models_by_brand(brand)


# ---------------------------------------------------------------------------
# Routes — Search
# ---------------------------------------------------------------------------
@app.post("/api/search")
async def search_audio(file: UploadFile = File(...)):
    """
    Upload file .wav → trích xuất features → tìm top-5 tương đồng nhất.
    """
    if not file.filename.lower().endswith((".wav", ".mp3", ".ogg", ".flac")):
        raise HTTPException(status_code=400, detail="Unsupported file format. Please upload a .wav file.")

    # Lưu file tạm
    suffix = Path(file.filename).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        # Extract features từ file query
        query_features = extract_features(tmp_path)
        query_details = extract_features_detailed(tmp_path)

        # Tìm kiếm
        result = search_similar(query_features, top_k=5)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])

        return {
            "query_filename": file.filename,
            "query_features": query_details,
            **result,
        }
    finally:
        os.unlink(tmp_path)
