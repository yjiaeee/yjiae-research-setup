"""科研绘图。样图编号和用法见 ../Matplotlib_科研绘图.md。"""
import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

# 配色、轴框、字体和位图分辨率独立生效。修改配置后请重新加载模块。
_CONFIG = Path(__file__).with_name("plot_style.json")
_PREFS = json.loads(_CONFIG.read_text(encoding="utf-8-sig")) if _CONFIG.is_file() else {}
PALETTES = {
    "01A": ("#008585", "#52616D", "#9B8F82"),
    "01B": ("#008585", "#C16A3B", "#53658E"),
    "01C": ("#008585", "#8462A5", "#CD805D"),
}
_palette = _PREFS.get("palette", "01B")
TEAL, ORANGE, BLUE = COLORS = PALETTES[_palette] if isinstance(_palette, str) else tuple(_palette)
AXES = _PREFS.get("axes", "02A")
FONT = _PREFS.get("font", "Arial")
DPI = _PREFS.get("dpi", 600)
INK, GREY = "#20262B", "#5A6369"
MARKERS = ("o", "s", "^")
CORR = LinearSegmentedColormap.from_list("correlation", [
    (0, "#A74926"), (.21, "#E5A26F"), (.5, "#FBFAF6"),
    (.72, "#75C2BB"), (.85, "#008585"), (1, "#06484D")], N=101)


def style():
    """在 with style(): 内建图和保存，退出后恢复原设置。"""
    return mpl.rc_context({
        "font.family": FONT, "font.size": 6.5, "text.color": INK,
        "mathtext.fontset": "custom", "mathtext.rm": FONT, "mathtext.it": f"{FONT}:italic",
        "mathtext.bf": f"{FONT}:bold", "mathtext.cal": FONT,
        "figure.facecolor": "white", "axes.facecolor": "white", "axes.grid": False,
        "axes.prop_cycle": mpl.cycler(color=COLORS), "axes.labelcolor": INK,
        "axes.labelsize": 7, "axes.titlesize": 7, "axes.labelpad": 3.2,
        "axes.linewidth": .55, "axes.edgecolor": "black", "axes.spines.top": AXES == "02B",
        "axes.spines.right": AXES == "02B", "axes.spines.left": True, "axes.spines.bottom": True,
        "legend.frameon": False, "legend.fontsize": 6.25, "lines.linewidth": 1.1,
        "svg.fonttype": "none", "pdf.fonttype": 42, "savefig.bbox": None,
        "savefig.facecolor": "white", "savefig.transparent": False,
        **{f"{axis}tick.{key}": v for axis in "xy" for key, v in
           {"major.width": .55, "major.size": 2.6, "major.pad": 2.6, "color": INK,
            "direction": "in" if AXES == "02B" else "out", "labelsize": 6.5, "minor.visible": False}.items()}
    })


# 画幅单位 mm，轴框按左、下、宽、高占画布的比例定位。
_SINGLE = {
    **{f"0{i}{j}": (.158, .178, .795, .755) for i in (1, 2, 3) for j in "ABC"},
    "04A": (.14, .175, .74, .76), "04B": (.14, .175, .74, .76), "04C": (.18, .175, .64, .65),
    "05A": (.152, .175, .80, .735), "05B": (.152, .175, .80, .65),
    "05C": (.157, .165, .80, .766), "06A": (.245, .175, .69, .755),
    "06B": (.248, .224, .375, .656), "06C": (.245, .175, .69, .755),
    **{f"07{j}": (.235, .25, .69, .67) for j in "ABC"},
    "08A": (.145, .18, .81, .75),
    "08B": (.225, .176, .735, .618), "08C": (.15, .18, .80, .76)
}
# 每个组图面板同时指定字母锚点和轴框。
_MULTI = {
    "09A": (114, [(.012, .995, .074, .605, .90, .35), (.012, .505, .074, .108, .37, .35),
                  (.475, .505, .556, .108, .16, .35), (.731, .505, .812, .108, .16, .35)]),
    "09B": (110, [(.012, .993, .078, .115, .521, .827), (.63, .993, .696, .606, .282, .336),
                  (.63, .505, .696, .115, .282, .336)]),
    "09C": (116, [(.012, .988, .078, .605, .394, .322), (.507, .988, .573, .605, .394, .322),
                  (.012, .492, .078, .105, .394, .322), (.507, .492, .573, .105, .394, .322)])
}


