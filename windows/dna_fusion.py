"""
爆款视频DNA融合器 - 完整版
功能：把音频识别结果 + 镜头检测结果 + 爆款结构分析结果 全部整合
支持细粒度双向关联：单条字幕跨多个镜头，单个镜头跨多条字幕
输出完整可直接发给LLM生成分镜脚本的爆款DNA打包结构
"""

import json
from typing import List, Dict, Any
from dataclasses import dataclass, asdict


@dataclass
class FineGrainedSubtitle:
    """细粒度字幕信息"""
    subtitle_id: int
    text: str
    start_time: float
    end_time: float
    related_shot_ids: List[int]


@dataclass
class ShotFullInfo:
    """完整镜头信息（包含所有视觉分析结果）"""
    shot_id: int
    start_time: float
    end_time: float
    duration: float
    emotion_impact: str
    content_description: str
    shot_type: str
    has_product: bool
    has_person: str
    related_subtitle_ids: List[int]


@dataclass
class DNASection:
    """三段结构信息"""
    section_type: str
    text: str
    style: str
    description: str
    start_time: float
    end_time: float
    related_shot_ids: List[int]
    related_subtitle_ids: List[int]


@dataclass
class FullVideoDNA:
    """完整标准爆款视频DNA - 可直接发给LLM生成分镜脚本"""
    total_duration: float
    width: int
    height: int
    fps: float
    basic_video_style: str
    advanced_style: Dict[str, Any]
    cover_style: Dict[str, Any]
    hook_duration_ratio: float
    selling_point_duration_ratio: float
    cta_duration_ratio: float
    shots: List[ShotFullInfo]
    subtitles: List[FineGrainedSubtitle]
    sections: List[DNASection]


