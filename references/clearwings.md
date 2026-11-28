# 透翅的结构与光

![胭脂笺定稿，观察前翅局部银光、断续的翼缘与后翅粉鳞](../assets/rouge-letter.webp)

《胭脂笺》是以 *Cithaerias aurorina* 为原型的艺术习作。“粉斑蝶”是这次委托的称呼。华希昆虫博物馆的展翅标本适合读翅形和脉序。厄瓜多尔的活体照片适合看背景透过翅膜后的颜色，以及后翅粉斑与眼斑的位置。暖灰纸底和银白反光是本作选择的布光。

[华希昆虫博物馆标本](https://artsandculture.google.com/asset/cithaerias-aurorina-zhao-li/vwFtbiW_-OGXaQ) · [Roger Rittmaster 的野外照片](https://commons.wikimedia.org/wiki/File:Cithaerias_aurorina_28994879.jpg)

1. **取形。** 沿前翅前缘读到翅尖，再沿外缘回到后翅相接处。画出中央翅室，逐一接上向外分叉的翅脉。分别确定背面、腹面和左右翅的受光角度。
2. **画透射与鳞区。** 把透明膜、暖褐翅脉、玫瑰鳞区和眼斑分开绘制。膜面保留低覆盖率，翅脉和眼斑能遮住底纹。用逐渐变稀的鳞粒收住色斑，局部留细小不规则的透光缝。
3. **让光沿褶转折。** 先用膜面高度投影颜色和透明度，再对高度求局部坡度。按光源方向选择迎光的坡面，画宽而淡的冷银反光，局部叠一小段近白亮脊。按另一个方向的坡度及翅室位置截断亮带。两翅角度略异，反光的长度、位置也应有别。
4. **把边缘画薄。** 让卷起的小段同时带亮唇和紧贴的浅影。沿周长改变翅缘的着色，位移边缘时让膜面和邻近翅脉一起移动。用同一高度与覆盖率算接触影和离纸影，透明区的影子应浅于鳞区的影子。
5. **换底检查。** 在浅底、暖灰底和深底上各看一次，再缩至手机宽度。底色能穿过翅室，银光仍留在局部；至少一段边缘能渐隐，眼斑仍能辨认。若整翅发白，先缩小高光覆盖范围；若只剩褐色线框，在迎光褶面添反射及紧邻的暗面。

从 skill 根目录运行以下命令可重绘示范。安装依赖见 SKILL.md 的运行说明。

```sh
python3 scripts/draw_clearwing.py output/rouge-letter.svg
inkscape output/rouge-letter.svg --export-width=1800 --export-filename=output/rouge-letter.png
```

[示范绘制程序](../scripts/draw_clearwing.py)负责翅形、斑纹和身体。[透明翅膜反光](../scripts/clearwing_optics.py)接收投影后的 RGBA 翅面及其高度场，返回仍可叠在其他底色上的材质层。绘制新蝶时，按它的翅形移动受光区，再调反光宽度与强度。