def layout(code=AXES, *, width=None, height=None):
    """返回 (fig, ax)。09 系列只建空面板，返回 (fig, (a, b, ...))。"""
    if code in _SINGLE:
        size = (width or 88, height or (79 if code.startswith("07") else 68))
        fig = plt.figure(figsize=np.array(size) / 25.4)
        ax = fig.add_axes(_SINGLE[code])
        if code.startswith("02"):
            fig._short_axes = code == "02C"
            ax.spines[["right", "top"]].set_visible(code == "02B")
            ax.tick_params(direction="in" if code == "02B" else "out")
        return fig, ax
    h, panels = _MULTI[code]
    fig = plt.figure(figsize=np.array([width or 180, height or h]) / 25.4)
    axes = []
    for letter, (x, y, *rect) in zip("abcd", panels):
        fig.text(x, y, letter, size=8, weight="bold", va="top", color="black")
        axes.append(fig.add_axes(rect))
    return fig, tuple(axes)


def _reserve(ax, width=1, height=1, left=0, bottom=0):
    """组图内为边际分布、图例或数值列留白。"""
    if len(ax.figure.axes) > 1:
        x, y, w, h = ax.get_position().bounds
        ax.set_position([x + left*w, y + bottom*h, width*w, height*h])


def box_swarm(ax, groups):
    """03A。groups 按顺序映射组名到独立观测值，须延伸至距四分位数 1.5 IQR 内的最远观测。"""
    import seaborn as sns
    for i, values in enumerate(groups.values()):
        ax.boxplot([values], positions=[i], widths=.25, showfliers=False, manage_ticks=False,
                   patch_artist=True, boxprops=dict(fc="#ffffff61", ec=INK, lw=.76),
                   medianprops=dict(color=INK, lw=1.1), whiskerprops=dict(color=INK, lw=.62),
                   capprops=dict(color=INK, lw=.62))
    start = len(ax.collections)
    sns.swarmplot(data=list(groups.values()), ax=ax, size=2.75, alpha=.65,
                  linewidth=.25, edgecolor="white", zorder=1)
    for i, points in enumerate(ax.collections[start:]):
        points.set_facecolor(COLORS[i % len(COLORS)])
    ax.set_xticks(range(len(groups)), list(groups))
    ax.tick_params(axis="x", length=0, pad=4)


def distribution(ax, groups, code="03A"):
    """03A 蜂群箱线，03B 半小提琴叠原始点，03C 小提琴。白点为中位数，粗线为四分位距。"""
    if code == "03A":
        return box_swarm(ax, groups)
    if code not in ("03B", "03C"):
        raise ValueError(code)
    rain = code == "03B"
    rng = np.random.default_rng(0)
    for i, values in enumerate(groups.values()):
        color = COLORS[i % len(COLORS)]
        center = i - .05 if rain else i
        values = np.asarray(values, dtype=float)
        body = ax.violinplot([values], positions=[center], widths=.74, showextrema=False)["bodies"][0]
        body.set(facecolor=color, edgecolor=color, alpha=.36, linewidth=.8)
        if rain:
            verts = body.get_paths()[0].vertices
            verts[:, 0] = np.minimum(verts[:, 0], center)
            ax.scatter(i+rng.uniform(.10, .40, len(values)), values, s=7, color=color,
                       edgecolors="white", linewidths=.2, alpha=.85)
        low, med, high = np.quantile(values, [.25, .5, .75])
        ax.plot([i, i], [low, high], lw=2.15, color=INK, solid_capstyle="butt")
        ax.scatter(i, med, s=12, edgecolor=INK, facecolor="white", lw=.7, zorder=3)
    ax.set(xticks=range(len(groups)), xticklabels=list(groups), xlim=(-.57, len(groups)-.43))
    ax.tick_params(axis="x", length=0, pad=4)


