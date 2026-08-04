"""
数据加载模块：支持 Excel (.xlsx/.xls) 和 CSV 文件自动识别加载
"""
import pandas as pd
from pathlib import Path


def load_data(file_path: str) -> pd.DataFrame:
    """
    根据文件后缀自动选择合适的引擎加载数据

    参数:
        file_path: 文件路径

    返回:
        pd.DataFrame: 加载好的数据表
    """
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix in (".xlsx", ".xls"):
        # Excel 文件：尝试 openpyxl（新格式）→ xlrd（旧格式）
        engine = "openpyxl" if suffix == ".xlsx" else "xlrd"
        try:
            df = pd.read_excel(file_path, engine=engine)
        except Exception:
            # 兜底：不指定引擎，让 pandas 自动选择
            df = pd.read_excel(file_path)
    elif suffix == ".csv":
        # CSV 文件：尝试常见编码
        for encoding in ["utf-8", "utf-8-sig", "gbk", "gb2312", "latin-1"]:
            try:
                df = pd.read_csv(file_path, encoding=encoding)
                break
            except (UnicodeDecodeError, UnicodeError):
                continue
        else:
            raise ValueError(f"无法识别 CSV 文件编码: {file_path}")
    else:
        raise ValueError(f"不支持的文件格式: {suffix}，支持 .xlsx/.xls/.csv")

    print(f"✅ 已加载: {path.name} ({df.shape[0]} 行 × {df.shape[1]} 列)")
    return df


def quick_info(df: pd.DataFrame) -> dict:
    """快速获取数据集基本信息"""
    info = {
        "shape": df.shape,
        "columns": list(df.columns),
        "dtypes": df.dtypes.to_dict(),
        "missing_count": df.isnull().sum().to_dict(),
        "missing_pct": (df.isnull().sum() / len(df) * 100).round(2).to_dict(),
    }
    return info
