"""
HTML 报告生成器：将所有分析结果和图表组装成精美的 HTML 报告
"""
from datetime import datetime
from pathlib import Path


def build_html_report(
    file_name: str,
    df_shape: tuple,
    clean_log: dict,
    stats: dict,
    correlation: dict,
    charts: dict,
) -> str:
    """
    组装完整的 HTML 分析报告
    """
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    rows, cols = df_shape

    # === 预计算所有需要的数据 ===
    outlier_info = clean_log.get("异常值检测", {})
    normal_field_count = cols
    if outlier_info:
        normal_field_count = cols - len([k for k, v in outlier_info.items() if v.get("异常值数量", 0) > 0])

    clean_ops = clean_log.get("操作记录", [])
    insights = stats.get("整体洞察", [])
    num_stats = stats.get("数值列统计", {})
    text_stats = stats.get("文本列统计", {})
    strong_pairs = correlation.get("top5强相关", [])
    has_strong_corr = len(strong_pairs) > 0

    # 缺失值图表
    missing_chart_html = ""
    missing_chart = charts.get("missing_overview")
    if missing_chart:
        missing_chart_html = f"""
    <div class="block">
        <h3>Missing Value Overview</h3>
        <img class="chart-img" src="{missing_chart}">
    </div>"""

    # 异常值表格行
    outlier_rows = ""
    if outlier_info:
        for col_name, info in outlier_info.items():
            n_out = info.get("异常值数量", 0)
            if n_out > 0:
                badge = '<span class="tag tag-yellow">Warning</span>'
                outlier_rows += (
                    f'<tr><td>{col_name}</td>'
                    f'<td>{n_out} {badge}</td>'
                    f'<td>{info["占比"]}</td>'
                    f'<td>{info["正常范围"]}</td></tr>\n'
                )

    # 数值列统计表格行
    num_stat_rows = ""
    for col_name, stat in num_stats.items():
        num_stat_rows += (
            f'<tr><td><strong>{col_name}</strong></td>'
            f'<td>{stat.get("mean", "-"):.2f}</td>'
            f'<td>{stat.get("std", "-"):.2f}</td>'
            f'<td>{stat.get("min", "-"):.2f}</td>'
            f'<td>{stat.get("50%", "-"):.2f}</td>'
            f'<td>{stat.get("max", "-"):.2f}</td>'
            f'<td>{stat.get("偏度(skewness)", "-")}</td>'
            f'<td>{stat.get("峰度(kurtosis)", "-")}</td></tr>\n'
        )

    # 文本列统计表格行
    text_stat_rows = ""
    for col_name, info in text_stats.items():
        top5 = ", ".join([f"{k}({v})" for k, v in info.get("Top5", {}).items()])
        text_stat_rows += (
            f'<tr><td><strong>{col_name}</strong></td>'
            f'<td>{info["唯一值数"]}</td>'
            f'<td>{info["缺失数"]}</td>'
            f'<td style="font-size:0.85em">{top5}</td></tr>\n'
        )

    # 强相关表格行
    corr_rows = ""
    for pair in strong_pairs:
        badge = '<span class="tag tag-green">Very Strong</span>' if abs(pair["pearson_r"]) > 0.8 else '<span class="tag tag-blue">Strong</span>'
        corr_rows += (
            f'<tr><td>{pair["列1"]}</td><td>{pair["列2"]}</td>'
            f'<td>{pair["pearson_r"]}</td><td>{pair["spearman_r"]}</td>'
            f'<td>{pair["关系"]} {badge}</td></tr>\n'
        )

    # === 构建 HTML 各部分 ===

    # 清洗记录列表
    clean_list_html = ""
    for op in clean_ops:
        clean_list_html += f'            <li>{op}</li>\n'

    # 洞察列表
    insight_list_html = ""
    for insight in insights:
        insight_list_html += f'            <li>{insight}</li>\n'

    # 分布图 section
    dist_section_html = ""
    dist_charts = {k: v for k, v in charts.items() if k.startswith("dist_")}
    if dist_charts:
        dist_section_html = """
<div class="section">
    <div class="section-title"><span class="icon">📉</span> Distribution Analysis</div>"""
        for name, img in dist_charts.items():
            col_name = name.replace("dist_", "")
            dist_section_html += f"""
    <div class="block">
        <h3>Field: [{col_name}]</h3>
        <img class="chart-img" src="{img}">
    </div>"""
        dist_section_html += "\n</div>"

    # 柱状图 section
    bar_section_html = ""
    bar_charts = {k: v for k, v in charts.items() if k.startswith("bar_")}
    if bar_charts:
        bar_section_html = """
<div class="section">
    <div class="section-title"><span class="icon">📊</span> Category Frequency</div>"""
        for name, img in bar_charts.items():
            col_name = name.replace("bar_", "")
            bar_section_html += f"""
    <div class="block">
        <h3>Category: [{col_name}]</h3>
        <img class="chart-img" src="{img}">
    </div>"""
        bar_section_html += "\n</div>"

    # 相关性 section
    corr_section_html = ""
    corr_chart = charts.get("correlation_heatmap")
    if corr_chart:
        corr_section_html = f"""
<div class="section">
    <div class="section-title"><span class="icon">🔗</span> Correlation Analysis</div>
    <div class="block">
        <img class="chart-img" src="{corr_chart}">
    </div>"""
        if strong_pairs:
            corr_section_html += f"""
    <div class="block">
        <h3>Strong Correlations Found</h3>
        <table>
            <tr><th>Field A</th><th>Field B</th><th>Pearson r</th><th>Spearman r</th><th>Description</th></tr>
            {corr_rows}
        </table>
    </div>"""
        corr_section_html += "\n</div>"

    # 散点图 section
    scatter_section_html = ""
    scatter_chart = charts.get("scatter_matrix")
    if scatter_chart:
        scatter_section_html = f"""
<div class="section">
    <div class="section-title"><span class="icon">🔵</span> Scatter Matrix</div>
    <div class="block">
        <img class="chart-img" src="{scatter_chart}">
    </div>
</div>"""

    # 分组对比 section
    group_section_html = ""
    group_charts = {k: v for k, v in charts.items() if k.startswith("group_")}
    if group_charts:
        group_section_html = """
<div class="section">
    <div class="section-title"><span class="icon">⚖️</span> Group Comparison</div>"""
        for name, img in group_charts.items():
            parts = name.replace("group_", "").split("_vs_")
            group_section_html += f"""
    <div class="block">
        <h3>Comparison: {parts[0]} vs {parts[1]}</h3>
        <img class="chart-img" src="{img}">
    </div>"""
        group_section_html += "\n</div>"

    # 结论建议
    recommend_items = ""
    if has_strong_corr:
        top_pair = strong_pairs[0]
        recommend_items += f'            <li><strong>{top_pair["列1"]}</strong> and <strong>{top_pair["列2"]}</strong> are strongly correlated (r={top_pair["pearson_r"]}), further investigation recommended</li>\n'
    missing_ops = [op for op in clean_ops if "缺失" in op]
    if missing_ops:
        recommend_items += '            <li>Missing values were detected and auto-filled during cleaning. Consider improving data collection to reduce missing rates</li>\n'
    recommend_items += '            <li>This report was auto-generated by Data Analyzer Pro. For custom analysis or further development, contact the author</li>\n'

    # === 组装完整 HTML ===
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Data Analysis Report - {file_name}</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Microsoft YaHei", sans-serif;
    background: #f0f2f5;
    color: #2c3e50;
    line-height: 1.7;
}}
.cover {{
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    color: white;
    padding: 80px 60px;
    text-align: center;
}}
.cover h1 {{
    font-size: 2.8em;
    margin-bottom: 20px;
    letter-spacing: 3px;
}}
.cover .subtitle {{
    font-size: 1.2em;
    opacity: 0.8;
    margin-bottom: 40px;
}}
.cover .meta {{
    display: flex;
    justify-content: center;
    gap: 60px;
    font-size: 0.95em;
    opacity: 0.7;
    flex-wrap: wrap;
}}
.summary-cards {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 20px;
    padding: 40px 60px;
    max-width: 1200px;
    margin: -30px auto 0;
}}
.card {{
    background: white;
    border-radius: 16px;
    padding: 28px 24px;
    text-align: center;
    box-shadow: 0 4px 20px rgba(0,0,0,0.08);
    transition: transform 0.2s;
}}
.card:hover {{ transform: translateY(-3px); }}
.card .number {{
    font-size: 2.4em;
    font-weight: 800;
    background: linear-gradient(135deg, #3498db, #2ecc71);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}}
.card .label {{ color: #7f8c8d; font-size: 0.9em; margin-top: 8px; }}
.section {{
    max-width: 1200px;
    margin: 0 auto 30px;
    padding: 0 60px;
}}
.section-title {{
    font-size: 1.6em;
    font-weight: 700;
    margin-bottom: 20px;
    padding-bottom: 12px;
    border-bottom: 3px solid #3498db;
}}
.block {{
    background: white;
    border-radius: 16px;
    padding: 30px;
    margin-bottom: 20px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}}
.block h3 {{ margin-bottom: 18px; font-size: 1.15em; color: #2c3e50; }}
.chart-img {{
    width: 100%;
    border-radius: 8px;
    margin: 10px 0;
}}
table {{
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0;
    font-size: 0.9em;
}}
th {{
    background: #f8f9fa;
    padding: 12px 14px;
    text-align: left;
    font-weight: 600;
    border-bottom: 2px solid #dee2e6;
    color: #495057;
}}
td {{
    padding: 10px 14px;
    border-bottom: 1px solid #e9ecef;
}}
tr:hover td {{ background: #f8f9ff; }}
.insight-list {{ list-style: none; padding: 0; }}
.insight-list li {{
    padding: 10px 16px;
    margin: 6px 0;
    border-left: 4px solid #3498db;
    background: #f0f7ff;
    border-radius: 0 8px 8px 0;
    font-size: 0.95em;
}}
.tag {{
    display: inline-block;
    padding: 3px 10px;
    border-radius: 12px;
    font-size: 0.8em;
    font-weight: 600;
}}
.tag-green {{ background: #d4edda; color: #155724; }}
.tag-yellow {{ background: #fff3cd; color: #856404; }}
.tag-red {{ background: #f8d7da; color: #721c24; }}
.tag-blue {{ background: #d6eaf8; color: #1a5276; }}
.recommend-box {{
    background: linear-gradient(135deg, #fff3cd, #ffeeba);
    border: 2px solid #f39c12;
    border-radius: 16px;
    padding: 28px 32px;
    margin: 20px 0;
}}
.recommend-box h3 {{ color: #856404; margin-bottom: 12px; }}
.footer {{
    text-align: center;
    padding: 40px;
    color: #95a5a6;
    font-size: 0.85em;
}}
</style>
</head>
<body>

<div class="cover">
    <h1>📊 Data Analysis Report</h1>
    <div class="subtitle">Automated Data Intelligence &amp; Insights</div>
    <div class="meta">
        <span>📁 Source: {file_name}</span>
        <span>📅 Generated: {now}</span>
        <span>📏 Size: {rows:,} rows x {cols} cols</span>
    </div>
</div>

<div class="summary-cards">
    <div class="card">
        <div class="number">{rows:,}">
        <div class="label">📋 Total Records</div>
    </div>
    <div class="card">
        <div class="number">{cols}">
        <div class="label">📌 Total Fields</div>
    </div>
    <div class="card">
        <div class="number">{normal_field_count}">
        <div class="label">✅ Clean Fields</div>
    </div>
    <div class="card">
        <div class="number">{len(clean_ops)}">
        <div class="label">🔧 Cleaning Ops</div>
    </div>
</div>

<div class="section">
    <div class="section-title"><span class="icon">🔍</span> Data Quality Assessment</div>
    <div class="block">
        <h3>Cleaning Operations</h3>
        <ul class="insight-list">
{clean_list_html}
        </ul>
    </div>
{missing_chart_html}
    <div class="block">
        <h3>Outlier Detection (IQR Method)</h3>
        <table>
            <tr><th>Field</th><th>Outlier Count</th><th>Ratio</th><th>Normal Range</th></tr>
{outlier_rows}
        </table>
    </div>
</div>

<div class="section">
    <div class="section-title"><span class="icon">📈</span> Descriptive Statistics</div>
    <div class="block">
        <h3>🤖 Data Insights</h3>
        <ul class="insight-list">
{insight_list_html}
        </ul>
    </div>
    <div class="block">
        <h3>Numeric Fields Summary</h3>
        <table>
            <tr><th>Field</th><th>Mean</th><th>Std</th><th>Min</th><th>Median</th><th>Max</th><th>Skew</th><th>Kurt</th></tr>
{num_stat_rows}
        </table>
    </div>
    <div class="block">
        <h3>Categorical Fields Overview</h3>
        <table>
            <tr><th>Field</th><th>Unique Values</th><th>Missing</th><th>Top 5 Values</th></tr>
{text_stat_rows}
        </table>
    </div>
</div>

{dist_section_html}

{bar_section_html}

{corr_section_html}

{scatter_section_html}

{group_section_html}

<div class="section">
    <div class="section-title"><span class="icon">💡</span> Conclusions &amp; Recommendations</div>
    <div class="recommend-box">
        <h3>📌 Data-Driven Recommendations</h3>
        <ul class="insight-list">
{recommend_items}
        </ul>
    </div>
</div>

<div class="footer">
    <p>🤖 Data Analyzer Pro v1.0 · Automated Data Intelligence Tool</p>
    <p>Supports Excel / CSV · Drag-and-drop to generate professional reports</p>
    <p style="margin-top:12px">Generated: {now}</p>
</div>

</body>
</html>"""

    return html


def save_report(html: str, output_path: str) -> str:
    """保存 HTML 报告到文件"""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    return output_path
