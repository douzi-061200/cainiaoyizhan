"""
LLM 结构识别模块：将语音文本总结为 Hook/卖点/CTA 三段结构
支持豆包 API
"""

import json
import httpx
from typing import Optional, Dict, List
from dataclasses import dataclass
from api_config import DEFAULT_API_URL, DOUBAO_DEFAULT_API_KEY, DOUBAO_DEFAULT_MODEL


@dataclass
class StructureSegment:
    """结构片段"""
    section: str    # hook / selling_point / cta
    text: str       # 该段的文字内容
    start_time: float = 0.0  # 对应的时间起点（秒）
    end_time: float = 0.0    # 对应的时间终点（秒）
    style: str = ""          # 该段的爆款类型标签
    description: str = ""    # 该段的特征描述


@dataclass
class StructureResult:
    """结构识别结果 - 爆款视频DNA"""
    hook: StructureSegment
    selling_point: StructureSegment
    cta: StructureSegment
    total_duration: float = 0.0  # 视频总时长
    hook_duration_ratio: float = 0.0  # Hook 占比
    selling_point_duration_ratio: float = 0.0  # 卖点占比
    cta_duration_ratio: float = 0.0  # CTA 占比
    raw_response: str = ""  # 原始 LLM 响应


# ============================================================
# 豆包 API 调用
# ============================================================

# 提示词模板
STRUCTURE_PROMPT = """你是一个拥有10年经验的爆款短视频运营专家。请深度分析以下带货视频的口播文案，不仅拆解为三段结构，还要提取每一段的爆款策略特征，为后续结构迁移做准备。

## 三段结构定义
1. **Hook（钩子）**：开场白，0-5秒抓注意力的部分
2. **Selling Point（卖点）**：产品介绍、使用场景、效果展示、优惠信息等核心内容
3. **CTA（行动号召）**：结尾引导下单、点击链接、限时抢购的部分

## 爆款类型标签库
Hook 可选类型：
- 提问式：一开口就问观众问题
- 惊讶式：用夸张语气喊出惊人信息
- 痛点式：直接戳中用户的痛点
- 福利式：直接说送福利/送优惠
- 展示式：直接展示产品效果

卖点可选类型：
- 效果展示：重点讲使用后的效果
- 场景演示：讲不同场景下怎么用
- 对比测评：和其他产品做对比
- 成分解析：讲产品成分/技术
- 优惠轰炸：连续报多个优惠

CTA 可选类型：
- 限时抢购：强调库存不多/马上涨价
- 引导点击：直接喊点小黄车/点链接
- 稀缺性：强调限量/手慢无
- 福利加码：现在下单额外送东西

请以严格的 JSON 格式输出，格式如下：
```json
{{
  "hook": {{
    "text": "钩子部分的文字内容",
    "style": "提问式",
    "description": "通过提问的方式直接戳中用户痛点，快速抓住注意力",
    "segment_indices": [0, 1, 2, 3, 4]
  }},
  "selling_point": {{
    "text": "卖点部分的文字内容",
    "style": "效果展示",
    "description": "重点展示产品使用后的效果，用真实场景打动用户",
    "segment_indices": [5, 6, 7, 8, 9]
  }},
  "cta": {{
    "text": "行动号召部分的文字内容",
    "style": "限时抢购",
    "description": "强调库存有限、限时优惠，制造紧迫感促使用户立刻下单",
    "segment_indices": [90, 91]
  }}
}}
```

注意：
- style 字段必须从上面的「爆款类型标签库」里选，不能自己瞎编
- 保持原文的核心信息，不要过度改写
- description 要写清楚这一段的爆款策略逻辑，方便后续迁移
- segment_indices 是一个数组，填写该段内容对应的下方字幕片段的索引编号（从0开始数）

以下是带索引的完整字幕片段列表：
---
{transcript_with_indices}
---

请直接输出 JSON，不要有其他内容。"""


