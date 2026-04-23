"""
search.py
Tìm kiếm tiếng động cơ tương đồng bằng Cosine Similarity.

Quy trình:
  1. Nhận feature vector của file query (đã normalize)
  2. Tải toàn bộ feature vectors từ DB
  3. Tính cosine similarity giữa query và từng record
  4. Sắp xếp giảm dần theo similarity
  5. Trả về top-k kết quả kèm kết quả trung gian (intermediate steps)
"""
import numpy as np
from database import get_all_files


def minmax_normalize(values: list[float]) -> list[float]:
    """Min-max normalize một list giá trị."""
    arr = np.array(values, dtype=float)
    mn, mx = arr.min(), arr.max()
    if mx == mn:
        return [0.0] * len(values)
    return ((arr - mn) / (mx - mn)).tolist()


def normalize_query_vector(query_raw: dict, db_records: list[dict]) -> np.ndarray:
    """
    Normalize feature vector của query dựa trên min-max của toàn bộ DB
    (thêm query vào tập để normalize cùng).
    """
    keys = ["zcr", "rmse", "centroid", "bandwidth"]

    # Tập giá trị từ DB + query
    combined = {k: [r[k] for r in db_records] + [query_raw[k]] for k in keys}

    normalized = {}
    for k in keys:
        vals = np.array(combined[k], dtype=float)
        mn, mx = vals.min(), vals.max()
        if mx == mn:
            normalized[k] = 0.0
        else:
            normalized[k] = (query_raw[k] - mn) / (mx - mn)

    return np.array([normalized[k] for k in keys])


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))


def search_similar(query_features: dict, top_k: int = 5) -> dict:
    """
    Tìm top_k file tương đồng nhất với query_features.

    Trả về:
      {
        "query_vector_raw": {...},
        "query_vector_normalized": [...],
        "intermediate_steps": [{"id":..., "filename":..., "similarity":..., "vector":...}],
        "results": [top-k records sorted by similarity desc]
      }
    """
    db_records = get_all_files()
    if not db_records:
        return {"error": "Database is empty. Please initialize the database first."}

    # Normalize query vector theo phân phối của DB
    query_vec = normalize_query_vector(query_features, db_records)

    # Tính similarity với từng record
    intermediate = []
    for rec in db_records:
        db_vec = np.array([
            rec["zcr_norm"] or 0.0,
            rec["rmse_norm"] or 0.0,
            rec["centroid_norm"] or 0.0,
            rec["bandwidth_norm"] or 0.0,
        ])
        sim = cosine_similarity(query_vec, db_vec)
        intermediate.append({
            "id": rec["id"],
            "filename": rec["filename"],
            "brand": rec["brand"],
            "model": rec["model"],
            "rpm": rec["rpm"],
            "similarity": round(sim, 6),
            "vector": {
                "zcr_norm": round(db_vec[0], 6),
                "rmse_norm": round(db_vec[1], 6),
                "centroid_norm": round(db_vec[2], 6),
                "bandwidth_norm": round(db_vec[3], 6),
            },
        })

    # Sắp xếp giảm dần theo similarity
    intermediate.sort(key=lambda x: x["similarity"], reverse=True)

    top_results = []
    for item in intermediate[:top_k]:
        rec = next(r for r in db_records if r["id"] == item["id"])
        top_results.append({
            **rec,
            "similarity": item["similarity"],
        })

    return {
        "query_vector_raw": {
            k: round(query_features[k], 6)
            for k in ["zcr", "rmse", "centroid", "bandwidth"]
        },
        "query_vector_normalized": {
            "zcr_norm": round(float(query_vec[0]), 6),
            "rmse_norm": round(float(query_vec[1]), 6),
            "centroid_norm": round(float(query_vec[2]), 6),
            "bandwidth_norm": round(float(query_vec[3]), 6),
        },
        "total_compared": len(db_records),
        "intermediate_steps": intermediate,  # toàn bộ để FE hiển thị
        "results": top_results,
    }
