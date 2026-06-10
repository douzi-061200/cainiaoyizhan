"""
样例视频完整解析流水线

输入一个样例视频，自动完成：
1. 音频转写 transcript.json
2. 爆款结构分析 structure.json
3. 视觉镜头分析 scene.json
4. 完整 DNA 融合 final_complete_dna.json
"""

import argparse
import json
import os
from datetime import datetime
from typing import Any, Dict
from api_config import (
    DEFAULT_API_URL,
    DEFAULT_VISION_API_URL,
    DOUBAO_DEFAULT_API_KEY,
    DOUBAO_DEFAULT_MODEL,
    DOUBAO_VISION_DEFAULT_MODEL,
)

from audio_processor import (
    save_transcript,
    transcript_to_dict,
    transcribe_video,
)
from dna_fusion import (
    build_full_dna,
    full_dna_to_dict,
    save_full_dna,
)
from scene_detector import (
    analyze_scene,
    save_scene_result,
    scene_result_to_dict,
)
from structure_analyzer import (
    analyze_structure_from_audio_result,
    save_structure,
    structure_to_dict,
)


def make_video_output_dir(output_dir: str, video_path: str) -> str:
    """为单个视频创建独立输出目录。"""
    video_name = os.path.splitext(os.path.basename(video_path))[0]
    video_output_dir = os.path.join(output_dir, video_name)
    os.makedirs(video_output_dir, exist_ok=True)
    return video_output_dir