def call_doubao_api(
    prompt: str,
    api_key: str = DOUBAO_DEFAULT_API_KEY,
    model: str = DOUBAO_DEFAULT_MODEL,
    temperature: float = 0.3,
    max_tokens: int = 2000,
    api_url: str = DEFAULT_API_URL
) -> str:
    """
    调用 LLM API（支持任意 OpenAI 兼容 API）
    
    Args:
        prompt: 提示词
        api_key: API Key
        model: 模型名称
        temperature: 温度参数
        max_tokens: 最大输出 token 数
        api_url: API 请求地址
    
    Returns:
        API 响应文本
    """
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": temperature,
        "max_tokens": max_tokens
    }
    
    with httpx.Client(timeout=300.0) as client:
        response = client.post(
            api_url,
            headers=headers,
            json=payload
        )
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"]


def parse_structure_response(response: str) -> Dict:
    """
    解析 LLM 响应，提取带爆款特征的三段结构
    
    Args:
        response: LLM 的原始响应
    
    Returns:
        包含 hook, selling_point, cta 完整信息的字典
    """
    # 尝试从响应中提取 JSON
    response = response.strip()
    
    # 如果响应包含 ```json ... ```，提取其中的内容
    if "```json" in response:
        start = response.find("```json") + 7
        end = response.find("```", start)
        response = response[start:end].strip()
    elif "```" in response:
        start = response.find("```") + 3
        end = response.find("```", start)
        response = response[start:end].strip()
    
    # 解析 JSON
    try:
        data = json.loads(response)
        return {
            "hook": data.get("hook", {"text": "", "style": "", "description": "", "segment_indices": []}),
            "selling_point": data.get("selling_point", {"text": "", "style": "", "description": "", "segment_indices": []}),
            "cta": data.get("cta", {"text": "", "style": "", "description": "", "segment_indices": []})
        }
    except json.JSONDecodeError:
        # 如果解析失败，返回空结构
        return {
            "hook": {"text": "", "style": "", "description": "", "segment_indices": []},
            "selling_point": {"text": "", "style": "", "description": "", "segment_indices": []},
            "cta": {"text": "", "style": "", "description": "", "segment_indices": []}
        }


def analyze_structure_from_audio_result(
    audio_result: Dict,
    api_key: str = DOUBAO_DEFAULT_API_KEY,
    model: str = DOUBAO_DEFAULT_MODEL,
    api_url: str = DEFAULT_API_URL
) -> StructureResult:
    """
    直接从 audio_processor 的输出结果深度分析爆款视频DNA
    接口100%对齐 audio_processor 的输出格式
    
    Args:
        audio_result: audio_processor 输出的完整字典（包含 full_text 和 segments）
        api_key: API Key
        model: 模型名称
        api_url: API 请求地址
    
    Returns:
        StructureResult 对象（爆款视频DNA，已自动完成时间戳对齐）
    """
    # 从 audio_result 里自动提取全文和分段
    segments = audio_result.get("segments", [])
    
    # 构建带索引的字幕列表
    transcript_with_indices_lines = []
    for idx, seg in enumerate(segments):
        transcript_with_indices_lines.append(f"[{idx}] {seg.get('text', '')}")
    transcript_with_indices = "\n".join(transcript_with_indices_lines)
    
    # 构建提示词
    prompt = STRUCTURE_PROMPT.format(transcript_with_indices=transcript_with_indices)
    
    # 调用 API
    print("正在调用LLM深度分析爆款视频DNA...")
    response = call_doubao_api(prompt, api_key, model, api_url=api_url)
    
    # 解析响应
    structure = parse_structure_response(response)
    
    # 提取三个部分的片段索引列表
    hook_indices = structure["hook"].get("segment_indices", [])
    selling_point_indices = structure["selling_point"].get("segment_indices", [])
    cta_indices = structure["cta"].get("segment_indices", [])
    
    # 构建基础结果
    result = StructureResult(
        hook=StructureSegment(
            section="hook",
            text=structure["hook"].get("text", ""),
            style=structure["hook"].get("style", ""),
            description=structure["hook"].get("description", "")
        ),
        selling_point=StructureSegment(
            section="selling_point",
            text=structure["selling_point"].get("text", ""),
            style=structure["selling_point"].get("style", ""),
            description=structure["selling_point"].get("description", "")
        ),
        cta=StructureSegment(
            section="cta",
            text=structure["cta"].get("text", ""),
            style=structure["cta"].get("style", ""),
            description=structure["cta"].get("description", "")
        ),
        raw_response=response
    )
    
    # 如果有 segments，通过索引直接完成时间戳对齐和节奏占比计算
    if segments:
        print("正在通过片段索引精准完成时间戳对齐...")
        result = align_structure_with_timestamps(
            result, 
            segments, 
            hook_indices, 
            selling_point_indices, 
            cta_indices
        )
    
    return result