def prediction(ax, measured, predicted, *, bins=28, unit=None, code="04C"):
    """04A 散点，04B 六边形计数，04C 同分箱边际分布。传 unit 才标 MAE。"""
    if code not in ("04A", "04B", "04C"):
        raise ValueError(code)
    if code == "04C":
        _reserve(ax, .85, .85)
    x, y = np.asarray(measured), np.asarray(predicted)
    lo, hi = np.min([x, y]), np.max([x, y])
    margin = (hi - lo) * .1 or .5
    limits = lo - margin, hi + margin
    ax.plot(limits, limits, color=GREY, lw=.74, zorder=0)
    if code == "04B":
        cmap = LinearSegmentedColormap.from_list("counts", ["#e9f2f1", "#008585"])
        points = ax.hexbin(x, y, gridsize=bins, extent=limits*2, cmap=cmap, mincnt=1, lw=.15, ec="white")
        bar = ax.figure.colorbar(points, cax=ax.inset_axes([.64, .16, .30, .036]), orientation="horizontal")
        bar.ax.set_title("Count", size=6, pad=3)
        bar.ax.xaxis.set_major_locator(mpl.ticker.MaxNLocator(3, integer=True))
        bar.outline.set_visible(False)
    else:
        ax.scatter(x, y, s=5.4, lw=0, alpha=.31, color=TEAL)
    ax.set(xlim=limits, ylim=limits, aspect="equal")
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_locator(mpl.ticker.MaxNLocator(5))
    if unit is not None:
        ax.text(.055, .90, f"MAE = {np.abs(y-x).mean():.2f} {unit}".strip(),
                transform=ax.transAxes, size=6.4)
    if code != "04C":
        return
    edges = np.linspace(*limits, bins + 1)
    top = ax.inset_axes([0, 1.034, 1, .142])
    side = ax.inset_axes([1.034, 0, .142, 1])
    top.hist(x, edges, color=TEAL, alpha=.65, rwidth=.86)
    side.hist(y, edges, color=BLUE, alpha=.75, rwidth=.86, orientation="horizontal")
    top.set_xlim(limits)
    side.set_ylim(limits)
    top.axis("off")
    side.axis("off")


def trend(ax, x, series, code="05A"):
    """05A/B 各组为 (估计值, 下界, 上界)。05C 各组为个体×时间矩阵，返回自上而下的分面轴。"""
    if code == "05C":
        left, bottom, width, height = ax.get_position().bounds
        step = height / len(series)
        panels = []
        for i, (name, values) in enumerate(series.items()):
            data = np.asarray(values)
            if data.ndim != 2 or data.shape[1] != len(x):
                raise ValueError("05C requires one row per subject and one column per time point.")
            rect = [left, bottom+height-step*(i+1), width*.86, step*.86]
            panel = ax if not i else ax.figure.add_axes(rect, sharex=ax, sharey=ax)
            panel.set_position(rect)
            color = COLORS[i % len(COLORS)]
            panel.plot(x, data.T, lw=.32, alpha=.24, color=color)
            panel.plot(x, np.nanmean(data, axis=0), lw=1.25, color=color)
            panel.text(1.025, .5, name, transform=panel.transAxes, va="center")
            if i < len(series)-1:
                panel.tick_params(axis="x", bottom=False, labelbottom=False)
                if AXES != "02B":
                    panel.spines["bottom"].set_visible(False)
            panels.append(panel)
        return tuple(panels)
    if code not in ("05A", "05B"):
        raise ValueError(code)
    if code == "05B":
        _reserve(ax, height=.87)
    for i, (name, values) in enumerate(series.items()):
        y, low, high = map(np.asarray, values)
        color = COLORS[i % len(COLORS)]
        line = dict(marker=MARKERS[i % len(MARKERS)], color=color, mew=.7,
                    mfc=color if i == 0 else "white", ms=3, label=name)
        if code == "05B":
            ax.errorbar(x, y, yerr=[y-low, high-y], lw=.95, elinewidth=.72, capsize=1.55, **line)
        else:
            ax.fill_between(x, low, high, fc=color, alpha=.15, lw=0)
            ax.plot(x, y, lw=1.26 if i == 0 else .97, **line)
            k = np.flatnonzero(np.isfinite(y))[-1]
            ax.annotate(name, (np.asarray(x)[k], y[k]), xytext=(6, 0),
                        textcoords="offset points", va="center", size=6.45)
    if code == "05B":
        ax.legend(loc="lower center", bbox_to_anchor=(.5, 1.02), ncol=len(series),
                  handlelength=1.3, columnspacing=1.35)
    else:
        ax.margins(x=.035)
        left, right = ax.get_xlim()
        if AXES != "02B":
            ax.spines["bottom"].set_bounds(left, right)
        ax.set_xlim(left, right + .19 * (right-left))


