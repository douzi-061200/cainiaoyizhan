"""
音频处理模块：从视频中提取语音并转文字
支持两种方式：
1. 本地 Whisper 模型（免费，需要下载模型）
2. OpenAI Whisper API（收费，速度快）
"""

import subprocess
import os
import json
from typing import Optional, Dict, List
from dataclasses import dataclass
from pathlib import Path
from ffmpeg_config import FFMPEG_PATH, FFPROBE_PATH, SYSTEM_TEMP_DIR


@dataclass
class TranscriptSegment:
    """语音片段"""
    start: float  # 开始时间（秒）
    end: float    # 结束时间（秒）
    text: str     # 文字内容


@dataclass
class TranscriptResult:
    """语音识别结果"""
    full_text: str                    # 完整文字
    segments: List[TranscriptSegment] # 分段信息
    language: str                     # 检测到的语言
    duration: float                   # 音频总时长


def extract_audio_from_video(video_path: str, output_audio_path: str) -> bool:
    """
    从视频中提取音频
    
    Args:
        video_path: 视频文件路径
        output_audio_path: 输出音频文件路径
    
    Returns:
        是否成功
    """
    command = [
        FFMPEG_PATH,
        "-i", video_path,
        "-vn",                    # 不包含视频
        "-acodec", "pcm_s16le",   # 16bit PCM 编码
        "-ar", "16000",           # 采样率 16kHz（Whisper 推荐）
        "-ac", "1",               # 单声道
        "-y",                     # 覆盖已存在的文件
        output_audio_path
    ]
    
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding='utf-8',
        errors='ignore',
        shell=False
    )
    
    return result.returncode == 0


def get_audio_duration(audio_path: str) -> float:
    """获取音频时长（秒）"""
    command = [
        FFPROBE_PATH,
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "json",
        audio_path
    ]
    
    result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8', errors='ignore', shell=False)
    if result.returncode == 0:
        data = json.loads(result.stdout)
        return float(data["format"]["duration"])
    return 0.0


# ============================================================
# 方式一：本地 Whisper 模型
# ============================================================