def analyze_structure(
    transcript: str,
    api_key: str = DOUBAO_DEFAULT_API_KEY,
    model: str = DOUBAO_DEFAULT_MODEL
) -> StructureResult:
    """
    深度分析文案结构，提取爆款视频DNA（兼容旧接口，传入纯文本）
    
    Args:
        transcript: 语音识别的纯文字内容
        api_key: 豆包 API Key
        model: 模型名称
    
    Returns:
        StructureResult 对象
    """
    # 构建提示词
    prompt = STRUCTURE_PROMPT.format(transcript=transcript)
    
    # 调用 API
    print("正在调用LLM深度分析爆款视频DNA...")
    response = call_doubao_api(prompt, api_key, model, api_url=api_url)
    
    # 解析响应
    structure = parse_structure_response(response)
    
    # 构建结果
    return StructureResult(
        hook=StructureSegment(
            section="hook",
            text=structure["hook"].get("text", ""),
            style=structure["hook"].get("style", ""),
            description=structure["hook"].get("description", "")
        ),
        selling_point=StructureSegment(
            section="selling_point",
            text=structure["selling_point"].get("text", ""),
            style=structure["selling_point"].get("style", ""),
            description=structure["selling_point"].get("description", "")
        ),
        cta=StructureSegment(
            section="cta",
            text=structure["cta"].get("text", ""),
            style=structure["cta"].get("style", ""),
            description=structure["cta"].get("description", "")
        ),
        raw_response=response
    )


# ============================================================
# 与语音时间戳对齐
# ============================================================

def align_structure_with_timestamps(
    structure: StructureResult,
    transcript_segments: List[Dict],
    hook_segment_indices: List[int],
    selling_point_segment_indices: List[int],
    cta_segment_indices: List[int]
) -> StructureResult:
    """
    通过片段索引直接对齐时间戳，100%精准定位，完全跳过文本匹配
    
    Args:
        structure: 结构识别结果
        transcript_segments: Whisper 输出的语音片段列表，每个片段包含 start, end, text
        hook_segment_indices: Hook 部分对应的片段索引列表
        selling_point_segment_indices: 卖点部分对应的片段索引列表
        cta_segment_indices: CTA 部分对应的片段索引列表
    
    Returns:
        更新了时间戳和节奏特征的 StructureResult
    """
    def get_time_range_from_indices(indices: List[int], segments: List[Dict]) -> tuple:
        """从片段索引列表中获取对应的时间范围"""
        if not indices or not segments:
            return 0.0, 0.0
        
        # 过滤掉无效索引
        valid_indices = [i for i in indices if 0 <= i < len(segments)]
        if not valid_indices:
            return 0.0, 0.0
        
        # 取最小索引的开始时间，最大索引的结束时间
        min_idx = min(valid_indices)
        max_idx = max(valid_indices)
        start_time = segments[min_idx]["start"]
        end_time = segments[max_idx]["end"]
        
        return start_time, end_time
    
    # 通过索引直接获取时间戳
    structure.hook.start_time, structure.hook.end_time = get_time_range_from_indices(
        hook_segment_indices, transcript_segments
    )
    structure.selling_point.start_time, structure.selling_point.end_time = get_time_range_from_indices(
        selling_point_segment_indices, transcript_segments
    )
    structure.cta.start_time, structure.cta.end_time = get_time_range_from_indices(
        cta_segment_indices, transcript_segments
    )
    
    # 计算总时长和各段占比（爆款节奏特征）
    if transcript_segments:
        total_duration = transcript_segments[-1]["end"]
        structure.total_duration = total_duration
        
        hook_duration = structure.hook.end_time - structure.hook.start_time
        selling_point_duration = structure.selling_point.end_time - structure.selling_point.start_time
        cta_duration = structure.cta.end_time - structure.cta.start_time
        
        if total_duration > 0:
            structure.hook_duration_ratio = round(hook_duration / total_duration, 2)
            structure.selling_point_duration_ratio = round(selling_point_duration / total_duration, 2)
            structure.cta_duration_ratio = round(cta_duration / total_duration, 2)
    
    return structure


