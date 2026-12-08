# Image comparison and composition structure

## Two ways to use the collection

Open [the gallery](../index.html) to compare the saved display images without installing a processing application. Use [composition.py](../src/composition.py) when you already have aligned display arrays and want to reproduce one composition equation. The gallery displays retained results; the small numerical module handles the documented composition operations.

```mermaid
flowchart LR
  P[Saved display images] --> G[Offline gallery and image viewer]
  A[Aligned local display arrays] --> V[Shape and finite-value checks]
  V --> C[Selected composition equation]
  C --> O[New NPZ output and numerical record]
  O --> R[Inspect range, bright regions and colour transitions]
  G --> R
```

## File responsibilities

| File or directory | Purpose |
| --- | --- |
| [index.html](../index.html) and [style.css](../style.css) | Browser presentation and comparison of the included local images |
| [images/](../images/) | Presentation copies of the retained processing experiments |
| [src/composition.py](../src/composition.py) | NumPy composition functions and the NPZ command-line interface |
| [tests/test_composition.py](../tests/test_composition.py) | Small deterministic checks of equations, channel behaviour, invalid inputs and output preservation |
| [processing.md](processing.md) | The underlying processing choices, equations and relation to the native applications |
| [image-records.json](image-records.json) | Identities and measurements for the retained images |

## Why the inputs are explicit

The tone operation receives a prepared large-scale difference. The screen operation receives the original display, reference starless display and replacement starless display. Supplying those roles separately lets a reviewer compare the intended change with its effect on stars, bright regions and background. A common gain or opacity acts consistently across RGB channels.

Outputs go to a new path so one comparison does not overwrite another. The module reports numerical range and preservation checks; visual acceptance still involves inspecting the displayed image. The full Siril or PixInsight workflow is described in the processing notes rather than hidden inside these small composition functions.
