@echo off
chcp 65001 >nul
title 📊 数据智能分析器

:: 拖拽 Excel/CSV 文件到这个 bat 上即可自动分析
:: 或者直接双击运行，会弹出文件选择框

if "%~1"=="" (
    py main.py
) else (
    py main.py "%~1"
)

echo.
echo 按任意键关闭...
pause >nul
