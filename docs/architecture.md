# Image comparison and composition structure

## Two ways to use the collection

Open [the gallery](../index.html) to compare the saved display images. Use [composition.py](../src/composition.py) to check and compose aligned local display arrays. Its `sample` command creates a small synthetic starting input; `tone` and `screen` expose the composition parameters.

```mermaid
flowchart LR
  P[Saved display images] --> G[Offline gallery and image viewer]
  A[Aligned local display arrays] --> H[Array headers and memory budget]
  H --> V[Shape and finite-value checks]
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
| [tests/test_composition.py](../tests/test_composition.py) and [test_cli_usage.py](../tests/test_cli_usage.py) | Equation checks and the sample/check/edit/save path, including invalid inputs and output preservation |
| [processing.md](processing.md) | The underlying processing choices, equations and relation to the native applications |
| [image-records.json](image-records.json) | Identities and measurements for the retained images |

## Why the inputs are explicit

Prepare the tone difference before `tone`, and supply the original, reference starless and replacement starless displays separately for `screen`. Each operation has parameter help and a `--check-only` path. The CLI reads array headers to check keys, matching shape and float type before loading samples. It estimates full-array memory use against the selected budget, then checks finite values and reports each input's range.

Save each experiment to a new path. The NPZ contains the result and a JSON report with parameters, input hash, numerical ranges and guarded-reference count. Inspect the result around stars, bright regions and background transitions. See [processing choices](processing.md) for the Siril and PixInsight steps that produced the saved examples.