# ============================================================
# 工具函数
# ============================================================

def structure_to_dict(result: StructureResult) -> dict:
    """将 StructureResult 转换为字典格式（爆款视频DNA）"""
    return {
        "total_duration": result.total_duration,
        "hook_duration_ratio": result.hook_duration_ratio,
        "selling_point_duration_ratio": result.selling_point_duration_ratio,
        "cta_duration_ratio": result.cta_duration_ratio,
        "hook": {
            "section": result.hook.section,
            "text": result.hook.text,
            "style": result.hook.style,
            "description": result.hook.description,
            "start_time": result.hook.start_time,
            "end_time": result.hook.end_time
        },
        "selling_point": {
            "section": result.selling_point.section,
            "text": result.selling_point.text,
            "style": result.selling_point.style,
            "description": result.selling_point.description,
            "start_time": result.selling_point.start_time,
            "end_time": result.selling_point.end_time
        },
        "cta": {
            "section": result.cta.section,
            "text": result.cta.text,
            "style": result.cta.style,
            "description": result.cta.description,
            "start_time": result.cta.start_time,
            "end_time": result.cta.end_time
        },
        "raw_response": result.raw_response
    }


def save_structure(result: StructureResult, output_path: str):
    """保存结构识别结果到 JSON 文件"""
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(structure_to_dict(result), f, ensure_ascii=False, indent=2)
    print(f"结构识别结果已保存到: {output_path}")


# ============================================================
# 测试代码
# ============================================================

