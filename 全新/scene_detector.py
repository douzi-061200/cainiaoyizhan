"""
镜头检测模块：使用 FFmpeg 检测视频镜头切换
完整视觉信息提取：镜头时间戳、视频元数据、封面提取、深度风格分析
新增：封面风格分析模块 + 镜头内容描述模块
"""

import subprocess
import os
import json
import re
import base64
from typing import List, Tuple, Optional, Dict, Any
from dataclasses import dataclass, asdict
from api_config import (
    DOUBAO_API_URL,
    DOUBAO_DEFAULT_API_KEY,
    DOUBAO_DEFAULT_MODEL,
    DOUBAO_VISION_DEFAULT_MODEL,
)


@dataclass
class ShotInfo:
    """镜头信息"""
    shot_id: int
    start_time: float
    end_time: float
    duration: float
    emotion_impact: str = ""
    content_description: str = ""
    shot_type: str = ""
    has_product: bool = False
    has_person: bool = False


@dataclass
class CoverStyle:
    """封面图片风格分析结果"""
    main_color_tone: str
    visual_style: str
    composition: str
    has_text_overlay: bool
    cover_description: str


@dataclass
class AdvancedStyle:
    """高级视频风格分析结果"""
    shot_change_speed: str
    overall_rhythm: str
    subtitle_density: str
    overall_mood_style: str
    style_description: str


@dataclass
class SceneResult:
    """完整视觉分析结果"""
    total_duration: float
    width: int
    height: int
    fps: float
    total_shots: int
    shots: List[ShotInfo]
    cover_path: str
    basic_video_style: str
    advanced_style: AdvancedStyle
    cover_style: CoverStyle
    subtitle_list: List[Dict[str, Any]]


def encode_image_to_base64(image_path: str) -> str:
    """将本地图片转为base64编码"""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def get_video_info(video_path: str) -> Dict[str, Any]:
    """用FFprobe获取视频完整元数据"""
    command = [
        "ffprobe",
        "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,duration",
        "-of", "json",
        video_path
    ]
    
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"获取视频信息失败: {result.stderr}")
    
    data = json.loads(result.stdout)
    stream = data["streams"][0]
    
    fps_str = stream.get("r_frame_rate", "30/1")
    num, den = map(int, fps_str.split("/"))
    fps = num / den if den != 0 else 30.0
    
    return {
        "width": int(stream.get("width", 0)),
        "height": int(stream.get("height", 0)),
        "fps": fps,
        "duration": float(stream.get("duration", 0.0))
    }


def detect_shot_changes(video_path: str, threshold: float = 0.3) -> List[float]:
    """使用FFmpeg的select滤镜检测镜头切换点"""
    os.makedirs("temp", exist_ok=True)
    
    command = [
        "ffmpeg",
        "-i", video_path,
        "-vf", f"select='gt(scene,{threshold})',showinfo",
        "-f", "null",
        "-",
        "-y"
    ]
    
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    
    shot_times = []
    pattern = re.compile(r"pts_time:(\d+\.\d+)")
    for line in result.stdout.split("\n"):
        match = pattern.search(line)
        if match:
            t = float(match.group(1))
            shot_times.append(t)
    
    shot_times = sorted(list(set(shot_times)))
    return shot_times


