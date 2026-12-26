# Matplotlib 科研绘图
关键词：科研绘图 图像风格 配色 轴框 多面板 Matplotlib figure_style Seaborn 热图 GWAS

[绘图脚本](scripts/figure_style.py) · [导出元数据](Matplotlib_导出元数据.md)

## 使用偏好

在用户允许绘图后，优先查看同目录的 `Matplotlib_绘图偏好.md`（若有），按当前任务要求核对每项选择和补充说明。多选表示可用方案。先根据数据和问题选图型，再独立安排面板。示例中的变量、统计量和阈值只作演示。未选择的项目按实际需求处理。

`figure_style.py` 在加载时读取 `scripts/plot_style.json`。可选键为 `palette`（01 编号或主色、两种辅助色组成的三个颜色值数组）、`axes`（02 编号）、`font`（已安装的字体名称）和 `dpi`（正数）。无设置的键直接省略。修改后重新加载模块。03～09 由调用者按需选择，脚本不会根据文字推断图型。

## 选项与调用

表中 `code` 为对应编号。设置配色和轴框后，在 `with fs.style():` 中使用 `fs.layout(code)` 取画布与坐标轴，再调用相应函数。09 系列返回空面板元组，逐个传入不同图型的函数。

| 项目 | 选项 | 调用及条件 |
|---|---|---|
| 配色 | 01A 青绿与灰褐、01B 青绿与陶橙、01C 青绿与紫罗兰 | `palette` 也可用自定色值。热图使用独立色标 |
| 轴框 | 02A 左下双轴、02B 四边框与内向刻度、02C 分离短轴 | `axes` 控制常规数值轴，02C 由 `fs.save` 在导出时截至可见首末刻度 |
| 组间分布 | 03A 蜂群点叠箱线、03B 雨云图、03C 小提琴图与中位数 | `fs.distribution(ax, groups, code)`。每组一列原始观测，B、C 显示中位数与四分位距 |
| 预测对照 | 04A 散点、04B 六边形计数、04C 散点与边际分布 | `fs.prediction(ax, measured, predicted, code=code)`。输入逐一配对且单位一致，斜线表示完全一致。传 `unit` 可标 MAE |
| 时间趋势 | 05A 区间带与线端标签、05B 误差棒与共用图例、05C 个体轨迹分面 | `fs.trend(ax, x, series, code)`。A、B 各组传（估计值、下界、上界），注明区间定义。C 各组传个体×时间矩阵，粗线为逐时点均值，返回分面轴 |
| 效应量 | 06A 点区间、06B 森林图与数值列、06C 估计量分布轮廓与区间 | `fs.effects(ax, names, estimate, lower, upper, code=code)`。按效应尺度设 `ref`。C 另传正且有限的标准误 `se`，需有正态近似依据 |
| 热图 | 07A 全矩阵、07B 下三角色块、07C 下三角圆点 | `fs.heatmap(ax, matrix, rows, code=code)`。B、C 限同序对称矩阵，上三角标值。C 圆面积正比于相关系数绝对值。其他指标用 A 并设置 `columns, label, limits, cmap` |
| 关联与差异 | 08A 单性状曼哈顿图、08B 多性状点阵、08C 火山图 | A、B 用 `fs.association(ax, chrom, p, cutoff)`，标记按染色体和位置排序。B 传性状×标记矩阵及 `traits`，`top_only=True` 只保留各染色体过阈值的最强信号。C 用 `fs.volcano(ax, log2fc, adjusted_p, cutoff)`，传已校正的 P 值 |
| 面板排列 | 09A 上方通栏、下排三格左宽，09B 左大右侧上下两格，09C 两行两列等分 | `fig, axes = fs.layout(code)`，分别返回 4、3、4 个坐标轴。仅约定位置和比例。需要直接比较且单位相同时再统一尺度 |

## 调用示例

需要 Python 3.10+、NumPy、Matplotlib，03A 另需 Seaborn。下例的 `methods_dir` 为实际方法库目录，`groups` 为组名到观测向量的有序字典，`code` 取 03A、03B 或 03C。

```python
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

def export_distribution(methods_dir, groups, ylabel, output, code):
    import matplotlib.pyplot as plt
    script = Path(methods_dir) / "scripts" / "figure_style.py"
    spec = spec_from_file_location("figure_style", script)
    fs = module_from_spec(spec)
    spec.loader.exec_module(fs)
    with fs.style():
        fig, ax = fs.layout(code)
        try:
            fs.distribution(ax, groups, code)
            ax.set_ylabel(ylabel)
            fs.save(fig, output)
        finally:
            plt.close(fig)
```

**验收** 按目标图宽和图高（`width`、`height`，单位 mm）核对字体、单位、区间定义、图例、裁切和元数据。输出扩展名为 PNG、PDF 或 SVG。

**图例参考** [Nature Communications · 分组趋势](https://www.nature.com/articles/s41467-024-50809-9#Fig1) · [Nature Genetics · 多性状图谱](https://www.nature.com/articles/s41588-025-02355-3#Fig1) · [Nature · 多面板](https://www.nature.com/articles/s41586-024-07323-1#Fig2)
