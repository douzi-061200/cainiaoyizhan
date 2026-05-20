from typing import List, Optional
from models import NewContentInput, StructureAnalysisResult


class ContentValidator:
    """新内容与素材验证模块"""

    def validate_materials(self, new_content: NewContentInput) -> dict:
        """
        验证素材是否足够支撑目标视频结构
        
        Args:
            new_content: 新内容与素材输入
            
        Returns:
            dict: 验证结果，包含是否足够、缺少什么等
        """
        # 检查素材类型
        material_types = set()
        material_count = 0
        
        if new_content.materials:
            for material in new_content.materials:
                mat_type = material.get('type', 'text')
                material_types.add(mat_type)
                material_count += 1
        
        has_image = 'image' in material_types
        has_video = 'video' in material_types
        has_text = 'text' in material_types
        
        # 检查主题和卖点
        has_topic = bool(new_content.topic and new_content.topic.strip())
        has_selling_points = bool(new_content.product_selling_points and len(new_content.product_selling_points) > 0)
        
        # 评估素材充足度
        issues = []
        suggestions = []
        
        if not has_topic:
            issues.append("缺少主题")
            suggestions.append("请输入视频主题")
        
        if not has_selling_points:
            issues.append("缺少商品卖点")
            suggestions.append("请添加至少一个商品卖点")
        
        if material_count == 0:
            issues.append("缺少素材")
            suggestions.append("至少需要上传图片、视频或文案中的一种")
        elif material_count < 3:
            suggestions.append("建议提供更多素材以丰富内容")
        
        # 判断是否足够
        is_sufficient = len(issues) == 0
        
        return {
            "sufficient": is_sufficient,
            "issues": issues,
            "suggestions": suggestions,
            "has_image": has_image,
            "has_video": has_video,
            "has_text": has_text,
            "has_topic": has_topic,
            "has_selling_points": has_selling_points,
            "material_count": material_count,
            "material_types": list(material_types)
        }

    def process_new_content(self, new_content: NewContentInput) -> dict:
        """
        处理新内容输入
        
        Args:
            new_content: 新内容与素材输入
            
        Returns:
            dict: 处理后的新内容
        """
        # 分类整理素材
        materials_by_type = {
            "image": [],
            "video": [],
            "text": []
        }
        
        if new_content.materials:
            for material in new_content.materials:
                mat_type = material.get('type', 'text')
                if mat_type in materials_by_type:
                    materials_by_type[mat_type].append(material)
        
        # 提取卖点列表
        selling_points = new_content.product_selling_points or []
        
        return {
            "topic": new_content.topic,
            "topic_clean": new_content.topic.strip() if new_content.topic else None,
            "selling_points": selling_points,
            "selling_points_count": len(selling_points),
            "materials": new_content.materials or [],
            "materials_by_type": materials_by_type,
            "total_materials": len(new_content.materials) if new_content.materials else 0,
            "has_image": len(materials_by_type["image"]) > 0,
            "has_video": len(materials_by_type["video"]) > 0,
            "has_text": len(materials_by_type["text"]) > 0
        }

    def suggest_materials(self, structure: StructureAnalysisResult) -> dict:
        """
        根据目标结构建议所需素材
        
        Args:
            structure: 目标视频结构
            
        Returns:
            dict: 素材建议
        """
        suggestions = {
            "required": [],
            "recommended": [],
            "optional": []
        }
        
        # 根据脚本结构建议素材
        script = structure.script_structure
        if script:
            suggestions["required"].append("封面图（用于吸引点击）")
            suggestions["required"].append("产品主图/视频（核心展示）")
            suggestions["recommended"].append("使用场景图/视频")
            suggestions["recommended"].append("用户见证或评价素材")
        
        # 根据节奏结构建议素材数量
        rhythm = structure.rhythm_structure
        if rhythm:
            shot_count = rhythm.get("total_shots", 15)
            suggestions["optional"].append(f"建议准备 {shot_count} 个以上的素材片段")
        
        # 根据包装结构建议素材风格
        packaging = structure.packaging_structure
        if packaging:
            cover_style = packaging.get("cover_style", "")
            suggestions["required"].append(f"符合「{cover_style}」风格的封面")
        
        return suggestions