def normalize_shots(shot_times: List[float], total_duration: float, target_min: int = 3, target_max: int = 5) -> List[ShotInfo]:
    """规范化镜头列表，尽量控制在3~5个之间，短视频不强行拆出过短镜头"""
    min_shot_duration = 0.8
    all_times = [0.0] + shot_times + [total_duration]
    all_times = sorted(list(set(all_times)))
    
    shots = []
    for i in range(len(all_times) - 1):
        start = all_times[i]
        end = all_times[i + 1]
        if end - start > 0.5:
            shots.append(ShotInfo(
                shot_id=len(shots),
                start_time=start,
                end_time=end,
                duration=end - start
            ))
    
    while len(shots) > target_max:
        min_idx = 1
        min_duration = 9999
        for i in range(1, len(shots)):
            if shots[i].duration < min_duration:
                min_duration = shots[i].duration
                min_idx = i
        
        shots[min_idx - 1].end_time = shots[min_idx].end_time
        shots[min_idx - 1].duration = shots[min_idx - 1].end_time - shots[min_idx - 1].start_time
        shots.pop(min_idx)
    
    while len(shots) < target_min:
        if not shots:
            break

        longest_idx = max(range(len(shots)), key=lambda i: shots[i].duration)
        longest_shot = shots[longest_idx]

        if longest_shot.duration < min_shot_duration * 2:
            break

        mid = longest_shot.start_time + (longest_shot.duration / 2)
        split_shots = [
            ShotInfo(
                shot_id=longest_idx,
                start_time=longest_shot.start_time,
                end_time=mid,
                duration=mid - longest_shot.start_time
            ),
            ShotInfo(
                shot_id=longest_idx + 1,
                start_time=mid,
                end_time=longest_shot.end_time,
                duration=longest_shot.end_time - mid
            )
        ]
        shots = shots[:longest_idx] + split_shots + shots[longest_idx + 1:]
    
    for i, shot in enumerate(shots):
        shot.shot_id = i
    
    return shots


def extract_cover_frame(video_path: str, output_dir: str = "temp") -> str:
    """提取视频首帧作为封面"""
    os.makedirs(output_dir, exist_ok=True)
    video_name = os.path.splitext(os.path.basename(video_path))[0]
    cover_path = os.path.join(output_dir, f"cover_{video_name}.jpg")
    
    command = [
        "ffmpeg",
        "-i", video_path,
        "-vframes", "1",
        "-q:v", "2",
        "-y",
        cover_path
    ]
    
    subprocess.run(command, capture_output=True)
    return cover_path


def extract_shot_keyframes(video_path: str, shots: List[ShotInfo], output_dir: str = "temp") -> List[str]:
    """为每个镜头提取中间关键帧"""
    os.makedirs(output_dir, exist_ok=True)
    video_name = os.path.splitext(os.path.basename(video_path))[0]
    keyframe_paths = []
    
    for shot in shots:
        mid_time = shot.start_time + (shot.duration / 2)
        keyframe_path = os.path.join(output_dir, f"keyframe_{video_name}_shot{shot.shot_id}.jpg")
        
        command = [
            "ffmpeg",
            "-ss", str(mid_time),
            "-i", video_path,
            "-vframes", "1",
            "-q:v", "2",
            "-y",
            keyframe_path
        ]
        
        subprocess.run(command, capture_output=True)
        keyframe_paths.append(keyframe_path)
    
    return keyframe_paths


def classify_basic_style(width: int, height: int, fps: float) -> str:
    """基础视频风格分类"""
    aspect_ratio = width / height if height > 0 else 9/16
    
    if abs(aspect_ratio - 9/16) < 0.1:
        return "抖音竖屏带货"
    elif abs(aspect_ratio - 16/9) < 0.1:
        return "横屏教程/测评"
    else:
        return "通用电商视频"


def calculate_rule_based_style(shots: List[ShotInfo], total_duration: float, subtitle_list: List[Dict]) -> Dict[str, Any]:
    """基于规则计算的风格特征：镜头切换速度、节奏、信息密度"""
    avg_shot_duration = sum(s.duration for s in shots) / len(shots) if len(shots) > 0 else 5.0
    
    # 镜头切换速度
    if avg_shot_duration < 2.0:
        shot_change_speed = "极快"
    elif avg_shot_duration < 4.0:
        shot_change_speed = "较快"
    elif avg_shot_duration < 7.0:
        shot_change_speed = "适中"
    else:
        shot_change_speed = "较慢"
    
    # 整体节奏
    if avg_shot_duration < 3.0:
        overall_rhythm = "快节奏高燃"
    elif avg_shot_duration < 6.0:
        overall_rhythm = "中等节奏舒适"
    else:
        overall_rhythm = "慢节奏沉稳"
    
    # 字幕信息密度
    total_subtitle_chars = sum(len(s.get("text", "")) for s in subtitle_list)
    chars_per_second = total_subtitle_chars / total_duration if total_duration > 0 else 0
    
    if chars_per_second < 3:
        subtitle_density = "字幕较少"
    elif chars_per_second < 7:
        subtitle_density = "字幕适中"
    else:
        subtitle_density = "字幕密集"
    
    return {
        "shot_change_speed": shot_change_speed,
        "overall_rhythm": overall_rhythm,
        "subtitle_density": subtitle_density,
        "avg_shot_duration": round(avg_shot_duration, 1),
        "chars_per_second": round(chars_per_second, 1)
    }


