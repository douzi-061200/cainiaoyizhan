"""
结构拆解可视化模块
功能：
1. 节奏结构可视化（Hook/卖点/CTA 时间轴分布）
2. 镜头切换频率统计（次/分钟）
3. 高潮位置时间戳分布
4. 结构迁移对比可视化（样例 vs 新内容）
"""

import json
from typing import Dict, List, Any


def calculate_shot_switch_frequency(shots: List[Dict]) -> float:
    """
    计算镜头切换频率（次/分钟）
    基于DNA中的镜头列表计算单位时间内的镜头切换次数
    """
    if not shots or len(shots) <= 1:
        return 0.0
    
    total_duration = shots[-1].get("end_time", 0) - shots[0].get("start_time", 0)
    if total_duration <= 0:
        return 0.0
    
    switch_count = len(shots) - 1
    frequency = (switch_count / total_duration) * 60  # 转换为次/分钟
    return round(frequency, 2)


def find_climax_positions(dna: Dict) -> List[Dict]:
    """
    查找高潮位置时间戳分布
    基于情绪作用和镜头类型识别高潮点
    """
    shots = dna.get("shots", [])
    subtitles = dna.get("subtitles", [])
    climax_positions = []
    
    for idx, shot in enumerate(shots):
        emotion = shot.get("emotion_impact", "")
        shot_type = shot.get("shot_type", "")
        has_product = shot.get("has_product", False)
        
        # 高潮判定规则
        is_climax = False
        climax_type = ""
        confidence = 0.0
        
        if "强烈" in emotion or "冲击" in emotion or "震撼" in emotion:
            is_climax = True
            climax_type = "情绪高潮"
            confidence = 0.9
        elif "特写" in shot_type or "大特写" in shot_type:
            is_climax = True
            climax_type = "视觉高潮"
            confidence = 0.85
        elif has_product and idx > 0 and shots[idx-1].get("has_product", False):
            is_climax = True
            climax_type = "产品展示高潮"
            confidence = 0.75
        
        if is_climax:
            climax_positions.append({
                "shot_id": shot.get("shot_id", idx),
                "start_time": shot.get("start_time", 0),
                "end_time": shot.get("end_time", 0),
                "center_time": (shot.get("start_time", 0) + shot.get("end_time", 0)) / 2,
                "climax_type": climax_type,
                "confidence": confidence,
                "shot_type": shot_type,
                "emotion": emotion
            })
    
    return climax_positions


def build_rhythm_structure(dna: Dict) -> Dict[str, Any]:
    """
    构建完整的节奏结构分析
    包含：时长占比、切换频率、高潮分布、情绪曲线
    """
    shots = dna.get("shots", [])
    sections = dna.get("sections", [])
    
    # 基础节奏信息
    total_duration = dna.get("total_duration", 0)
    hook_ratio = dna.get("hook_duration_ratio", 0)
    sp_ratio = dna.get("selling_point_duration_ratio", 0)
    cta_ratio = dna.get("cta_duration_ratio", 0)
    
    # 镜头切换频率
    switch_freq = calculate_shot_switch_frequency(shots)
    
    # 高潮位置
    climax_positions = find_climax_positions(dna)
    
    # 情绪节奏曲线
    emotion_curve = []
    for idx, shot in enumerate(shots):
        emotion = shot.get("emotion_impact", "")
        # 将情绪描述量化为数值
        emotion_score = 0.5  # 默认中性
        if any(w in emotion for w in ["吸引", "悬念", "好奇"]):
            emotion_score = 0.7
        elif any(w in emotion for w in ["信任", "专业", "可靠"]):
            emotion_score = 0.6
        elif any(w in emotion for w in ["震撼", "强烈", "冲击"]):
            emotion_score = 0.9
        elif any(w in emotion for w in ["行动", "紧迫", "抢购"]):
            emotion_score = 0.8
        
        emotion_curve.append({
            "shot_id": idx,
            "time": shot.get("start_time", 0),
            "emotion_text": emotion,
            "emotion_score": emotion_score
        })
    
    return {
        "total_duration": total_duration,
        "hook_ratio": hook_ratio,
        "selling_point_ratio": sp_ratio,
        "cta_ratio": cta_ratio,
        "shot_switch_frequency": switch_freq,  # 次/分钟
        "climax_positions": climax_positions,
        "emotion_curve": emotion_curve,
        "shot_count": len(shots),
        "average_shot_duration": total_duration / max(len(shots), 1) if shots else 0
    }


