"""
数据清洗模块：自动检测并处理缺失值、异常值、重复值
"""
import pandas as pd
import numpy as np


def clean_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """
    自动清洗数据，并记录每一步的操作

    返回:
        (清洗后的 DataFrame, 清洗日志)
    """
    log = {"原始行数": len(df), "原始列数": len(df.columns), "操作记录": []}

    # 1. 删除全空行
    before = len(df)
    df = df.dropna(how="all")
    if len(df) < before:
        log["操作记录"].append(f"删除全空行: {before - len(df)} 行")

    # 2. 删除全空列
    before_cols = len(df.columns)
    df = df.dropna(axis=1, how="all")
    if len(df.columns) < before_cols:
        log["操作记录"].append(f"删除全空列: {before_cols - len(df.columns)} 列")

    # 3. 删除完全重复的行
    before = len(df)
    df = df.drop_duplicates()
    if len(df) < before:
        log["操作记录"].append(f"删除重复行: {before - len(df)} 行")

    # 4. 调整列名（去除前后空格）
    df.columns = df.columns.str.strip()

    # 5. 智能填充缺失值
    fill_log = []
    for col in df.columns:
        missing_count = int(df[col].isnull().sum())
        if missing_count > 0:
            if pd.api.types.is_numeric_dtype(df[col]):
                # 数值列：用中位数填充（比均值更抗异常值）
                median_val = df[col].median()
                df[col] = df[col].fillna(median_val)
                fill_log.append(f"'{col}' (数值) 缺失 {missing_count} 个（{missing_count/len(df)*100:.1f}%）→ 中位数填充")
            else:
                # 文本列：用"未知"填充
                df[col] = df[col].fillna("未知")
                fill_log.append(f"'{col}' (文本) 缺失 {missing_count} 个（{missing_count/len(df)*100:.1f}%）→ '未知' 填充")

    if fill_log:
        log["操作记录"].extend(fill_log)

    # 6. 异常值检测（IQR 方法，仅记录不删除）
    outlier_info = {}
    for col in df.select_dtypes(include=[np.number]).columns:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR
        outliers = df[(df[col] < lower) | (df[col] > upper)]
        if len(outliers) > 0:
            outlier_info[col] = {
                "异常值数量": len(outliers),
                "占比": f"{len(outliers) / len(df) * 100:.1f}%",
                "正常范围": f"[{lower:.2f}, {upper:.2f}]",
            }

    log["异常值检测"] = outlier_info
    log["清洗后行数"] = len(df)
    log["清洗后列数"] = len(df.columns)

    return df, log