def call_doubao_for_style_analysis(
    rule_style: Dict[str, Any],
    shots: List[ShotInfo],
    subtitle_list: List[Dict],
    api_key: str = DOUBAO_DEFAULT_API_KEY,
    model: str = DOUBAO_DEFAULT_MODEL
) -> Dict[str, Any]:
    """调用豆包LLM做深度风格分析"""
    import httpx
    
    shots_desc = "\n".join([
        f"镜头{s.shot_id}: {s.start_time:.1f}s-{s.end_time:.1f}s (时长{s.duration:.1f}s)"
        for s in shots
    ])
    
    subtitles_text = "\n".join([
        f"[{s.get('start', 0):.1f}s] {s.get('text', '')}"
        for s in subtitle_list
    ])
    
    prompt = f"""你是一个资深短视频运营专家。请根据以下电商视频的镜头信息和字幕信息，深度分析视频的整体风格。

## 规则计算得到的基础特征
镜头切换速度: {rule_style['shot_change_speed']}
整体节奏: {rule_style['overall_rhythm']}
字幕密度: {rule_style['subtitle_density']}
平均镜头时长: {rule_style['avg_shot_duration']}秒
每秒字数: {rule_style['chars_per_second']}字

## 镜头列表
{shots_desc}

## 字幕内容
{subtitles_text}

请以严格JSON格式输出，字段如下：
```json
{{
  "overall_mood_style": "活力风/沉稳风/温馨风/科技感风/性价比风 五选一",
  "style_description": "用一两句话描述这个电商视频的整体风格特点",
  "shot_emotion_impacts": [
    {{
      "shot_id": 0,
      "emotion_impact": "吸引注意力/建立信任/展示效果/促单转化 选一个"
    }}
  ]
}}
```
请直接输出JSON，不要其他内容。"""
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3,
        "max_tokens": 1500
    }
    
    try:
        with httpx.Client(timeout=60.0) as client:
            response = client.post(DOUBAO_API_URL, headers=headers, json=payload)
            response.raise_for_status()
            result = response.json()
            content = result["choices"][0]["message"]["content"]
            
            # 提取JSON
            if "```json" in content:
                start = content.find("```json") + 7
                end = content.find("```", start)
                content = content[start:end].strip()
            elif "```" in content:
                start = content.find("```") + 3
                end = content.find("```", start)
                content = content[start:end].strip()
            
            return json.loads(content)
    except Exception as e:
        print(f"LLM风格分析失败，使用默认值: {str(e)}")
        return {
            "overall_mood_style": "活力风",
            "style_description": "典型的电商带货视频风格",
            "shot_emotion_impacts": [
                {"shot_id": i, "emotion_impact": "展示效果"} for i in range(len(shots))
            ]
        }


