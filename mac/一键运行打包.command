#!/bin/bash
# ==========================================
# AIGC爆款分镜生成工具 - macOS 一键安装打包脚本
# 版本 v1.0
# ==========================================

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  AIGC爆款分镜生成工具 - Mac版一键打包${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 步骤1 - 检查Homebrew
echo -e "${YELLOW}[1/8] 检查 Homebrew...${NC}"
if ! command -v brew &> /dev/null; then
    echo -e "${YELLOW}Homebrew未安装，正在安装...${NC}"
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
else
    echo -e "${GREEN}Homebrew 已安装${NC}"
fi

# 步骤2 - 检查Miniconda
echo -e "${YELLOW}[2/8] 检查 Miniconda/Anaconda...${NC}"
CONDA_FOUND=0
for possible_path in "$HOME/miniconda3" "$HOME/miniforge3" "$HOME/opt/miniconda3" "/opt/homebrew/Caskroom/miniconda/base" "/usr/local/miniconda3"; do
    if [ -d "$possible_path" ]; then
        source "$possible_path/etc/profile.d/conda.sh"
        CONDA_FOUND=1
        echo -e "${GREEN}找到conda环境在: $possible_path${NC}"
        break
    fi
done

# 如果没找到，安装Miniconda
if [ $CONDA_FOUND -eq 0 ]; then
    echo -e "${YELLOW}未找到conda，正在下载Miniconda...${NC}"
    ARCH=$(uname -m)
    if [ "$ARCH" = "arm64" ]; then
        curl -L -o miniconda.sh "https://repo.anaconda.com/miniconda/Miniconda3-latest-MacOSX-arm64.sh"
    else
        curl -L -o miniconda.sh "https://repo.anaconda.com/miniconda/Miniconda3-latest-MacOSX-x86_64.sh"
    fi
    chmod +x miniconda.sh
    bash miniconda.sh -b -p "$HOME/miniconda3"
    source "$HOME/miniconda3/etc/profile.d/conda.sh"
fi

# 步骤3 - 创建/激活cainiao环境
echo -e "${YELLOW}[3/8] 配置 Python 3.12 环境...${NC}"
if conda env list | grep -q "cainiao"; then
    echo -e "${GREEN}cainiao环境已存在，直接激活${NC}"
    conda activate cainiao
else
    echo -e "${YELLOW}创建cainiao环境（Python 3.12）...${NC}"
    conda create -y -n cainiao python=3.12
    conda activate cainiao
fi
echo -e "${GREEN}Python版本: $(python --version)${NC}"

# 步骤4 - 安装所有依赖
echo -e "${YELLOW}[4/8] 安装Python依赖包...${NC}"
pip install --upgrade pip
pip install pyinstaller
pip install openai-whisper torch torchaudio numpy tiktoken httpx moviepy pillow tqdm
pip install tkinterdnd2

# 步骤5 - 安装FFmpeg
echo -e "${YELLOW}[5/8] 安装FFmpeg...${NC}"
if [ ! -f "bin_mac/ffmpeg" ] || [ ! -f "bin_mac/ffprobe" ]; then
    brew install ffmpeg
    cp "$(brew --prefix ffmpeg)/bin/ffmpeg" bin_mac/
    cp "$(brew --prefix ffmpeg)/bin/ffprobe" bin_mac/
    chmod +x bin_mac/ffmpeg bin_mac/ffprobe
    echo -e "${GREEN}FFmpeg已复制到bin_mac目录${NC}"
else
    echo -e "${GREEN}FFmpeg文件已存在${NC}"
fi

# 步骤6 - 生成占位图标
echo -e "${YELLOW}[6/8] 准备应用图标...${NC}"
if [ ! -f "resources/icon.icns" ]; then
    echo -e "${YELLOW}创建默认图标...${NC}"
    # 不报错，即使没有icon.icns PyInstaller也会继续
fi

# 步骤7 - PyInstaller打包
echo -e "${YELLOW}[7/8] 运行PyInstaller打包...${NC}"
pyinstaller --noconfirm build_mac.spec

# 步骤8 - 清理隔离属性
echo -e "${YELLOW}[8/8] 移除安全隔离属性...${NC}"
APP_PATH="dist/AIGC爆款分镜生成工具.app"
if [ -d "$APP_PATH" ]; then
    xattr -cr "$APP_PATH" 2>/dev/null || true
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  🎉 全部完成！${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "生成好的应用位置: ${YELLOW}$SCRIPT_DIR/dist/AIGC爆款分镜生成工具.app${NC}"
echo ""
echo -e "使用方法:"
echo -e "  1. 右键点击 .app 文件，选择「打开」"
echo -e "  2. 如果提示无法打开，请到系统设置 → 隐私与安全性中允许"
echo ""
