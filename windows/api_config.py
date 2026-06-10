"""
统一 API 配置

支持所有 OpenAI 兼容格式的 API（豆包、OpenAI、通义千问、智谱、DeepSeek、硅基流动等）。
优先读取环境变量，方便部署和比赛演示时替换配置。
"""

import os


# OpenAI 兼容的 chat completions 端点地址（可覆盖）
DEFAULT_API_URL = os.getenv(
    "OPENAI_API_BASE_URL",
    "https://ark.cn-beijing.volces.com/api/v3/chat/completions",
)
DEFAULT_VISION_API_URL = os.getenv(
    "OPENAI_VISION_API_BASE_URL",
    DEFAULT_API_URL,
)
DOUBAO_DEFAULT_API_KEY = os.getenv("DOUBAO_API_KEY", "")
DOUBAO_DEFAULT_MODEL = os.getenv("DOUBAO_TEXT_MODEL", "")
DOUBAO_VISION_DEFAULT_MODEL = os.getenv("DOUBAO_VISION_MODEL", "")


API_URL_PRESETS = [
    {"name": "豆包 (火山方舟)", "url": "https://ark.cn-beijing.volces.com/api/v3/chat/completions"},
    {"name": "OpenAI", "url": "https://api.openai.com/v1/chat/completions"},
    {"name": "通义千问", "url": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"},
    {"name": "智谱 GLM", "url": "https://open.bigmodel.cn/api/paas/v4/chat/completions"},
    {"name": "DeepSeek", "url": "https://api.deepseek.com/v1/chat/completions"},
    {"name": "硅基流动", "url": "https://api.siliconflow.cn/v1/chat/completions"},
    {"name": "腾讯混元", "url": "https://api.hunyuan.cloud.tencent.com/v1/chat/completions"},
    {"name": "Moonshot (Kimi)", "url": "https://api.moonshot.cn/v1/chat/completions"},
    {"name": "自定义", "url": ""},
]
