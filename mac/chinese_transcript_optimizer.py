"""
中文语音识别准确率增强模块
专门针对电商带货视频场景优化，解决常见Whisper中文识别错别字
"""

import json
from typing import List, Dict, Any
from api_config import DEFAULT_API_URL, DOUBAO_DEFAULT_API_KEY
import httpx

# 电商场景高频识别错误修正词典
ECOMMERCE_CORRECTION_DICT = {
    "习生党": "学生党",
    "习生": "学生",
    "打工人": "打工人",
    "高大上": "高大上",
    "性价比": "性价比",
    "薅羊毛": "薅羊毛",
    "专柜价": "专柜价",
    "代购价": "代购价",
    "大品牌": "大品牌",
    "大牌": "大牌",
    "直播间": "直播间",
    "小黄车": "小黄车",
    "限时抢购": "限时抢购",
    "库存有限": "库存有限",
    "手慢无": "手慢无",
    "学生": "学生",
    "上班族": "上班族",
    "打工人": "打工人",
    "通勤": "通勤",
    "穿搭": "穿搭",
    "种草": "种草",
    "爆款": "爆款",
    "好物": "好物",
    "安利": "安利",
    "分享": "分享",
    "推荐": "推荐",
    "链接": "链接",
    "下单": "下单",
    "购买": "购买",
    "优惠": "优惠",
    "福利": "福利",
    "品质": "品质",
    "正品": "正品",
    "包邮": "包邮",
    "退货": "退货",
    "售后": "售后",
    "品牌": "品牌",
    "专柜": "专柜",
    "正品": "正品",
    "折扣": "折扣",
    "秒杀": "秒杀",
    "限量": "限量",
    "新款": "新款",
    "热卖": "热卖",
    "热销": "热销",
    "网红": "网红",
    "达人": "达人",
    "实测": "实测",
    "亲测": "亲测",
    "试穿": "试穿",
    "试用": "试用",
    "上身": "上身",
    "效果": "效果",
    "质量": "质量",
    "舒适": "舒适",
    "好看": "好看",
    "漂亮": "漂亮",
    "百搭": "百搭",
    "时尚": "时尚",
    "流行": "流行",
    "潮流": "潮流",
    "高级": "高级",
    "奢华": "奢华",
    "简约": "简约",
    "大气": "大气",
    "精致": "精致",
    "细节": "细节",
    "做工": "做工",
    "面料": "面料",
    "材质": "材质",
    "皮革": "皮革",
    "真皮": "真皮",
    "牛皮": "牛皮",
    "羊皮": "羊皮",
    "帆布": "帆布",
    "运动鞋": "运动鞋",
    "休闲鞋": "休闲鞋",
    "高跟鞋": "高跟鞋",
    "靴子": "靴子",
    "包包": "包包",
    "背包": "背包",
    "手提包": "手提包",
    "单肩包": "单肩包",
    "斜挎包": "斜挎包",
    "钱包": "钱包",
    "腰带": "腰带",
    "皮带": "皮带",
    "帽子": "帽子",
    "围巾": "围巾",
    "眼镜": "眼镜",
    "墨镜": "墨镜",
    "首饰": "首饰",
    "项链": "项链",
    "耳环": "耳环",
    "戒指": "戒指",
    "手链": "手链",
}


def dictionary_correction(text: str) -> str:
    """
    第一阶段：基于电商场景词典的快速修正
    """
    corrected_text = text
    for wrong, right in ECOMMERCE_CORRECTION_DICT.items():
        corrected_text = corrected_text.replace(wrong, right)
    return corrected_text


def correct_segments_with_dict(segments: List[Dict]) -> List[Dict]:
    """
    对所有字幕分段进行词典修正
    """
    corrected_segments = []
    for seg in segments:
        corrected_seg = dict(seg)
        original_text = seg.get("text", "")
        corrected_text = dictionary_correction(original_text)
        corrected_seg["text"] = corrected_text
        corrected_seg["original_text"] = original_text
        corrected_seg["has_correction"] = (original_text != corrected_text)
        corrected_segments.append(corrected_seg)
    return corrected_segments


