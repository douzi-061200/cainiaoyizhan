@echo off
chcp 65001 >nul
echo ========================================
echo 电商爆款视频分镜生成工具 - 打包脚本
echo ========================================
echo.

echo [1/3] 检查依赖...
pip show pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo 正在安装 PyInstaller...
    pip install pyinstaller
)

echo.
echo [2/3] 开始打包...
echo 这可能需要几分钟时间，请耐心等待...
echo.

pyinstaller --noconfirm build.spec

echo.
echo [3/3] 打包完成！
echo.
echo 输出目录: dist\电商爆款视频分镜生成工具\
echo 可执行文件: dist\电商爆款视频分镜生成工具\电商爆款视频分镜生成工具.exe
echo.
echo 按任意键退出...
pause >nul
