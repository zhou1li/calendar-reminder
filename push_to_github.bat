@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   推送到 GitHub - Windows 脚本
echo ========================================
echo.

REM 检查是否在git仓库中
git status >nul 2>&1
if errorlevel 1 (
    echo 错误: 当前目录不是Git仓库
    pause
    exit /b 1
)

echo 步骤1: 检查当前远程仓库配置
echo.
git remote -v
echo.

echo 步骤2: 请按照以下步骤操作：
echo 1. 在GitHub上创建新仓库: https://github.com/new
echo 2. 获取仓库URL (格式: https://github.com/用户名/仓库名.git)
echo 3. 使用以下命令添加远程仓库:
echo    git remote add origin 你的仓库URL
echo 4. 使用以下命令推送代码:
echo    git push -u origin master
echo.

echo 或者，如果你已经添加了远程仓库，直接运行:
echo    git push -u origin master
echo.

set /p CHOICE="是否要现在添加远程仓库? (y/n): "
if /i "%CHOICE%"=="y" (
    set /p REPO_URL="请输入GitHub仓库URL: "
    git remote add origin "%REPO_URL%"
    if errorlevel 1 (
        echo 添加远程仓库失败
        pause
        exit /b 1
    )
    echo 远程仓库添加成功
    echo.
    echo 正在推送到GitHub...
    git push -u origin master
    if errorlevel 1 (
        echo 推送失败，请检查网络连接和权限
        pause
        exit /b 1
    )
    echo 推送成功!
) else (
    echo 请手动执行上述步骤
)

echo.
pause
exit /b 0