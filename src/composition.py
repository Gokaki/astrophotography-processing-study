"""Portable composition equations extracted from the retained processing trials.

Inputs are prepared nonlinear RGB displays with channel-first shape (3, H, W).
The native preprocessing steps are described in docs/processing.md.
"""

from pathlib import Path
import argparse
import json
import math
import numpy as np


def _rgb(*arrays):
    converted = [np.asarray(array, dtype=np.float64) for array in arrays]
    shape = converted[0].shape
    if len(shape) != 3 or shape[0] != 3 or min(shape[1:]) == 0:
        raise ValueError("Expected RGB arrays of shape (3, height, width)")
    if any(array.shape != shape for array in converted):
        raise ValueError("RGB arrays must have matching shapes")
    if any(not np.isfinite(array).all() for array in converted):
        raise ValueError("RGB arrays must contain finite samples")
    return converted


def screen_recompose(base, reference, replacement, epsilon=1e-7):
    """Keep the recorded RGB screen factor while replacing a starless display.

    Pixels with a saturated reference channel keep the original base in all
    channels. Values outside 0..1 are retained for subsequent inspection.
    """
    base, reference, replacement = _rgb(base, reference, replacement)
    if not math.isfinite(epsilon) or not 0 < epsilon < 1:
        raise ValueError("epsilon must be finite and between zero and one")
    valid = np.min(1 - reference, axis=0) > epsilon
    factor = np.zeros_like(base)
    np.divide(1 - base, 1 - reference, out=factor, where=valid[None, :, :])
    result = base + (replacement - reference) * factor
    return result, int((~valid).sum())


def transfer_tone(base, large_scale_difference, gain=1.0):
    """Transfer an already filtered RGB tone difference with one common gain."""
    base, difference = _rgb(base, large_scale_difference)
    if not math.isfinite(gain) or gain <= 0:
        raise ValueError("gain must be finite and positive")
    return gain * (base + difference)


def bounded_opacity(baseline, proposal):
    """Find a shared RGB opacity within the baseline's available 0..1 range."""
    baseline, proposal = _rgb(baseline, proposal)
    if baseline.min() < 0 or baseline.max() > 1:
        raise ValueError("The baseline must be within 0..1")
    delta = proposal - baseline
    upper = np.full_like(delta, np.inf)
    lower = np.full_like(delta, np.inf)
    np.divide(1 - baseline, delta, out=upper, where=delta > 0)
    np.divide(-baseline, delta, out=lower, where=delta < 0)
    alpha = np.clip(np.minimum(upper, lower).min(axis=0), 0, 1).astype(np.float32)
    return np.nextafter(alpha, np.zeros_like(alpha))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["screen", "tone"])
    parser.add_argument("input", type=Path, help="NPZ containing prepared RGB arrays")
    parser.add_argument("output", type=Path, help="New NPZ output path")
    parser.add_argument("--gain", type=float, default=1.0)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("The output path already exists")
    with np.load(args.input, allow_pickle=False) as inputs:
        if args.operation == "screen":
            result, guarded = screen_recompose(inputs["base"], inputs["reference"], inputs["replacement"])
        else:
            result = transfer_tone(inputs["base"], inputs["difference"], args.gain)
            guarded = 0
    report = {"operation": args.operation, "shape": list(result.shape),
              "minimum": float(result.min()), "maximum": float(result.max()),
              "below_zero": int((result < 0).sum()), "above_one": int((result > 1).sum()),
              "guarded_reference_pixels": guarded}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as output:
        np.savez_compressed(output, image=result, report=json.dumps(report))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