def call_llm_for_smart_correction(
    full_text: str,
    segments: List[Dict],
    api_key: str = "",
    model: str = "",
    api_url: str = DEFAULT_API_URL
) -> Dict[str, Any]:
    """
    第二阶段：使用LLM智能深度纠错，专门针对电商带货视频场景（支持任意 OpenAI 兼容 API）
    """
    import httpx
    
    if not api_key:
        api_key = DOUBAO_DEFAULT_API_KEY
    if not model:
        model = DOUBAO_DEFAULT_MODEL
    
    prompt = f"""你是一位专业的电商带货视频语音转写纠错专家。
以下是Whisper语音识别的原始结果，有不少中文识别错误（比如"学生党"经常被识别成"习生党"这类同音字错误）。

原始识别全文:
{full_text}

原始分段字幕:
{json.dumps([{"text": s.get("text",""), "start": s.get("start",0), "end": s.get("end",0)} for s in segments], ensure_ascii=False, indent=2)}

请以严格JSON格式输出纠错后的内容：
```json
{{
  "corrected_full_text": "纠错后的完整全文",
  "corrected_segments": [
    {{
      "start": 0.0,
      "end": 5.2,
      "text": "完全纠正后的准确字幕文本"
    }}
  ],
  "correction_summary": {{
    "total_corrections": 10,
    "examples": ["习生党 → 学生党", ...]
  }}
}}
```

注意事项：
1. 专门针对电商带货场景词汇进行纠错
2. 保持原有时间戳完全不变，只修正文字内容
3. 不要添加任何额外内容，只修正明显的识别错误
4. 输出必须是完整合法JSON
"""
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1,
        "max_tokens": 4000
    }
    
    try:
        with httpx.Client(timeout=300.0) as client:
            response = client.post(api_url, headers=headers, json=payload)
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
            
            return json.loads(content)
    except Exception as e:
        print(f"LLM智能纠错失败: {str(e)}，返回原始内容")
        return {
            "corrected_full_text": full_text,
            "corrected_segments": segments,
            "correction_summary": {"total_corrections": 0, "examples": []}
        }


def optimize_transcript_result(
    original_transcript_result: Dict[str, Any],
    enable_llm_correction: bool = True,
    api_key: str = "",
    model: str = "",
    api_url: str = ""
) -> Dict[str, Any]:
    """
    主入口函数：双层优化策略
    1. 第一层：电商场景高频词典快速修正
    2. 第二层：LLM智能深度纠错
    """
    print("="*60)
    print("🔍 开始中文语音识别准确率增强优化")
    print("="*60)
    
    full_text = original_transcript_result.get("full_text", "")
    segments = original_transcript_result.get("segments", [])
    
    # 阶段1: 词典修正
    print("\n[阶段1] 电商场景高频词典快速修正...")
    corrected_seg_dict = correct_segments_with_dict(segments)
    dict_corrected_count = sum(1 for s in corrected_seg_dict if s.get("has_correction", False))
    dict_full_text = dictionary_correction(full_text)
    print(f"  ✅ 词典快速修正完成，修正了 {dict_corrected_count} 处")
    
    # 阶段2: LLM智能纠错
    final_result = dict(original_transcript_result)
    if enable_llm_correction:
        print("\n[阶段2] LLM智能深度纠错...")
        llm_result = call_llm_for_smart_correction(dict_full_text, corrected_seg_dict, api_key=api_key, model=model, api_url=api_url)
        
        final_result["full_text"] = llm_result.get("corrected_full_text", dict_full_text)
        final_result["segments"] = llm_result.get("corrected_segments", corrected_seg_dict)
        
        total_corrections = llm_result.get("correction_summary", {}).get("total_corrections", 0)
        examples = llm_result.get("correction_summary", {}).get("examples", [])
        print(f"  ✅ LLM智能深度纠错完成，共修正 {total_corrections} 处")
        if examples:
            print(f"     示例修正: {examples[:5]}")
    else:
        final_result["full_text"] = dict_full_text
        final_result["segments"] = [
            {k:v for k,v in s.items() if k not in ["original_text", "has_correction"]}
            for s in corrected_seg_dict
        ]
    
    print("\n" + "="*60)
    print("🎉 中文语音识别准确率增强优化完成！")
    print("="*60)
    
    return final_result
