# Astrophotography processing study

[English](#english) | [日本語](#japanese) | [中文](#chinese)

<a id="english"></a>

I want to bring out faint structure and colour in telescope images while keeping bright regions and stars readable. My local automated processing workflow connects calibration, frame selection, alignment and grouped stacking with multi-band composition, colour calibration, stretching and image review. This repository shares selected pictures, comparisons and composition equations from that work. The related [AstroFlow workbench](https://github.com/Gokaki/astroflow-local-workbench) contains the workflow software and interface work from the same photographic project.

I choose the appearance and quality requirements, compare alternatives and direct revisions. For example, I check how a change reveals faint nebulosity while affecting bright cores, stars and transitions in the background. AI helps me research processing methods, write and check scripts, use Siril and PixInsight for repeated steps, and keep the results and processing records.

Open [the offline gallery](index.html) to compare the saved nonlinear display images, or try the selected composition equations on small prepared RGB arrays with the Python CLI below. The examples provide pictures and numerical operations to inspect; the broader local workflow and its operating requirements are described in AstroFlow.

This processing study has been ongoing since April 2026. I also work with friends on remote observatories in Ningxia (since April 2024) and Yunnan (since November 2025), contributing to observing-target discussions, equipment operation and data management. The image records below identify the saved processing examples.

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

For M42, I asked for different treatment of bright and faint nebulosity, then compared the broad RGB tone transfer onto the existing HaRGB image, which combines Hα data with RGB. The source-derived headers record an RC12 telescope and QHY600M camera. [Contributions and tools](docs/contributions.md) describe the roles and acquisition context.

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

<a id="japanese"></a>

## 日本語

望遠鏡の撮影画像で、明るい領域や星の見え方を保ちながら、淡い構造や色を引き出したいと考えています。ローカルの自動処理ワークフローでは、キャリブレーション、選別、位置合わせ、グループごとのスタッキングから、複数の波長帯の画像の合成、色較正、ストレッチ、画像の確認までをつないでいます。このリポジトリでは、その作業から選んだ画像、比較、合成式を公開しています。同じ天体写真プロジェクトの処理ソフトウェアと操作画面の開発は、関連する[AstroFlowワークベンチ](https://github.com/Gokaki/astroflow-local-workbench#japanese)に収録しています。

私は見せ方と品質の条件を定め、処理案を比較して修正を指示します。例えば、淡い星雲の構造を見えるようにした変更が、明るい中心部、星、背景の移り変わりにどう影響するかを確認します。AIは処理手法の調査、スクリプトの作成・確認、SirilやPixInsightを使う反復作業、結果と処理記録の整理に活用しています。

[オフラインギャラリー](index.html)で保存済みの非線形表示画像を比較できます。また、下記のPython CLIで、準備済みの小さなRGB配列を使って合成式を試せます。これらは画像と数値処理を確かめるために選んだ例です。より広いローカル処理の流れと必要な環境はAstroFlowで説明しています。

この画像処理の検討は2026年4月から続けています。また、友人と寧夏（2024年4月から）および雲南（2025年11月から）の遠隔天文台に取り組み、観測対象の検討、機器の操作、データ管理に携わっています。以下の画像記録で、保存した処理例を特定できます。

![M42の大きなスケールの階調を変える実験](images/m42-large-scale-tone.png)

### 保存済みの実験を比較する

M42では、HaRGBの基準画像と広いスケールの階調を適用した結果の間で、仕切りを動かしてください。両方に同じRGBゲインを使っています。**Image pixels** を選ぶと、保存された画素の細部を確認できます。見たい領域までスクロールし、その位置を保ったまま **Reference** と **Experiment** を切り替えられます。**Fit width** で表示をリセットします。中心部、淡い広がり、星の周囲の移り変わりを確認してください。

M77では、全体像と保存済みの拡大部分を比較し、輝度と色情報の合成を確認してください。この実験では、星と背景の定量的な受け入れ判定は未完了です。

| 基準 | 別の処理案 |
| --- | --- |
| ![比較用ゲインを適用したM42の基準画像](images/m42-reference.png) | ![広いスケールのRGB階調をHaRGB表示画像に適用したM42](images/m42-large-scale-tone.png) |
| ![M77の輝度と色の合成実験](images/m77-luminance-colour.png) | ![同じM77実験の拡大部分](images/m77-detail.png) |

これらは非線形の表示画像です。式と測定値は[処理ノート](docs/processing.md#japanese)、保存ファイルを特定する情報は[画像記録](docs/image-records.json)を参照してください。元の線形画像とネイティブスクリプトは別途保管しています。

### 合成を試す

NumPyをインストールしたPythonを使います。リポジトリのルートで実行してください。

```sh
python -m pip install -r requirements.txt

# Create a small synthetic prepared input, check it, then change the common gain.
python src/composition.py sample tone outputs/tone-input.npz
python src/composition.py tone outputs/tone-input.npz --check-only
python src/composition.py tone outputs/tone-input.npz outputs/tone-result.npz --gain 0.8
```

サンプルの形状は `(3, 32, 48)` で、人工的に作った表示配列が入っています。結果のNPZには `image` とJSON形式の `report` が入り、選択したゲイン、入力ハッシュ、配列の値域、リソースの推定値を記録します。出力には毎回新しいパスを使ってください。別の設定と比較する際は、ファイル名を変えます。

星なし表示画像の置換を試すには、次を実行します。

```sh
python src/composition.py sample screen outputs/screen-input.npz
python src/composition.py screen outputs/screen-input.npz --check-only
python src/composition.py screen outputs/screen-input.npz outputs/screen-result.npz --epsilon 1e-7
```

`screen` は、参照値から求める分母が `epsilon` 以下になる画素で、全チャンネルの元の値を保持します。レポートには、この保護が働いた画素数を記録します。関連するパラメーターは `python src/composition.py tone --help` または `screen --help` で確認できます。

#### 自分の入力を準備する

合成前に、配列を同じ画素グリッドに位置合わせしてください。チャンネルを先頭の軸とする形状 `(3, height, width)` で、有限の浮動小数点値を使います。必要な配列はすべて同じ形状にしてください。

| 操作 | 必要なNPZ配列 | 準備 |
| --- | --- | --- |
| `tone` | `base`, `difference` | 既存の表示画像と、フィルター処理済みの広いスケールのRGB階調差分を用意 |
| `screen` | `base`, `reference`, `replacement` | 元のRGB表示画像、その基準となる星なし表示画像、置換用の星なし表示画像を用意 |

M42の試行では、合成前に階調差分をフィルター処理しました。使用する処理ツールで差分と必要な星なし画像を準備し、完成した配列をCLIに渡してください。保存例のゲインは `0.9175589038932794` でした。自分の準備済み入力に合わせてゲインを選んでください。

`--check-only` は、出力先を選ぶ前に、必要なキー、形状、型、サンプル値の有限性、数値の範囲を確認します。必要な配列がない場合は、その名前と必要な入力を表示します。`0..1` の範囲外の値は報告され、数値結果にも保持されます。

#### 作業メモリの予算を選ぶ

CLIは配列を読み込む前に、NPZ内のNPYメンバーのヘッダーを読みます。配列全体の入力バッファーとfloat64の一時配列に、64 MiBのオーバーヘッドを加えた使用量を推定し、`--memory-limit-mib`（既定値：512）と比較します。例：

```sh
python src/composition.py tone outputs/tone-input.npz --check-only --memory-limit-mib 256
```

推定値が予算を超えた場合は、より小さな切り抜きを準備するか、利用可能なRAMに収まる予算を指定してください。NPZメンバーは読み込み時にメモリへ展開されます。コマンドはNumPyによる逐次計算を行います。推定値は実行前の確認に使うもので、プロセスのメモリ使用量に上限を強制するものではありません。出力領域の検査では、float64の結果とNPZのオーバーヘッドを見込みます。

### 処理上の選択

M42の実験では、RGBの階調差分を平滑化し、既存のHaRGB画像の微細構造を保持しています。基準画像と結果に共通のゲインを使い、比較できるようにしています。M77のスクリーン合成式では、RGBのスクリーン合成成分を固定して星なし表示画像を置き換えます。[composition.py](src/composition.py)には、利用可能な表示範囲を超える変更案に対して、値域に収まる不透明度を全チャンネル共通で求める関数もあります。

[モジュールとデータの流れ](docs/architecture.md#japanese)で、入力、式、出力の関係を確認できます。特に明部、星、背景の移り変わりに注目し、数値の範囲と表示結果を照らし合わせてください。

### プロジェクトでの作業

M42では、明るい領域と淡い領域を別々に扱うよう求め、広いスケールのRGB階調を、Hαの情報を加えた既存のHaRGB画像に適用した結果を比較しました。元データに由来するヘッダーには、RC12望遠鏡とQHY600Mカメラが記録されています。[担当とツール](docs/contributions.md#japanese)には、役割と撮影の背景を記載しています。

### 検査とファイル

```sh
python -m unittest discover -s tests -v

# Optional: comparison-control logic checks with Node.js.
node --test tests/test_comparison.cjs
```

小配列のテストでは、RGBの式、参照値が飽和した際の保護、共通の不透明度、パラメーター処理、入力・リソースのエラー、保存メタデータ、既存出力の保護を検査します。Nodeの検査では、小さなDOMテスト環境を使い、比較状態、共有するスクロール位置、表示のリセット、画像の欠落・不一致のメッセージを確認します。元のネイティブ処理試行による全画像の測定値は、処理ノートに別途記録しています。

- `index.html` と `style.css`：ローカル画像の比較とギャラリー。
- `images/`：変更していないPNGの表示用コピー。
- `src/composition.py`：数値関数とNPZ CLI。
- `tests/`：式と初回利用の検査。
- `docs/`：手法、画像記録、担当。

画像、プロジェクトのコード、第三者のツールの権利は、それぞれの権利者に帰属します。この資料の公開ライセンスは未選定です。

<a id="chinese"></a>

## 中文

我希望在望远镜拍摄的图像中呈现淡弱结构与色彩，同时保留明亮区域和星点的可读性。本地自动化处理流程把校准、选片、配准和分组叠加，与多波段合成、颜色校准、拉伸及图像检查接起来。本仓库分享从这项工作中选出的照片、对照与合成公式。同一天体摄影项目的流程软件和操作界面工作见相关[AstroFlow工作台](https://github.com/Gokaki/astroflow-local-workbench#chinese)。

我确定外观和质量要求，比较方案并提出修改。例如，我会检查一种处理在显现淡弱星云时，怎样影响明亮核心、星点和背景过渡。AI帮助我调查处理方法、编写和检查脚本、使用Siril和PixInsight执行重复步骤，并整理结果与处理记录。

打开[离线图库](index.html)可比较保存的非线性显示图像，也可用下方Python命令行，在准备好的小型RGB数组上尝试选定的合成公式。这些例子供读者检查图像和数值运算；更完整的本地流程及运行条件见AstroFlow。

这项处理研究自2026年4月持续至今。我还与朋友共同参与宁夏（自2024年4月）和云南（自2025年11月）的远程天文台工作，参与观测目标讨论、设备操作和数据管理。下方的图像记录标明了已保存的处理样例。

![M42大尺度色调实验](images/m42-large-scale-tone.png)

### 比较已保存的实验

对于M42，移动HaRGB参考图与大尺度色调结果之间的分隔线。两者使用相同的RGB增益。选择 **Image pixels** 查看保存的像素细节，然后滚动到某一区域，在保持位置的同时切换 **Reference** 与 **Experiment**。**Fit width** 会重置视图。请查看核心、暗淡延伸结构及星点周围的过渡。

对于M77，比较全视场和保存的局部细节，查看亮度与色彩的合成。该实验的星点和背景量化验收仍待完成。

| 参考 | 替代方案 |
| --- | --- |
| ![采用比较增益的M42参考图](images/m42-reference.png) | ![将大尺度RGB色调应用到HaRGB显示图像的M42](images/m42-large-scale-tone.png) |
| ![M77亮度与色彩实验](images/m77-luminance-colour.png) | ![同一M77实验的局部细节](images/m77-detail.png) |

这些是非线性显示图像。公式和测量值见[处理说明](docs/processing.md#chinese)，保存文件的身份信息见[图像记录](docs/image-records.json)。原始线性图像和原生脚本另行保留。

### 尝试合成

使用已安装NumPy的Python。在仓库根目录执行：

```sh
python -m pip install -r requirements.txt

# Create a small synthetic prepared input, check it, then change the common gain.
python src/composition.py sample tone outputs/tone-input.npz
python src/composition.py tone outputs/tone-input.npz --check-only
python src/composition.py tone outputs/tone-input.npz outputs/tone-result.npz --gain 0.8
```

样例形状为 `(3, 32, 48)`，包含合成的显示数组。结果NPZ包含 `image` 和JSON格式的 `report`，记录所选增益、输入哈希、数组值域和资源估计。每个输出路径都必须是新路径。比较不同设置时，请使用另一个文件名。

要尝试替换无星显示图像：

```sh
python src/composition.py sample screen outputs/screen-input.npz
python src/composition.py screen outputs/screen-input.npz --check-only
python src/composition.py screen outputs/screen-input.npz outputs/screen-result.npz --epsilon 1e-7
```

当参考值对应的分母不大于 `epsilon` 时，`screen` 会在该像素的全部通道保留底图值。报告会统计这些触发保护的像素。运行 `python src/composition.py tone --help` 或 `screen --help` 查看相应参数。

#### 准备自己的输入

合成前，先将数组对齐到同一像素网格。使用通道轴在前、形状为 `(3, height, width)` 的有限浮点值；所有必需数组的形状必须一致。

| 操作 | 必需的NPZ数组 | 准备内容 |
| --- | --- | --- |
| `tone` | `base`, `difference` | 提供已有显示图像，以及已滤波的大尺度RGB色调差分 |
| `screen` | `base`, `reference`, `replacement` | 提供原始RGB显示图像、其参考无星显示图像和替换用无星显示图像 |

M42试验在合成前先对色调差分进行了滤波。用所选处理工具准备差分和所需的无星图像，再将完成的数组传给CLI。已保留样例的增益为 `0.9175589038932794`；请根据自己准备的输入选择增益。

`--check-only` 会在选择输出前检查必需键、形状、类型、采样值有限性和数值范围。缺少数组时，会显示其名称和所需输入。超出 `0..1` 的值会被报告，并保留在数值结果中。

#### 选择工作内存预算

CLI在加载数组前读取NPZ内的NPY成员头信息。它估算完整数组的输入缓冲区和float64临时数组占用，并加上64 MiB额外开销，然后与 `--memory-limit-mib`（默认值：512）比较。例如：

```sh
python src/composition.py tone outputs/tone-input.npz --check-only --memory-limit-mib 256
```

若估计值超过预算，请准备更小的裁切区域，或选择适合可用RAM的预算。读取NPZ成员时会将其解压到内存；命令使用NumPy顺序计算。该估计用于执行前检查，并非进程内存硬上限。输出空间检查会计入float64结果和NPZ额外开销。

### 处理选择

M42实验平滑RGB色调差分，同时保留已有HaRGB底图的细节结构。共同增益使参考图和结果可比较。M77的滤色合成公式在替换无星显示图像时，保持固定的RGB滤色合成分量。[composition.py](src/composition.py)还提供一个函数，将全部通道共用的不透明度限定在允许范围内，用于处理超出可用显示范围的改动方案。

通过[模块与数据流](docs/architecture.md#chinese)了解这些输入、公式和输出的关系。请将数值范围与显示结果对照，尤其查看明亮区域、星点及背景过渡。

### 项目工作

对于M42，我要求分别处理明亮和暗淡的星云区域，再比较将大尺度RGB色调应用到已有HaRGB图像上的结果；HaRGB结合了Hα与RGB数据。源数据所对应的头信息记录了RC12望远镜和QHY600M相机。[贡献与工具](docs/contributions.md#chinese)说明了角色和采集背景。

### 检查与文件

```sh
python -m unittest discover -s tests -v

# Optional: comparison-control logic checks with Node.js.
node --test tests/test_comparison.cjs
```

小数组测试检查RGB公式、参考值饱和时的保护、共同不透明度、参数处理、输入和资源错误、保存的元数据以及已有输出的保护。Node检查使用一个小型DOM测试环境，检查比较状态、共享滚动位置、视图重置，以及图像缺失或不匹配时的提示。原始原生试验的全图测量值另行记录在处理说明中。

- `index.html` 和 `style.css`：本地图像比较与图库。
- `images/`：未经修改的PNG展示副本。
- `src/composition.py`：数值函数与NPZ CLI。
- `tests/`：公式和首次使用检查。
- `docs/`：方法、图像记录和贡献。

图像、项目代码和第三方工具的权属各自保留。本资料的发布许可证仍待选择。
