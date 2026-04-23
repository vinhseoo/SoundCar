"""
database.py
MySQL schema và các thao tác CRUD cho hệ CSDL tiếng động cơ.

Cấu hình kết nối đọc từ file backend/.env (hoặc biến môi trường):
  DB_HOST     = localhost
  DB_PORT     = 3306
  DB_USER     = root
  DB_PASSWORD = <your_password>
  DB_NAME     = engine_sound_db

Schema:
  audio_files(id, filename, brand, model, rpm, file_path,
              zcr, rmse, centroid, bandwidth,
              zcr_norm, rmse_norm, centroid_norm, bandwidth_norm)
"""
import os
from pathlib import Path
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import Error as MySQLError

# Load .env từ thư mục backend/
load_dotenv(Path(__file__).parent / ".env")

# ---------------------------------------------------------------------------
# Cấu hình kết nối — đọc từ biến môi trường, fallback về giá trị mặc định
# ---------------------------------------------------------------------------
DB_CONFIG = {
    "host":     os.getenv("DB_HOST",     "localhost"),
    "port":     int(os.getenv("DB_PORT", "3306")),
    "user":     os.getenv("DB_USER",     "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME",     "engine_sound_db"),
    "charset":  "utf8mb4",
}


def get_connection() -> mysql.connector.MySQLConnection:
    """
    Mở kết nối MySQL mới.
    Ném RuntimeError với hướng dẫn rõ ràng nếu kết nối thất bại.
    """
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except MySQLError as e:
        raise RuntimeError(
            f"Không thể kết nối MySQL: {e}\n"
            f"Kiểm tra thông tin trong backend/.env:\n"
            f"  DB_HOST={DB_CONFIG['host']}, DB_PORT={DB_CONFIG['port']},\n"
            f"  DB_USER={DB_CONFIG['user']}, DB_NAME={DB_CONFIG['database']}"
        ) from e


# ---------------------------------------------------------------------------
# Khởi tạo database & schema
# ---------------------------------------------------------------------------
def ensure_database_exists():
    """
    Tạo database nếu chưa tồn tại.
    Kết nối không chỉ định database để có thể chạy CREATE DATABASE.
    """
    cfg = {k: v for k, v in DB_CONFIG.items() if k != "database"}
    conn = mysql.connector.connect(**cfg)
    cur = conn.cursor()
    cur.execute(
        f"CREATE DATABASE IF NOT EXISTS `{DB_CONFIG['database']}` "
        f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
    )
    conn.commit()
    cur.close()
    conn.close()


def init_schema():
    """Tạo database và bảng nếu chưa tồn tại."""
    ensure_database_exists()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS audio_files (
            id             INT          NOT NULL AUTO_INCREMENT PRIMARY KEY,
            filename       VARCHAR(255) NOT NULL,
            brand          VARCHAR(100) NOT NULL,
            model          VARCHAR(100) NOT NULL,
            rpm            INT          NOT NULL,
            file_path      VARCHAR(512) NOT NULL UNIQUE,
            zcr            DOUBLE,
            rmse           DOUBLE,
            centroid       DOUBLE,
            bandwidth      DOUBLE,
            zcr_norm       DOUBLE,
            rmse_norm      DOUBLE,
            centroid_norm  DOUBLE,
            bandwidth_norm DOUBLE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)
    conn.commit()
    cur.close()
    conn.close()


# ---------------------------------------------------------------------------
# CRUD operations
# ---------------------------------------------------------------------------
def clear_all():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM audio_files")
    conn.commit()
    cur.close()
    conn.close()


def insert_file(filename: str, brand: str, model: str, rpm: int,
                file_path: str, features: dict) -> int:
    """
    Thêm hoặc cập nhật record (REPLACE INTO xử lý trùng file_path).
    Trả về id của row vừa insert.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        REPLACE INTO audio_files
          (filename, brand, model, rpm, file_path, zcr, rmse, centroid, bandwidth)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        filename, brand, model, rpm, file_path,
        features["zcr"], features["rmse"],
        features["centroid"], features["bandwidth"],
    ))
    conn.commit()
    last_id = cur.lastrowid
    cur.close()
    conn.close()
    return last_id


def update_normalized_features(records: list[dict]):
    """
    Cập nhật các giá trị normalized sau khi đã tính min-max toàn bộ DB.
    records: list of {"id": int, "zcr_norm":..., "rmse_norm":..., ...}
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.executemany("""
        UPDATE audio_files
        SET zcr_norm      = %(zcr_norm)s,
            rmse_norm     = %(rmse_norm)s,
            centroid_norm = %(centroid_norm)s,
            bandwidth_norm= %(bandwidth_norm)s
        WHERE id = %(id)s
    """, records)
    conn.commit()
    cur.close()
    conn.close()


def get_all_files() -> list[dict]:
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT id, filename, brand, model, rpm, file_path,
               zcr, rmse, centroid, bandwidth,
               zcr_norm, rmse_norm, centroid_norm, bandwidth_norm
        FROM audio_files
        ORDER BY brand, model, rpm, filename
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def get_file_by_id(file_id: int) -> dict | None:
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM audio_files WHERE id = %s", (file_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row


def get_stats() -> dict:
    conn = get_connection()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT COUNT(*) AS total FROM audio_files")
    total = cur.fetchone()["total"]

    cur.execute("SELECT COUNT(DISTINCT brand) AS cnt FROM audio_files")
    brands = cur.fetchone()["cnt"]

    cur.execute(
        "SELECT COUNT(DISTINCT CONCAT(brand, '_', model)) AS cnt FROM audio_files"
    )
    models = cur.fetchone()["cnt"]

    cur.execute("""
        SELECT rpm, COUNT(*) AS `count`
        FROM audio_files
        GROUP BY rpm
        ORDER BY rpm
    """)
    rpm_dist = cur.fetchall()

    cur.execute("""
        SELECT brand, COUNT(*) AS `count`
        FROM audio_files
        GROUP BY brand
        ORDER BY brand
    """)
    brand_dist = cur.fetchall()

    cur.close()
    conn.close()

    return {
        "total_files": total,
        "total_brands": brands,
        "total_models": models,
        "rpm_distribution": rpm_dist,
        "brand_distribution": brand_dist,
    }


def get_brands() -> list[str]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT brand FROM audio_files ORDER BY brand")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [r[0] for r in rows]


def get_models_by_brand(brand: str) -> list[str]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT DISTINCT model FROM audio_files WHERE brand = %s ORDER BY model",
        (brand,)
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [r[0] for r in rows]


def get_files_by_brand_model_rpm(brand: str | None, model: str | None,
                                  rpm: int | None) -> list[dict]:
    query = "SELECT * FROM audio_files WHERE 1=1"
    params: list = []

    if brand:
        query += " AND brand = %s"
        params.append(brand)
    if model:
        query += " AND model = %s"
        params.append(model)
    if rpm:
        query += " AND rpm = %s"
        params.append(rpm)

    query += " ORDER BY brand, model, rpm, filename"

    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(query, params)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows
