"""
数据智能分析器 — 全家桶版
用法:
    python main.py                     → 弹出文件选择对话框
    python main.py data.xlsx           → 直接分析指定文件
    python main.py data.csv            → 支持 CSV 格式

输出：{文件名}_分析结果/  文件夹，包含：
    - 数据报告.html       可视化分析报告
    - 清洗后数据.xlsx      清洗后的 Excel
    - 图表/                PNG 高清图表（可贴 PPT/论文）
    - 分析摘要.txt         关键结论文字
"""
import sys, os, webbrowser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from analyzer.data_loader import load_data
from analyzer.cleaner import clean_data
from analyzer.statistics import descriptive_stats, correlation_analysis, group_comparison
from analyzer.visualizer import (
    plot_distribution, plot_correlation_heatmap, plot_top_categories,
    plot_group_comparison, plot_missing_overview, plot_scatter_matrix,
)
from analyzer.reporter import build_html_report, save_report
from analyzer.pdf_report import generate_pdf


def select_file():
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk(); root.withdraw(); root.attributes("-topmost", True)
        path = filedialog.askopenfilename(
            title="选择要分析的数据文件",
            filetypes=[("Excel 文件", "*.xlsx *.xls"), ("CSV 文件", "*.csv"), ("所有文件", "*.*")],
        )
        root.destroy()
        return path or None
    except Exception:
        return None


def generate_summary(df_clean, stats, correlation, clean_log) -> str:
    """生成分析摘要文本"""
    lines = []
    lines.append("=" * 50)
    lines.append("数据智能分析摘要")
    lines.append("=" * 50)
    lines.append(f"数据规模: {df_clean.shape[0]} 条记录, {df_clean.shape[1]} 个字段")
    lines.append(f"清洗操作: {len(clean_log.get('操作记录', []))} 项")
    lines.append("")

    # 关键统计
    lines.append("【关键统计指标】")
    for col, stat in list(stats.get("数值列统计", {}).items())[:5]:
        lines.append(f"  {col}: 均值={stat.get('mean', '-'):.2f}, 中位数={stat.get('50%', '-'):.2f}, 标准差={stat.get('std', '-'):.2f}")
    lines.append("")

    # 强相关
    strong = correlation.get("top5强相关", [])
    if strong:
        lines.append("【强相关关系】")
        for p in strong:
            lines.append(f"  {p['列1']} ↔ {p['列2']}: r={p['pearson_r']} ({p['关系']})")
        lines.append("")

    # 洞察
    lines.append("【数据洞察】")
    for insight in stats.get("整体洞察", []):
        lines.append(f"  • {insight}")
    lines.append("")

    lines.append("=" * 50)
    lines.append("由「数据智能分析器」自动生成")
    lines.append("如需深度解读或定制分析，请联系作者")
    return "\n".join(lines)


def analyze(file_path: str):
    """完整分析流程 → 输出全家桶文件夹"""
    file_name = Path(file_path).name
    base_name = Path(file_path).stem
    input_dir = Path(file_path).parent

    # 输出文件夹
    out_dir = str(input_dir / f"{base_name}_分析结果")
    charts_dir = str(Path(out_dir) / "charts")
    os.makedirs(charts_dir, exist_ok=True)

    print(f"\n{'='*60}")
    print(f"📊 数据智能分析器 v1.0")
    print(f"{'='*60}")
    print(f"📁 输入: {file_name}")
    print(f"📂 输出: {out_dir}/")
    print(f"{'='*60}")

    # [1/5] 加载
    print(f"\n[1/5] 加载数据...")
    df_orig = load_data(file_path)

    # [2/5] 清洗
    print(f"\n[2/5] 清洗数据...")
    df_clean, clean_log = clean_data(df_orig.copy())
    for op in clean_log.get("操作记录", []):
        print(f"  🔧 {op}")

    # 导出清洗后 Excel
    excel_path = str(Path(out_dir) / "清洗后数据.xlsx")
    df_clean.to_excel(excel_path, index=False, engine="openpyxl")
    print(f"  📋 清洗后数据已导出: 清洗后数据.xlsx")

    # [3/5] 统计
    print(f"\n[3/5] 统计分析...")
    stats = descriptive_stats(df_clean)
    for insight in stats.get("整体洞察", []):
        print(f"  💡 {insight}")
    correlation = correlation_analysis(df_clean)
    group_result = group_comparison(df_clean)

    # [4/5] 图表
    print(f"\n[4/5] 生成图表...")
    charts = {}

    mc = plot_missing_overview(df_orig, charts_dir)
    if mc:
        charts["missing_overview"] = mc
        print("  📊 缺失值总览")

    nums = list(df_clean.select_dtypes(include=["number"]).columns)
    for i, col in enumerate(nums[:6]):
        try:
            img, _ = plot_distribution(df_clean, col, charts_dir)
            charts[f"dist_{col}"] = img
            print(f"  📉 {col} ({i+1}/{min(len(nums),6)})")
        except Exception as e:
            print(f"  ⚠️ {col}: {e}")

    texts = list(df_clean.select_dtypes(exclude=["number"]).columns)
    for i, col in enumerate(texts[:4]):
        try:
            img = plot_top_categories(df_clean, col, charts_dir)
            charts[f"bar_{col}"] = img
            print(f"  📊 {col} ({i+1}/{min(len(texts),4)})")
        except Exception as e:
            print(f"  ⚠️ {col}: {e}")

    if len(nums) >= 2:
        try:
            ch = plot_correlation_heatmap(df_clean, charts_dir)
            if ch:
                charts["correlation_heatmap"] = ch
                print("  🔗 相关性热力图")
        except Exception as e:
            print(f"  ⚠️ 相关图: {e}")

    if 2 <= len(nums) <= 5:
        try:
            sm = plot_scatter_matrix(df_clean, charts_dir)
            if sm:
                charts["scatter_matrix"] = sm
                print("  🔵 散点图矩阵")
        except Exception as e:
            print(f"  ⚠️ 散点图: {e}")

    if group_result.get("分组列"):
        gcol = group_result["分组列"]
        for num_col in nums[:3]:
            try:
                img = plot_group_comparison(df_clean, gcol, num_col, charts_dir)
                charts[f"group_{gcol}_vs_{num_col}"] = img
                print(f"  ⚖️ {gcol} × {num_col}")
            except Exception as e:
                print(f"  ⚠️ 分组图: {e}")

    # [5/5] 报告 + 摘要
    print(f"\n[5/5] 生成报告和摘要...")

    if group_result.get("分组列"):
        stats["分组分析"] = group_result

    html = build_html_report(
        file_name=file_name, df_shape=df_clean.shape,
        clean_log=clean_log, stats=stats,
        correlation=correlation, charts=charts,
    )

    html_path = str(Path(out_dir) / "数据报告.html")
    save_report(html, html_path)
    print(f"  📄 报告: 数据报告.html")

    summary = generate_summary(df_clean, stats, correlation, clean_log)
    summary_path = str(Path(out_dir) / "分析摘要.txt")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(summary)
    print(f"  📝 摘要: 分析摘要.txt")

    # PDF 报告
    try:
        pdf_path = str(Path(out_dir) / "数据报告.pdf")
        generate_pdf(pdf_path, file_name, df_clean.shape,
                     clean_log, stats, correlation, charts_dir)
        print(f"  📕 PDF: 数据报告.pdf")
    except Exception as e:
        print(f"  ⚠️ PDF 生成失败: {e}")
        pdf_path = None

    # 统计图表数量
    png_count = len(list(Path(charts_dir).glob("*.png")))
    print(f"\n{'='*60}")
    print(f"✅ 分析完成！")
    print(f"📂 {out_dir}/")
    print(f"   ├── 数据报告.html        ({len(charts)+1} 张图表)")
    if pdf_path:
        print(f"   ├── 数据报告.pdf         (手机/平板友好)")
    print(f"   ├── 清洗后数据.xlsx       ({df_clean.shape[0]}行×{df_clean.shape[1]}列)")
    print(f"   ├── charts/              ({png_count} 个 PNG 高清图表)")
    print(f"   └── 分析摘要.txt")
    print(f"{'='*60}\n")

    # 打开 HTML 报告
    abs_html = os.path.abspath(html_path).replace(chr(92), '/')
    webbrowser.open(f"file:///{abs_html}")
    print("🌐 已在浏览器中打开报告")

    # 打开输出文件夹
    os.startfile(out_dir)
    print(f"📂 已打开输出文件夹\n")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if args:
        file_path = args[0]
    else:
        file_path = select_file()
        if not file_path:
            print("❌ 未选择文件。")
            print("💡 提示: 也可以拖拽 Excel/CSV 到 main.py 上运行")
            return

    if not os.path.exists(file_path):
        print(f"❌ 文件不存在: {file_path}")
        return

    try:
        analyze(file_path)
    except Exception as e:
        print(f"\n❌ 出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
