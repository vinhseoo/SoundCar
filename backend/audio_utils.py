"""
audio_utils.py
Tiền xử lý file âm thanh: load, trim/pad về đúng độ dài chuẩn 10 giây.
"""
import numpy as np
import librosa

TARGET_DURATION = 10.0  # giây
TARGET_SR = 22050       # sample rate chuẩn


def load_and_normalize(file_path: str) -> tuple[np.ndarray, int]:
    """
    Load file âm thanh và chuẩn hóa về TARGET_DURATION giây.
    - Nếu dài hơn: cắt bỏ phần thừa
    - Nếu ngắn hơn: pad bằng zero ở cuối
    Trả về (signal, sample_rate)
    """
    y, sr = librosa.load(file_path, sr=TARGET_SR, mono=True)

    target_samples = int(TARGET_DURATION * sr)

    if len(y) > target_samples:
        y = y[:target_samples]
    elif len(y) < target_samples:
        pad_width = target_samples - len(y)
        y = np.pad(y, (0, pad_width), mode="constant")

    return y, sr