def analyze_structure_batch(
    input_dir: str,
    output_dir: str,
    api_key: str = DOUBAO_DEFAULT_API_KEY,
    model: str = DOUBAO_DEFAULT_MODEL
) -> dict:
    """
    批量处理目录中所有 audio_processor 输出的 transcript JSON 文件
    和 audio_processor 的批量输出完美对接
    
    Args:
        input_dir: 输入目录（存放audio_processor批量输出的transcript JSON）
        output_dir: 输出目录（存放批量生成的structure JSON）
        api_key: 豆包 API Key
        model: 模型名称
    
    Returns:
        批量处理汇总报告
    """
    import glob
    
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 查找所有 transcript JSON 文件
    transcript_files = glob.glob(os.path.join(input_dir, "*_transcript.json"))
    if not transcript_files:
        transcript_files = glob.glob(os.path.join(input_dir, "*.json"))
    
    if not transcript_files:
        print(f"在目录 {input_dir} 中未找到JSON文件")
        return {"total": 0, "success": 0, "failed": 0, "results": []}
    
    print(f"找到 {len(transcript_files)} 个待处理的JSON文件")
    
    results = []
    success_count = 0
    failed_count = 0
    
    for idx, transcript_path in enumerate(transcript_files):
        try:
            video_name = os.path.splitext(os.path.basename(transcript_path))[0].replace("_transcript", "")
            output_json = os.path.join(output_dir, f"{video_name}_structure.json")
            
            print(f"\n[{idx+1}/{len(transcript_files)}] 正在处理: {os.path.basename(transcript_path)}")
            
            # 读取audio结果
            with open(transcript_path, "r", encoding="utf-8") as f:
                audio_result = json.load(f)
            
            # 分析结构
            result = analyze_structure_from_audio_result(audio_result, api_key, model)
            
            # 保存
            save_structure(result, output_json)
            
            print(f"✅ 完成: {video_name}")
            results.append({
                "input_file": transcript_path,
                "video_name": video_name,
                "output_file": output_json,
                "status": "success"
            })
            success_count += 1
            
        except Exception as e:
            print(f"❌ 失败: {str(e)}")
            results.append({
                "input_file": transcript_path,
                "status": "failed",
                "error": str(e)
            })
            failed_count += 1
    
    # 生成汇总报告
    summary = {
        "total": len(transcript_files),
        "success": success_count,
        "failed": failed_count,
        "results": results
    }
    
    summary_path = os.path.join(output_dir, "batch_summary_structure.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    print(f"\n{'='*70}")
    print(f"批量处理完成！总计: {summary['total']}, 成功: {success_count}, 失败: {failed_count}")
    print(f"汇总报告已保存到: {summary_path}")
    print(f"{'='*70}")
    
    return summary


if __name__ == "__main__":
    import argparse
    import os
    
    parser = argparse.ArgumentParser(description="爆款视频DNA深度提取工具 - 支持单文件和批量处理")
    parser.add_argument("input", help="单个transcript JSON文件路径 或 包含transcript JSON的目录路径")
    parser.add_argument("--batch", action="store_true",
                        help="启用批量处理模式（input参数为目录路径）")
    parser.add_argument("--output-dir", default="./output_structures",
                        help="批量处理模式下的输出目录（默认 ./output_structures）")
    parser.add_argument("--api-key", default=DOUBAO_DEFAULT_API_KEY,
                        help="豆包 API Key")
    parser.add_argument("--model", default=DOUBAO_DEFAULT_MODEL,
                        help="豆包模型名称")
    parser.add_argument("--output", default="structure.json",
                        help="单文件模式下的输出JSON文件路径")
    
    args = parser.parse_args()
    
    # 获取 API Key
    api_key = args.api_key or os.environ.get("DOUBAO_API_KEY")
    if not api_key:
        raise ValueError("请提供豆包 API Key，通过 --api-key 参数或 DOUBAO_API_KEY 环境变量")
    
    if args.batch:
        # 批量处理模式
        print(f"启用批量处理模式，输入目录: {args.input}")
        analyze_structure_batch(
            input_dir=args.input,
            output_dir=args.output_dir,
            api_key=api_key,
            model=args.model
        )
    else:
        # 单文件模式
        print(f"单文件处理模式，输入路径: {args.input}")
        
        # 读取输入 - 自动识别类型
        if os.path.exists(args.input):
            print(f"检测到输入是JSON文件，自动识别为audio_processor输出格式")
            with open(args.input, "r", encoding="utf-8") as f:
                audio_result = json.load(f)
            # 直接调用新接口，100%对齐audio_processor输出
            result = analyze_structure_from_audio_result(audio_result, api_key, args.model)
        else:
            print(f"检测到输入是纯文本，使用兼容模式")
            transcript = args.input
            result = analyze_structure(transcript, api_key, args.model)
        
        # 打印结果
        print("\n" + "=" * 70)
        print("🎬 爆款视频DNA 深度分析结果:")
        print("=" * 70)
        print(f"\n总时长: {result.total_duration:.1f}秒")
        print(f"节奏占比: Hook {int(result.hook_duration_ratio*100)}% | 卖点 {int(result.selling_point_duration_ratio*100)}% | CTA {int(result.cta_duration_ratio*100)}%")
        print(f"\n【Hook - {result.hook.style}】({result.hook.start_time:.1f}s - {result.hook.end_time:.1f}s)")
        print(f"策略说明: {result.hook.description}")
        print(f"文案: {result.hook.text}")
        print(f"\n【卖点 - {result.selling_point.style}】({result.selling_point.start_time:.1f}s - {result.selling_point.end_time:.1f}s)")
        print(f"策略说明: {result.selling_point.description}")
        print(f"文案: {result.selling_point.text}")
        print(f"\n【CTA - {result.cta.style}】({result.cta.start_time:.1f}s - {result.cta.end_time:.1f}s)")
        print(f"策略说明: {result.cta.description}")
        print(f"文案: {result.cta.text}")
        
        # 保存结果
        save_structure(result, args.output)
