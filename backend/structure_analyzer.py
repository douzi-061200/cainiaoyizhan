from models import VideoInfo, StructureAnalysisResult


class StructureAnalyzer:
    """结构拆解分析模块"""

    def analyze_script_structure(self, video_info: VideoInfo) -> dict:
        """
        分析脚本/段落结构
        
        Args:
            video_info: 视频基础信息
            
        Returns:
            dict: 脚本结构分析结果
        """
        # 基于视频时长划分结构比例
        duration = video_info.duration
        
        # 典型短视频结构比例
        hook_duration = duration * 0.15  # 前15%作为开头hook
        middle_duration = duration * 0.70  # 中间70%作为中段展开
        cta_duration = duration * 0.15    # 最后15%作为结尾CTA
        
        # 计算时间点
        hook_end = hook_duration
        middle_end = hook_duration + middle_duration
        
        # 生成结构描述（模拟分析结果）
        return {
            "hook": {
                "time_range": f"00:00 - {int(hook_end // 60):02d}:{int(hook_end % 60):02d}",
                "duration": round(hook_duration, 2),
                "description": "吸引人的开头，快速抓住观众注意力",
                "suggestion": "建议使用悬念、冲突或惊喜作为hook"
            },
            "middle": {
                "time_range": f"{int(hook_end // 60):02d}:{int(hook_end % 60):02d} - {int(middle_end // 60):02d}:{int(middle_end % 60):02d}",
                "duration": round(middle_duration, 2),
                "description": "内容主体展开，详细介绍产品/主题",
                "suggestion": "建议包含产品演示、使用场景、用户见证等"
            },
            "cta": {
                "time_range": f"{int(middle_end // 60):02d}:{int(middle_end % 60):02d} - {int(duration // 60):02d}:{int(duration % 60):02d}",
                "duration": round(cta_duration, 2),
                "description": "行动号召，引导观众互动",
                "suggestion": "建议明确引导点击、关注、购买等行为"
            }
        }

    def analyze_rhythm_structure(self, video_info: VideoInfo) -> dict:
        """
        分析节奏结构
        
        Args:
            video_info: 视频基础信息
            
        Returns:
            dict: 节奏结构分析结果
        """
        duration = video_info.duration
        shot_count = video_info.shot_count
        
        # 计算平均镜头时长
        avg_shot_duration = duration / shot_count if shot_count > 0 else 0
        
        # 根据平均镜头时长判断节奏类型
        if avg_shot_duration < 2.0:
            rhythm_type = "快速节奏"
            rhythm_description = "镜头切换频繁，节奏紧凑，适合快消品、娱乐内容"
        elif avg_shot_duration < 4.0:
            rhythm_type = "中等节奏"
            rhythm_description = "镜头切换适中，适合讲解、教程类内容"
        else:
            rhythm_type = "缓慢节奏"
            rhythm_description = "镜头切换较慢，适合情感类、纪录片内容"
        
        # 估算高潮位置（通常在视频中部偏后）
        climax_time = duration * 0.6
        climax_position = f"{int(climax_time // 60):02d}:{int(climax_time % 60):02d}"
        
        # 计算镜头切换频率
        switch_frequency = shot_count / duration
        
        return {
            "shot_switch_frequency": rhythm_type,
            "frequency_value": round(switch_frequency, 2),
            "avg_shot_duration": round(avg_shot_duration, 2),
            "rhythm_description": rhythm_description,
            "paragraph_speed_changes": "待分析（需要帧级分析）",
            "climax_position": climax_position,
            "estimated_climax_time": round(climax_time, 2),
            "total_shots": shot_count
        }

    def analyze_packaging_structure(self, video_info: VideoInfo) -> dict:
        """
        分析包装结构
        
        Args:
            video_info: 视频基础信息
            
        Returns:
            dict: 包装结构分析结果
        """
        duration = video_info.duration
        shot_count = video_info.shot_count
        
        # 根据视频特征推断包装风格
        if duration < 30:
            subtitle_density = "高密度"
            subtitle_style = "简洁醒目，大字体"
        elif duration < 60:
            subtitle_density = "中密度"
            subtitle_style = "适中密度，关键信息突出"
        else:
            subtitle_density = "低密度"
            subtitle_style = "适当点缀，不干扰内容"
        
        # 根据节奏推断封面风格
        avg_shot_duration = duration / shot_count if shot_count > 0 else 0
        if avg_shot_duration < 2.0:
            cover_style = "活力动感"
            transition_style = "快速转场，闪白、缩放等"
        else:
            cover_style = "沉稳大气"
            transition_style = "平滑过渡，淡入淡出等"
        
        return {
            "subtitle_density": subtitle_density,
            "subtitle_style": subtitle_style,
            "title_bar": "建议使用品牌色，简洁明了",
            "stickers": "根据内容添加相关贴纸",
            "transitions": transition_style,
            "cover_style": cover_style,
            "packaging_suggestion": "保持风格统一，强化品牌识别"
        }

    def analyze(self, video_info: VideoInfo) -> StructureAnalysisResult:
        """
        综合结构分析（完成3类结构分析）
        
        Args:
            video_info: 视频基础信息
            
        Returns:
            StructureAnalysisResult: 结构分析结果
        """
        script_structure = self.analyze_script_structure(video_info)
        rhythm_structure = self.analyze_rhythm_structure(video_info)
        packaging_structure = self.analyze_packaging_structure(video_info)

        return StructureAnalysisResult(
            script_structure=script_structure,
            rhythm_structure=rhythm_structure,
            packaging_structure=packaging_structure
        )
