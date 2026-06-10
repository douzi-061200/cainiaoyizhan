# 电商爆款视频分镜生成工具

> 作者：中山大学-菜鸟驿站 | 成员：贺璇、王灏鸣、吴羽涵

## 项目简介

这是一款 **AI电商短视频分镜生成工具**。上传你喜欢的爆款视频 + 自己的产品视频，AI自动分析爆款视频的「套路」，结合你的产品生成专业的分镜脚本。

## 快速开始

### Windows 用户（推荐）

直接下载最新 [Releases](../../releases) 中的安装包，双击安装即可使用，无需配置任何环境。

### 源码运行

```bash
# 1. 克隆仓库
git clone https://github.com/douzi-061200/cainiaoyizhan.git
cd cainiaoyizhan/windows

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动程序
python main.py
```

## 功能特性

- **智能结构分析**：自动识别爆款视频的Hook/卖点/CTA三段式结构
- **视觉镜头分析**：基于帧差算法检测镜头切换，分析情绪和场景
- **DNA融合**：自研细粒度双向关联算法，实现字幕-镜头多对多映射
- **分镜脚本生成**：自动生成包含画面、口播、字幕、运镜的完整分镜脚本
- **素材缺口分析**：智能检测素材不足并给出补全建议
- **安全合规检查**：敏感词过滤、广告法合规、AIGC标注、未成年人保护

## 项目文档

详细的技术文档、架构图、评分标准、使用说明请查看 [完整项目说明文档](./windows/README.md)

## 技术栈

| 模块 | 技术 |
|------|------|
| 视频处理 | FFmpeg、Whisper |
| 内容生成 | 豆包LLM API |
| 界面框架 | Python Tkinter |
| 打包工具 | PyInstaller + Inno Setup |

## 目录结构

```
├── windows/            # Windows版本源码和打包配置
│   ├── main.py         # GUI主程序
│   ├── build.spec      # PyInstaller打包配置
│   ├── installer.iss   # Inno Setup安装脚本
│   └── README.md       # 完整项目说明文档
├── mac/                # Mac版本源码
├── 项目说明文档.md      # 根目录项目说明
└── .trae/              # 项目配置
```