def analyze_sample_video(
    video_path: str,
    output_dir: str = "./sample_pipeline_results",
    audio_method: str = "local",
    audio_model: str = "large",
    audio_language: str | None = None,
    openai_api_key: str | None = None,
    doubao_api_key: str = DOUBAO_DEFAULT_API_KEY,
    doubao_model: str = DOUBAO_DEFAULT_MODEL,
    doubao_vision_model: str = DOUBAO_VISION_DEFAULT_MODEL,
    api_url: str = DEFAULT_API_URL,
) -> Dict[str, Any]:
    """
    完整解析单个样例视频，返回所有输出文件路径和核心结果。
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"视频文件不存在: {video_path}")

    video_output_dir = make_video_output_dir(output_dir, video_path)
    video_name = os.path.splitext(os.path.basename(video_path))[0]

    transcript_path = os.path.join(video_output_dir, f"{video_name}_transcript.json")
    structure_path = os.path.join(video_output_dir, f"{video_name}_structure.json")
    scene_path = os.path.join(video_output_dir, f"{video_name}_scene.json")
    dna_path = os.path.join(video_output_dir, f"{video_name}_final_complete_dna.json")
    summary_path = os.path.join(video_output_dir, f"{video_name}_pipeline_summary.json")

    print("=" * 80)
    print("样例视频完整解析流水线启动")
    print("=" * 80)
    print(f"输入视频: {video_path}")
    print(f"输出目录: {video_output_dir}")

    print("\n[1/4] 音频转写")
    transcript_result = transcribe_video(
        video_path=video_path,
        method=audio_method,
        model_size=audio_model,
        openai_api_key=openai_api_key,
        language=audio_language,
        api_key=doubao_api_key,
        model=doubao_model,
        api_url=api_url,
    )
    save_transcript(transcript_result, transcript_path)
    audio_data = transcript_to_dict(transcript_result)

    print("\n[2/4] 爆款结构分析")
    structure_result = analyze_structure_from_audio_result(
        audio_result=audio_data,
        api_key=doubao_api_key,
        model=doubao_model,
        api_url=api_url,
    )
    save_structure(structure_result, structure_path)
    structure_data = structure_to_dict(structure_result)

    print("\n[3/4] 视觉镜头分析")
    scene_result = analyze_scene(
        video_path=video_path,
        audio_segments=audio_data.get("segments", []),
        api_key=doubao_api_key,
        text_model=doubao_model,
        vision_model=doubao_vision_model,
        api_url=api_url,
    )
    save_scene_result(scene_result, scene_path)
    scene_data = scene_result_to_dict(scene_result)

    print("\n[4/4] 完整 DNA 融合")
    final_dna = build_full_dna(
        audio_data=audio_data,
        scene_data=scene_data,
        structure_data=structure_data,
    )
    save_full_dna(final_dna, dna_path)
    dna_data = full_dna_to_dict(final_dna)

    summary = {
        "status": "success",
        "video_path": video_path,
        "video_name": video_name,
        "output_dir": video_output_dir,
        "outputs": {
            "transcript": transcript_path,
            "structure": structure_path,
            "scene": scene_path,
            "final_dna": dna_path,
        },
        "metrics": {
            "duration": dna_data.get("total_duration", 0.0),
            "total_shots": len(dna_data.get("shots", [])),
            "total_subtitles": len(dna_data.get("subtitles", [])),
            "total_sections": len(dna_data.get("sections", [])),
            "basic_video_style": dna_data.get("basic_video_style", ""),
        },
    }

    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 80)
    print("样例视频完整解析完成")
    print("=" * 80)
    print(f"音频结果: {transcript_path}")
    print(f"结构结果: {structure_path}")
    print(f"视觉结果: {scene_path}")
    print(f"最终 DNA: {dna_path}")
    print(f"汇总报告: {summary_path}")

    return summary


def main():
    parser = argparse.ArgumentParser(description="样例视频完整解析流水线")
    parser.add_argument("video", help="样例视频文件路径")
    parser.add_argument("--output-dir", default="./sample_pipeline_results", help="输出目录")
    parser.add_argument("--audio-method", choices=["local", "openai_api"], default="local", help="音频识别方式")
    parser.add_argument("--audio-model", default="base", help="本地 Whisper 模型大小")
    parser.add_argument("--audio-language", default=None, help="音频语言代码，如 zh/en")
    parser.add_argument("--openai-key", default=None, help="OpenAI API Key，仅 openai_api 方式需要")
    parser.add_argument("--doubao-key", default=DOUBAO_DEFAULT_API_KEY, help="豆包 API Key")
    parser.add_argument("--doubao-model", default=DOUBAO_DEFAULT_MODEL, help="豆包文本模型")
    parser.add_argument("--doubao-vision-model", default=DOUBAO_VISION_DEFAULT_MODEL, help="豆包视觉模型")

    args = parser.parse_args()

    analyze_sample_video(
        video_path=args.video,
        output_dir=args.output_dir,
        audio_method=args.audio_method,
        audio_model=args.audio_model,
        audio_language=args.audio_language,
        openai_api_key=args.openai_key,
        doubao_api_key=args.doubao_key,
        doubao_model=args.doubao_model,
        doubao_vision_model=args.doubao_vision_model,
    )


def analyze_multiple_sample_videos(
    video_paths: list,
    output_dir: str = "./sample_pipeline_results_multi",
    audio_method: str = "local",
    audio_model: str = "large",
    audio_language: str | None = None,
    openai_api_key: str | None = None,
    doubao_api_key: str = DOUBAO_DEFAULT_API_KEY,
    doubao_model: str = DOUBAO_DEFAULT_MODEL,
    doubao_vision_model: str = DOUBAO_VISION_DEFAULT_MODEL,
    api_url: str = DEFAULT_API_URL,
) -> Dict[str, Any]:
    """
    批量解析多个样例视频，然后融合所有DNA生成一个综合爆款DNA。
    
    输入多个样例视频路径，输出最终融合的爆款DNA，对后续分镜生成进行综合训练。
    """
    if not video_paths:
        raise ValueError("至少需要提供一个样例视频！")

    os.makedirs(output_dir, exist_ok=True)
    
    print("=" * 80)
    print(f"多视频爆款DNA融合流水线启动 (共{len(video_paths)}个样例视频)")
    print("=" * 80)
    print(f"输入视频列表:")
    for idx, vp in enumerate(video_paths):
        print(f"  [{idx+1}] {vp}")
    print(f"输出目录: {output_dir}")
    
    all_dna_paths = []
    all_video_results = []
    
    for idx, video_path in enumerate(video_paths):
        if not os.path.exists(video_path):
            print(f"警告: 视频不存在，跳过: {video_path}")
            continue
        
        print(f"\n--- 正在分析第 {idx+1}/{len(video_paths)} 个视频 ---")
        single_video_dir = os.path.join(output_dir, f"video_{idx+1}")
        result = analyze_sample_video(
            video_path=video_path,
            output_dir=single_video_dir,
            audio_method=audio_method,
            audio_model=audio_model,
            audio_language=audio_language,
            openai_api_key=openai_api_key,
            doubao_api_key=doubao_api_key,
            doubao_model=doubao_model,
            doubao_vision_model=doubao_vision_model,
            api_url=api_url,
        )
        all_video_results.append(result)
        dna_path = result['outputs']['final_dna']
        all_dna_paths.append(dna_path)
        print(f"  第{idx+1}个视频DNA生成完成")
    
    print(f"\n--- 开始融合 {len(all_dna_paths)} 个视频的爆款DNA ---")
    
    merged_dna_path = os.path.join(output_dir, f"merged_{len(all_dna_paths)}_videos_dna.json")
    
    from dna_fusion import build_full_dna
    
    merged_data = {
        "version": "v1.0",
        "total_sample_videos": len(all_dna_paths),
        "source_dna_paths": all_dna_paths,
        "merged_timestamp": datetime.now().isoformat(),
        "merged_shots": [],
        "merged_subtitles": [],
        "merged_sections": [],
        "merged_basic_video_style": "",
        "merged_total_duration": 0.0,
        "total_unique_shots": 0,
    }
    
    all_sections = []
    all_subtitles = []
    all_shots = []
    style_collection = []
    
    for dna_file in all_dna_paths:
        if os.path.exists(dna_file):
            with open(dna_file, 'r', encoding='utf-8') as f:
                d = json.load(f)
                if "shots" in d and d["shots"]:
                    all_shots.extend(d["shots"])
                if "subtitles" in d and d["subtitles"]:
                    all_subtitles.extend(d["subtitles"])
                if "sections" in d and d["sections"]:
                    all_sections.extend(d["sections"])
                if "basic_video_style" in d and d["basic_video_style"]:
                    style_collection.append(d["basic_video_style"])
                if "total_duration" in d:
                    merged_data["merged_total_duration"] += d["total_duration"]
    
    merged_data["merged_shots"] = all_shots
    merged_data["merged_subtitles"] = all_subtitles
    merged_data["merged_sections"] = all_sections
    merged_data["total_unique_shots"] = len(all_shots)
    
    if style_collection:
        from collections import Counter
        style_counter = Counter(style_collection)
        most_common = style_counter.most_common(3)
        merged_data["merged_basic_video_style"] = " + ".join([s[0] for s in most_common])
    else:
        merged_data["merged_basic_video_style"] = "通用爆款视频风格"
    
    with open(merged_dna_path, 'w', encoding='utf-8') as f:
        json.dump(merged_data, f, ensure_ascii=False, indent=2)
    
    summary = {
        "status": "success",
        "total_processed_videos": len(all_video_results),
        "success_count": len(all_dna_paths),
        "output_dir": output_dir,
        "outputs": {
            "individual_dnas": all_dna_paths,
            "final_merged_dna": merged_dna_path,
        },
        "metrics": {
            "total_unique_shots": merged_data["total_unique_shots"],
            "total_unique_subtitles": len(all_subtitles),
            "total_unique_sections": len(all_sections),
            "merged_total_duration": merged_data["merged_total_duration"],
            "dominant_style": merged_data["merged_basic_video_style"],
        }
    }
    
    summary_path = os.path.join(output_dir, "multi_video_pipeline_summary.json")
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    print("\n" + "=" * 80)
    print("多视频爆款DNA融合完成")
    print("=" * 80)
    print(f"成功处理视频: {len(all_dna_paths)}/{len(video_paths)} 个")
    print(f"融合后镜头总数: {merged_data['total_unique_shots']}")
    print(f"主导风格: {merged_data['merged_basic_video_style']}")
    print(f"最终融合DNA: {merged_dna_path}")
    print(f"汇总报告: {summary_path}")
    
    return summary


def main():
    parser = argparse.ArgumentParser(description="样例视频完整解析流水线")
    parser.add_argument("video", help="样例视频文件路径")
    parser.add_argument("--output-dir", default="./sample_pipeline_results", help="输出目录")
    parser.add_argument("--audio-method", choices=["local", "openai_api"], default="local", help="音频识别方式")
    parser.add_argument("--audio-model", default="base", help="本地 Whisper 模型大小")
    parser.add_argument("--audio-language", default=None, help="音频语言代码，如 zh/en")
    parser.add_argument("--openai-key", default=None, help="OpenAI API Key，仅 openai_api 方式需要")
    parser.add_argument("--doubao-key", default=DOUBAO_DEFAULT_API_KEY, help="豆包 API Key")
    parser.add_argument("--doubao-model", default=DOUBAO_DEFAULT_MODEL, help="豆包文本模型")
    parser.add_argument("--doubao-vision-model", default=DOUBAO_VISION_DEFAULT_MODEL, help="豆包视觉模型")

    args = parser.parse_args()

    analyze_sample_video(
        video_path=args.video,
        output_dir=args.output_dir,
        audio_method=args.audio_method,
        audio_model=args.audio_model,
        audio_language=args.audio_language,
        openai_api_key=args.openai_key,
        doubao_api_key=args.doubao_key,
        doubao_model=args.doubao_model,
        doubao_vision_model=args.doubao_vision_model,
        api_url=args.doubao_key,
    )


if __name__ == "__main__":
    import sys
    main()