def effects(ax, names, estimate, lower, upper, *, se=None, ref=0, ci="CI", focus=0, code=None):
    """06A 点区间，06B 数值列。06C 需各估计量的标准误 se，并假定正态近似成立。"""
    code = code or ("06B" if se is None else "06C")
    if code == "06C" and (se is None or np.shape(se) != (len(names),) or
                          not np.all(np.isfinite(se) & (np.asarray(se) > 0))):
        raise ValueError("06C requires one positive, finite standard error per estimate.")
    if code not in ("06A", "06B", "06C"):
        raise ValueError(code)
    if code == "06B":
        _reserve(ax, .49, .92, left=.10)
    ax.axvline(ref, lw=.65, color="#9CA8AE")
    rows = range(len(names) - 1, -1, -1)
    for i, (r, v, lo, hi) in enumerate(zip(rows, estimate, lower, upper, strict=True)):
        c = TEAL if i == focus else GREY
        if code == "06A":
            ax.plot([lo, hi], [r, r], ls="none", marker="|", ms=4.5, mew=.9, color=c)
        elif code == "06B":
            if i % 2 == 0:
                ax.add_patch(plt.Rectangle((-.62, r-.44), 2.52, .88, transform=ax.get_yaxis_transform(),
                                           clip_on=False, fc="#F1F5F5", lw=0, zorder=-2))
            label = f"{v:.2f}  [{lo:.2f}, {hi:.2f}]".replace("-", "−")
            ax.text(1.11, r, label, size=6, va="center", transform=ax.get_yaxis_transform())
        else:
            z = np.linspace(-3.6, 3.6, 129)
            x, y = v + se[i]*z, r + .61*np.exp(-z*z/2)
            ax.fill_between(x, r, y, color=c, alpha=.28, lw=0)
            ax.plot(x, y, color=c, lw=.65)
        ax.plot([lo, hi], [r, r], color=c, lw=1.15)
        ax.scatter(v, r, marker="D" if i == focus else "o", s=18, fc=c, ec="white", lw=.55, zorder=4)
    if code == "06B":
        ax.text(1.11, 1.032, f"Estimate [{ci}]", transform=ax.transAxes, weight="bold", size=6.2)
        ax.text(-.08, 1.032, "Trait", transform=ax.transAxes, weight="bold", size=6.2, ha="right")
    ax.set(yticks=rows, yticklabels=names, ylim=(-.58, len(names)-.15))
    if AXES != "02B":
        ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0, pad=5)
    if focus is not None:
        ax.get_yticklabels()[focus].set_weight("bold")


