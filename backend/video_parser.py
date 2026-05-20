import os
from typing import List
from models import VideoInfo, VideoAnalysisRequest
from ffmpeg_utils import (
    get_video_info, 
    calculate_shots, 
    extract_frame,
    get_video_duration,
    get_video_dimensions,
    get_video_fps
)


class VideoParser:
    """视频输入与解析模块（基于FFmpeg）"""

    def parse_single_video(self, video_path: str) -> VideoInfo:
        """
        解析单个视频，提取基础信息
        
        Args:
            video_path: 视频文件路径
            
        Returns:
            VideoInfo: 视频基础信息
        """
        # 确保临时目录存在
        os.makedirs("temp", exist_ok=True)
        
        # 使用FFmpeg获取视频信息
        info = get_video_info(video_path)
        
        # 提取时长
        duration = get_video_duration(video_path)
        
        # 获取分辨率和帧率
        width, height = get_video_dimensions(video_path)
        fps = get_video_fps(video_path)
        
        # 检测镜头数量
        shot_count = calculate_shots(video_path)
        
        # 提取首帧作为封面
        cover_filename = f"cover_{os.path.basename(video_path)}.jpg"
        cover_path = os.path.join("temp", cover_filename)
        extract_frame(video_path, 0.0, cover_path)
        
        # 尝试提取字幕概览（需要语音识别能力）
        subtitle_summary = None
        
        # 封面风格分析（需要图像分析能力）
        cover_style = None
        
        return VideoInfo(
            duration=duration,
            shot_count=shot_count,
            subtitle_summary=subtitle_summary,
            cover_style=cover_style
        )

    def parse_multiple_videos(self, request: VideoAnalysisRequest) -> List[VideoInfo]:
        """
        批量解析多个视频
        
        Args:
            request: 视频分析请求
            
        Returns:
            List[VideoInfo]: 视频基础信息列表
        """
        results = []
        for video_path in request.video_files:
            video_info = self.parse_single_video(video_path)
            results.append(video_info)
        return results

    def extract_video_features(self, video_path: str) -> dict:
        """
        提取视频特征信息（扩展方法）
        
        Args:
            video_path: 视频文件路径
            
        Returns:
            dict: 视频特征信息
        """
        width, height = get_video_dimensions(video_path)
        fps = get_video_fps(video_path)
        duration = get_video_duration(video_path)
        shot_count = calculate_shots(video_path)
        
        return {
            "duration": duration,
            "shot_count": shot_count,
            "width": width,
            "height": height,
            "fps": fps,
            "avg_shot_duration": duration / shot_count if shot_count > 0 else 0
        }
