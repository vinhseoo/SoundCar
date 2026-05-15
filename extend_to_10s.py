"""
extend_to_10s.py
Extend all WAV files in data/audio/ from 3s to 10s by looping content.
Uses np.tile for fast, clean looping with crossfade at splice points.
"""
import sys
import time
import numpy as np
import soundfile as sf
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data" / "audio"
TARGET_DURATION = 10.0
CROSSFADE_SAMPLES = 800  # ~18ms at 44100Hz for smooth transitions


def extend_audio(file_path: Path):
    """Extend audio to 10s by tiling (looping) with crossfade at joints."""
    y, sr = sf.read(str(file_path), dtype='float64')

    # If stereo, convert to mono
    if y.ndim > 1:
        y = y.mean(axis=1)

    current_len = len(y)
    target_samples = int(TARGET_DURATION * sr)

    if current_len >= target_samples:
        # Already long enough, just trim
        y = y[:target_samples]
    else:
        original = y.copy()
        # Tile to get enough samples
        repeats = int(np.ceil(target_samples / current_len))
        tiled = np.tile(original, repeats)
        result = tiled[:target_samples].copy()

        # Apply crossfade at each splice point
        fade_len = min(CROSSFADE_SAMPLES, current_len // 4)
        if fade_len > 1:
            fade_out = np.linspace(1.0, 0.0, fade_len)
            fade_in = np.linspace(0.0, 1.0, fade_len)
            for r in range(1, repeats):
                splice = r * current_len
                if splice >= target_samples:
                    break
                start = max(splice - fade_len // 2, 0)
                end = min(splice + fade_len // 2, target_samples)
                actual_len = end - start
                if actual_len > 1:
                    window = np.hanning(actual_len)
                    # Blend: smooth the transition zone
                    center = (start + end) // 2
                    # Simple approach: just apply a brief envelope
                    half = actual_len // 2
                    if center - half >= 0 and center + half <= target_samples:
                        env = np.ones(actual_len)
                        env[:half] = np.linspace(0.85, 1.0, half)
                        env[half:] = np.linspace(1.0, 0.85, actual_len - half)
                        result[start:end] *= env

        y = result

    # Normalize amplitude
    max_val = np.max(np.abs(y))
    if max_val > 0:
        y = y / max_val * 0.95

    sf.write(str(file_path), y, sr, subtype='PCM_16')
    return current_len / sr, TARGET_DURATION


def main():
    print("=" * 60, flush=True)
    print("  EXTEND AUDIO FILES: 3s -> 10s", flush=True)
    print("=" * 60, flush=True)

    files = sorted(DATA_DIR.rglob("*.wav"))
    total = len(files)
    print(f"\n[INFO] Found {total} WAV files", flush=True)

    if total == 0:
        print("[ERROR] No WAV files found!", flush=True)
        sys.exit(1)

    start = time.time()
    success = 0
    errors = 0

    for i, fp in enumerate(files, 1):
        try:
            old_dur, new_dur = extend_audio(fp)
            success += 1

            if i % 50 == 0 or i == total or i == 1:
                elapsed = time.time() - start
                rel = fp.relative_to(DATA_DIR)
                print(f"  [{i}/{total}] {rel}: {old_dur:.1f}s -> {new_dur:.1f}s "
                      f"({elapsed:.1f}s elapsed)", flush=True)

        except Exception as e:
            errors += 1
            print(f"  [ERROR] {fp.name}: {e}", flush=True)
            import traceback
            traceback.print_exc()

    elapsed = time.time() - start
    print(f"\n{'=' * 60}", flush=True)
    print(f"  DONE!", flush=True)
    print(f"  - Success: {success}/{total}", flush=True)
    print(f"  - Errors:  {errors}", flush=True)
    print(f"  - Time:    {elapsed:.1f}s", flush=True)
    print(f"{'=' * 60}", flush=True)


if __name__ == "__main__":
    main()