def heatmap(ax, matrix, rows, *, columns=None, label="Pearson r", limits=(-1, 1), cmap=CORR,
            diagonal=False, code="07A"):
    """07A 全矩阵。07B/C 限对称矩阵，上三角标值，下三角为色块或面积正比 |r| 的圆点。"""
    mat = np.asarray(matrix, dtype=float)
    n, m = mat.shape
    if code not in ("07A", "07B", "07C"):
        raise ValueError(code)
    if code != "07A" and (n != m or not np.allclose(mat, mat.T, equal_nan=True)
                          or (columns is not None and list(rows) != list(columns))):
        raise ValueError("Triangular displays require matching labels and a symmetric matrix.")
    _reserve(ax, height=.78, bottom=.22)
    if code == "07C":
        if np.any(np.abs(mat) > 1 + 1e-8):
            raise ValueError("07C requires correlation coefficients between -1 and 1.")
        i, j = np.where(np.tri(n, dtype=bool) & np.isfinite(mat))
        span = ax.get_position().size * ax.figure.get_size_inches() * 72
        area = (.86 * min(span) / n)**2
        obj = ax.scatter(j+.5, i+.5, c=mat[i, j], s=area*np.abs(mat[i, j]),
                         cmap=cmap, vmin=limits[0], vmax=limits[1], lw=0)
    else:
        cells = np.ma.array(mat, mask=np.triu(np.ones_like(mat), 1)) if code == "07B" else mat
        obj = ax.pcolormesh(cells, vmin=limits[0], vmax=limits[1], cmap=cmap, edgecolors="white", lw=.55)
    ax.set(xticks=np.arange(m)+.5, xticklabels=rows if columns is None else columns,
           yticks=np.arange(n)+.5, yticklabels=rows, xlim=(0, m), ylim=(n, 0), aspect="equal")
    plt.setp(ax.get_xticklabels(), rotation=42, ha="right", rotation_mode="anchor")
    ax.tick_params(length=0, pad=3, labelsize=6.1)
    ax.set_frame_on(False)
    for (i, j), r in np.ndenumerate(mat):
        if code != "07A" and i > j and np.isfinite(r):
            continue
        if diagonal or (columns is not None and code == "07A") or i != j or not np.isfinite(r):
            txt = f"{r:.2f}".replace("-", "−") if np.isfinite(r) else "NA"
            if abs(r) < 1:
                txt = txt.replace("0.", ".")
            rgb = obj.cmap(obj.norm(r))[:3]
            dark = (code == "07A" or i == j) and np.dot(rgb, [.2126, .7152, .0722]) < .5
            ax.text(j+.5, i+.5, txt, ha="center", va="center", size=5.8,
                    color="white" if np.isfinite(r) and dark else INK)
    bar = ax.figure.colorbar(obj, cax=ax.inset_axes([.22, -.28, .56, .04]),
                             orientation="horizontal", ticks=np.linspace(*limits, 3))
    bar.outline.set_visible(False)
    bar.solids.set_rasterized(False)
    bar.ax.tick_params(length=1.8, labelsize=6, pad=1.5)
    bar.ax.set_title(label, size=6.5, pad=3)


def _score(p):
    p = np.asarray(p, dtype=float)
    if not np.all((p > 0) & (p <= 1)):
        raise ValueError("P values must be finite and in (0, 1].")
    return -np.log10(p)


