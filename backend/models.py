from enum import Enum
from typing import List, Optional
from pydantic import BaseModel


class VideoInfo(BaseModel):
    """视频基础信息"""
    duration: float  # 时长(秒)
    shot_count: int  # 镜头数
    subtitle_summary: Optional[str]  # 字幕/语音概览
    cover_style: Optional[str]  # 封面风格


class ScriptStructure(BaseModel):
    """脚本/段落结构"""
    hook: Optional[str]  # 开头 hook
    middle: Optional[str]  # 中段展开
    cta: Optional[str]  # 结尾 CTA


class RhythmStructure(BaseModel):
    """节奏结构"""
    shot_switch_frequency: Optional[str]  # 镜头切换频率
    paragraph_speed_changes: Optional[str]  # 段落快慢变化
    climax_position: Optional[str]  # 高潮位置


class PackagingStructure(BaseModel):
    """包装结构"""
    subtitle_density: Optional[str]  # 字幕密度
    title_bar: Optional[str]  # 标题条
    stickers: Optional[str]  # 贴纸
    transitions: Optional[str]  # 转场
    cover_style: Optional[str]  # 封面风格


class StructureAnalysisResult(BaseModel):
    """结构拆解分析结果"""
    script_structure: Optional[ScriptStructure] = None
    rhythm_structure: Optional[RhythmStructure] = None
    packaging_structure: Optional[PackagingStructure] = None


class ContentType(str, Enum):
    """内容类型"""
    IMAGE = "image"
    VIDEO = "video"
    TEXT = "text"


class NewContentInput(BaseModel):
    """新内容与素材输入"""
    topic: Optional[str]  # 主题
    product_selling_points: Optional[List[str]]  # 商品卖点
    materials: List[dict]  # 用户素材列表，每项包含 type(ContentType) 和 content


class OutputType(str, Enum):
    """输出类型"""
    SCRIPT = "script"  # 脚本
    STORYBOARD = "storyboard"  # 分镜
    TIMELINE = "timeline"  # 时间线草案
    PACKAGING = "packaging"  # 包装建议
    DEMO = "demo"  # 成片 demo


class GenerationResult(BaseModel):
    """生成结果"""
    output_types: List[OutputType]  # 选择的输出类型
    result: dict  # 具体结果内容


class VideoAnalysisRequest(BaseModel):
    """视频分析请求"""
    video_files: List[str]  # 视频文件路径或URL


class MigrationRequest(BaseModel):
    """结构迁移请求"""
    structure_analysis: StructureAnalysisResult  # 样例结构分析结果
    new_content: NewContentInput  # 新内容
    output_types: List[OutputType]  # 期望的输出类型

