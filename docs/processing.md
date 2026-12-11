# Processing choices

[English](#english) | [日本語](#japanese) | [中文](#chinese)

<a id="english"></a>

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

<a id="japanese"></a>

## 日本語

### M42：広いスケールのRGB階調差分の適用

出発点となったのは、既存のHaRGB画像と、明部・暗部の扱いが異なるRGBの星なし画像の候補です。この処理試行ではRGBの階調差分を求め、その差分だけにガウシアンフィルターを適用しました。指定したガウシアンのsigmaは45.15616442179672ピクセルでした。既存のHaの加算成分と、その適用範囲は保持しました。

最終的な表示画像の式は次のとおりです。

`result = gain * (existing_HaRGB_display + large_scale_RGB_tone_difference)`

基準の表示画像にも同じゲイン `0.9175589038932794` を使いました。これにより、ギャラリーでは両者を共通のゲインで比較できます。保存したネイティブ処理結果には、非有限値も `[0, 1]` の範囲外の値もありませんでした。記録した式に対する最大絶対誤差は `2.980232227667301e-08` でした。

元のSirilでの試行では、インパルスと正負の定数配列を使ってガウシアン処理を検査しました。測定されたsigmaは45.133689829567096ピクセルでした。RGBの階調差分を平滑化することで、既存のHaRGB画像の微細構造を保持しました。表示画像を比較する際は、星とその周囲の移り変わりを確認してください。

`transfer_tone` に渡す前に、RGBの階調差分を準備してフィルター処理してください。この関数は、選択した共通ゲインを使って、差分と既存の表示画像を合成します。

### M77：RGBのスクリーン合成成分を固定した星なし画像の変更

この処理では、輝度とRGBの情報を組み合わせ、HistogramTransformationとasinhによる表示候補を検討して、星なし画像を再合成しました。`B` を元のRGB表示画像、`N` をその基準となる星なし表示画像、`F` を置換用の星なし表示画像とします。保持するスクリーン合成係数は `(1-B)/(1-N)` で、次の式になります。

`C = B + (F-N) * (1-B)/(1-N)`

ネイティブ実装では、`1-N` のいずれかのチャンネルが `1e-7` 以下の画素で `B` を保持しました。保存したM77のnatural-HT結果では、飽和した参照値の件数はゼロ、式に対する最大絶対誤差は `3.1325079863364635e-08` でした。成分サンプル165,318,846個のうち、ゼロ未満は46個でした。最小値は約 `-0.00174772`、最大値は約 `0.99998021` でした。PNGは、このFITS結果を表示用にレンダリングしたものです。

星と背景の定量的な受け入れ判定は未完了です。この式は、今回の試行で使った非線形の表示配列に適用します。

### RGB共通の不透明度

彩度をさらに上げる案では、個々のチャンネルが利用可能な表示範囲を超えることがあります。元の処理コードは、各チャンネルの値域の余裕を上限として、RGB全チャンネルで共有する画素ごとの不透明度を計算しました。この資料には、値域に収まる不透明度を求める同じ計算を、単独で呼び出せる関数として収めています。提案したRGB変化の方向を保ち、値域の制約に応じて変化量を小さくします。

### 出典とソフトウェア

上記のM42とM77の測定値は、2026年12月5日のネイティブ処理試行と作業結果の引き渡し記録に基づきます。ギャラリーには保存済みのプレビューを変更せずに収めています。移植可能なNumPyモジュールには合成式があり、その小配列での検査は、画像全体の測定とは別に行うものです。

元の処理で使ったツールには、[Siril](https://siril.org/)、[PixInsight](https://pixinsight.com/)、Python、NumPyがあります。PixInsightはPleiades Astrophotoとその貢献者が開発しています。対応するネイティブ操作には、そのアプリケーションと、別途ライセンスが必要な処理ツールを利用できる環境が必要です。

<a id="chinese"></a>

## 中文

### M42：应用大尺度RGB色调差分

初始材料包括已有的HaRGB图像，以及对明亮、暗淡区域采用不同处理方式的RGB无星图像候选。本次处理试验先构造RGB色调差分，再仅对差分应用高斯滤波。所要求的高斯sigma为45.15616442179672像素。已有的Ha增量及其作用范围保持不变。

最终显示公式为：

`result = gain * (existing_HaRGB_display + large_scale_RGB_tone_difference)`

参考显示图像使用相同的增益 `0.9175589038932794`，因此图库可以在共同增益下比较两者。保存的原生处理结果中，非有限采样值为零，超出 `[0, 1]` 的采样值也为零；相对于所记录公式的最大绝对误差为 `2.980232227667301e-08`。

原始Siril试验使用脉冲和带正负号的常数数组检查高斯操作。测得的sigma为45.133689829567096像素。平滑RGB色调差分保留了已有HaRGB底图的细节结构。比较显示图像时，请检查星点及过渡区域。

将RGB色调差分传给 `transfer_tone` 前，先准备差分并完成滤波。该函数用选定的共同增益，将差分与已有显示图像合成。

### M77：固定RGB滤色合成分量，更换无星显示图像

处理工作结合了亮度和RGB信息，尝试了HistogramTransformation与asinh显示方案，并重新合成无星显示图像。设 `B` 为原始RGB显示图像，`N` 为其参考无星显示图像，`F` 为替换用无星显示图像。保留的滤色合成系数为 `(1-B)/(1-N)`，得到：

`C = B + (F-N) * (1-B)/(1-N)`

原生实现会在 `1-N` 任一通道不大于 `1e-7` 的像素处保留 `B`。对于保存的M77 natural-HT结果，记录的参考值饱和计数为零，最大公式绝对误差为 `3.1325079863364635e-08`；165,318,846个分量采样值中有46个低于零。最小值约为 `-0.00174772`，最大值约为 `0.99998021`。PNG是该FITS结果的显示渲染图。

星点和背景的量化验收仍待完成。该公式适用于本次试验使用的非线性显示数组。

### RGB共同不透明度

进一步增加饱和度的方案可能使个别通道超出可用显示范围。原始处理代码计算每个像素在全部RGB通道间共用的不透明度，并根据各通道剩余的数值空间限制其取值。本资料以可独立调用的函数提供相同的不透明度计算。它保留所提议RGB改变量的方向，并在值域要求下减小改变量的幅度。

### 来源与软件

上述M42和M77测量值来自2026年12月5日的原生处理试验和交付记录。图库原样保留了当时保存的预览。可移植的NumPy模块包含合成公式；其小数组检查与上述全图测量分别进行。

原始处理工作使用的工具包括 [Siril](https://siril.org/)、[PixInsight](https://pixinsight.com/)、Python和NumPy。PixInsight由Pleiades Astrophoto及其贡献者开发。执行相应的原生操作，需要能够使用对应的原生应用以及任何另行许可的处理工具。