def load_audio_result(audio_json_path: str) -> Dict[str, Any]:
    """加载 audio_processor 输出的JSON"""
    with open(audio_json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_scene_result(scene_json_path: str) -> Dict[str, Any]:
    """加载 scene_detector 输出的JSON"""
    with open(scene_json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_structure_result(structure_json_path: str) -> Dict[str, Any]:
    """加载 structure_analyzer 输出的JSON"""
    with open(structure_json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def calculate_overlap_seconds(
    seg_start: float, seg_end: float,
    shot_start: float, shot_end: float
) -> float:
    """计算两个时间区间的重叠时长"""
    overlap_start = max(seg_start, shot_start)
    overlap_end = min(seg_end, shot_end)
    return max(0.0, overlap_end - overlap_start)


def build_full_dna(
    audio_data: Dict[str, Any],
    scene_data: Dict[str, Any],
    structure_data: Dict[str, Any]
) -> FullVideoDNA:
    """
    核心融合算法：实现细粒度双向关联
    
    完美处理场景：
    - 三句台词四个镜头 → 台词一对应镜头一二，台词二对应镜头二三，台词三对应镜头三四
    - 单个镜头跨多条字幕
    - 多对多任意映射
    """
    
    # 1. 先提取所有基础信息
    total_duration = scene_data.get("total_duration", 0.0)
    width = scene_data.get("width", 1080)
    height = scene_data.get("height", 1920)
    fps = scene_data.get("fps", 30.0)
    basic_video_style = scene_data.get("basic_video_style", "抖音竖屏带货")
    advanced_style = scene_data.get("advanced_style", {})
    cover_style = scene_data.get("cover_style", {})
    
    # 2. 构建细粒度字幕列表 + 预关联镜头
    raw_subtitles = audio_data.get("segments", audio_data.get("subtitle_list", []))
    fine_subtitles: List[FineGrainedSubtitle] = []
    
    for idx, sub in enumerate(raw_subtitles):
        sub_start = sub.get("start", 0.0)
        sub_end = sub.get("end", 0.0)
        fine_subtitles.append(FineGrainedSubtitle(
            subtitle_id=idx,
            text=sub.get("text", ""),
            start_time=sub_start,
            end_time=sub_end,
            related_shot_ids=[]
        ))
    
    # 3. 构建完整镜头列表 + 预关联字幕
    raw_shots = scene_data.get("shots", [])
    full_shots: List[ShotFullInfo] = []
    
    for idx, shot in enumerate(raw_shots):
        shot_start = shot.get("start_time", 0.0)
        shot_end = shot.get("end_time", 0.0)
        full_shots.append(ShotFullInfo(
            shot_id=idx,
            start_time=shot_start,
            end_time=shot_end,
            duration=shot.get("duration", shot_end - shot_start),
            emotion_impact=shot.get("emotion_impact", ""),
            content_description=shot.get("content_description", ""),
            shot_type=shot.get("shot_type", "中景"),
            has_product=shot.get("has_product", True),
            has_person=shot.get("has_person", False),
            related_subtitle_ids=[]
        ))
    
    # 4. 核心双向关联算法！！！
    # 字幕 → 镜头
    for sub in fine_subtitles:
        for shot in full_shots:
            overlap = calculate_overlap_seconds(
                sub.start_time, sub.end_time,
                shot.start_time, shot.end_time
            )
            if overlap > 0.1:
                sub.related_shot_ids.append(shot.shot_id)
    
    # 镜头 → 字幕
    for shot in full_shots:
        for sub in fine_subtitles:
            overlap = calculate_overlap_seconds(
                shot.start_time, shot.end_time,
                sub.start_time, sub.end_time
            )
            if overlap > 0.1:
                shot.related_subtitle_ids.append(sub.subtitle_id)
    
    # 5. 构建三段结构 + 关联镜头和字幕
    raw_sections = [
        {
            "section_type": "hook",
            "data": structure_data.get("hook", {})
        },
        {
            "section_type": "selling_point",
            "data": structure_data.get("selling_point", {})
        },
        {
            "section_type": "cta",
            "data": structure_data.get("cta", {})
        }
    ]
    
    sections: List[DNASection] = []
    for raw_sec in raw_sections:
        sec_data = raw_sec["data"]
        sec_start = sec_data.get("start_time", 0.0)
        sec_end = sec_data.get("end_time", 0.0)
        
        related_shot_ids = []
        related_subtitle_ids = []
        
        for shot in full_shots:
            overlap = calculate_overlap_seconds(sec_start, sec_end, shot.start_time, shot.end_time)
            if overlap > 0.1:
                related_shot_ids.append(shot.shot_id)
        
        for sub in fine_subtitles:
            overlap = calculate_overlap_seconds(sec_start, sec_end, sub.start_time, sub.end_time)
            if overlap > 0.1:
                related_subtitle_ids.append(sub.subtitle_id)
        
        sections.append(DNASection(
            section_type=raw_sec["section_type"],
            text=sec_data.get("text", ""),
            style=sec_data.get("style", ""),
            description=sec_data.get("description", ""),
            start_time=sec_start,
            end_time=sec_end,
            related_shot_ids=related_shot_ids,
            related_subtitle_ids=related_subtitle_ids
        ))
    
    # 6. 节奏占比
    hook_ratio = structure_data.get("hook_duration_ratio", 0.0)
    sp_ratio = structure_data.get("selling_point_duration_ratio", 0.0)
    cta_ratio = structure_data.get("cta_duration_ratio", 0.0)
    
    return FullVideoDNA(
        total_duration=total_duration,
        width=width,
        height=height,
        fps=fps,
        basic_video_style=basic_video_style,
        advanced_style=advanced_style,
        cover_style=cover_style,
        hook_duration_ratio=hook_ratio,
        selling_point_duration_ratio=sp_ratio,
        cta_duration_ratio=cta_ratio,
        shots=full_shots,
        subtitles=fine_subtitles,
        sections=sections
    )


def full_dna_to_dict(dna: FullVideoDNA) -> Dict[str, Any]:
    """把完整DNA转成可序列化字典，完全保留所有字段"""
    return {
        "total_duration": dna.total_duration,
        "width": dna.width,
        "height": dna.height,
        "fps": dna.fps,
        "basic_video_style": dna.basic_video_style,
        "advanced_style": dna.advanced_style,
        "cover_style": dna.cover_style,
        "hook_duration_ratio": dna.hook_duration_ratio,
        "selling_point_duration_ratio": dna.selling_point_duration_ratio,
        "cta_duration_ratio": dna.cta_duration_ratio,
        "shots": [asdict(shot) for shot in dna.shots],
        "subtitles": [asdict(sub) for sub in dna.subtitles],
        "sections": [asdict(sec) for sec in dna.sections]
    }


def save_full_dna(dna: FullVideoDNA, output_path: str):
    """保存完整爆款DNA到JSON"""
    dna_dict = full_dna_to_dict(dna)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(dna_dict, f, ensure_ascii=False, indent=2)
    print(f"✅ 完整爆款视频DNA已保存到: {output_path}")


def print_dna_summary(dna: FullVideoDNA):
    """打印直观的双向关联摘要，展示多对多映射结果"""
    print("\n" + "=" * 70)
    print("🎬 完整爆款视频DNA 双向关联完成！")
    print("=" * 70)
    print(f"\n总时长: {dna.total_duration:.1f}秒")
    print(f"分辨率: {dna.width}x{dna.height} @ {dna.fps:.1f}fps")
    print(f"基础风格: {dna.basic_video_style}")
    print(f"节奏占比: Hook {int(dna.hook_duration_ratio*100)}% | 卖点 {int(dna.selling_point_duration_ratio*100)}% | CTA {int(dna.cta_duration_ratio*100)}%")
    
    print(f"\n🎥 镜头列表（带关联字幕）:")
    for shot in dna.shots:
        print(f"  镜头{shot.shot_id}: {shot.start_time:.1f}s-{shot.end_time:.1f}s [{shot.shot_type}]")
        print(f"    内容: {shot.content_description}")
        print(f"    关联字幕ID: {shot.related_subtitle_ids}")
    
    print(f"\n📝 字幕列表（带关联镜头）:")
    for sub in dna.subtitles:
        print(f"  字幕{sub.subtitle_id}: [{sub.start_time:.1f}s-{sub.end_time:.1f}s] \"{sub.text}\"")
        print(f"    → 关联镜头ID: {sub.related_shot_ids}")
    
    print(f"\n📦 三段结构关联:")
    for sec in dna.sections:
        print(f"  [{sec.section_type.upper()}] {sec.start_time:.1f}s-{sec.end_time:.1f}s")
        print(f"    → 关联镜头: {sec.related_shot_ids}")
        print(f"    → 关联字幕: {sec.related_subtitle_ids}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="完整版爆款视频DNA融合器 - 细粒度双向关联")
    parser.add_argument("--audio", required=True, help="audio_processor输出的transcript JSON路径")
    parser.add_argument("--scene", required=True, help="scene_detector输出的scene JSON路径")
    parser.add_argument("--structure", required=True, help="structure_analyzer输出的structure JSON路径")
    parser.add_argument("--output", default="final_complete_dna.json", help="最终完整DNA输出路径")
    
    args = parser.parse_args()
    
    print(f"正在加载音频结果: {args.audio}")
    audio_data = load_audio_result(args.audio)
    
    print(f"正在加载视觉镜头结果: {args.scene}")
    scene_data = load_scene_result(args.scene)
    
    print(f"正在加载爆款结构分析结果: {args.structure}")
    structure_data = load_structure_result(args.structure)
    
    final_dna = build_full_dna(audio_data, scene_data, structure_data)
    
    print_dna_summary(final_dna)
    save_full_dna(final_dna, args.output)
