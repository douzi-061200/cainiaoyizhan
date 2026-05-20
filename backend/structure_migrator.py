from typing import List
from models import (
    StructureAnalysisResult,
    NewContentInput,
    OutputType,
    GenerationResult
)


class StructureMigrator:
    """结构迁移与结果生成模块"""

    def generate_script(self, structure: StructureAnalysisResult, new_content: NewContentInput) -> dict:
        """
        生成脚本
        
        Args:
            structure: 样例结构分析结果
            new_content: 新内容
            
        Returns:
            dict: 生成的脚本
        """
        script = structure.script_structure or {}
        hook_info = script.get("hook", {})
        middle_info = script.get("middle", {})
        cta_info = script.get("cta", {})
        
        # 构建脚本内容
        hook_duration = hook_info.get("duration", 9)
        middle_duration = middle_info.get("duration", 42)
        cta_duration = cta_info.get("duration", 9)
        
        selling_points = new_content.product_selling_points or []
        
        script_content = f"""
# 短视频脚本 - {new_content.topic}

## 🎬 整体信息
- 主题：{new_content.topic}
- 总时长：{int(hook_duration + middle_duration + cta_duration)}秒
- 结构比例：Hook({hook_duration:.0f}s) → 中段({middle_duration:.0f}s) → CTA({cta_duration:.0f}s)

---

## 🎯 第一部分：Hook（00:00 - {int(hook_duration // 60):02d}:{int(hook_duration % 60):02d}）
【时长】{hook_duration:.1f}秒
【目标】吸引眼球，引发好奇心

【建议内容】
- 使用悬念式开场："你知道吗？..."
- 展示产品最吸引人的特点
- 提出问题引发思考

【镜头建议】
- 快速剪辑，视觉冲击力强
- 使用特写镜头突出重点

---

## 📖 第二部分：中段展开（{int(hook_duration // 60):02d}:{int(hook_duration % 60):02d} - {int((hook_duration + middle_duration) // 60):02d}:{int((hook_duration + middle_duration) % 60):02d}）
【时长】{middle_duration:.1f}秒
【目标】详细介绍，建立信任

【卖点展示】
"""
        
        for i, point in enumerate(selling_points, 1):
            script_content += f"""
{i}. {point}
   - 展示方式：产品演示/使用场景/对比展示
   - 讲解要点：突出优势和价值
"""
        
        script_content += f"""
---

## 🚀 第三部分：CTA（{int((hook_duration + middle_duration) // 60):02d}:{int((hook_duration + middle_duration) % 60):02d} - {int((hook_duration + middle_duration + cta_duration) // 60):02d}:{int((hook_duration + middle_duration + cta_duration) % 60):02d}）
【时长】{cta_duration:.1f}秒
【目标】引导行动

【建议内容】
- 明确的行动指令："点击下方链接"
- 紧迫感营造："限时优惠"、"数量有限"
- 强化品牌认知

【镜头建议】
- 展示购买/关注按钮
- 品牌Logo展示
- 引导性手势或文字

---

## 💡 脚本要点总结
1. 保持语言简洁，口语化
2. 每段内容聚焦一个核心点
3. 配合画面展示，避免信息过载
4. 节奏紧凑，保持观众注意力
"""
        
        return {
            "script_text": script_content.strip(),
            "hook_duration": hook_duration,
            "middle_duration": middle_duration,
            "cta_duration": cta_duration,
            "topic": new_content.topic,
            "selling_points": selling_points
        }

    def generate_storyboard(self, structure: StructureAnalysisResult, new_content: NewContentInput) -> dict:
        """
        生成分镜
        
        Args:
            structure: 样例结构分析结果
            new_content: 新内容
            
        Returns:
            dict: 生成的分镜
        """
        rhythm = structure.rhythm_structure or {}
        total_shots = rhythm.get("total_shots", 15)
        avg_shot_duration = rhythm.get("avg_shot_duration", 4)
        rhythm_type = rhythm.get("shot_switch_frequency", "中等节奏")
        
        storyboard = []
        current_time = 0.0
        
        # Hook部分 (约占15%)
        hook_shots = int(total_shots * 0.15) or 2
        for i in range(hook_shots):
            storyboard.append({
                "shot_number": i + 1,
                "time_code": f"{int(current_time // 60):02d}:{int(current_time % 60):02d}",
                "duration": round(avg_shot_duration * 0.8, 1),
                "scene": "Hook",
                "description": f"开场镜头{i+1}：吸引眼球的视觉内容",
                "suggestion": "使用高对比度画面，快速剪辑"
            })
            current_time += avg_shot_duration * 0.8
        
        # 中段部分 (约占70%)
        middle_shots = int(total_shots * 0.70) or 10
        selling_points = new_content.product_selling_points or ["产品特点"]
        
        for i in range(middle_shots):
            point_idx = i % len(selling_points)
            storyboard.append({
                "shot_number": hook_shots + i + 1,
                "time_code": f"{int(current_time // 60):02d}:{int(current_time % 60):02d}",
                "duration": round(avg_shot_duration, 1),
                "scene": "Middle",
                "description": f"卖点展示{i+1}：{selling_points[point_idx]}",
                "suggestion": "清晰展示产品，配合文字说明"
            })
            current_time += avg_shot_duration
        
        # CTA部分 (约占15%)
        cta_shots = int(total_shots * 0.15) or 2
        for i in range(cta_shots):
            storyboard.append({
                "shot_number": hook_shots + middle_shots + i + 1,
                "time_code": f"{int(current_time // 60):02d}:{int(current_time % 60):02d}",
                "duration": round(avg_shot_duration * 1.2, 1),
                "scene": "CTA",
                "description": f"行动号召{i+1}",
                "suggestion": "明确展示行动按钮或二维码"
            })
            current_time += avg_shot_duration * 1.2
        
        return {
            "total_shots": len(storyboard),
            "rhythm_type": rhythm_type,
            "avg_shot_duration": avg_shot_duration,
            "estimated_total_duration": round(current_time, 1),
            "storyboard": storyboard
        }

    def generate_timeline(self, structure: StructureAnalysisResult, new_content: NewContentInput) -> dict:
        """
        生成时间线草案
        
        Args:
            structure: 样例结构分析结果
            new_content: 新内容
            
        Returns:
            dict: 生成的时间线草案
        """
        script = structure.script_structure or {}
        
        hook_duration = script.get("hook", {}).get("duration", 9)
        middle_duration = script.get("middle", {}).get("duration", 42)
        cta_duration = script.get("cta", {}).get("duration", 9)
        
        total_duration = hook_duration + middle_duration + cta_duration
        
        timeline = [
            {
                "segment": "Hook",
                "start_time": 0.0,
                "end_time": hook_duration,
                "duration": hook_duration,
                "percentage": round(hook_duration / total_duration * 100, 1),
                "color": "#FF6B6B",
                "description": "吸引眼球的开头",
                "key_points": ["快速切入主题", "制造悬念", "视觉冲击"]
            },
            {
                "segment": "Middle",
                "start_time": hook_duration,
                "end_time": hook_duration + middle_duration,
                "duration": middle_duration,
                "percentage": round(middle_duration / total_duration * 100, 1),
                "color": "#4ECDC4",
                "description": "内容主体展开",
                "key_points": ["介绍产品卖点", "展示使用场景", "建立信任"]
            },
            {
                "segment": "CTA",
                "start_time": hook_duration + middle_duration,
                "end_time": total_duration,
                "duration": cta_duration,
                "percentage": round(cta_duration / total_duration * 100, 1),
                "color": "#45B7D1",
                "description": "行动号召",
                "key_points": ["明确引导", "营造紧迫感", "强化品牌"]
            }
        ]
        
        # 添加高潮位置标记
        climax_time = total_duration * 0.6
        climax_segment = "Middle"
        if climax_time > hook_duration + middle_duration:
            climax_segment = "CTA"
        elif climax_time < hook_duration:
            climax_segment = "Hook"
        
        return {
            "total_duration": round(total_duration, 1),
            "time_units": "seconds",
            "climax_position": {
                "time": round(climax_time, 1),
                "time_code": f"{int(climax_time // 60):02d}:{int(climax_time % 60):02d}",
                "segment": climax_segment,
                "description": "视频高潮位置"
            },
            "timeline": timeline
        }

    def generate_packaging_suggestions(self, structure: StructureAnalysisResult, new_content: NewContentInput) -> dict:
        """
        生成包装建议
        
        Args:
            structure: 样例结构分析结果
            new_content: 新内容
            
        Returns:
            dict: 包装建议
        """
        packaging = structure.packaging_structure or {}
        
        return {
            "subtitle": {
                "density": packaging.get("subtitle_density", "中密度"),
                "style": packaging.get("subtitle_style", "适中密度，关键信息突出"),
                "color": "#FFFFFF",
                "font_size": "24-32px",
                "position": "底部居中",
                "suggestion": "关键信息使用醒目颜色，保持简洁"
            },
            "title_bar": {
                "position": "顶部",
                "background": "渐变半透明",
                "font_size": "18-24px",
                "suggestion": "使用品牌主色调，文字简洁明了"
            },
            "stickers": {
                "style": "简洁现代",
                "suggestions": [
                    "添加品牌Logo贴纸",
                    "使用表情符号增加活力",
                    "关键数据用数字贴纸突出"
                ]
            },
            "transitions": {
                "style": packaging.get("transitions", "平滑过渡"),
                "suggestions": [
                    "快速节奏视频使用闪白/缩放转场",
                    "中等节奏视频使用淡入淡出",
                    "保持转场风格统一"
                ]
            },
            "cover": {
                "style": packaging.get("cover_style", "活力动感"),
                "requirements": [
                    "清晰展示产品主体",
                    "添加醒目标题文字",
                    "使用品牌色调",
                    "人物出镜增加亲和力"
                ]
            },
            "music": {
                "style": "轻快流行",
                "volume": "20-30%",
                "suggestion": "选择无版权音乐，避免侵权"
            }
        }

    def generate_demo(self, structure: StructureAnalysisResult, new_content: NewContentInput) -> dict:
        """
        生成制作说明（由于无生视频Token，生成详细制作指南）
        
        Args:
            structure: 样例结构分析结果
            new_content: 新内容
            
        Returns:
            dict: 成片制作说明
        """
        timeline = self.generate_timeline(structure, new_content)
        storyboard = self.generate_storyboard(structure, new_content)
        packaging = self.generate_packaging_suggestions(structure, new_content)
        
        total_duration = timeline["total_duration"]
        
        demo_content = f"""
# 🎬 短视频制作指南

## 📋 项目概览
- 主题：{new_content.topic}
- 时长：{total_duration:.1f}秒
- 镜头数：{storyboard["total_shots"]}个

---

## 🎯 结构规划

| 段落 | 时长 | 占比 | 功能 |
|------|------|------|------|
| Hook | {timeline["timeline"][0]["duration"]:.1f}s | {timeline["timeline"][0]["percentage"]}% | 吸引注意力 |
| Middle | {timeline["timeline"][1]["duration"]:.1f}s | {timeline["timeline"][1]["percentage"]}% | 内容展开 |
| CTA | {timeline["timeline"][2]["duration"]:.1f}s | {timeline["timeline"][2]["percentage"]}% | 引导行动 |

---

## 📝 分镜清单 ({storyboard["total_shots"]}个镜头)

"""
        
        for shot in storyboard["storyboard"]:
            demo_content += f"""
### 镜头{shot["shot_number"]}
- 时间：{shot["time_code"]}
- 时长：{shot["duration"]}秒
- 场景：{shot["scene"]}
- 内容：{shot["description"]}
- 建议：{shot["suggestion"]}
"""
        
        demo_content += f"""

---

## 🎨 包装规范

### 字幕设置
- 密度：{packaging["subtitle"]["density"]}
- 字体大小：{packaging["subtitle"]["font_size"]}
- 颜色：{packaging["subtitle"]["color"]}
- 位置：{packaging["subtitle"]["position"]}

### 封面要求
- 风格：{packaging["cover"]["style"]}
- 要求：{', '.join(packaging["cover"]["requirements"])}

### 转场风格
- 类型：{packaging["transitions"]["style"]}

---

## 🎵 音效建议
- 背景音乐：{packaging["music"]["style"]}
- 音量：{packaging["music"]["volume"]}

---

## 📦 输出设置
- 分辨率：1080x1920（竖屏）
- 帧率：30fps
- 格式：MP4
- 编码：H.264

---

## 💡 制作建议
1. 使用剪映/PR等工具按分镜制作
2. 保持节奏紧凑，避免拖沓
3. 重点内容添加字幕强调
4. 导出前检查画面比例和清晰度
"""
        
        return {
            "type": "制作指南",
            "format": "markdown",
            "content": demo_content.strip(),
            "total_duration": total_duration,
            "shot_count": storyboard["total_shots"],
            "recommended_tools": ["剪映", "Premiere Pro", "Final Cut Pro", "Remotion"]
        }

    def migrate(self, 
                structure: StructureAnalysisResult, 
                new_content: NewContentInput, 
                output_types: List[OutputType]) -> GenerationResult:
        """
        综合结构迁移与生成
        
        Args:
            structure: 样例结构分析结果
            new_content: 新内容
            output_types: 期望的输出类型列表
            
        Returns:
            GenerationResult: 生成结果
        """
        result_data = {}
        
        if OutputType.SCRIPT in output_types:
            result_data['script'] = self.generate_script(structure, new_content)
            
        if OutputType.STORYBOARD in output_types:
            result_data['storyboard'] = self.generate_storyboard(structure, new_content)
            
        if OutputType.TIMELINE in output_types:
            result_data['timeline'] = self.generate_timeline(structure, new_content)
            
        if OutputType.PACKAGING in output_types:
            result_data['packaging'] = self.generate_packaging_suggestions(structure, new_content)
            
        if OutputType.DEMO in output_types:
            result_data['demo'] = self.generate_demo(structure, new_content)
        
        return GenerationResult(
            output_types=output_types,
            result=result_data
        )
