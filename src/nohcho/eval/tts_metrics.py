"""Lightweight, reference-free TTS sanity metrics.

These are NOT quality scores — perceptual quality for Chechen must come from
native-speaker MOS ratings (see eval/listening_template). These catch broken
synthesis: silence, clipping, implausible speaking rate.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AudioCheck:
    duration_s: float
    peak: float
    rms: float
    chars_per_second: float
    is_silent: bool
    is_clipping: bool


def check_waveform(samples, sample_rate: int, text: str) -> AudioCheck:
    import numpy as np

    arr = np.asarray(samples, dtype="float32")
    if arr.ndim != 1 or arr.size == 0:
        raise ValueError("expected non-empty 1-D waveform")

    duration = arr.size / sample_rate
    peak = float(np.max(np.abs(arr)))
    rms = float(np.sqrt(np.mean(arr**2)))
    cps = (len(text) / duration) if duration > 0 else 0.0
    return AudioCheck(
        duration_s=round(duration, 3),
        peak=round(peak, 4),
        rms=round(rms, 4),
        chars_per_second=round(cps, 2),
        is_silent=rms < 1e-3,
        is_clipping=peak >= 0.999,
    )
