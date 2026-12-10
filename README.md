# Astrophotography processing study

Compare saved M42 and M77 processing experiments, then try the composition equations on small prepared RGB arrays. I wanted to reveal faint structure while keeping bright regions, colour transitions and stars useful to look at.

Open [the offline gallery](index.html) to inspect the saved images. It loads the local photographs and comparison controls from this directory.

![M42 large-scale tone experiment](images/m42-large-scale-tone.png)

## Compare the saved experiments

For M42, move the divider between the HaRGB reference and broad-tone result. Both use the same RGB gain. Choose **Image pixels** to inspect saved pixel detail, then scroll to a region and switch between **Reference** and **Experiment** while keeping its position. **Fit width** resets the view. Inspect the core, faint extensions and transitions around stars.

For M77, compare the full field and saved detail to examine the luminance/colour composition. Quantitative stellar and background acceptance remains pending for that experiment.

| Reference | Alternative |
| --- | --- |
| ![M42 reference at the comparison gain](images/m42-reference.png) | ![M42 broad RGB tone transferred onto the HaRGB display](images/m42-large-scale-tone.png) |
| ![M77 luminance and colour experiment](images/m77-luminance-colour.png) | ![Detail of the same M77 experiment](images/m77-detail.png) |

These are nonlinear display images. Use the [processing notes](docs/processing.md) for equations and measurements, and [image records](docs/image-records.json) for the saved files' identities. The original linear images and native scripts are retained separately.

## Try a composition

Use Python with NumPy installed. From the repository root:

```sh
python -m pip install -r requirements.txt

# Create a small synthetic prepared input, check it, then change the common gain.
python src/composition.py sample tone outputs/tone-input.npz
python src/composition.py tone outputs/tone-input.npz --check-only
python src/composition.py tone outputs/tone-input.npz outputs/tone-result.npz --gain 0.8
```

The sample has shape `(3, 32, 48)` and contains synthetic display arrays. The result NPZ contains `image` and a JSON `report` with the chosen gain, input hash, array ranges and resource estimate. Each output path must be new. Use another filename to compare a different setting.

To try replacement of a starless display:

```sh
python src/composition.py sample screen outputs/screen-input.npz
python src/composition.py screen outputs/screen-input.npz --check-only
python src/composition.py screen outputs/screen-input.npz outputs/screen-result.npz --epsilon 1e-7
```

`screen` keeps the base pixel in all channels when a reference denominator is at most `epsilon`. The report counts those guarded pixels. Run `python src/composition.py tone --help` or `screen --help` for the relevant parameters.

### Prepare your own inputs

Align the arrays on the same pixel grid before composition. Use finite floating-point values with channel-first shape `(3, height, width)`; all required arrays must have the same shape.

| Operation | Required NPZ arrays | Preparation |
| --- | --- | --- |
| `tone` | `base`, `difference` | Supply the existing display and an already filtered broad RGB tone difference |
| `screen` | `base`, `reference`, `replacement` | Supply the original RGB display, its reference starless display and a replacement starless display |

The M42 trial filtered the tone difference before composition. Prepare that difference and any starless images with your chosen processing tools, then pass the finished arrays to the CLI. The retained example gain was `0.9175589038932794`; choose a gain for your own prepared input.

`--check-only` reviews required keys, shape, type, finite samples and numerical ranges before you choose an output. Missing arrays produce their names and the required inputs. Values outside `0..1` are reported and retained in the numerical result.

### Choose a working-memory budget

The CLI reads NPY member headers inside the NPZ before loading the arrays. It estimates full-array input buffers and float64 temporaries, with 64 MiB overhead, and compares the estimate with `--memory-limit-mib` (default: 512). For example:

```sh
python src/composition.py tone outputs/tone-input.npz --check-only --memory-limit-mib 256
```

If the estimate exceeds your budget, use a smaller prepared crop or select a budget that fits available RAM. NPZ members are decompressed into memory when read; the command uses sequential NumPy calculations. The estimate is a preflight check rather than a process memory cap. Output-space checks allow for the float64 result and NPZ overhead.

## Processing choices

The M42 experiment smooths the RGB tone difference while retaining the existing HaRGB base's fine structure. A common gain keeps reference and result comparable. The M77 screen equation keeps a fixed RGB screen contribution while replacing the starless display. [composition.py](src/composition.py) also exposes a common-channel bounded-opacity function for proposals that exceed the available display range.

Follow [the module and data flow](docs/architecture.md) to connect these inputs, equations and outputs. Compare the numerical range with the displayed result, especially around bright regions, stars and background transitions.

## Project work

I set the image-processing goals, designed the processing and image-comparison workflow, compared alternatives and directed revisions. AI helped me write and check scripts, carry out repeatable steps in Siril and PixInsight, and keep processing records. For M42, I asked for different treatment of bright and faint nebulosity, then compared the broad RGB tone transfer onto the existing HaRGB work. The source-derived headers record an RC12 telescope and QHY600M camera. [Contributions and tools](docs/contributions.md) describe the roles and acquisition context.

## Checks and files

```sh
python -m unittest discover -s tests -v

# Optional: comparison-control logic checks with Node.js.
node --test tests/test_comparison.cjs
```

The small-array tests check the RGB equations, saturated-reference guard, shared opacity, parameter handling, input/resource errors, saved metadata and preservation of existing outputs. The Node checks exercise comparison state, shared scroll position, view reset and missing/mismatched-image messages in a small DOM test fixture. Full-image measurements from the original native trials are recorded separately in the processing notes.

- `index.html` and `style.css`: local image comparison and gallery.
- `images/`: unchanged PNG presentation copies.
- `src/composition.py`: numerical functions and NPZ CLI.
- `tests/`: equation and first-use checks.
- `docs/`: methods, image records and contributions.

The images, project code and third-party tools retain their respective ownership. The collection's publication license remains to be selected.