def analyze_cover_style(
    cover_path: str,
    api_key: str = DOUBAO_DEFAULT_API_KEY,
    model: str = DOUBAO_VISION_DEFAULT_MODEL
) -> CoverStyle:
    """封面图片风格分析模块"""
    import httpx
    
    try:
        base64_image = encode_image_to_base64(cover_path)
    except Exception as e:
        print(f"封面图片编码失败，使用默认封面风格: {str(e)}")
        return CoverStyle(
            main_color_tone="明亮色调",
            visual_style="电商带货风",
            composition="居中构图",
            has_text_overlay=True,
            cover_description="典型的电商带货视频封面"
        )
    
    prompt = """你是一个资深电商短视频封面设计师。请分析这张电商视频封面图片，以严格JSON格式输出分析结果：
```json
{
  "main_color_tone": "主色调描述，如明亮暖色调/冷色调/高饱和撞色/低饱和莫兰迪等",
  "visual_style": "视觉风格，如活力带货风/高端轻奢风/科技感风/生活化真实风 等",
  "composition": "构图方式，如居中构图/三分法构图/大特写构图/全景展示构图",
  "has_text_overlay": true或false，表示封面上是否有叠加的醒目文字标题",
  "cover_description": "用一两句话描述这个封面的整体视觉特点"
}
```
请直接输出JSON，不要其他内容。"""
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
                ]
            }
        ],
        "temperature": 0.3,
        "max_tokens": 1000
    }
    
    try:
        with httpx.Client(timeout=60.0) as client:
            response = client.post(DOUBAO_API_URL, headers=headers, json=payload)
            response.raise_for_status()
            result = response.json()
            content = result["choices"][0]["message"]["content"]
            
            if "```json" in content:
                start = content.find("```json") + 7
                end = content.find("```", start)
                content = content[start:end].strip()
            elif "```" in content:
                start = content.find("```") + 3
                end = content.find("```", start)
                content = content[start:end].strip()
            
            data = json.loads(content)
            return CoverStyle(
                main_color_tone=data.get("main_color_tone", "明亮色调"),
                visual_style=data.get("visual_style", "电商带货风"),
                composition=data.get("composition", "居中构图"),
                has_text_overlay=data.get("has_text_overlay", True),
                cover_description=data.get("cover_description", "典型的电商带货视频封面")
            )
    except Exception as e:
        print(f"封面风格LLM分析失败，使用默认值: {str(e)}")
        return CoverStyle(
            main_color_tone="明亮色调",
            visual_style="电商带货风",
            composition="居中构图",
            has_text_overlay=True,
            cover_description="典型的电商带货视频封面"
        )


def analyze_shot_contents(
    keyframe_paths: List[str],
    subtitle_list: List[Dict],
    shots: List[ShotInfo],
    api_key: str = DOUBAO_DEFAULT_API_KEY,
    model: str = DOUBAO_VISION_DEFAULT_MODEL
) -> List[Dict[str, Any]]:
    """镜头内容描述模块：识别近景远景、产品、人物等画面内容"""
    import httpx
    
    results = []
    
    for idx, (keyframe_path, shot) in enumerate(zip(keyframe_paths, shots)):
        try:
            base64_image = encode_image_to_base64(keyframe_path)
        except Exception as e:
            print(f"镜头{idx}关键帧编码失败，使用默认内容描述: {str(e)}")
            results.append({
                "shot_id": idx,
                "content_description": "画面展示产品相关内容",
                "shot_type": "中景",
                "has_product": True,
                "has_person": False
            })
            continue
        
        shot_subtitles = [
            s.get("text", "") for s in subtitle_list
            if shot.start_time <= s.get("start", 0) < shot.end_time
        ]
        subtitle_text = " ".join(shot_subtitles) if shot_subtitles else "无字幕"
        
        prompt = f"""你是一个资深电商视频镜头分析师。请分析这张镜头关键帧图片，结合字幕内容，以严格JSON格式输出分析结果：
当前镜头字幕内容参考: {subtitle_text}

```json
{{
  "content_description": "详细描述画面内容，比如人物拿着产品展示/产品特写展示细节/远景展示使用场景/近景人物讲解等",
  "shot_type": "镜头类型，从以下选一个：远景/中景/近景/大特写",
  "has_product": true或false，画面中是否清晰展示了产品",
  "has_person": true或false，画面中是否出现了人物"
}}
```
请直接输出JSON，不要其他内容。"""
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
                    ]
                }
            ],
            "temperature": 0.3,
            "max_tokens": 800
        }
        
        try:
            with httpx.Client(timeout=60.0) as client:
                response = client.post(DOUBAO_API_URL, headers=headers, json=payload)
                response.raise_for_status()
                result = response.json()
                content = result["choices"][0]["message"]["content"]
                
                if "```json" in content:
                    start = content.find("```json") + 7
                    end = content.find("```", start)
                    content = content[start:end].strip()
                elif "```" in content:
                    start = content.find("```") + 3
                    end = content.find("```", start)
                    content = content[start:end].strip()
                
                data = json.loads(content)
                results.append({
                    "shot_id": idx,
                    "content_description": data.get("content_description", "画面展示产品相关内容"),
                    "shot_type": data.get("shot_type", "中景"),
                    "has_product": data.get("has_product", True),
                    "has_person": data.get("has_person", False)
                })
        except Exception as e:
            print(f"镜头{idx}内容分析失败，使用默认值: {str(e)}")
            results.append({
                "shot_id": idx,
                "content_description": "画面展示产品相关内容",
                "shot_type": "中景",
                "has_product": True,
                "has_person": False
            })
    
    return results


