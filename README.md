# 蝶翼手稿 · A Butterfly for You

把这个 skill 交给常聊天的 AI，向它讨一只蝶。

> 参考我们的关系和相处经历，画一只你觉得属于我的蝴蝶。给它起个名字，告诉我你把哪个小细节藏在了翅膀上。

![四段相处，四只蝶。最下方是遮去颜色后的翅形。](gallery/Wings-in-Four-Stories.webp)

## 找找翅膀上的暗号

这些公开示例用的是虚构的小事。点开单张可以放大看鳞片、浅褶和卷边。SVG 是透明底，可以单独保存。

| 蝶 | 它记住了什么 | 单张 | 透明 SVG |
| --- | --- | --- | --- |
| 合脉 | 每年互寄一片落叶。今年一红一金，两道叶脉恰好在胸口接上。 | [看翅脉](gallery/Leaf-Letter.webp) | [合脉](gallery/Leaf-Letter.svg) |
| 照虾 | 退潮后，两人蹲在水洼两边。左翅先露出虾影，右翅才能找到黑眼睛和长须。 | [找小虾](gallery/Tide-Pool.webp) | [照虾](gallery/Tide-Pool.svg) |
| 双印 | 草莓蛋糕上的奶油怎么都抹不平，干脆一人按一下。两枚指腹纹，一深一浅。 | [看指印](gallery/Berry-Imprint.webp) | [双印](gallery/Berry-Imprint.svg) |
| 同落 | 排练忘拍时敲三下桌沿。两枚短金斑是提醒，第三拍两翼一起落到胸前。 | [数拍子](gallery/Third-Beat.webp) | [同落](gallery/Third-Beat.svg) |
| 留灯 | 末班车到家，发两个句号。另一端总留着一盏灯。 | [看灯影](gallery/A-Butterfly-for-You.webp) | [留灯](gallery/Leave-a-Light.svg) |

## 带回去用

从仓库的 **Code → Download ZIP** 下载后解压。支持本地 skills 的客户端可把包含 `SKILL.md` 的整个文件夹放进它的 skills 目录，并命名为 `draw-butterfly-wings`。也可以在能读取项目文件、运行 Python 和 Inkscape 的 AI 编程环境里打开仓库，让它照 [SKILL.md](SKILL.md) 完成上面的委托。

从新对话开始时，给它一件你愿意分享的小事就够了。拿到的礼物是一只命名的想象蝶、一张预览，以及能离线打开的 SVG。

## 自己重画一只

安装 Python 3、[Inkscape](https://inkscape.org/)（命令行能找到 `inkscape`），然后在仓库根目录执行：

```sh
python3 -m pip install -r requirements.txt
python3 scripts/personal.py examples/Tide-Pool output/tide.svg
inkscape output/tide.svg --export-filename=output/tide.png
```

从 [四份原创设计](examples/) 或[《留灯》的设计](assets/leave-a-light/)开始。改 `design.json` 里的前后翅轮廓、主脉、卷边和缺刻，再画正反面的色纹。局部 SVG 管斑纹，绘制程序把斑纹和鳞片一起弯进薄膜，最后把透明材质层嵌入成品 SVG。文件字段和单侧暗号的画法见[个性化出图](references/personal-output.md)。

## 从蓝闪蝶开始的材质练习

[![蓝闪蝶与暖赭凤蝶的材质定稿，附蓝闪蝶翅室与翻卷翼缘的局部放大](gallery/Butterfly-Wing-Details.webp)](gallery/Butterfly-Wing-Details.webp)

[蓝闪蝶透明 SVG](assets/blue-folds.svg) · [凤蝶型透明 SVG](assets/swallowtail.svg) · [《EXUVIA》玻璃标本整幅](gallery/EXUVIA-Morpho-helenor.webp)

代码、说明和本仓库原创示例采用 [MIT License](LICENSE)。
