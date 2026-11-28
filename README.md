# 蝶翼手稿 · A Butterfly for You

把这个 skill 交给常聊天的 AI，向它讨一只蝶。

> 参考我们的关系和相处经历，画一只你觉得属于我的蝴蝶。给它起个名字，告诉我你把哪个小细节藏在了翅膀上。

[![胭脂笺。一只浅粉色透翅蝶，左前翅的银光沿细褶弯折，后翅各有一枚眼斑。](gallery/plates/rouge-letter.webp)](gallery/Rouge-Letter.svg)

以 *Cithaerias aurorina* 为原型。淡褐色的脉间透出纸色，一小段银光随翅膜转折，玫瑰色鳞粉在后翅渐渐散开。[透明 SVG](gallery/Rouge-Letter.svg) · [标本、实拍与画法](references/clearwings.md)

## 三只蝶的翼缘

![天堂凤蝶、君主斑蝶和傲白蛱蝶的展翅图，依次显示蓝黑、橙黑和黑白三种翅面。](gallery/plates/three-wing-studies.webp)

单只透明 SVG：[天堂凤蝶](gallery/Ulysses.svg) · [君主斑蝶](gallery/Monarch.svg) · [傲白蛱蝶](gallery/Emperor.svg)

左、右两列取自同一处翼缘，放大比例相同。看天堂凤蝶的蓝鳞怎样散进黑边，君主斑蝶的白点旁怎样露出底色，再看傲白蛱蝶的细黑波纹和它外侧的一层白色鳞毛。

[![三组翼缘细节，左列为前一版，右列为重绘后。](references/wing-margins.webp)](references/wing-margins.webp)

## 五份赠蝶

下面的五段相处都是虚构的。点蝶名可以打开独立的透明 SVG。

![合脉与照虾。一只枫红与蜜金，如两片挨近的落叶；另一只翅面青绿，向两侧平展。](gallery/plates/leaf-and-tide.webp)

[合脉](gallery/Leaf-Letter.svg)　每年互寄一片落叶。今年的两道叶脉，恰好在胸口接上。

[照虾](gallery/Tide-Pool.svg)　两个人蹲在潮池两边。一边先找到虾影，另一边才认出眼睛和长须。

![双印与同落。莓红和奶油白的圆翅上有两枚指印；深紫蝶的翅尖向上，两枚短金斑靠近翅脉。](gallery/plates/berry-and-beat.webp)

[双印](gallery/Berry-Imprint.svg)　草莓蛋糕上的奶油怎么也抹不平，干脆一人按一下，一深一浅。

[同落](gallery/Third-Beat.svg)　排练忘拍时敲三下桌沿。两枚短金斑是提醒，第三拍两翼一同落下。

[![留灯。蓝紫色翅面下，一边亮起一扇小窗，另一边留着两个浅色句号。](gallery/plates/leave-a-light.webp)](gallery/Leave-a-Light.svg)

[留灯](gallery/Leave-a-Light.svg)　末班车到家，发两个句号。另一端总留着一盏灯。

## 带回去用

[下载完整仓库](https://github.com/yanceydaisy/draw-butterfly-wings/archive/refs/heads/main.zip)并解压。支持本地 skills 的客户端可将包含 `SKILL.md` 的整个文件夹命名为 `draw-butterfly-wings`，放入客户端的 skills 目录。也可以在能读取项目文件、运行 Python 和 Inkscape 的 AI 编程环境里打开仓库，让它照 [SKILL.md](SKILL.md) 完成上面的委托。

从新对话开始时，给它一件你愿意分享的小事就够了。拿到的礼物是一只命名的想象蝶、一张预览，以及能离线打开的 SVG。

## 自己重画

安装 Python 3 和 [Inkscape](https://inkscape.org/)，确保命令行能找到 `inkscape`。在仓库根目录执行：

```sh
python3 -m pip install -r requirements.txt
python3 scripts/personal.py examples/Tide-Pool output/tide.svg
python3 scripts/draw_clearwing.py output/rouge-letter.svg
inkscape output/rouge-letter.svg --export-width=1800 --export-filename=output/rouge-letter.png
```

从[四份原创设计](examples/)或[《留灯》的设计](assets/leave-a-light/)开始，可以分别修改翅形、正反面的色纹、卷边与缺刻。局部 SVG 供改绘斑纹，程序将它们与鳞片一起投影，再把透明材质层嵌入最终的 SVG。[个性化出图说明](references/personal-output.md)

早期材质习作可供查阅。[蓝闪蝶透明 SVG](assets/blue-folds.svg) · [暖赭凤蝶型透明 SVG](assets/swallowtail.svg) · [《EXUVIA》玻璃标本整幅](gallery/EXUVIA-Morpho-helenor.webp)

代码、说明和本仓库原创示例采用 [MIT License](LICENSE)。
