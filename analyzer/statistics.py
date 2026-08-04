"""
统计分析模块：自动对数据做描述性统计、相关性分析、分组对比
"""
import pandas as pd
import numpy as np
from scipy import stats as sp_stats


def descriptive_stats(df: pd.DataFrame) -> dict:
    """
    对数值列做描述性统计，对文本列做频次统计

    返回:
        {
            "数值列统计": {列名: {count, mean, std, min, 25%, 50%, 75%, max, ...}},
            "文本列统计": {列名: {唯一值数, Top5频次}},
            "整体洞察": [文字总结列表]
        }
    """
    result = {"数值列统计": {}, "文本列统计": {}, "整体洞察": []}

    numeric_cols = df.select_dtypes(include=[np.number]).columns
    text_cols = df.select_dtypes(exclude=[np.number]).columns

    # 数值列描述统计
    if len(numeric_cols) > 0:
        desc = df[numeric_cols].describe(percentiles=[0.25, 0.5, 0.75]).to_dict()
        # 额外加入偏度和峰度
        for col in numeric_cols:
            col_data = df[col].dropna()
            desc[col]["偏度(skewness)"] = round(float(col_data.skew()), 3)
            desc[col]["峰度(kurtosis)"] = round(float(col_data.kurtosis()), 3)
            desc[col]["缺失数"] = int(df[col].isnull().sum())
        result["数值列统计"] = desc

    # 文本列频次统计
    for col in text_cols:
        value_counts = df[col].value_counts()
        result["文本列统计"][col] = {
            "唯一值数": int(len(value_counts)),
            "缺失数": int(df[col].isnull().sum()),
            "Top5": value_counts.head(5).to_dict(),
        }

    # 生成整体洞察
    insights = result["整体洞察"]

    # 数据规模
    insights.append(f"数据集共 {df.shape[0]} 条记录、{df.shape[1]} 个字段")

    # 缺失情况
    missing_cols = [c for c in df.columns if df[c].isnull().sum() > 0]
    if missing_cols:
        insights.append(f"有 {len(missing_cols)} 个字段存在缺失值: {', '.join(missing_cols[:5])}")
    else:
        insights.append("所有字段数据完整，无缺失值 ✅")

    # 数值列分布特征
    for col in list(numeric_cols)[:5]:
        skew = float(df[col].skew())
        if abs(skew) > 1:
            direction = "右偏（有较大值）" if skew > 0 else "左偏（有较小值）"
            insights.append(f"'{col}' 呈{direction}，偏度={skew:.2f}")

    return result


def correlation_analysis(df: pd.DataFrame) -> dict:
    """
    数值列相关性分析（Pearson + Spearman）
    """
    numeric_df = df.select_dtypes(include=[np.number])

    if numeric_df.shape[1] < 2:
        return {"相关性矩阵": {}, "强相关对": [], "提示": "数值列不足2列，无法计算相关性"}

    # Pearson 相关系数
    pearson = numeric_df.corr(method="pearson")
    # Spearman 秩相关系数（对非线性关系更鲁棒）
    spearman = numeric_df.corr(method="spearman")

    # 找出强相关对 (|r| > 0.6)
    strong_pairs = []
    cols = list(numeric_df.columns)
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            r = pearson.iloc[i, j]
            if abs(r) > 0.6:
                direction = "正相关" if r > 0 else "负相关"
                strength = "极强" if abs(r) > 0.8 else "强"
                strong_pairs.append({
                    "列1": cols[i],
                    "列2": cols[j],
                    "pearson_r": round(r, 3),
                    "spearman_r": round(spearman.iloc[i, j], 3),
                    "关系": f"{strength}{direction}",
                })

    strong_pairs.sort(key=lambda x: abs(x["pearson_r"]), reverse=True)

    return {
        "pearson矩阵": pearson.round(3).to_dict(),
        "spearman矩阵": spearman.round(3).to_dict(),
        "强相关对": strong_pairs,
        "top5强相关": strong_pairs[:5],
    }


def group_comparison(df: pd.DataFrame, group_col: str = None) -> dict:
    """
    分组对比分析：自动选择一个合适的文本列做分组，比较各组数值差异
    """
    text_cols = df.select_dtypes(exclude=[np.number]).columns
    numeric_cols = df.select_dtypes(include=[np.number]).columns

    if group_col and group_col in df.columns:
        pass
    elif len(text_cols) > 0:
        # 自动选择：优先选唯一值 2~10 个的列（最适合作分组）
        for col in text_cols:
            n_unique = df[col].nunique()
            if 2 <= n_unique <= 10:
                group_col = col
                break
        else:
            return {"提示": "没有找到适合分组的文本列（需要唯一值 2~10 个）"}
    else:
        return {"提示": "数据中没有文本列可供分组"}

    groups = df.groupby(group_col)
    result = {"分组列": group_col, "分组数": df[group_col].nunique(), "各组统计": {}}

    for name, group_df in groups:
        result["各组统计"][str(name)] = {
            "样本数": len(group_df),
            "占比": f"{len(group_df) / len(df) * 100:.1f}%",
        }
        # 每组数值列的均值
        for num_col in list(numeric_cols)[:5]:
            result["各组统计"][str(name)][f"{num_col}(均值)"] = round(float(group_df[num_col].mean()), 2)

    # 如果只有两组，做 t 检验
    group_names = list(groups.groups.keys())
    if len(group_names) == 2 and len(numeric_cols) > 0:
        result["统计检验"] = {}
        for num_col in list(numeric_cols)[:3]:
            g1 = df[df[group_col] == group_names[0]][num_col].dropna()
            g2 = df[df[group_col] == group_names[1]][num_col].dropna()
            if len(g1) > 1 and len(g2) > 1:
                t_stat, p_val = sp_stats.ttest_ind(g1, g2)
                result["统计检验"][num_col] = {
                    "t统计量": round(float(t_stat), 3),
                    "p值": round(float(p_val), 4),
                    "显著性": "显著差异 ⭐" if p_val < 0.05 else "无显著差异",
                }

    return result
