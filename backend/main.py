from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import os

from models import (
    VideoAnalysisRequest,
    StructureAnalysisResult,
    NewContentInput,
    MigrationRequest,
    GenerationResult,
    VideoInfo
)
from video_parser import VideoParser
from structure_analyzer import StructureAnalyzer
from content_processor import ContentValidator
from structure_migrator import StructureMigrator

app = FastAPI(
    title="短视频结构迁移生成系统",
    description="基于样例视频结构分析，结合新内容生成新的短视频方案",
    version="1.0.0"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化各模块
video_parser = VideoParser()
structure_analyzer = StructureAnalyzer()
content_validator = ContentValidator()
structure_migrator = StructureMigrator()


# ==================== 任务1: 样例视频输入与解析 ====================

@app.post("/api/v1/videos/parse", response_model=List[VideoInfo])
async def parse_videos(request: VideoAnalysisRequest):
    """
    解析样例视频，提取基础信息
    
    - 支持输入1条或多样例视频
    - 返回视频的基础信息：时长、镜头数、字幕/语音概览、封面等
    """
    try:
        video_infos = video_parser.parse_multiple_videos(request)
        return video_infos
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"视频解析失败: {str(e)}")


@app.post("/api/v1/videos/upload-parse", response_model=List[VideoInfo])
async def upload_and_parse_videos(files: List[UploadFile] = File(...)):
    """
    上传并解析样例视频
    
    - 支持上传多个视频文件
    - 自动保存到临时目录并解析
    """
    # TODO: 实现文件上传和保存逻辑
    try:
        video_paths = []
        for file in files:
            # 保存上传的文件
            file_path = f"temp/{file.filename}"
            os.makedirs("temp", exist_ok=True)
            with open(file_path, "wb") as f:
                content = await file.read()
                f.write(content)
            video_paths.append(file_path)
        
        request = VideoAnalysisRequest(video_files=video_paths)
        video_infos = video_parser.parse_multiple_videos(request)
        return video_infos
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"视频上传解析失败: {str(e)}")


# ==================== 任务2: 结构拆解 ====================

@app.post("/api/v1/structure/analyze", response_model=StructureAnalysisResult)
async def analyze_video_structure(video_info: VideoInfo):
    """
    分析视频结构
    
    - 至少完成3类结构信息中的任意2类：
      1. 脚本/段落结构（开头hook、中段展开、结尾CTA）
      2. 节奏结构（镜头切换频率、段落快慢变化、高潮位置）
      3. 包装结构（字幕密度、标题条、贴纸、转场、封面风格）
    """
    try:
        analysis_result = structure_analyzer.analyze(video_info)
        return analysis_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"结构分析失败: {str(e)}")


# ==================== 任务3: 新内容与素材输入 ====================

@app.post("/api/v1/content/validate")
async def validate_new_content(new_content: NewContentInput):
    """
    验证新内容与素材
    
    - 支持输入新的主题、商品卖点或用户素材
    - 识别当前素材是否足以支撑目标视频结构
    """
    try:
        validation_result = content_validator.validate_materials(new_content)
        return validation_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"内容验证失败: {str(e)}")


@app.post("/api/v1/content/process")
async def process_new_content(new_content: NewContentInput):
    """
    处理新内容输入
    
    - 解析主题、商品卖点
    - 分类整理用户素材（图片/视频/文案）
    """
    try:
        processed_content = content_validator.process_new_content(new_content)
        return processed_content
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"内容处理失败: {str(e)}")


# ==================== 任务4: 结构迁移与结果生成 ====================

@app.post("/api/v1/migrate/generate", response_model=GenerationResult)
async def migrate_and_generate(request: MigrationRequest):
    """
    基于样例结构和新内容，生成新的短视频方案
    
    - 结果形式可为以下任意两项：
      1. 脚本
      2. 分镜
      3. 时间线草案
      4. 包装建议
      5. 成片 demo
    """
    try:
        generation_result = structure_migrator.migrate(
            structure=request.structure_analysis,
            new_content=request.new_content,
            output_types=request.output_types
        )
        return generation_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"结构迁移生成失败: {str(e)}")


# ==================== 健康检查 ====================

@app.get("/api/v1/health")
async def health_check():
    """健康检查接口"""
    return {"status": "ok", "message": "短视频结构迁移生成系统运行正常"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
