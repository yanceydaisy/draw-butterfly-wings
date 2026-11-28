# 让一段经历长成独立蝶形

在工作目录新建一份设计，按收礼人的故事重画轮廓和图案。运行 `python3 scripts/personal.py 设计目录 成品.svg`。依赖同主文档的材质绘制环境。可直接用 `python3 scripts/personal.py assets/leave-a-light output/leave-a-light.svg` 复现虚构故事样例《留灯》。[样例设计](../assets/leave-a-light/design.json)给出一套完整字段和坐标。创作新的赠礼时，把参考留在一旁，用本次经历决定翅形和记号。

设计目录含 `design.json` 和四份局部 SVG：`fore-front.svg`、`hind-front.svg`、`fore-back.svg`、`hind-back.svg`。它们分别装前、后翅的正、反面纹样。用统一的局部坐标 `viewBox="-6 -200 320 430"`，翼根约在 (5, 8)，前翅向右上生长，后翅向右下。各 SVG 的根节点内放 defs、路径与渐变，把底留给程序绘制的鳞色。需要特别的身体与触角时，可加一份局部坐标为 `-80 -111 160 203` 的 `body.svg`，否则沿用定稿身体。给任一面添加同名前缀的 `-sheen.svg` 可用透明度控制反光区域（例如 `fore-front-sheen.svg`）。

一侧单独留暗号时，在共用底纹上增加 `hind-front-left.svg` 或 `hind-front-right.svg` 一类的局部透明图层。它会在铺鳞和弯折之前覆盖原稿，所以同一处斑纹也有薄褶和起伏。对应的 `-left-sheen.svg` 或 `-right-sheen.svg` 可单独设置这侧的反光范围。可选 `fore-transmission.svg` 或 `hind-transmission.svg` 用局部透明度指定正面翅膜透光量，投影也会随之变浅。

`design.json` 字段如下。

- `name`、`description` 写最终题名和看得见的标志，进入 SVG 的标题与替代文本。公开示例应使用虚构片段或获得许可的题材。
- `fore`、`hind` 各含 `outline`（从翼根出发、顺时针绕回的闭合 SVG 路径）、`veins`（若干开放曲线路径）、`turns`（卷边点 [x,y,沿边宽度]）、`bites`（磨损点 [x,y,沿边宽度,深度]）。坐标取本次轮廓的点，给最细的尾突留出净边。可参考 `scripts/swallowtail.py` 中的轮廓尺寸。
- `front`、`back` 各含 `palette`（七个由深到亮的 RGB 三元组）、`vein_light`、`vein_dark`、`scales`（数个 CSS 色值）、`micro_inks`（细黑纹、暗银鳞、孤立亮鳞三色）。可给 `gleam_rgb` 指定额外反光的 RGB 增量，哑光可填 [0,0,0]，膜褶仍然受光。
- 可选 `fold` 以投影后左翅的局部坐标指定 `clip`（露反面的闭合区域）、`crease`（折口内缘路径）、`glints`（零星亮笔）。略去时自然叠合前后翅。可选 `viewBox` 调整最终留边；`seed` 改变鳞片分布。

同一名字和题记也能配在许多图上。验收时先盖住文字，指出一个只属于这段经历的可见细节，再解释它的位置和形态。检查它是否随着翅褶弯曲，重要斑纹在手机上能否认出，触角、尾突与投影是否留在画幅中。将上述检查留在制作过程里，给收礼人的只有成品、名字和简短赠言。
