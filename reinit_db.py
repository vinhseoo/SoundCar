"""
reinit_db.py
Re-index the database after extending audio files to 10 seconds.
"""
import sys
import time
from pathlib import Path

# Add backend/ to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

import database as db
from feature_extractor import extract_features
from search import minmax_normalize

DATA_DIR = Path(__file__).parent / "data" / "audio"


def parse_path(file_path: str) -> tuple:
    """Parse file path to extract brand, model, rpm."""
    parts = Path(file_path).parts
    try:
        audio_idx = next(i for i, p in enumerate(parts) if p == "audio")
        brand = parts[audio_idx + 1]
        model = parts[audio_idx + 2]
        rpm = int(parts[audio_idx + 3])
        return brand, model, rpm
    except (StopIteration, IndexError, ValueError):
        return "Unknown", "Unknown", 0


def main():
    print("=" * 60, flush=True)
    print("  RE-INDEX DATABASE - Update features for 10s files", flush=True)
    print("=" * 60, flush=True)

    # 1. Init schema
    print("\n[1/4] Init schema...", flush=True)
    db.init_schema()

    # 2. Clear old data
    print("[2/4] Clearing old data...", flush=True)
    db.clear_all()

    # 3. Scan and extract features
    files = sorted(DATA_DIR.rglob("*.wav"))
    total = len(files)
    print(f"[3/4] Extracting features from {total} files...", flush=True)

    start = time.time()
    inserted = 0
    errors = 0

    for i, fp in enumerate(files, 1):
        try:
            brand, model, rpm = parse_path(str(fp))
            features = extract_features(str(fp))
            db.insert_file(
                filename=fp.name,
                brand=brand,
                model=model,
                rpm=rpm,
                file_path=str(fp),
                features=features,
            )
            inserted += 1

            if i % 50 == 0 or i == total or i == 1:
                elapsed = time.time() - start
                rel = fp.relative_to(DATA_DIR)
                print(f"  [{i}/{total}] {rel} ({elapsed:.1f}s elapsed)", flush=True)

        except Exception as e:
            errors += 1
            print(f"  [ERROR] {fp.name}: {e}", flush=True)

    # 4. Calculate normalized features
    print(f"[4/4] Calculating normalized features...", flush=True)
    all_records = db.get_all_files()

    if all_records:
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

    elapsed = time.time() - start
    print(f"\n{'=' * 60}", flush=True)
    print(f"  DONE!", flush=True)
    print(f"  - Inserted: {inserted}/{total}", flush=True)
    print(f"  - Errors:   {errors}", flush=True)
    print(f"  - Time:     {elapsed:.1f}s", flush=True)
    print(f"{'=' * 60}", flush=True)


if __name__ == "__main__":
    main()