def analyze_scene(
    video_path: str,
    audio_segments: Optional[List[Dict]] = None,
    api_key: str = DOUBAO_DEFAULT_API_KEY,
    text_model: str = DOUBAO_DEFAULT_MODEL,
    vision_model: str = DOUBAO_VISION_DEFAULT_MODEL
) -> SceneResult:
    """完整视觉分析主函数，包含深度风格分析 + 新增封面风格 + 镜头内容描述"""
    print(f"正在分析视频: {os.path.basename(video_path)}")
    
    info = get_video_info(video_path)
    print("  → 获取视频元数据...")
    
    raw_shot_times = detect_shot_changes(video_path)
    print("  → 检测镜头切换...")
    
    shots = normalize_shots(raw_shot_times, info["duration"])
    print("  → 规范化镜头数量到3~5个...")
    
    cover_path = extract_cover_frame(video_path)
    print("  → 提取封面首帧...")
    
    basic_style = classify_basic_style(info["width"], info["height"], info["fps"])
    
    # 规则计算风格
    print("  → 规则计算镜头节奏与信息密度...")
    rule_style = calculate_rule_based_style(shots, info["duration"], audio_segments or [])
    
    # LLM深度风格分析
    print("  → LLM深度分析视频情绪风格...")
    llm_style = call_doubao_for_style_analysis(
        rule_style,
        shots,
        audio_segments or [],
        api_key=api_key,
        model=text_model
    )
    
    # 把LLM分析的镜头情绪影响回填到ShotInfo
    for emotion_item in llm_style.get("shot_emotion_impacts", []):
        shot_id = emotion_item.get("shot_id", -1)
        if 0 <= shot_id < len(shots):
            shots[shot_id].emotion_impact = emotion_item.get("emotion_impact", "")
    
    # 新增：封面风格分析
    print("  → 封面风格分析模块...")
    cover_style = analyze_cover_style(cover_path, api_key=api_key, model=vision_model)
    
    # 新增：提取镜头关键帧
    print("  → 提取镜头关键帧...")
    keyframe_paths = extract_shot_keyframes(video_path, shots)
    
    # 新增：镜头内容描述模块
    print("  → 镜头内容描述模块...")
    shot_contents = analyze_shot_contents(
        keyframe_paths,
        audio_segments or [],
        shots,
        api_key=api_key,
        model=vision_model
    )
    
    # 回填镜头内容信息
    for content_item in shot_contents:
        shot_id = content_item.get("shot_id", -1)
        if 0 <= shot_id < len(shots):
            shots[shot_id].content_description = content_item.get("content_description", "")
            shots[shot_id].shot_type = content_item.get("shot_type", "中景")
            shots[shot_id].has_product = content_item.get("has_product", True)
            shots[shot_id].has_person = content_item.get("has_person", False)
    
    # 组装高级风格
    advanced_style = AdvancedStyle(
        shot_change_speed=rule_style["shot_change_speed"],
        overall_rhythm=rule_style["overall_rhythm"],
        subtitle_density=rule_style["subtitle_density"],
        overall_mood_style=llm_style.get("overall_mood_style", "活力风"),
        style_description=llm_style.get("style_description", "")
    )
    
    subtitle_list = audio_segments if audio_segments else []
    
    result = SceneResult(
        total_duration=info["duration"],
        width=info["width"],
        height=info["height"],
        fps=info["fps"],
        total_shots=len(shots),
        shots=shots,
        cover_path=cover_path,
        basic_video_style=basic_style,
        advanced_style=advanced_style,
        cover_style=cover_style,
        subtitle_list=subtitle_list
    )
    
    print(f"  ✅ 完成！检测到 {len(shots)} 个镜头")
    return result


