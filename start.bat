@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   个人日程提醒软件 - Windows启动器
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.6或更高版本
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM 检查Python版本
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo Python版本: %PYTHON_VERSION%

REM 检查主程序文件
if not exist "main.py" (
    echo 错误: 找不到主程序文件 main.py
    pause
    exit /b 1
)

REM 运行程序
echo.
echo 正在启动个人日程提醒软件...
echo 按Ctrl+C可退出程序
echo ========================================
echo.

python main.py

if errorlevel 1 (
    echo.
    echo 程序异常退出，错误代码: %errorlevel%
    echo 请检查:
    echo 1. Python是否安装正确
    echo 2. 是否安装了Tkinter
    echo 3. 尝试以管理员身份运行
    pause
)

exit /b 0