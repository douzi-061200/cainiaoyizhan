#!/bin/bash
# AIGC爆款分镜生成工具 - Mac 版本打包脚本
# 请在 Mac 电脑上运行此脚本

set -e

echo "========================================"
echo "AIGC爆款分镜生成工具 - Mac 打包脚本"
echo "========================================"
echo ""

# 检查系统
if [[ "$(uname)" != "Darwin" ]]; then
    echo "错误：此脚本只能在 macOS 系统上运行"
    exit 1
fi

echo "当前目录: $(pwd)"
echo ""

# 步骤 1: 检查 Python
echo "步骤 1: 检查 Python 环境..."
if ! command -v python3 &> /dev/null; then
    echo "未找到 Python3，请先安装 Python 3.10+"
    echo "   安装方法: brew install python@3.12"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "Python 版本: $PYTHON_VERSION"

# 检查 Python 版本是否 >= 3.10
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
if [[ $PYTHON_MAJOR -lt 3 ]] || [[ $PYTHON_MAJOR -eq 3 && $PYTHON_MINOR -lt 10 ]]; then
    echo "Python 版本需要 3.10 或更高"
    exit 1
fi

# 步骤 2: 安装依赖
echo ""
echo "步骤 2: 安装依赖..."
pip3 install -r requirements.txt

# 检查 PyInstaller
if ! command -v pyinstaller &> /dev/null; then
    echo "   正在安装 PyInstaller..."
    pip3 install pyinstaller
fi

# 步骤 3: 下载 Mac 版 FFmpeg
echo ""
echo "步骤 3: 准备 FFmpeg..."

FFMPEG_DIR="./bin"
mkdir -p "$FFMPEG_DIR"

if [[ -f "$FFMPEG_DIR/ffmpeg" ]] && [[ -f "$FFMPEG_DIR/ffprobe" ]]; then
    echo "FFmpeg 已存在"
else
    echo "   正在下载 FFmpeg..."
    
    # 使用 Homebrew 安装 FFmpeg
    if command -v brew &> /dev/null; then
        brew install ffmpeg
        
        # 复制 FFmpeg 到 bin 目录
        FFMPEG_PATH=$(which ffmpeg)
        FFPROBE_PATH=$(which ffprobe)
        
        cp "$FFMPEG_PATH" "$FFMPEG_DIR/ffmpeg"
        cp "$FFPROBE_PATH" "$FFMPEG_DIR/ffprobe"
        
        chmod +x "$FFMPEG_DIR/ffmpeg"
        chmod +x "$FFMPEG_DIR/ffprobe"
    else
        echo "未找到 Homebrew，请先安装 Homebrew"
        echo "   安装方法: /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
        exit 1
    fi
fi

echo "FFmpeg 准备完成"

# 步骤 4: 使用 PyInstaller 打包
echo ""
echo "步骤 4: 开始打包..."

pyinstaller --noconfirm mac_build.spec

echo ""
echo "打包完成！"

# 步骤 5: 创建 DMG 安装包
echo ""
echo "步骤 5: 创建 DMG 安装包..."

if [[ -d "dist/AIGC爆款分镜生成工具.app" ]]; then
    # 使用 hdiutil 创建 DMG
    hdiutil create -volname "AIGC爆款分镜生成工具" \
                   -srcfolder "dist/AIGC爆款分镜生成工具.app" \
                   -ov -format UDZO \
                   "AIGC爆款分镜生成工具_v1.0.dmg"
    
    echo ""
    echo "========================================"
    echo "Mac 版本打包完成！"
    echo "========================================"
    echo ""
    echo "输出文件:"
    echo "   - dist/AIGC爆款分镜生成工具.app"
    echo "   - AIGC爆款分镜生成工具_v1.0.dmg"
    echo ""
    echo "使用说明:"
    echo "   1. 将 .dmg 文件发送给用户"
    echo "   2. 用户双击打开 .dmg"
    echo "   3. 拖拽应用到 /Applications 文件夹"
    echo ""
else
    echo "打包失败，未找到 .app 文件"
    exit 1
fi