def transcribe_with_local_whisper(
    audio_path: str,
    model_size: str = "base",
    language: Optional[str] = None
) -> TranscriptResult:
    """
    使用本地 Whisper 模型进行语音识别（带漂亮进度显示）
    
    Args:
        audio_path: 音频文件路径
        model_size: 模型大小，可选 tiny/base/small/medium/large
        language: 语言代码（如 zh, en），None 为自动检测
    
    Returns:
        TranscriptResult 对象
    
    使用前需要安装：
        pip install openai-whisper
    """
    try:
        import whisper
    except ImportError:
        raise ImportError(
            "请先安装 openai-whisper: pip install openai-whisper"
        )
    
    # 获取音频总时长
    total_duration = get_audio_duration(audio_path)
    total_minutes = int(total_duration // 60)
    total_seconds = int(total_duration % 60)
    
    # 加载模型
    print(f"正在加载 Whisper 模型: {model_size}")
    model = whisper.load_model(model_size)
    
    # 显示开始识别信息
    print("\n" + "=" * 70)
    print(f"🎤 开始语音识别 - 音频总时长: {total_minutes:02d}:{total_seconds:02d}")
    print("=" * 70)
    print("  [阶段1/3] 音频特征提取中...")
    
    # 转录 - 优化版，不依赖内部API，自动显示已处理的片段
    transcribe_kwargs = {"task": "transcribe"}
    if language:
        transcribe_kwargs["language"] = language
    
    result = model.transcribe(audio_path, **transcribe_kwargs)
    
    # 识别完成后，用已得到的segments计算最终进度
    print("\r  [阶段2/3] 解码识别中...", end="", flush=True)
    
    segments = result.get("segments", [])
    print("\r  [阶段3/3] 结果整理中...", end="", flush=True)
    
    # 最后显示完成大进度条
    print("\n\n", end="")
    bar = "█" * 50
    print(f"[{bar}] 100%  语音识别 100% 完成!")
    print(f"\n  识别到 {len(segments)} 个语音片段")
    print(f"  完整文字长度: {len(result.get('text', ''))} 字")
    print("=" * 70)
    
    # 解析结果
    segments = []
    for seg in result["segments"]:
        segments.append(TranscriptSegment(
            start=seg["start"],
            end=seg["end"],
            text=seg["text"].strip()
        ))
    
    return TranscriptResult(
        full_text=result["text"].strip(),
        segments=segments,
        language=result.get("language", "unknown"),
        duration=get_audio_duration(audio_path)
    )


# ============================================================
# 方式二：OpenAI Whisper API
# ============================================================

def transcribe_with_openai_api(
    audio_path: str,
    api_key: Optional[str] = None,
    language: Optional[str] = None
) -> TranscriptResult:
    """
    使用 OpenAI Whisper API 进行语音识别
    
    Args:
        audio_path: 音频文件路径
        api_key: OpenAI API Key，None 则从环境变量读取
        language: 语言代码（如 zh, en），None 为自动检测
    
    Returns:
        TranscriptResult 对象
    
    使用前需要：
        1. 设置环境变量 OPENAI_API_KEY 或传入 api_key
        2. 安装: pip install openai
    """
    try:
        from openai import OpenAI
    except ImportError:
        raise ImportError(
            "请先安装 openai: pip install openai"
        )
    
    # 初始化客户端
    client = OpenAI(api_key=api_key)
    
    # 调用 API
    print("正在调用 OpenAI Whisper API...")
    
    with open(audio_path, "rb") as audio_file:
        transcribe_kwargs = {
            "model": "whisper-1",
            "response_format": "verbose_json"
        }
        if language:
            transcribe_kwargs["language"] = language
        
        transcript = client.audio.transcriptions.create(
            file=audio_file,
            **transcribe_kwargs
        )
    
    # 解析结果
    segments = []
    if hasattr(transcript, 'segments') and transcript.segments:
        for seg in transcript.segments:
            segments.append(TranscriptSegment(
                start=seg.start,
                end=seg.end,
                text=seg.text.strip()
            ))
    else:
        # 如果没有分段信息，创建一个整体段落
        segments.append(TranscriptSegment(
            start=0.0,
            end=transcript.duration if hasattr(transcript, 'duration') else 0.0,
            text=transcript.text.strip()
        ))
    
    return TranscriptResult(
        full_text=transcript.text.strip(),
        segments=segments,
        language=transcript.language if hasattr(transcript, 'language') else "unknown",
        duration=transcript.duration if hasattr(transcript, 'duration') else get_audio_duration(audio_path)
    )


# ============================================================
# 统一接口
# ============================================================

def transcribe_video(
    video_path: str,
    method: str = "local",
    model_size: str = "large",
    openai_api_key: Optional[str] = None,
    language: Optional[str] = "zh",
    temp_dir: str = SYSTEM_TEMP_DIR,
    enable_chinese_optimizer: bool = True,
    api_key: str = "",
    model: str = "",
    api_url: str = ""
) -> TranscriptResult:
    """
    从视频中提取语音并转文字（统一接口 - 中文优化版）
    
    Args:
        video_path: 视频文件路径
        method: 识别方式，"local" 或 "openai_api"
        model_size: 本地模型大小，默认large（大幅提升中文准确率）
        openai_api_key: OpenAI API Key（仅 method="openai_api" 时有效）
        language: 语言代码，默认"zh"强制指定中文，避免自动检测误判
        temp_dir: 临时文件目录
        enable_chinese_optimizer: 是否启用中文电商场景准确率增强
    
    Returns:
        TranscriptResult 对象
    """
    # 检查视频文件
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"视频文件不存在: {video_path}")
    
    # 提取音频
    audio_path = os.path.join(temp_dir, f"temp_audio_{os.getpid()}.wav")
    print(f"正在从视频中提取音频...")
    
    if not extract_audio_from_video(video_path, audio_path):
        raise RuntimeError("音频提取失败，请检查 FFmpeg 是否正确安装")
    
    print(f"音频已保存到: {audio_path}")
    
    try:
        # 根据方式调用不同的识别函数
        result = None
        if method == "local":
            result = transcribe_with_local_whisper(
                audio_path,
                model_size=model_size,
                language=language
            )
        elif method == "openai_api":
            result = transcribe_with_openai_api(
                audio_path,
                api_key=openai_api_key,
                language=language
            )
        else:
            raise ValueError(f"不支持的识别方式: {method}")
        
        # 中文电商场景准确率增强
        if enable_chinese_optimizer and language == "zh":
            print(f"\n启用中文电商场景准确率增强优化...")
            try:
                from chinese_transcript_optimizer import optimize_transcript_result
                original_dict = transcript_to_dict(result)
                optimized_dict = optimize_transcript_result(
                    original_dict,
                    enable_llm_correction=False,
                    api_key=api_key,
                    model=model,
                    api_url=api_url
                )
                # 转换回TranscriptResult对象
                result = TranscriptResult(
                    full_text=optimized_dict.get("full_text", ""),
                    segments=[
                        TranscriptSegment(
                            start=s.get("start", 0.0),
                            end=s.get("end", 0.0),
                            text=s.get("text", "")
                        )
                        for s in optimized_dict.get("segments", [])
                    ],
                    language=optimized_dict.get("language", "zh"),
                    duration=optimized_dict.get("duration", 0.0)
                )
                print(f"  ✅ 中文准确率优化完成！")
            except Exception as e:
                print(f"  ⚠️  中文准确率优化跳过: {str(e)}")
        
        return result
    
    finally:
        # 清理临时文件
        if os.path.exists(audio_path):
            os.remove(audio_path)
            print(f"已清理临时文件: {audio_path}")


