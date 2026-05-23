"""
统一 API 配置

优先读取环境变量，方便部署和比赛演示时替换配置。
"""

import os


DOUBAO_API_URL = os.getenv(
    "DOUBAO_API_URL",
    "https://ark.cn-beijing.volces.com/api/v3/chat/completions",
)
DOUBAO_DEFAULT_API_KEY = os.getenv(
    "DOUBAO_API_KEY",
    "ark-3a6a7711-6bc2-444d-9572-f9e1887a7aab-40a6c",
)
DOUBAO_DEFAULT_MODEL = os.getenv(
    "DOUBAO_TEXT_MODEL",
    "ep-20260508213828-7ntjl",
)
DOUBAO_VISION_DEFAULT_MODEL = os.getenv(
    "DOUBAO_VISION_MODEL",
    "Doubao-Seed-2.0-vision",
)