def association(ax, chrom, p, cutoff, *, traits=None, peaks=None, top_only=False):
    """08A 单性状，08B 多性状。标记按染色体和位置排好，横轴为标记顺序。
    p 为一维或性状×标记的 P 值，cutoff 同尺度，peaks 为从 0 起的标记索引到名称。
    08B 显示过阈值的标记。top_only=True 时每性状每染色体仅显示最高分。
    """
    chrom = np.asarray(chrom)
    scores, threshold = _score(p), _score(cutoff)
    starts = np.r_[0, np.flatnonzero(chrom[1:] != chrom[:-1])+1]
    stops = np.r_[starts[1:], len(chrom)]
    ax.set(xticks=(starts+stops-1)/2, xticklabels=chrom[starts],
           xlim=(-.5, len(chrom)-.5), xlabel="Chromosome")
    ax.tick_params(axis="x", length=0, pad=4)
    if scores.ndim == 1:
        colors = np.repeat(np.resize(["#86939F", "#CBD3D6"], len(starts)), stops-starts)
        colors[scores >= threshold] = TEAL
        ax.scatter(np.arange(len(chrom)), scores, c=colors, s=2.8, lw=0)
        ax.axhline(threshold, lw=.5, color=GREY)
        ax.set_ylabel("−log$_{10}$(P)")
        ax.set_ylim(0, max(threshold, scores.max())*1.22)
        for k, name in (peaks or {}).items():
            ax.scatter(k, scores[k], fc=TEAL, ec="white", lw=.38, s=15, marker="D", zorder=4)
            ax.annotate(name, (k, scores[k]), xytext=(0, 4), textcoords="offset points", ha="center")
    else:
        _reserve(ax, height=.80)
        for i, row in enumerate(scores):
            ax.axhspan(i-.46, i+.46, fc="#F3F6F7", lw=0, zorder=-1)
            idx = np.flatnonzero(row >= threshold)
            if top_only:
                strongest = np.array([a+np.argmax(row[a:b]) for a, b in zip(starts, stops)])
                idx = strongest[row[strongest] >= threshold]
            ax.scatter(idx, np.full(idx.size, i), s=row[idx]*3.9, alpha=.9, fc=TEAL, lw=0)
        for end in stops[:-1]:
            ax.axvline(end-.5, color="white", lw=1.4, zorder=0)
        ax.set(ylim=(len(scores)-.5, -.58), yticks=range(len(scores)), yticklabels=traits)
        ax.set_frame_on(False)
        ax.tick_params(length=0)
        for k, name in (peaks or {}).items():
            ax.text(k, -.81, name, ha="center")
        levels = np.unique(np.round(np.linspace(threshold, max(threshold, scores.max()), 3), 1))
        handles = [ax.scatter([], [], color=TEAL, s=v*3.9, label=f"{v:g}") for v in levels]
        ax.legend(handles=handles, ncol=3, loc="lower right", bbox_to_anchor=(1, 1.09),
                  handlelength=1, handletextpad=.4, columnspacing=.95)
        ax.text(.04, 1.157, "−log$_{10}$(P)", transform=ax.transAxes)


def volcano(ax, log2fc, adjusted_p, cutoff, *, labels=None):
    """08C。传入已校正的 P 值与同尺度阈值，labels 为从 0 起的索引到名称。"""
    x, y, level = np.asarray(log2fc), _score(adjusted_p), _score(cutoff)
    sig = y >= level
    ax.axhline(level, color=GREY, lw=.55)
    for mask, c, mark in [(~sig | (x == 0), "#B1BBC1", "o"),
                          (sig & (x > 0), TEAL, "^"), (sig & (x < 0), ORANGE, "v")]:
        ax.scatter(x[mask], y[mask], fc=c, marker=mark, s=5.5 if mark == "o" else 10,
                   lw=.18, ec="white", alpha=.84)
    for k, name in (labels or {}).items():
        ax.annotate(name, (x[k], y[k]), xytext=(0, 4), textcoords="offset points", ha="center")
    ax.margins(x=.12, y=.13)
    ax.set(xlabel="log$_2$(fold change)", ylabel="−log$_{10}$(adjusted P)")
    ax.annotate(f"Adjusted P = {cutoff:g}", (.5, level), xycoords=("axes fraction", "data"),
                xytext=(0, 3), textcoords="offset points", ha="center", size=5.8)


def save(fig, path, dpi=DPI):
    """按画幅导出。dpi 用于位图和嵌入的栅格图层。02C 在最终坐标范围内截短轴线。"""
    if getattr(fig, "_short_axes", AXES == "02C"):
        for ax in fig.axes:
            if not ax.axison or not ax.get_frame_on():
                continue
            for key, ticks, limits in (("bottom", ax.get_xticks(), ax.get_xlim()),
                                       ("left", ax.get_yticks(), ax.get_ylim())):
                visible = ticks[(min(limits) <= ticks) & (ticks <= max(limits))]
                if len(visible) >= 2:
                    ax.spines[key].set_bounds(visible.min(), visible.max())
                    ax.spines[key].set_position(("outward", 3))
    metadata = {".png": {"Software": None}, ".svg": {"Creator": None, "Date": None},
                ".pdf": dict.fromkeys(["Creator", "Producer", "CreationDate", "ModDate"])}
    fig.savefig(path, dpi=dpi, metadata=metadata[Path(path).suffix.lower()])

