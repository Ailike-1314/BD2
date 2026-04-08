@echo off
REM 棕色尘埃II自动化脚本快速启动
echo 正在激活bd2auto环境...
call conda activate bd2auto

echo.
echo 请选择要执行的操作：
echo 1. 运行主自动化脚本
echo 2. 运行截图辅助工具
echo 3. 运行环境测试
echo 4. 查看日志文件
echo 5. 退出
echo.

set /p choice="请输入选项 (1-5): "

if "%choice%"=="1" (
    echo 正在运行主自动化脚本...
    python bd2_automation.py
    pause
    exit /b
)

if "%choice%"=="2" (
    echo 正在运行截图辅助工具...
    python capture_screenshots.py
    pause
    exit /b
)

if "%choice%"=="3" (
    echo 正在运行环境测试...
    python test_automation.py
    pause
    exit /b
)

if "%choice%"=="4" (
    echo 正在显示日志文件内容...
    if exist automation.log (
        type automation.log
    ) else (
        echo 日志文件不存在。
    )
    pause
    exit /b
)

if "%choice%"=="5" (
    echo 退出。
    exit /b
)

echo 无效选项。
pause