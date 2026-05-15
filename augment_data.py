"""
augment_data.py
Tăng cường dữ liệu tiếng động cơ từ 152 → 500+ file WAV
bằng các kỹ thuật Data Augmentation chuẩn trong nghiên cứu Audio ML.

Kỹ thuật sử dụng:
  1. Pitch Shifting (±1, ±2 semitone)
  2. Time Stretching (0.9x, 1.1x) + trim/pad về đúng 10 giây
  3. Add Gaussian Noise (SNR ~25dB)

File mới được lưu vào đúng cấu trúc Brand/Model/RPM/ hiện tại.
"""

import os
import sys
import numpy as np
import librosa
import soundfile as sf
from pathlib import Path

# ============================================================
# CẤU HÌNH
# ============================================================
DATA_DIR = Path(__file__).parent / "data" / "audio"
TARGET_SR = 44100       # Sample rate gốc của dataset
TARGET_DURATION = 10.0  # Giây — chuẩn 10 giây
TARGET_TOTAL = 500      # Mục tiêu tối thiểu

# Các kỹ thuật augmentation và thứ tự ưu tiên
AUGMENTATIONS = [
    ("pitch_up1",   lambda y, sr: librosa.effects.pitch_shift(y, sr=sr, n_steps=1)),
    ("pitch_down1", lambda y, sr: librosa.effects.pitch_shift(y, sr=sr, n_steps=-1)),
    ("pitch_up2",   lambda y, sr: librosa.effects.pitch_shift(y, sr=sr, n_steps=2)),
    ("pitch_down2", lambda y, sr: librosa.effects.pitch_shift(y, sr=sr, n_steps=-2)),
    ("stretch_fast", lambda y, sr: librosa.effects.time_stretch(y, rate=1.1)),
    ("stretch_slow", lambda y, sr: librosa.effects.time_stretch(y, rate=0.9)),
    ("noise_light",  lambda y, sr: _add_noise(y, snr_db=30)),
    ("noise_medium", lambda y, sr: _add_noise(y, snr_db=20)),
]


def _add_noise(y: np.ndarray, snr_db: float = 25) -> np.ndarray:
    """Thêm nhiễu Gaussian với SNR cho trước."""
    rms_signal = np.sqrt(np.mean(y ** 2))
    rms_noise = rms_signal / (10 ** (snr_db / 20))
    noise = np.random.normal(0, rms_noise, len(y))
    return y + noise


def _trim_pad(y: np.ndarray, sr: int, duration: float) -> np.ndarray:
    """Cắt hoặc pad signal về đúng duration giây."""
    target_len = int(duration * sr)
    if len(y) > target_len:
        y = y[:target_len]
    elif len(y) < target_len:
        y = np.pad(y, (0, target_len - len(y)), mode="constant")
    return y


def collect_original_files() -> list[Path]:
    """Thu thập tất cả file WAV gốc (0001.wav)."""
    files = sorted(DATA_DIR.rglob("*.wav"))
    # Chỉ lấy file gốc (0001.wav hoặc các file đã có)
    return files


def get_next_filename(directory: Path) -> str:
    """Tìm số thứ tự tiếp theo cho file trong thư mục."""
    existing = sorted(directory.glob("*.wav"))
    if not existing:
        return "0001.wav"
    # Lấy số lớn nhất hiện có
    max_num = 0
    for f in existing:
        try:
            num = int(f.stem)
            max_num = max(max_num, num)
        except ValueError:
            pass
    return f"{max_num + 1:04d}.wav"


def main():
    print("=" * 60)
    print("  DATA AUGMENTATION - Engine Sound Dataset")
    print("=" * 60)

    # 1. Thu thập file gốc
    original_files = collect_original_files()
    print(f"\n[INFO] Tim thay {len(original_files)} file WAV goc")

    if len(original_files) == 0:
        print("[ERROR] Khong tim thay file WAV nao trong data/audio/")
        sys.exit(1)

    if len(original_files) >= TARGET_TOTAL:
        print(f"[INFO] Da co {len(original_files)} file >= {TARGET_TOTAL}. Khong can augment.")
        return

    # 2. Tính số file cần tạo thêm
    needed = TARGET_TOTAL - len(original_files)
    print(f"[INFO] Can tao them {needed} file de dat {TARGET_TOTAL}")

    # 3. Phân bổ augmentation cho từng file gốc
    # Lặp qua từng kỹ thuật, áp dụng cho tất cả file gốc cho đến khi đủ
    created = 0
    aug_round = 0

    for aug_name, aug_fn in AUGMENTATIONS:
        if created >= needed:
            break

        aug_round += 1
        print(f"\n--- Vong {aug_round}: {aug_name} ---")

        for src_path in original_files:
            if created >= needed:
                break

            try:
                # Load file gốc
                y, sr = librosa.load(str(src_path), sr=TARGET_SR, mono=True)

                # Áp dụng augmentation
                y_aug = aug_fn(y, sr)

                # Chuẩn hóa về đúng 3 giây
                y_aug = _trim_pad(y_aug, sr, TARGET_DURATION)

                # Normalize amplitude để tránh clipping
                max_val = np.max(np.abs(y_aug))
                if max_val > 0:
                    y_aug = y_aug / max_val * 0.95

                # Xác định thư mục đích (cùng thư mục với file gốc)
                dest_dir = src_path.parent
                dest_name = get_next_filename(dest_dir)
                dest_path = dest_dir / dest_name

                # Lưu file
                sf.write(str(dest_path), y_aug, sr, subtype='PCM_16')
                created += 1

                if created % 25 == 0 or created == needed:
                    total_now = len(original_files) + created
                    print(f"  [PROGRESS] Da tao {created}/{needed} file "
                          f"(tong: {total_now}/{TARGET_TOTAL})")

            except Exception as e:
                print(f"  [WARN] Loi xu ly {src_path.name}: {e}")
                continue

    # 4. Tổng kết
    final_count = len(list(DATA_DIR.rglob("*.wav")))
    print(f"\n{'=' * 60}")
    print(f"  HOAN TAT!")
    print(f"  - File goc:     {len(original_files)}")
    print(f"  - File moi tao: {created}")
    print(f"  - TONG CONG:    {final_count} file WAV")
    print(f"  - Muc tieu:     {TARGET_TOTAL}")
    print(f"  - Ket qua:      {'DAT' if final_count >= TARGET_TOTAL else 'CHUA DAT'}")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
