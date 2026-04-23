"""
feature_extractor.py
Trích xuất 4 đặc trưng âm thanh từ file .wav:
  1. ZCR  (Zero-Crossing Rate)       — tần suất đổi dấu tín hiệu
  2. RMSE (Root Mean Square Energy)  — năng lượng âm thanh trung bình
  3. Spectral Centroid               — trọng tâm phổ tần số
  4. Spectral Bandwidth              — độ rộng phổ tần số
"""
import numpy as np
import librosa
from audio_utils import load_and_normalize


def extract_features(file_path: str) -> dict:
    """
    Trả về dict chứa 4 đặc trưng (giá trị trung bình theo frame).
    """
    y, sr = load_and_normalize(file_path)

    # 1. Zero-Crossing Rate
    zcr = librosa.feature.zero_crossing_rate(y)
    zcr_mean = float(np.mean(zcr))

    # 2. Root Mean Square Energy
    rmse = librosa.feature.rms(y=y)
    rmse_mean = float(np.mean(rmse))

    # 3. Spectral Centroid
    centroid = librosa.feature.spectral_centroid(y=y, sr=sr)
    centroid_mean = float(np.mean(centroid))

    # 4. Spectral Bandwidth
    bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr)
    bandwidth_mean = float(np.mean(bandwidth))

    return {
        "zcr": zcr_mean,
        "rmse": rmse_mean,
        "centroid": centroid_mean,
        "bandwidth": bandwidth_mean,
    }


def extract_features_detailed(file_path: str) -> dict:
    """
    Trả về cả giá trị theo từng frame (để visualize waveform + features).
    """
    y, sr = load_and_normalize(file_path)
    hop_length = 512

    zcr = librosa.feature.zero_crossing_rate(y, hop_length=hop_length)
    rmse = librosa.feature.rms(y=y, hop_length=hop_length)
    centroid = librosa.feature.spectral_centroid(y=y, sr=sr, hop_length=hop_length)
    bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr, hop_length=hop_length)

    # Timestamps tương ứng với mỗi frame
    frames = np.arange(zcr.shape[1])
    times = librosa.frames_to_time(frames, sr=sr, hop_length=hop_length).tolist()

    return {
        "summary": {
            "zcr": float(np.mean(zcr)),
            "rmse": float(np.mean(rmse)),
            "centroid": float(np.mean(centroid)),
            "bandwidth": float(np.mean(bandwidth)),
        },
        "timeseries": {
            "times": times,
            "zcr": zcr[0].tolist(),
            "rmse": rmse[0].tolist(),
            "centroid": centroid[0].tolist(),
            "bandwidth": bandwidth[0].tolist(),
        },
        "waveform": {
            # Downsample waveform để gửi về FE (tối đa 2000 điểm)
            "samples": _downsample(y, 2000).tolist(),
            "sample_rate": sr,
            "duration": len(y) / sr,
        },
    }


def _downsample(signal: np.ndarray, target_len: int) -> np.ndarray:
    if len(signal) <= target_len:
        return signal
    step = len(signal) // target_len
    return signal[::step][:target_len]