def build_migration_comparison(sample_dna: Dict, new_script: Dict) -> Dict[str, Any]:
    """
    构建结构迁移对比可视化数据
    展示样例视频结构与新分镜脚本的结构映射关系
    """
    sample_rhythm = build_rhythm_structure(sample_dna)
    
    # 解析新脚本的节奏结构
    new_shots = new_script.get("shot_scripts", [])
    new_total_duration_text = new_script.get("total_duration", "30秒")
    
    # 提取新脚本的时长信息
    import re
    duration_match = re.search(r'(\d+)', new_total_duration_text)
    new_total_duration = int(duration_match.group(1)) if duration_match else 30
    
    # 估算新脚本各段占比（基于镜头数量分布）
    total_new_shots = len(new_shots)
    hook_shots = max(1, int(total_new_shots * sample_rhythm["hook_ratio"]))
    sp_shots = max(1, int(total_new_shots * sample_rhythm["selling_point_ratio"]))
    cta_shots = total_new_shots - hook_shots - sp_shots
    
    new_rhythm = {
        "total_duration": new_total_duration,
        "hook_ratio": sample_rhythm["hook_ratio"],  # 保持骨架不变
        "selling_point_ratio": sample_rhythm["selling_point_ratio"],
        "cta_ratio": sample_rhythm["cta_ratio"],
        "shot_count": total_new_shots,
        "hook_shots": hook_shots,
        "sp_shots": sp_shots,
        "cta_shots": max(1, cta_shots)
    }
    
    # 结构映射关系
    mapping = {
        "hook": {
            "sample_time": f"0-{int(sample_rhythm['total_duration'] * sample_rhythm['hook_ratio'])}s",
            "new_time": f"0-{int(new_total_duration * sample_rhythm['hook_ratio'])}s",
            "sample_style": "",
            "new_style": "新产品Hook",
            "preserved": True,
            "migrated_elements": ["时长占比", "镜头数量比例", "情绪节奏"]
        },
        "selling_point": {
            "sample_time": f"{int(sample_rhythm['total_duration'] * sample_rhythm['hook_ratio'])}-{int(sample_rhythm['total_duration'] * (sample_rhythm['hook_ratio'] + sample_rhythm['selling_point_ratio']))}s",
            "new_time": f"{int(new_total_duration * sample_rhythm['hook_ratio'])}-{int(new_total_duration * (sample_rhythm['hook_ratio'] + sample_rhythm['selling_point_ratio']))}s",
            "sample_style": "",
            "new_style": "新产品卖点",
            "preserved": True,
            "migrated_elements": ["时长占比", "镜头序列模式", "台词-镜头关联"]
        },
        "cta": {
            "sample_time": f"{int(sample_rhythm['total_duration'] * (sample_rhythm['hook_ratio'] + sample_rhythm['selling_point_ratio']))}-{int(sample_rhythm['total_duration'])}s",
            "new_time": f"{int(new_total_duration * (sample_rhythm['hook_ratio'] + sample_rhythm['selling_point_ratio']))}-{new_total_duration}s",
            "sample_style": "",
            "new_style": "新产品CTA",
            "preserved": True,
            "migrated_elements": ["时长占比", "紧迫感营造方式"]
        }
    }
    
    # 提取样例风格信息
    sample_style = sample_dna.get("basic_video_style", "")
    if sample_dna.get("sections"):
        hook_section = next((s for s in sample_dna["sections"] if s.get("section_type") == "hook"), None)
        if hook_section:
            mapping["hook"]["sample_style"] = hook_section.get("style", "")
        
        sp_section = next((s for s in sample_dna["sections"] if s.get("section_type") == "selling_point"), None)
        if sp_section:
            mapping["selling_point"]["sample_style"] = sp_section.get("style", "")
        
        cta_section = next((s for s in sample_dna["sections"] if s.get("section_type") == "cta"), None)
        if cta_section:
            mapping["cta"]["sample_style"] = cta_section.get("style", "")
    
    return {
        "sample_rhythm": sample_rhythm,
        "new_rhythm": new_rhythm,
        "structure_mapping": mapping,
        "preservation_rate": "100%",  # 骨架完全保留
        "adaptation_note": new_script.get("style_adaptation_note", "保持了样例爆款骨架，智能适配新产品风格")
    }


def generate_visualization_data(dna_path: str = None, dna_data: Dict = None) -> Dict[str, Any]:
    """
    生成可视化所需的完整数据结构
    支持从文件路径或直接传入DNA数据
    """
    if dna_path and not dna_data:
        with open(dna_path, 'r', encoding='utf-8') as f:
            dna_data = json.load(f)
    
    if not dna_data:
        raise ValueError("必须提供 dna_path 或 dna_data")
    
    rhythm_structure = build_rhythm_structure(dna_data)
    
    return {
        "rhythm_structure": rhythm_structure,
        "shot_count": len(dna_data.get("shots", [])),
        "subtitle_count": len(dna_data.get("subtitles", [])),
        "section_count": len(dna_data.get("sections", [])),
        "basic_style": dna_data.get("basic_video_style", ""),
        "advanced_style": dna_data.get("advanced_style", {})
    }