def scene_result_to_dict(result: SceneResult) -> Dict[str, Any]:
    """转成可序列化字典，包含新增的封面风格和镜头内容描述"""
    return {
        "total_duration": result.total_duration,
        "width": result.width,
        "height": result.height,
        "fps": result.fps,
        "total_shots": result.total_shots,
        "shots": [asdict(shot) for shot in result.shots],
        "cover_path": result.cover_path,
        "basic_video_style": result.basic_video_style,
        "advanced_style": {
            "shot_change_speed": result.advanced_style.shot_change_speed,
            "overall_rhythm": result.advanced_style.overall_rhythm,
            "subtitle_density": result.advanced_style.subtitle_density,
            "overall_mood_style": result.advanced_style.overall_mood_style,
            "style_description": result.advanced_style.style_description
        },
        "cover_style": {
            "main_color_tone": result.cover_style.main_color_tone,
            "visual_style": result.cover_style.visual_style,
            "composition": result.cover_style.composition,
            "has_text_overlay": result.cover_style.has_text_overlay,
            "cover_description": result.cover_style.cover_description
        },
        "subtitle_list": result.subtitle_list
    }


def save_scene_result(result: SceneResult, output_path: str):
    """保存视觉分析结果到JSON"""
    data = scene_result_to_dict(result)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"✅ 视觉分析结果已保存到: {output_path}")


VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".flv", ".wmv", ".webm", ".m4v"}


def find_video_files(directory: str) -> List[str]:
    """在目录中查找所有视频文件"""
    video_files = []
    for root, _, files in os.walk(directory):
        for file in files:
            ext = os.path.splitext(file.lower())[1]
            if ext in VIDEO_EXTENSIONS:
                video_files.append(os.path.join(root, file))
    return sorted(video_files)


