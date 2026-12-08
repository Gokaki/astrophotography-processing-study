# Processing choices

## M42: broad RGB tone transfer

The starting material included an existing HaRGB image and RGB starless alternatives with different treatments of the bright and faint regions. The processing trial formed an RGB tone difference and applied a Gaussian filter to that difference alone. The requested Gaussian sigma was 45.15616442179672 pixels. The existing Ha increment and support were retained.

The final display equation was:

`result = gain * (existing_HaRGB_display + large_scale_RGB_tone_difference)`

The reference display used the same gain, `0.9175589038932794`. This lets the gallery compare the two on a common gain. The saved native result had zero nonfinite samples and zero samples outside `[0, 1]`; the maximum absolute error against the recorded equation was `2.980232227667301e-08`.

The original Siril trial checked the Gaussian operation with an impulse and signed constant arrays. The measured sigma was 45.133689829567096 pixels. Smoothing the RGB tone difference kept the existing HaRGB base's fine structure. Inspect the stars and transitions when comparing the displays.

Prepare and filter the RGB tone difference before passing it to `transfer_tone`. The function combines that difference with the existing display using the selected common gain.

## M77: change a starless display with a fixed RGB screen contribution

The processing work combined luminance and RGB information, explored HistogramTransformation and asinh display alternatives, and recomposed the starless display. Let `B` be the original RGB display, `N` its reference starless display, and `F` the replacement starless display. The retained screen factor is `(1-B)/(1-N)`, giving:

`C = B + (F-N) * (1-B)/(1-N)`

The native implementation retained `B` where any channel of `1-N` was at most `1e-7`. For the saved M77 natural-HT result, the recorded saturated-reference count was zero, the maximum absolute equation error was `3.1325079863364635e-08`, and there were 46 samples below zero out of 165,318,846 component samples. The minimum was approximately `-0.00174772`; the maximum was approximately `0.99998021`. The PNG is a display rendering of that FITS result.

Quantitative stellar and background acceptance is pending. The equation applies to the nonlinear display arrays used in this trial.

## Common RGB opacity

An extra saturation proposal can place individual channels outside the available display range. The original processing code calculated a per-pixel opacity shared by all RGB channels, bounded by each channel's headroom. This collection includes the same bounded-opacity calculation in an independently callable function. It keeps the direction of the proposed RGB change and decreases its magnitude where the range requires it.

## Sources and software

The M42 and M77 measurements above come from the native trials and delivery records of 5 December 2026. The gallery keeps their saved previews unchanged. The portable NumPy module contains the composition equations; its small-array checks are separate from those full-image measurements.

Tools used in the original processing work include [Siril](https://siril.org/), [PixInsight](https://pixinsight.com/), Python and NumPy. PixInsight is developed by Pleiades Astrophoto and its contributors. Access to the native applications and any separately licensed processing tools is required for the corresponding native operations.
