"""
可视化模块：生成图表 PNG 文件，返回相对路径供 HTML 引用
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path

COLORS = {
    "accent": "#3498db", "danger": "#e74c3c", "warning": "#f39c12",
    "palette": ["#3498db", "#e74c3c", "#2ecc71", "#f39c12", "#9b59b6", "#1abc9c", "#e67e22", "#34495e"],
}

sns.set_style("whitegrid")
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.dpi": 120,
    "savefig.dpi": 120,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.15,
    "figure.facecolor": "white",
})

import matplotlib.font_manager as fm
try:
    fm._load_fontmanager(try_read_cache=False)
except Exception:
    pass


def _save(fig: plt.Figure, charts_dir: str, name: str) -> str:
    """保存 PNG，返回 HTML 可用的相对路径"""
    path = Path(charts_dir) / f"{name}.png"
    fig.savefig(str(path), dpi=120, bbox_inches="tight", facecolor="white", edgecolor="none")
    plt.close(fig)
    return f"charts/{name}.png"


def plot_distribution(df, col, charts_dir):
    data = df[col].dropna()
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    sns.histplot(data, kde=True, bins="auto", color=COLORS["accent"], alpha=0.6, ax=axes[0])
    axes[0].axvline(data.mean(), color=COLORS["danger"], linestyle="--", linewidth=1.5,
                    label=f'Mean={data.mean():.2f}')
    axes[0].axvline(data.median(), color=COLORS["warning"], linestyle="--", linewidth=1.5,
                    label=f'Median={data.median():.2f}')
    axes[0].set_title(f"Distribution: {col}", fontsize=12, fontweight="bold")
    axes[0].legend(fontsize=8)
    sns.boxplot(y=data, color=COLORS["accent"], width=0.3, ax=axes[1])
    axes[1].set_title(f"Boxplot: {col}", fontsize=12, fontweight="bold")
    fig.tight_layout()
    return _save(fig, charts_dir, f"dist_{_safe(col)}"), {
        "Mean": round(float(data.mean()), 2), "Median": round(float(data.median()), 2),
        "Std": round(float(data.std()), 2), "Min": round(float(data.min()), 2),
        "Max": round(float(data.max()), 2), "Skewness": round(float(data.skew()), 2),
        "Count": len(data),
    }


def plot_correlation_heatmap(df, charts_dir):
    nums = df.select_dtypes(include=[np.number])
    if nums.shape[1] < 2:
        return None
    corr = nums.corr()
    fig, ax = plt.subplots(figsize=(max(8, len(corr)*0.8), max(6, len(corr)*0.6)))
    mask = np.triu(np.ones_like(corr, dtype=bool))
    sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="RdBu_r",
                center=0, vmin=-1, vmax=1, square=True,
                linewidths=1, linecolor="white", cbar_kws={"shrink": 0.8}, ax=ax)
    ax.set_title("Correlation Heatmap (Pearson)", fontsize=14, fontweight="bold", pad=15)
    fig.tight_layout()
    return _save(fig, charts_dir, "correlation_heatmap")


def plot_top_categories(df, col, charts_dir, top_n=10):
    counts = df[col].value_counts().head(top_n)
    fig, ax = plt.subplots(figsize=(10, 5))
    colors = COLORS["palette"][:len(counts)]
    bars = ax.bar(range(len(counts)), counts.values, color=colors, edgecolor="white")
    ax.set_xticks(range(len(counts)))
    ax.set_xticklabels(counts.index, rotation=30, ha="right", fontsize=9)
    ax.set_title(f"Top {top_n}: {col}", fontsize=13, fontweight="bold")
    ax.set_ylabel("Count")
    for bar, val in zip(bars, counts.values):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+max(counts.values)*0.01,
                str(val), ha="center", va="bottom", fontsize=9, fontweight="bold")
    fig.tight_layout()
    return _save(fig, charts_dir, f"bar_{_safe(col)}")


def plot_group_comparison(df, group_col, value_col, charts_dir):
    means = df.groupby(group_col)[value_col].mean().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10, 5))
    colors = [COLORS["palette"][i%len(COLORS["palette"])] for i in range(len(means))]
    bars = ax.bar(range(len(means)), means.values, color=colors, edgecolor="white")
    ax.set_xticks(range(len(means)))
    ax.set_xticklabels(means.index, rotation=30, ha="right", fontsize=9)
    ax.set_title(f"Mean {value_col} by {group_col}", fontsize=13, fontweight="bold")
    ax.set_ylabel(f"{value_col} (mean)")
    for bar, val in zip(bars, means.values):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+max(means.values)*0.01,
                f"{val:.1f}", ha="center", va="bottom", fontsize=9, fontweight="bold")
    fig.tight_layout()
    return _save(fig, charts_dir, f"group_{_safe(group_col)}_vs_{_safe(value_col)}")


def plot_missing_overview(df, charts_dir):
    missing = df.isnull().sum()
    missing = missing[missing > 0].sort_values(ascending=False)
    if len(missing) == 0:
        return None
    fig, ax = plt.subplots(figsize=(10, max(4, len(missing)*0.5)))
    pcts = (missing / len(df) * 100)
    bars = ax.barh(range(len(missing)), pcts.values, color=COLORS["warning"], edgecolor="white")
    ax.set_yticks(range(len(missing)))
    ax.set_yticklabels(missing.index, fontsize=9)
    ax.set_xlabel("Missing Rate (%)")
    ax.set_title("Missing Values by Column", fontsize=13, fontweight="bold")
    ax.invert_yaxis()
    for bar, p in zip(bars, pcts.values):
        ax.text(bar.get_width()+0.3, bar.get_y()+bar.get_height()/2,
                f"{p:.1f}%", va="center", fontsize=9, fontweight="bold")
    fig.tight_layout()
    return _save(fig, charts_dir, "missing_overview")


def plot_scatter_matrix(df, charts_dir):
    nums = list(df.select_dtypes(include=[np.number]).columns)
    if len(nums) < 2 or len(nums) > 5:
        return None
    g = sns.pairplot(df[nums], diag_kind="kde", plot_kws={"alpha": 0.5, "s": 15})
    g.fig.suptitle("Scatter Matrix", fontsize=14, fontweight="bold", y=1.02)
    path = Path(charts_dir) / "scatter_matrix.png"
    g.fig.savefig(str(path), dpi=120, bbox_inches="tight", facecolor="white")
    plt.close(g.fig)
    return "charts/scatter_matrix.png"


def _safe(col):
    """中文列名 → 安全文件名"""
    import hashlib
    s = "".join(c if c.isascii() and (c.isalnum() or c=="_") else "_" for c in col).strip("_")
    return s if len(s) >= 2 else "col_"+hashlib.md5(col.encode()).hexdigest()[:8]