def analyze_scene_batch(
    input_dir: str,
    output_dir: str,
    transcripts_dir: Optional[str] = None,
    api_key: str = DOUBAO_DEFAULT_API_KEY,
    text_model: str = DOUBAO_DEFAULT_MODEL,
    vision_model: str = DOUBAO_VISION_DEFAULT_MODEL
) -> dict:
    """批量处理目录中所有视频文件"""
    os.makedirs(output_dir, exist_ok=True)
    
    video_files = find_video_files(input_dir)
    if not video_files:
        print(f"在目录 {input_dir} 中未找到视频文件")
        return {"total": 0, "success": 0, "failed": 0, "results": []}
    
    print(f"找到 {len(video_files)} 个视频文件")
    
    results = []
    success_count = 0
    failed_count = 0
    
    for idx, video_path in enumerate(video_files):
        try:
            video_name = os.path.splitext(os.path.basename(video_path))[0]
            output_json = os.path.join(output_dir, f"{video_name}_scene.json")
            
            print(f"\n[{idx+1}/{len(video_files)}] 正在处理: {os.path.basename(video_path)}")
            
            audio_segments = None
            if transcripts_dir and os.path.exists(transcripts_dir):
                possible_transcript = os.path.join(transcripts_dir, f"{video_name}_transcript.json")
                if os.path.exists(possible_transcript):
                    print(f"  → 自动关联字幕对齐: {os.path.basename(possible_transcript)}")
                    with open(possible_transcript, "r", encoding="utf-8") as f:
                        audio_data = json.load(f)
                        audio_segments = audio_data.get("segments", [])
            
            result = analyze_scene(
                video_path,
                audio_segments,
                api_key=api_key,
                text_model=text_model,
                vision_model=vision_model
            )
            save_scene_result(result, output_json)
            
            print(f"✅ 完成: {video_name}")
            results.append({
                "input_video": video_path,
                "video_name": video_name,
                "output_file": output_json,
                "status": "success"
            })
            success_count += 1
            
        except Exception as e:
            print(f"❌ 失败: {str(e)}")
            results.append({
                "input_video": video_path,
                "status": "failed",
                "error": str(e)
            })
            failed_count += 1
    
    summary = {
        "total": len(video_files),
        "success": success_count,
        "failed": failed_count,
        "results": results
    }
    
    summary_path = os.path.join(output_dir, "batch_summary_scene.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    print(f"\n{'='*70}")
    print(f"批量处理完成！总计: {summary['total']}, 成功: {success_count}, 失败: {failed_count}")
    print(f"汇总报告已保存到: {summary_path}")
    print(f"{'='*70}")
    
    return summary


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="镜头检测与深度风格分析工具 - 支持单文件和批量处理")
    parser.add_argument("input", help="单个视频文件路径 或 包含视频的目录路径")
    parser.add_argument("--batch", action="store_true", help="启用批量处理模式（input参数为目录路径）")
    parser.add_argument("--output-dir", default="./output_scenes", help="批量处理模式下的输出目录")
    parser.add_argument("--transcripts-dir", default=None, help="audio_processor批量输出的transcripts目录，自动关联字幕对齐")
    parser.add_argument("--output", default="scene.json", help="单文件模式下的输出JSON路径")
    parser.add_argument("--audio-json", default=None, help="audio_processor的输出JSON，用于字幕对齐")
    parser.add_argument("--api-key", default=DOUBAO_DEFAULT_API_KEY, help="豆包 API Key")
    parser.add_argument("--text-model", default=DOUBAO_DEFAULT_MODEL, help="豆包文本模型")
    parser.add_argument("--vision-model", default=DOUBAO_VISION_DEFAULT_MODEL, help="豆包视觉模型")
    
    args = parser.parse_args()
    
    if args.batch:
        print(f"启用批量处理模式，输入目录: {args.input}")
        analyze_scene_batch(
            input_dir=args.input,
            output_dir=args.output_dir,
            transcripts_dir=args.transcripts_dir,
            api_key=args.api_key,
            text_model=args.text_model,
            vision_model=args.vision_model
        )
    else:
        print(f"单文件处理模式，视频路径: {args.input}")
        
        audio_segments = None
        if args.audio_json and os.path.exists(args.audio_json):
            with open(args.audio_json, "r", encoding="utf-8") as f:
                audio_data = json.load(f)
                audio_segments = audio_data.get("segments", [])
        
        result = analyze_scene(
            args.input,
            audio_segments,
            api_key=args.api_key,
            text_model=args.text_model,
            vision_model=args.vision_model
        )
        
        print("\n" + "=" * 70)
        print("🎬 深度视觉分析结果:")
        print("=" * 70)
        print(f"分辨率: {result.width}x{result.height}")
        print(f"帧率: {result.fps:.1f}fps")
        print(f"总时长: {result.total_duration:.1f}秒")
        print(f"基础风格: {result.basic_video_style}")
        print(f"\n🎨 高级深度风格:")
        print(f"  镜头切换速度: {result.advanced_style.shot_change_speed}")
        print(f"  整体节奏: {result.advanced_style.overall_rhythm}")
        print(f"  字幕密度: {result.advanced_style.subtitle_density}")
        print(f"  情绪风格: {result.advanced_style.overall_mood_style}")
        print(f"  风格说明: {result.advanced_style.style_description}")
        print(f"\n🖼️  封面风格分析:")
        print(f"  主色调: {result.cover_style.main_color_tone}")
        print(f"  视觉风格: {result.cover_style.visual_style}")
        print(f"  构图: {result.cover_style.composition}")
        print(f"  有文字叠加: {'是' if result.cover_style.has_text_overlay else '否'}")
        print(f"  封面描述: {result.cover_style.cover_description}")
        print(f"\n🎥 镜头列表:")
        for shot in result.shots:
            print(f"  镜头{shot.shot_id}: {shot.start_time:.1f}s-{shot.end_time:.1f}s")
            print(f"    镜头类型: {shot.shot_type} | 有产品: {'是' if shot.has_product else '否'} | 有人物: {'是' if shot.has_person else '否'}")
            print(f"    情绪影响: {shot.emotion_impact}")
            print(f"    内容描述: {shot.content_description}")
        
        save_scene_result(result, args.output)
