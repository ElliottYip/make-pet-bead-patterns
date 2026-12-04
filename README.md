# 拼豆图纸生成器

**工作流基线** 2026-12-03 America/Los_Angeles（`d6085bf`）。**工程验证** 2026-12-03（洛杉矶），覆盖本地 PNG、CSV 导出与尺寸边界回归。可在仓库根目录运行 `make verify`。图纸转换由 Python 和 Pillow 在本地完成。可选的图像预处理由宿主提供，其模型实测日期待记录。

把照片、插画和图案变成可以照着拼的图纸：确定尺寸、整理照片，再生成数字编号、MARD 色号、成品预览和用量表。

这是一个面向 Codex 的开源 Skill，附带可独立运行的 Python 转换脚本。可用于人物、宠物、卡通角色、花卉、物品和简洁图案，制作肖像、挂件或小幅装饰，也方便比较不同尺寸下的细节与用料。

**中文** · [English](README.en.md)

仓库和安装命令沿用 `make-pet-bead-patterns` 这一名称，使用范围不限于宠物。

## 从图片到图纸

1. **选择尺寸** — 按指定行列生成网格，可为同一张图片制作多个尺寸版本。
2. **整理图片** — 在 Codex 中选择清晰的参考图，调整构图，并将主体放在纯白背景上。
3. **生成图纸** — 脚本完成网格化、颜色简化、MARD 色卡匹配和用量统计。
4. **检查细节** — 对照预览检查主体轮廓、主要配色和关键细节，再开始制作。

默认使用 MARD 5 mm 色卡。与画布边缘相连的近白色区域会被识别为空白格；主体内部的白色通常会保留。浅色主体或细节与背景相连时仍可能被误判，需要检查输出。

## 在 Codex 中使用

将以下地址交给 Codex 的 `skill-installer` 安装：

```text
https://github.com/ElliottYip/make-pet-bead-patterns/tree/main/skills/make-pet-bead-patterns
```

也可以克隆仓库后，手动复制 Skill 目录：

```bash
git clone https://github.com/ElliottYip/make-pet-bead-patterns.git
cd make-pet-bead-patterns
mkdir -p ~/.codex/skills
cp -R skills/make-pet-bead-patterns ~/.codex/skills/
```

安装后，附上参考图片并输入：

```text
使用 $make-pet-bead-patterns，把这张图片做成 20×20 和 30×30 两个版本。
保留主体轮廓、主要配色和关键细节，输出数字编号图纸、MARD 色号图纸、预览和用量表。
```

没有指定尺寸时，Skill 会先询问。输入支持 JPG、PNG 等格式；HEIC 需先转换。复杂背景的整理会使用 Codex 中可用的图像编辑能力，转换脚本本身不负责智能抠图。

## 每个尺寸会得到什么

| 文件 | 用途 |
| --- | --- |
| `名称_数字编号图纸.png` | 按格内编号与图例放置拼豆 |
| `名称_MARD色号图纸.png` | 直接查看每格对应的 MARD 色号 |
| `名称_成品预览.png` | 检查整体轮廓、配色和细节 |
| `名称_MARD用量表.csv` | 查看各色豆子数量及总用量 |

图纸编号用于对应图例，MARD 色号用于对应色卡。CSV 列出色号、颜色名、RGB 和数量。

## 独立运行脚本

需要 Python 3.9+ 和 Pillow。以下命令均在仓库根目录执行：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r skills/make-pet-bead-patterns/requirements.txt

python skills/make-pet-bead-patterns/scripts/make_bead_pattern.py \
  --source subject-white-background.png \
  --output-dir output/20x20 \
  --name my-design-20x20 \
  --size 20x20
```

请先准备**纯白背景、主体清晰**的 PNG 或 JPG。透明图片应先合成到白底；脚本不会自动进行透明背景合成。HEIC 可通过 `libheif` 提供的 `heif-convert` 转成 PNG 后使用。

### 生成多个尺寸

脚本每次处理一个尺寸。分别指定输出目录和名称，可以保留所有版本：

```bash
for size in 15x15 20x20 25x25 30x30; do
  python skills/make-pet-bead-patterns/scripts/make_bead_pattern.py \
    --source subject-white-background.png \
    --output-dir "output/$size" \
    --name "my-design-$size" \
    --size "$size"
done
```

| 参数 | 说明 |
| --- | --- |
| `--source` | 已整理为纯白背景的输入图片 |
| `--output-dir` | 输出文件夹 |
| `--name` | 输出文件名前缀 |
| `--size 20x20` | 固定为 20 列 × 20 行；也接受 `×` 或 `*`，使用 `*` 时请加引号 |
| `--size 56` | 固定为 56 列，按原图比例计算行数 |
| `--colors 7` | 限制颜色简化阶段的最大颜色数；最终色号数可能更少 |
| `--palette path.csv` | 指定其他兼容格式的色卡文件 |

指定行列时，每一维支持 5–200 格；只指定列数时，支持 5–200 列。固定宽高比可能裁去部分原图，建议预先调整构图。更详细的尺寸和配色建议见[尺寸指南](skills/make-pet-bead-patterns/references/size-guide.md)。

## 开发与验证

- [`make_bead_pattern.py`](skills/make-pet-bead-patterns/scripts/make_bead_pattern.py) 读取命令行参数、载入输入并调用转换和导出。
- [`bead_pattern.py`](skills/make-pet-bead-patterns/scripts/bead_pattern.py) 根据图片与色卡生成网格，负责背景识别与颜色匹配。
- [`bead_pattern_export.py`](skills/make-pet-bead-patterns/scripts/bead_pattern_export.py) 把网格写成两种图纸、预览和 CSV。
- [`tests/`](tests/) 从实际 CLI 验证产物与输入边界。测试自行生成图片，无需模型或服务账号。

在仓库根目录运行本地检查。GitHub Actions 会在 PR 和 `main` 上运行同一命令。

```bash
python -m unittest discover -s tests -v
```

## 使用说明

- 小尺寸更适合保留轮廓和主要特征；细小文字、复杂纹理或面部细节需要更大的网格。
- 色卡匹配依据 RGB 数据，实际豆子与屏幕显示可能存在差异，购买前请核对色号及系列。
- 脚本在本地处理图片；Codex 中的图像编辑是否调用在线服务，取决于所用工具。
- 仓库未附带用户照片或私人图纸。脚本内置的字体路径以 macOS 为主，其他系统可能需要调整字体配置才能正常显示中文。

## 开源许可

代码与 Skill 使用 [MIT License](LICENSE)。MARD 色卡来自 `maxcleme/beadcolors`；来源说明见[第三方数据](skills/make-pet-bead-patterns/references/third-party.md)，分发时请保留[原始许可证](skills/make-pet-bead-patterns/references/beadcolors-LICENSE.txt)。
