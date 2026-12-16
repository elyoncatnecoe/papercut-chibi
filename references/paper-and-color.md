# 纸层、配色与工具

## 1. 纸层滤镜

所有滤镜都在「脸宽 ≈ 419 设计单位」下标定。换坐标系时按 `scale = 脸宽设计值 / 419` 等比缩放位移、模糊半径和厚边；纸纹频率按 `1/scale` 反向缩放。`scripts/apply_papercut.py` 的 `--face-width` 会自动处理。

| 组 | 右下偏移 dx, dy | 模糊 σ | 投影不透明度 | 厚边 dy | 适用 |
|---|---|---|---|---|---|
| fine | 0.05, 1.45 | 0.82 | 0.32 | 0.72 | 眼睛、睫毛、小扣、细边饰 |
| lift | 1.1, 3.6 | 1.8 | 0.34 | 1.1 | 翻领、裙褶、信封、中等纸片 |
| float | 2.6, 7.4 | 3.7 | 0.38 | 1.6 | 刘海、帽冠、悬起的配件 |

- 投影来自纸片透明度的模糊偏移；厚边是更近的实边；受光缘取原轮廓与厚边的差，颜色 `#fff8dc`、透明度 0.61。
- 同一纸片内部用 1–2 块切面表现折痕；真正抬起的部件才单独加滤镜。不要给每个色块都加 lift，否则影子会脏。
- 纸纹：细纹 `baseFrequency≈0.52 0.65`，纤维 `0.085 0.38`，按 67/33 混合，裁入原透明度后按 8.2% 混回底图。想更细腻时先减纹理权重、同步增加底图权重（两项合计为 1）。
- 最外层只套一次 `paper` 纸纹；内部各层只套 `fine/lift/float`。镜像部件放在同一个外组上加影，保证光源方向一致。

## 2. 配色

**量化目标**
- 平均饱和度 0.18–0.30（底模实测约 0.23–0.25），平均亮度 150–190；纯白、纯黑占比都 < 2%。
- 主色 2 个（一冷一暖或同色系深浅），强调色 1 个，面积不超过全图 10–12%。
- 最深的颜色集中在：上眼线、睫毛、瞳孔、发片根部/发束交界；不要用纯黑 `#000000`，用暖深蓝/深紫灰（如 `#303149`）。
- 暖白高光：`#fff8ea` 一类的暖白，不用纯白；高光只点 1 处（单眼 1 枚），面积约为可见虹膜+眼线的 1%–2%。
- 肤色用暖象牙/浅蜜桃（`#fbe9dc → #fff2e6`），不要灰白或高饱和粉。
- 同色系层次：发色比裙色亮 8–15% 亮度；裙/外套用较深的同色相，象牙纸用于围裙、领口、花边，让三层可分辨。
- 渐变只做低对比（上下亮度差 ≤ 20%），用来消除平涂感，不要做高光塑料渐变。

**快速配色公式**
1. 选一个主色相，做 3 档：发色（亮）、衣色（深）、浅辅色（去饱和 40–50%）。
2. 暖白纸色作为最大面积底色（围裙、领口、帽子、鞋高光）。
3. 选一个补色/邻近色做强调（胸针、心形扣、嘴、腮红、发带），饱和度略高于主色但面积很小。
4. 墨线统一用暖深色，避免死黑。
5. 可参考 `assets/palette_presets.json` 的 6 套低饱和纸色；每套都给了 ink / hair / dress / ivory / light / skin / iris / accent / teal。

## 3. 人体底模与矢量素材

- `assets/base_body.svg`：正面 Q 版底模，含分组好的腿、躯干、手臂、三种手形（隐藏层）、脸、眼睛、嘴；直接复制到工作目录后在其上叠服装/发型。
- `assets/base_body_guides.svg`：带地标线的标注版，便于对照。
- `assets/base_body_metrics.json`：全部基准坐标，`scripts/check_character.py` 直接可读。
- `assets/eye_presets.json`：六套眉/眼线/下睫/嘴形曲线（petal、round、willow、down、calm、smile），自带开口遮罩和默认高光类型。
- `assets/paper.svg.inc`：标准纸层滤镜（脸宽 419 标定），也可由脚本动态生成缩放版。

