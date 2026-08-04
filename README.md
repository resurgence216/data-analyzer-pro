# 📊 数据智能分析器 (Data Analyzer Pro)

> 拖入 Excel/CSV → 自动清洗 → 一键生成全套分析结果（HTML 报告 + PDF + 高清图表 + 清洗后数据）

一个面向非技术用户的一站式数据分析工具。不需要任何编程基础，把数据文件拖进去，5 秒出专业分析报告。

## ✨ 功能特性

- **智能数据清洗** — 自动检测并处理缺失值（中位数填充）、异常值（IQR 方法）、重复数据
- **统计分析** — 均值/中位数/标准差/偏度/峰度全自动计算，自动生成数据洞察
- **相关性分析** — Pearson + Spearman 双矩阵，自动发现强相关字段
- **分组对比** — 自动选择分组字段，含 t 检验显著性判断
- **7 种可视化图表** — 分布直方图、箱线图、柱状图、相关性热力图、散点图矩阵、分组对比图、缺失值总览
- **一键全套交付**：
  - 📕 **PDF 报告**（手机/平板/电脑都能看）
  - 📄 **HTML 报告**（交互式，浏览器直接打开）
  - 📈 **PNG 高清图表**（可直接贴 PPT / 论文）
  - 📋 **清洗后数据.xlsx**（可直接使用）
  - 📝 **分析摘要.txt**（关键结论，复制即用）

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行

```bash
# 直接分析指定文件
python main.py 你的数据.xlsx

# 或双击运行，弹出文件选择框
# Windows 也可以把 Excel/CSV 拖到 一键运行.bat 上
```

### 3. 查看结果

运行完成后自动打开输出文件夹，包含全部交付物：

```
你的数据_分析结果/
├── 📕 数据报告.pdf        ← 手机友好，微信直接发
├── 📄 数据报告.html       ← 电脑交互式浏览
├── 📋 清洗后数据.xlsx      ← 清洗后的数据
├── 📈 charts/             ← 15 张高清 PNG 图表
└── 📝 分析摘要.txt         ← 关键结论
```

## 📁 项目结构

```
data_analyzer/
├── main.py                 ← 主程序入口
├── 一键运行.bat             ← Windows 双击运行
├── generate_demo.py        ← 生成演示数据
├── requirements.txt        ← Python 依赖
└── analyzer/
    ├── data_loader.py      ← 数据加载（Excel/CSV 多编码兼容）
    ├── cleaner.py          ← 数据清洗（缺失值/异常值/重复）
    ├── statistics.py       ← 统计分析（描述统计/相关性/t检验）
    ├── visualizer.py       ← 图表生成（matplotlib + seaborn）
    ├── reporter.py         ← HTML 报告生成
    └── pdf_report.py       ← PDF 报告生成（fpdf2，纯 Python 无额外依赖）
```

## 🛠️ 技术栈

Python 3.10+ · Pandas · NumPy · Matplotlib · Seaborn · openpyxl · fpdf2

## 🧠 数据分析能力

| 功能 | 说明 |
|------|------|
| 缺失值处理 | 数值列中位数填充，文本列标记"未知" |
| 异常值检测 | IQR 方法，标注正常范围 |
| 描述性统计 | 含偏度、峰度，自动生成文本洞察 |
| 相关性分析 | Pearson + Spearman 双矩阵 |
| 分组对比 | 自动选组 + t 检验显著性 |
| 可视化 | 7 种图表类型自动生成 |

## 📄 License

MIT

---

*Made for 数学建模 & 数据分析接单 · Powered by Claude Code*