# ============================================================
# 工具函数
# ============================================================

def transcript_to_dict(result: TranscriptResult) -> dict:
    """将 TranscriptResult 转换为字典格式"""
    return {
        "full_text": result.full_text,
        "language": result.language,
        "duration": result.duration,
        "segments": [
            {
                "start": seg.start,
                "end": seg.end,
                "text": seg.text
            }
            for seg in result.segments
        ]
    }


def save_transcript(result: TranscriptResult, output_path: str):
    """保存识别结果到 JSON 文件"""
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(transcript_to_dict(result), f, ensure_ascii=False, indent=2)
    print(f"识别结果已保存到: {output_path}")


# ============================================================
# 批量处理功能
# ============================================================

VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".flv", ".wmv", ".webm", ".m4v"}


def find_video_files(directory: str) -> List[str]:
    """
    在目录中查找所有视频文件
    
    Args:
        directory: 目录路径
    
    Returns:
        视频文件路径列表
    """
    video_files = []
    for root, _, files in os.walk(directory):
        for file in files:
            ext = os.path.splitext(file.lower())[1]
            if ext in VIDEO_EXTENSIONS:
                video_files.append(os.path.join(root, file))
    return sorted(video_files)


def transcribe_videos_batch(
    input_dir: str,
    output_dir: str,
    method: str = "local",
    model_size: str = "base",
    openai_api_key: Optional[str] = None,
    language: Optional[str] = None,
    temp_dir: str = SYSTEM_TEMP_DIR,
    max_workers: int = 2
) -> dict:
    """
    批量处理目录中的所有视频，提取语音并转文字
    
    Args:
        input_dir: 输入视频目录
        output_dir: 输出结果目录
        method: 识别方式，"local" 或 "openai_api"
        model_size: 本地模型大小
        openai_api_key: OpenAI API Key
        language: 语言代码
        temp_dir: 临时文件目录
        max_workers: 并发处理数量（本地模型建议设为1，避免显存冲突）
    
    Returns:
        批量处理汇总报告
    """
    from concurrent.futures import ThreadPoolExecutor, as_completed
    
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 查找所有视频文件
    video_files = find_video_files(input_dir)
    if not video_files:
        print(f"在目录 {input_dir} 中未找到视频文件")
        return {"total": 0, "success": 0, "failed": 0, "results": []}
    
    print(f"找到 {len(video_files)} 个视频文件")
    
    # 处理结果列表
    results = []
    success_count = 0
    failed_count = 0
    
    # 定义单个视频处理的包装函数
    def process_single_video(video_path: str):
        try:
            video_name = os.path.splitext(os.path.basename(video_path))[0]
            output_json = os.path.join(output_dir, f"{video_name}_transcript.json")
            
            print(f"\n[开始] 处理视频: {os.path.basename(video_path)}")
            result = transcribe_video(
                video_path=video_path,
                method=method,
                model_size=model_size,
                openai_api_key=openai_api_key,
                language=language,
                temp_dir=temp_dir
            )
            
            save_transcript(result, output_json)
            print(f"[完成] 视频: {os.path.basename(video_path)}")
            
            return {
                "video_path": video_path,
                "video_name": os.path.basename(video_path),
                "status": "success",
                "output_json": output_json,
                "duration": result.duration,
                "language": result.language,
                "full_text": result.full_text
            }
        except Exception as e:
            print(f"[失败] 视频 {os.path.basename(video_path)} 处理失败: {str(e)}")
            return {
                "video_path": video_path,
                "video_name": os.path.basename(video_path),
                "status": "failed",
                "error": str(e)
            }
    
    # 并发处理
    if max_workers > 1 and method == "local":
        print("警告：本地 Whisper 模型不建议多线程并发，可能导致显存溢出，建议 max_workers=1")
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(process_single_video, video): video for video in video_files}
        
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            if result["status"] == "success":
                success_count += 1
            else:
                failed_count += 1
    
    # 生成汇总报告
    summary = {
        "total": len(video_files),
        "success": success_count,
        "failed": failed_count,
        "results": results
    }
    
    # 保存汇总报告
    summary_path = os.path.join(output_dir, "batch_summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    print(f"\n{'='*60}")
    print(f"批量处理完成！总计: {summary['total']}, 成功: {success_count}, 失败: {failed_count}")
    print(f"汇总报告已保存到: {summary_path}")
    print(f"{'='*60}")
    
    return summary


# ============================================================
# 测试代码
# ============================================================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="视频语音提取工具 - 支持单个视频和批量处理")
    parser.add_argument("input", help="视频文件路径 或 包含视频的目录路径")
    parser.add_argument("--batch", action="store_true",
                        help="启用批量处理模式（input 参数为目录路径）")
    parser.add_argument("--output-dir", default="./output_transcripts",
                        help="批量处理模式下的输出目录（默认 ./output_transcripts）")
    parser.add_argument("--workers", type=int, default=2,
                        help="批量处理并发数（本地模型建议设为1）")
    parser.add_argument("--method", choices=["local", "openai_api"], default="local",
                        help="识别方式: local(本地模型) 或 openai_api(API)")
    parser.add_argument("--model", default="base",
                        help="本地模型大小: tiny/base/small/medium/large")
    parser.add_argument("--language", default=None,
                        help="语言代码，如 zh/en，不指定则自动检测")
    parser.add_argument("--output", default="transcript.json",
                        help="单文件模式下的输出 JSON 文件路径")
    parser.add_argument("--openai-key", default=None,
                        help="OpenAI API Key（使用 openai_api 方式时需要）")
    
    args = parser.parse_args()
    
    if args.batch:
        # 批量处理模式
        print(f"启用批量处理模式，输入目录: {args.input}")
        transcribe_videos_batch(
            input_dir=args.input,
            output_dir=args.output_dir,
            method=args.method,
            model_size=args.model,
            openai_api_key=args.openai_key,
            language=args.language,
            max_workers=args.workers
        )
    else:
        # 单文件模式
        print(f"单文件处理模式，视频路径: {args.input}")
        result = transcribe_video(
            video_path=args.input,
            method=args.method,
            model_size=args.model,
            openai_api_key=args.openai_key,
            language=args.language
        )
        
        # 打印结果
        print("\n" + "=" * 50)
        print("识别结果:")
        print("=" * 50)
        print(f"语言: {result.language}")
        print(f"时长: {result.duration:.2f} 秒")
        print(f"全文:\n{result.full_text}")
        print(f"\n分段数: {len(result.segments)}")
        
        # 保存结果
        save_transcript(result, args.output)
