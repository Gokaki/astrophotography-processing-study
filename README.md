# Astrophotography processing study

I use astronomical images to explore a practical image-processing problem: how can I reveal faint structure while keeping bright regions and stars useful to look at? This collection shows saved M42 and M77 processing experiments from December 2026.

Open [the offline gallery](index.html) for the images and the M42 comparison. The photographs load from this directory; the gallery has no external libraries or services.

![M42 large-scale tone experiment](images/m42-large-scale-tone.png)


## How the files work together

Follow [the implementation and data flow](docs/architecture.md) from local input through processing to the output you inspect.

## Follow a processing decision from image to equation

This collection is for an astrophotographer comparing finishing alternatives, or a developer who wants to inspect the numerical composition behind a saved display. The practical question is whether a change makes faint nebulosity or galaxy structure easier to see while keeping the bright region, colour transitions and stars acceptable. The gallery is the first step; the numerical code is useful when the reader already has aligned, prepared arrays.

1. Open [the offline gallery](index.html). Compare the M42 reference and large-scale-tone result at the same display gain, then inspect the bright core, faint extensions and star transitions. All images load locally.
2. Inspect the M77 luminance/colour rendering and its detail view. The retained record still calls for quantitative stellar/background acceptance, so this remains a processing experiment.
3. Read [the processing notes](docs/processing.md) to identify which arrays enter the composition. Prepare an NPZ with those arrays, use the CLI below with a new output path, and compare its output diagnostics with the visual result.

| Saved reference | Saved alternative |
| --- | --- |
| ![M42 reference display at the comparison gain](images/m42-reference.png) | ![M42 large-scale RGB tone transferred onto the retained HaRGB display](images/m42-large-scale-tone.png) |
| ![M77 luminance and colour processing experiment](images/m77-luminance-colour.png) | ![Detail of the retained M77 processing experiment](images/m77-detail.png) |

The pictures are the existing presentation copies. Their native processing records and source identities are described in [image records](docs/image-records.json); the portable CLI operates on arrays supplied by the reader.

| Prepared input | Action | Output to examine |
| --- | --- | --- |
| Existing HaRGB display and an already filtered RGB tone difference | Run `tone` with the selected common gain | New composed display array and range diagnostics |
| Original RGB display, reference starless display and replacement starless display | Run `screen` | New recomposed array, with saturated-reference handling recorded |
| RGB base and a proposed colour change, when calling the numerical functions | Bound the change with one opacity shared by the RGB channels | A reduced change that respects available channel headroom |

### Choices that support comparison and revision

In the M42 trial, smoothing only the tone difference lets the existing HaRGB base retain its fine structure. Applying the same gain to the reference and result makes a broad brightness change less likely to obscure the comparison. The M77 equation preserves a fixed RGB screen contribution while changing the starless display; its saturation guard makes the exceptional denominator case explicit. New output paths keep one experiment from overwriting the reference used to judge it.

These choices make a requested visual revision traceable to an input, equation and saved result. They do not turn nonlinear display arrays into calibrated photometric measurements. The project owner's contribution was setting those visual goals, comparing alternatives and selecting revisions; the existing contribution section below describes the implementation assistance and original acquisition context.

## My work

I set the visual goals, compared processing alternatives, inspected the results and asked for revisions. I used AI-assisted development to organise local Siril and PixInsight workflows and retain the processing records. In the M42 experiment I asked for different treatment of the bright and faint regions, then compared a transfer of the broad RGB tone difference onto the existing HaRGB image. The photographs and original scripts remain separate from these presentation copies.

The source-derived image headers record an RC12 telescope and QHY600M camera. The examples below demonstrate my processing and workflow work with the retained material.

## Experiments

| Image | Processing choice | What to inspect |
|---|---|---|
| M42 | Transfer the broad RGB tone difference onto an existing HaRGB display, then apply a common RGB gain to the reference and result | Core brightness, faint nebulosity, colour transitions and star appearance |
| M77 | Combine luminance and colour information, then change the starless display while retaining the RGB screen contribution | Galaxy structure, background and the transition around the bright central region |

Both examples are saved display experiments. The M77 record still calls for quantitative stellar and background review. These nonlinear displays are for visual comparison; the linear source images are retained separately.

## Code and checks

[`src/composition.py`](src/composition.py) makes the composition equations used in the retained experiments available as NumPy functions and a small command-line tool. It accepts already aligned, already prepared display arrays. The complete native processing workflow, including star removal and Siril transformations, is described in [the processing notes](docs/processing.md).

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python src/composition.py --help
```

An input NPZ for `screen` contains `base`, `reference` and `replacement`. An input NPZ for `tone` contains `base` and `difference`, where `difference` is the previously filtered large-scale RGB tone difference. Arrays have shape `(3, height, width)` and finite floating values.

```sh
python src/composition.py screen example.npz outputs/screen-result.npz
python src/composition.py tone example-tone.npz outputs/tone-result.npz --gain 0.9175589038932794
```

The output path must be new. The tool records the output range and the saturated-reference pixels retained unchanged by the screen operation. Small deterministic tests check the RGB equation, saturation guard, common-channel gamut opacity and rejection of invalid inputs. The saved full-image native checks are documented separately from these new small-array checks.

See [image records](docs/image-records.json) for hashes and retained processing measurements, and [contributions and tools](docs/contributions.md) for the division of work.

## Files

- `index.html`: offline comparison and image detail viewer.
- `images/`: unchanged PNG presentation copies.
- `src/composition.py`: reusable numerical composition functions and NPZ command-line interface.
- `tests/`: deterministic numerical and output-preservation checks.
- `docs/`: processing explanation, image records and contribution notes.

The images, original application code and third-party tools retain their respective ownership. A publication licence for this collection is to be selected during the owner's review.