底模中的隐藏组：`hand-open-l/r`、`hand-closed-l/r`、`optional-hair`（`hair-back`、`hair-front`、`forelock`）。切换时把主手形组隐藏、目标手形组改为 `display:inline` 即可。

## 4. 脚本用法

依赖：Python 3.10+，`psd-tools`、`Pillow`、`resvg_py`（只有 PSD 转换和 PNG 渲染需要）。

### 4.1 给任意 SVG 套纸层

```bash
python scripts/apply_papercut.py \
  --in my_character.svg --out out/character.svg \
  --face-width 419 \
  --map out/filter_map.json
```

- `--face-width`：你的 SVG 里脸宽占多少 viewBox 单位（底模为 419）。脚本自动缩放所有滤镜。
- `--map`：JSON，`{"元素id": "fine"|"lift"|"float"}`，把指定元素包一层滤镜；也可写 `{"filters": {...}}`。
- 默认给全部画面套一次 `paper` 纸纹；`--no-paper` 关闭；`--wrap-id` 只给指定组套纸纹。
- 输出同名 PNG；`--no-render` 只写 SVG。自动校验 id 唯一、引用完整。

### 4.2 量化检查

```bash
python scripts/check_character.py \
  --config examples/character_check_example.json \
  --svg out/character.svg --png out/character.png
```

配置字段（长度均为 F 单位）：`face_height`、`eye.{lash_width, inner_lash_gap, outer_lash_margin, center_y}`、`mouth.{center_y, chin_y}`、`neck.visible_height`、`body.height_ratio`、`shoe.{foot_width, width}`、`palette.{sat_mean, lum_mean, pure_white_share, pure_black_share}`。阈值可在配置里用 `thresholds` 覆盖。检查结果输出 JSON，失败时返回非零退出码。

### 4.3 PSD → 纸雕风 SVG

```bash
python scripts/psd_to_papercut.py --psd input.psd --list
python scripts/psd_to_papercut.py --psd input.psd --out out/styled.svg \
  --scale 1.0 --config out/style.json
```

- 保留所有可见矢量蒙版轮廓、像素层和文字层，不重画形状；把 PSD 的左右对称半片合并为单一闭合轮廓，避免中心细缝。
- 默认自动降饱和、暖白化、按面积自动分配 `lift/fine`；可用配置覆盖：
  ```json
  {
    "fills": {"#4c68fc": "gradient:hair"},
    "layer_fills": {"0": "gradient:hair", "6": "#3d4f76"},
    "gradients": {"hair": ["#7d94bb", "#5b739e"]},
    "strokes": {"#8ce4ff": "#86b6bd"},
    "filters": {"0": "lift", "1": "fine"},
    "raster_recolor": {"122": "#3d4f77"},
    "type_color": "#6f87ad"
  }
  ```
- `layer_fills` 的键是 `--list` 里的图层序号；`raster_recolor` 对文字/位图层做单色重映射（值可以是 hex，也可以是 `{原hex: 目标hex}`）。
- 输出为可编辑分层 SVG + 透明 PNG，设计坐标 = PSD 像素 / 3（脸宽约 419 单位）。

## 5. 验证与回修

- **缩图检查**：缩到 160 px 高，在浅底和深底各看一次。先看剪影、神态、手指、鞋底、肩带是否连续；再看原尺寸的纸边和投影。
- **局部检查**：眼睛高光必须落在开口内、与上眼线留间隙；下睫不连腮红；发片高光不出发片；鞋完全包住脚；领口/袖口/裙边留出纸层厚度。
- **SVG 检查**：组名、id 唯一、内部引用无缺失、透明边界正确、图层开关可用。
- **常见问题**：
  - 纸片像浮空贴纸：减少悬空层，把图案并回纸面，缩短接触影。
  - 投影被切直线：放宽 filter 区域，先裁切再加投影。
  - 缩图神情都一样：先关高光和发饰，改上睑最高点、外眼角方向、瞳孔露出面积，再配眉嘴。
  - 脸上有脏点/睫毛连腮红：降低纸纹权重，内移腮红或缩短睫尖。
  - 眼距/嘴位不对：回到 `base_body_metrics.json` 对照地标，用 `check_character.py` 量化，不凭感觉反复改。
