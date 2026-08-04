"""
PDF 报告生成器：用 fpdf2 生成带图表的 PDF 报告
纯 Python，无外部依赖，跨平台
"""
from fpdf import FPDF
from pathlib import Path
from datetime import datetime


class PDFReport(FPDF):
    """自定义 PDF 报告类"""

    def __init__(self, file_name: str):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.file_name = file_name
        self.set_auto_page_break(True, 15)
        # 注册中文字体（使用系统自带）
        try:
            self.add_font("CN", "", r"C:\Windows\Fonts\msyh.ttc", uni=True)
            self.add_font("CN", "B", r"C:\Windows\Fonts\msyhbd.ttc", uni=True)
            self.cn = "CN"
        except Exception:
            self.cn = "Helvetica"

    def header(self):
        if self.page_no() == 1:
            return  # 封面不显示页眉
        self.set_font(self.cn, "", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 6, f"Data Analysis Report - {self.file_name}", align="C")
        self.ln(8)

    def footer(self):
        self.set_y(-15)
        self.set_font(self.cn, "", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def cover_page(self, rows, cols):
        """封面"""
        self.add_page()
        self.ln(50)
        self.set_font(self.cn, "B", 32)
        self.set_text_color(44, 62, 80)
        self.cell(0, 15, "Data Analysis Report", align="C")
        self.ln(18)
        self.set_font(self.cn, "", 14)
        self.set_text_color(127, 140, 141)
        self.cell(0, 10, "Automated Data Intelligence & Insights", align="C")
        self.ln(25)
        self.set_font(self.cn, "", 11)
        self.cell(0, 8, f"Source: {self.file_name}", align="C")
        self.ln(8)
        self.cell(0, 8, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", align="C")
        self.ln(8)
        self.cell(0, 8, f"Size: {rows:,} rows x {cols} cols", align="C")

    def section_title(self, title):
        """章节标题"""
        self.ln(4)
        self.set_font(self.cn, "B", 16)
        self.set_text_color(52, 152, 219)
        self.cell(0, 10, title)
        self.ln(10)
        # 下划线
        self.set_draw_color(52, 152, 219)
        self.set_line_width(0.5)
        self.line(self.get_x(), self.get_y(), self.get_x() + 190, self.get_y())
        self.ln(4)

    def body_text(self, text):
        """正文"""
        self.set_font(self.cn, "", 10)
        self.set_text_color(44, 62, 80)
        self.multi_cell(0, 6, text)

    def stat_table(self, title, data: dict):
        """统计表格"""
        self.section_title(title)
        # 计算列宽
        self.set_font(self.cn, "", 9)
        col_w = 190 / max(len(data), 1)
        # 表头
        self.set_fill_color(52, 152, 219)
        self.set_text_color(255, 255, 255)
        for key in data.keys():
            self.cell(col_w, 8, str(key), border=1, fill=True, align="C")
        self.ln()
        # 数据行
        self.set_text_color(44, 62, 80)
        self.set_fill_color(245, 248, 250)
        for i, val in enumerate(data.values()):
            self.cell(col_w, 7, str(val) if not isinstance(val, float) else f"{val:.2f}",
                      border=1, fill=(i % 2 == 0), align="C")
        self.ln(10)

    def chart_image(self, img_path: str, caption: str = ""):
        """插入 PNG 图表"""
        path = Path(img_path)
        if not path.exists():
            self.body_text(f"[Chart not found: {img_path}]")
            return
        self.set_font(self.cn, "", 9)
        self.set_text_color(100, 100, 100)
        if caption:
            self.cell(0, 6, caption)
            self.ln(6)
        # 图表宽度自适应
        self.image(str(path), x=10, w=190)
        self.ln(4)

    def insight_list(self, items: list):
        """洞察列表"""
        for item in items:
            self.set_font(self.cn, "", 10)
            self.set_text_color(44, 62, 80)
            self.set_fill_color(240, 247, 255)
            self.cell(4, 6, "")
            self.cell(186, 6, f"  {item}", fill=True)
            self.ln(8)


def generate_pdf(
    output_path: str,
    file_name: str,
    df_shape: tuple,
    clean_log: dict,
    stats: dict,
    correlation: dict,
    charts_dir: str,
) -> str:
    """生成 PDF 报告"""
    pdf = PDFReport(file_name)
    rows, cols = df_shape

    # === 封面 ===
    pdf.cover_page(rows, cols)

    # === 数据质量 ===
    pdf.add_page()
    pdf.section_title("1. Data Quality Assessment")

    pdf.set_font(pdf.cn, "B", 11)
    pdf.set_text_color(44, 62, 80)
    pdf.cell(0, 8, "Cleaning Operations:")
    pdf.ln(8)
    pdf.insight_list(clean_log.get("操作记录", []))

    # 缺失值图
    missing_path = Path(charts_dir) / "missing_overview.png"
    if missing_path.exists():
        pdf.chart_image(str(missing_path), "Missing Values Overview")

    # 异常值
    outliers = clean_log.get("异常值检测", {})
    if outliers:
        pdf.set_font(pdf.cn, "B", 11)
        pdf.cell(0, 8, "Outlier Detection (IQR Method):")
        pdf.ln(8)
        for col_name, info in outliers.items():
            if info.get("异常值数量", 0) > 0:
                pdf.insight_list([
                    f"{col_name}: {info['异常值数量']} outliers ({info['占比']}), "
                    f"normal range {info['正常范围']}"
                ])

    # === 统计分析 ===
    pdf.add_page()
    pdf.section_title("2. Descriptive Statistics")
    pdf.insight_list(stats.get("整体洞察", []))

    # === 图表 ===
    png_files = sorted(Path(charts_dir).glob("*.png"))
    # 分布图
    dist_files = [f for f in png_files if f.stem.startswith("dist_")]
    if dist_files:
        pdf.add_page()
        pdf.section_title("3. Distribution Analysis")
        for pf in dist_files:
            col = pf.stem.replace("dist_", "")
            pdf.chart_image(str(pf), f"Distribution: {col}")

    # 柱状图
    bar_files = [f for f in png_files if f.stem.startswith("bar_")]
    if bar_files:
        pdf.add_page()
        pdf.section_title("4. Category Frequency")
        for pf in bar_files:
            col = pf.stem.replace("bar_", "")
            pdf.chart_image(str(pf), f"Categories: {col}")

    # 相关性
    corr_path = Path(charts_dir) / "correlation_heatmap.png"
    if corr_path.exists():
        pdf.add_page()
        pdf.section_title("5. Correlation Analysis")
        pdf.chart_image(str(corr_path), "Correlation Heatmap (Pearson)")

        strong = correlation.get("top5强相关", [])
        if strong:
            for p in strong:
                pdf.insight_list([
                    f"{p['列1']} <-> {p['列2']}: r={p['pearson_r']} ({p['关系']})"
                ])

    # 散点图
    scatter_path = Path(charts_dir) / "scatter_matrix.png"
    if scatter_path.exists():
        pdf.add_page()
        pdf.section_title("6. Scatter Matrix")
        pdf.chart_image(str(scatter_path))

    # 分组对比
    group_files = [f for f in png_files if f.stem.startswith("group_")]
    if group_files:
        pdf.add_page()
        pdf.section_title("7. Group Comparison")
        for pf in group_files:
            parts = pf.stem.replace("group_", "").split("_vs_")
            pdf.chart_image(str(pf), f"Comparison: {parts[0]} vs {parts[1]}")

    # === 结论 ===
    pdf.add_page()
    pdf.section_title("8. Conclusions & Recommendations")
    strong = correlation.get("top5强相关", [])
    items = []
    if strong:
        top = strong[0]
        items.append(f"{top['列1']} and {top['列2']} are strongly correlated (r={top['pearson_r']}), further investigation recommended.")
    missing_ops = [op for op in clean_log.get("操作记录", []) if "缺失" in op]
    if missing_ops:
        items.append("Missing values were detected and auto-filled. Consider improving data collection.")
    items.append("Generated by Data Analyzer Pro. Contact the author for custom analysis.")
    pdf.insight_list(items)

    # 保存
    pdf.output(output_path)
    return output_path
