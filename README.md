# 🚀 快速开始指南

## 环境要求

### 1. 安装 FFmpeg（必需）

```bash
# Windows: 下载并安装 FFmpeg
# https://ffmpeg.org/download.html#build-windows

# 验证安装
ffmpeg -version
```

### 2. 配置火山方舟 API（必需）

```bash
# 设置环境变量
export VOLCANO_ARK_API_KEY="your-api-key-here"
export VOLCANO_ARK_MODEL="seed-llama-3-8b-instruct"
```

或在 `.env` 文件中配置：

```bash
# backend/.env
VOLCANO_ARK_API_KEY=your-api-key-here
VOLCANO_ARK_MODEL=seed-llama-3-8b-instruct
```

### 3. 安装 Python 依赖

```bash
cd backend
pip install -r requirements.txt
```

## 启动服务

### 启动后端 API

```bash
cd backend
python main.py
```

后端服务将运行在：`http://localhost:8000`

### 启动前端界面

```bash
cd backend
python frontend.py
```

前端界面将运行在：`http://localhost:7860`

## 使用流程

### 1. 视频解析
- 上传样例视频
- 系统自动提取：时长、镜头数、分辨率等

### 2. 结构分析
- 分析脚本结构（Hook-中段-CTA）
- 分析节奏结构（镜头切换、高潮位置）
- 分析包装结构（字幕、封面、转场）

### 3. 新内容输入
- 输入主题
- 添加商品卖点
- 上传素材

### 4. 生成方案
- 选择输出类型：脚本、分镜、时间线、包装建议
- 生成完整的短视频制作方案

## 项目结构

```
backend/
├── main.py              # FastAPI 后端
├── frontend.py          # Gradio 前端
├── models.py            # 数据模型
├── ffmpeg_utils.py      # FFmpeg 工具
├── volcano_api.py       # 火山方舟 API
├── video_parser.py      # 视频解析
├── structure_analyzer.py # 结构分析
├── content_processor.py # 内容处理
├── structure_migrator.py # 结构迁移
└── requirements.txt     # 依赖清单
```

## 配置说明

详细配置说明请查看：[docs/实现说明文档.md](docs/实现说明文档.md)

## 注意事项

1. ⚠️ 必须安装 FFmpeg
2. ⚠️ 必须配置火山方舟 API 密钥
3. 📦 自备测试视频素材
4. 📝 生成的视频为制作指南，非直接生成视频

## 技术支持

如有问题，请查看 `docs/实现说明文档.md` 中的详细说明。
