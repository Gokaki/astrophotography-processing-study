# Image comparison and composition structure

[English](#english) | [日本語](#japanese) | [中文](#chinese)

<a id="english"></a>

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

<a id="japanese"></a>

## 日本語

### この資料の使い方

[ギャラリー](../index.html)を開くと、保存済みの表示画像を比較できます。[composition.py](../src/composition.py)では、位置合わせ済みのローカル表示配列を検査し、合成できます。`sample` コマンドは、出発点となる小さな入力を人工的に作ります。`tone` と `screen` では、合成パラメーターを指定できます。

```mermaid
flowchart LR
  P[保存済みの表示画像] --> G[オフラインギャラリーと画像ビューアー]
  A[位置合わせ済みのローカル表示配列] --> H[配列ヘッダーとメモリ予算]
  H --> V[形状と値の有限性の検査]
  V --> C[選択した合成式]
  C --> O[新しいNPZ出力と数値記録]
  O --> R[値域・明部・色の移り変わりを確認]
  G --> R
```

### ファイルの役割

| ファイルまたはディレクトリ | 用途 |
| --- | --- |
| [index.html](../index.html) と [style.css](../style.css) | 同梱したローカル画像をブラウザーで表示・比較 |
| [images/](../images/) | 保存した処理実験の表示用コピー |
| [src/composition.py](../src/composition.py) | NumPyの合成関数とNPZ用のコマンドラインインタフェース |
| [tests/test_composition.py](../tests/test_composition.py) と [test_cli_usage.py](../tests/test_cli_usage.py) | 式の検査と、サンプル作成・検査・変更・保存の流れの検査。不正な入力と既存出力の保護も対象 |
| [processing.md](processing.md#japanese) | 処理上の選択、式、元のアプリケーションとの関係 |
| [image-records.json](image-records.json) | 保存画像を特定する情報と測定値 |

### 入力を個別に指定する理由

`tone` を実行する前に階調差分を準備し、`screen` には元画像、基準の星なし画像、置換用の星なし画像をそれぞれ渡します。各操作にはパラメーターのヘルプと `--check-only` による検査があります。CLIはサンプル値を読み込む前に配列ヘッダーを読み、キー、形状の一致、浮動小数点型を検査します。配列全体のメモリ使用量の推定値を指定した予算と比較した後、値が有限であることを確認し、入力ごとの値域を報告します。

実験ごとに新しいパスへ保存してください。NPZには結果と、パラメーター、入力ハッシュ、数値の範囲、参照値の保護が働いた件数を含むJSONレポートが入ります。星の周囲、明部、背景の移り変わりを確認してください。保存例を作成したSirilとPixInsightの操作は、[処理上の選択](processing.md#japanese)を参照してください。

<a id="chinese"></a>

## 中文

### 本资料的使用方式

打开[图库](../index.html)，可以比较已保存的显示图像。使用 [composition.py](../src/composition.py)，可以检查并合成已对齐的本地显示数组。其 `sample` 命令会创建一个小型合成输入作为起点；`tone` 和 `screen` 可用于指定合成参数。

```mermaid
flowchart LR
  P[已保存的显示图像] --> G[离线图库和图像查看器]
  A[已对齐的本地显示数组] --> H[数组头信息与内存预算]
  H --> V[形状和数值有限性检查]
  V --> C[选定的合成公式]
  C --> O[新的NPZ输出和数值记录]
  O --> R[检查值域、明亮区域和色彩过渡]
  G --> R
```

### 文件职责

| 文件或目录 | 用途 |
| --- | --- |
| [index.html](../index.html) 和 [style.css](../style.css) | 在浏览器中展示和比较随仓库提供的本地图像 |
| [images/](../images/) | 已保留处理实验的展示副本 |
| [src/composition.py](../src/composition.py) | NumPy合成函数和NPZ命令行接口 |
| [tests/test_composition.py](../tests/test_composition.py) 和 [test_cli_usage.py](../tests/test_cli_usage.py) | 检查公式以及生成样例、检查、修改、保存的流程，包括无效输入和已有输出的保护 |
| [processing.md](processing.md#chinese) | 处理选择、公式及其与原生应用的关系 |
| [image-records.json](image-records.json) | 已保留图像的身份信息和测量值 |

### 为什么分别指定输入

运行 `tone` 前先准备色调差分；运行 `screen` 时，分别提供原始显示图像、参考无星显示图像和替换用无星显示图像。每项操作都有参数帮助和 `--check-only` 检查方式。CLI在加载采样值前先读取数组头信息，检查键、形状是否一致以及浮点类型。它将数组整体内存占用的估计值与所选预算比较，再检查数值是否有限，并报告各输入的值域。

每次实验都保存到新路径。NPZ包含结果和一份JSON报告，记录参数、输入哈希、数值范围及参考值触发保护的数量。请检查星点周围、明亮区域和背景过渡处的结果。生成已保存样例所用的Siril和PixInsight步骤见[处理选择](processing.md#chinese)。
