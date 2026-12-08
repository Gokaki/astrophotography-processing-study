"""Numerical invariants for the extracted image-composition equations."""
from pathlib import Path
import subprocess
import sys
import unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from composition import screen_recompose, transfer_tone, bounded_opacity


class CompositionChecks(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(20261205)

    def test_screen_retains_original_stellar_screen_component(self):
        reference = self.rng.uniform(0, .7, size=(3, 12, 15))
        stars = self.rng.uniform(0, .9, size=reference.shape)
        base = 1 - (1 - reference) * (1 - stars)
        replacement = self.rng.uniform(0, .9, size=reference.shape)
        result, guarded = screen_recompose(base, reference, replacement)
        expected = 1 - (1 - replacement) * (1 - stars)
        np.testing.assert_allclose(result, expected, rtol=0, atol=5e-16)
        self.assertEqual(guarded, 0)

    def test_saturated_reference_keeps_all_base_channels(self):
        reference = np.full((3, 2, 4), .2)
        reference[1, 0, 2] = 1
        base = np.full_like(reference, .6)
        result, guarded = screen_recompose(base, reference, np.zeros_like(base))
        np.testing.assert_array_equal(result[:, 0, 2], base[:, 0, 2])
        self.assertEqual(guarded, 1)

    def test_identity_replacement_retains_base(self):
        base = self.rng.random((3, 4, 7))
        reference = self.rng.random(base.shape)
        result, _ = screen_recompose(base, reference, reference)
        np.testing.assert_array_equal(result, base)

    def test_shared_opacity_preserves_rgb_change_direction(self):
        baseline = self.rng.uniform(.01, .99, size=(3, 10, 9))
        proposal = self.rng.uniform(-2, 3, size=baseline.shape)
        alpha = bounded_opacity(baseline, proposal)
        result = baseline + alpha * (proposal - baseline)
        self.assertGreaterEqual(result.min(), 0)
        self.assertLessEqual(result.max(), 1)
        np.testing.assert_array_equal(alpha.shape, baseline.shape[1:])

    def test_tone_uses_same_gain_for_each_channel(self):
        base = np.ones((3, 2, 3)) * .25
        difference = np.ones_like(base) * .1
        np.testing.assert_allclose(transfer_tone(base, difference, .8), .28)

    def test_invalid_arrays_rejected(self):
        good = np.zeros((3, 2, 2))
        for bad in [np.zeros((2, 2)), np.zeros((3, 3, 2)), np.full_like(good, np.nan)]:
            with self.assertRaises(ValueError):
                screen_recompose(good, good, bad)

    def test_existing_output_is_preserved(self):
        # Retain the fixture and sentinel in the ignored output directory.
        directory = Path(__file__).resolve().parents[1] / "outputs" / "cli-check"
        directory.mkdir(parents=True, exist_ok=True)
        fixture = directory / "input.npz"
        if not fixture.exists():
            with fixture.open("xb") as f:
                np.savez(f, base=np.zeros((3, 2, 2)), difference=np.zeros((3, 2, 2)))
        target = directory / "preserved.npz"
        if not target.exists():
            target.write_bytes(b"preserve this file")
        before = target.read_bytes()
        script = Path(__file__).resolve().parents[1] / "src" / "composition.py"
        result = subprocess.run([sys.executable, str(script), "tone", str(fixture), str(target)], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(target.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
