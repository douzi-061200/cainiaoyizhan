"""
多版本生成功能 - 高点击版/高转化版差异化版本生成
功能：
1. 基于相同样例DNA生成差异化版本的分镜脚本
2. 高点击版：强化悬念hook、前置吸引点、加快节奏
3. 高转化版：前置商品信息、强化CTA、增加信任背书
"""

import json
import httpx
from typing import Dict, Any, List, Optional
from api_config import DEFAULT_API_URL, DOUBAO_DEFAULT_API_KEY, DOUBAO_DEFAULT_MODEL


# 敏感词列表 - 用于合规性过滤
SENSITIVE_WORDS = [
    "最", "第一", "唯一", "绝对", "100%", "永久", "根治", "治愈",
    "国家级", "最高级", "最佳", "极品", "终极", "史上",
    "免费", "零风险", "无副作用", "无效退款",
    "政治敏感词", "暴力", "色情", "赌博", "毒品"
]

# 电商广告禁用词（广告法规定）
ADVERTISING_BANNED_WORDS = [
    "国家级", "最高级", "最佳", "第一品牌", "唯一", "顶级",
    "极品", "终极", "绝无仅有", "万里挑一", "完美", "绝对",
    "100%", "零风险", "无效退款", "根治", "治愈", "永不复发"
]


def filter_sensitive_content(text: str) -> Dict[str, Any]:
    """
    合规性过滤 - 敏感词检测与替换
    返回过滤后的文本和检测到的敏感词列表
    """
    if not text:
        return {"filtered_text": "", "detected_words": [], "is_clean": True}
    
    detected_words = []
    filtered_text = text
    
    # 检测广告法禁用词
    for word in ADVERTISING_BANNED_WORDS:
        if word in filtered_text:
            detected_words.append({
                "word": word,
                "type": "广告法禁用词",
                "severity": "high"
            })
            # 替换为合规表述
            replacements = {
                "最": "很",
                "第一": "领先",
                "唯一": "独特",
                "绝对": "非常",
                "100%": "极高",
                "最佳": "优秀",
                "完美": "出色",
                "顶级": "高端",
                "极品": "精品",
                "终极": "最终",
                "绝对": "相当"
            }
            if word in replacements:
                filtered_text = filtered_text.replace(word, replacements[word])
            else:
                filtered_text = filtered_text.replace(word, "[已过滤]")
    
    # 检测其他敏感词
    for word in SENSITIVE_WORDS:
        if word in filtered_text and word not in [w["word"] for w in detected_words]:
            if word not in ADVERTISING_BANNED_WORDS:
                detected_words.append({
                    "word": word,
                    "type": "一般敏感词",
                    "severity": "low"
                })
    
    is_clean = len(detected_words) == 0
    
    return {
        "filtered_text": filtered_text,
        "detected_words": detected_words,
        "is_clean": is_clean
    }


def apply_compliance_filter_to_script(script: Dict[str, Any]) -> Dict[str, Any]:
    """
    对整个分镜脚本应用合规性过滤
    """
    compliance_report = {
        "total_filtered": 0,
        "filtered_fields": [],
        "is_compliant": True
    }
    
    # 过滤视频标题
    if script.get("video_title"):
        result = filter_sensitive_content(script["video_title"])
        if not result["is_clean"]:
            script["video_title"] = result["filtered_text"]
            compliance_report["filtered_fields"].append({
                "field": "video_title",
                "detected_words": result["detected_words"]
            })
            compliance_report["total_filtered"] += len(result["detected_words"])
    
    # 过滤每个镜头的内容
    for shot in script.get("shot_scripts", []):
        for field in ["scene_content", "voiceover_text", "on_screen_text"]:
            if shot.get(field):
                result = filter_sensitive_content(shot[field])
                if not result["is_clean"]:
                    shot[field] = result["filtered_text"]
                    compliance_report["filtered_fields"].append({
                        "field": f"shot_{shot.get('shot_number', '?')}_{field}",
                        "detected_words": result["detected_words"]
                    })
                    compliance_report["total_filtered"] += len(result["detected_words"])
    
    # 过滤拍摄备注
    if script.get("shooting_notes"):
        result = filter_sensitive_content(script["shooting_notes"])
        if not result["is_clean"]:
            script["shooting_notes"] = result["filtered_text"]
            compliance_report["filtered_fields"].append({
                "field": "shooting_notes",
                "detected_words": result["detected_words"]
            })
            compliance_report["total_filtered"] += len(result["detected_words"])
    
    compliance_report["is_compliant"] = compliance_report["total_filtered"] == 0
    script["compliance_report"] = compliance_report
    
    return script


def build_click_optimized_prompt(full_dna: Dict, product_info: Dict) -> str:
    """
    构建高点击版优化提示词
    策略：强化悬念hook、前置吸引点、加快节奏、增加好奇心驱动
    """
    base_prompt = f"""你是一个擅长制作高点击率短视频的顶级导演。请基于以下爆款DNA，生成一个以"高点击率"为核心目标的优化版本。

## 高点击版核心策略
1. **Hook强化**：前3秒必须制造强烈悬念或好奇心，hook时长严格控制在2-3秒
2. **节奏加快**：镜头切换频率提升到20-25次/分钟，制造紧张感
3. **信息前置**：把最吸引人的卖点放在前5秒
4. **悬念驱动**：每个镜头都要留下钩子，让观众想继续看下去
5. **字幕密度**：控制在15字/秒以内，确保快速阅读

## 样例DNA节奏骨架（必须保持）
- Hook占比: {int(full_dna.get('hook_duration_ratio', 0.25) * 100)}%
- 卖点占比: {int(full_dna.get('selling_point_duration_ratio', 0.5) * 100)}%
- CTA占比: {int(full_dna.get('cta_duration_ratio', 0.25) * 100)}%

## 产品信息
- 产品名称: {product_info.get('name', '')}
- 产品卖点: {', '.join(product_info.get('features', []))}

请以JSON格式输出分镜脚本，重点优化Hook部分的悬念设计。
"""
    return base_prompt


def build_conversion_optimized_prompt(full_dna: Dict, product_info: Dict) -> str:
    """
    构建高转化版优化提示词
    策略：前置商品信息、强化CTA、增加信任背书、优化购买路径
    """
    base_prompt = f"""你是一个擅长制作高转化率带货视频的顶级导演。请基于以下爆款DNA，生成一个以"高转化率"为核心目标的优化版本。

## 高转化版核心策略
1. **产品前置**：前5秒必须清晰展示产品是什么、解决什么问题
2. **信任背书**：增加用户评价、数据证明、权威认证等信任元素
3. **CTA强化**：结尾CTA占比提升到30%，制造紧迫感
4. **利益驱动**：明确告诉观众"你能得到什么好处"
5. **行动引导**：每个卖点都要有明确的行动指引

## 样例DNA节奏骨架（必须保持）
- Hook占比: {int(full_dna.get('hook_duration_ratio', 0.25) * 100)}%
- 卖点占比: {int(full_dna.get('selling_point_duration_ratio', 0.5) * 100)}%
- CTA占比: {int(full_dna.get('cta_duration_ratio', 0.25) * 100)}%

## 产品信息
- 产品名称: {product_info.get('name', '')}
- 产品卖点: {', '.join(product_info.get('features', []))}

请以JSON格式输出分镜脚本，重点优化转化路径和信任建设。
"""
    return base_prompt


def call_llm_for_version(prompt: str, api_key: str, model: str, api_url: str) -> Dict[str, Any]:
    """调用LLM生成指定版本的分镜脚本"""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
        "max_tokens": 4000
    }
    
    try:
        with httpx.Client(timeout=120.0) as client:
            response = client.post(api_url, headers=headers, json=payload)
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
            
            script = json.loads(content)
            return script
    except Exception as e:
        print(f"生成失败: {str(e)}")
        return None


def generate_multiple_versions(
    full_dna: Dict[str, Any],
    product_info: Dict[str, Any],
    api_key: str = DOUBAO_DEFAULT_API_KEY,
    model: str = DOUBAO_DEFAULT_MODEL,
    api_url: str = DEFAULT_API_URL
) -> Dict[str, Any]:
    """
    生成多版本分镜脚本对比
    返回：标准版、高点击版、高转化版的对比数据
    """
    versions = {}
    
    # 1. 标准版（使用原有逻辑）
    print("正在生成标准版...")
    from script_generator import call_doubao_generate_script, build_smart_adaptation_prompt
    
    standard_prompt = build_smart_adaptation_prompt(
        full_dna=full_dna,
        user_product_name=product_info.get("name", ""),
        user_product_features=product_info.get("features", [])
    )
    standard_script = call_doubao_generate_script(standard_prompt, api_key, model, api_url)
    if standard_script:
        standard_script = apply_compliance_filter_to_script(standard_script)
        versions["standard"] = standard_script
    
    # 2. 高点击版
    print("正在生成高点击版...")
    click_prompt = build_click_optimized_prompt(full_dna, product_info)
    click_script = call_llm_for_version(click_prompt, api_key, model, api_url)
    if click_script:
        click_script = apply_compliance_filter_to_script(click_script)
        versions["click_optimized"] = click_script
    
    # 3. 高转化版
    print("正在生成高转化版...")
    conversion_prompt = build_conversion_optimized_prompt(full_dna, product_info)
    conversion_script = call_llm_for_version(conversion_prompt, api_key, model, api_url)
    if conversion_script:
        conversion_script = apply_compliance_filter_to_script(conversion_script)
        versions["conversion_optimized"] = conversion_script
    
    # 生成对比报告
    comparison_report = generate_comparison_report(versions)
    
    return {
        "versions": versions,
        "comparison_report": comparison_report
    }


def generate_comparison_report(versions: Dict[str, Any]) -> Dict[str, Any]:
    """
    生成多版本对比报告
    """
    report = {
        "version_count": len(versions),
        "versions": {}
    }
    
    for version_name, script in versions.items():
        shots = script.get("shot_scripts", [])
        total_duration_text = script.get("total_duration", "30秒")
        
        # 提取时长数值
        import re
        duration_match = re.search(r'(\d+)', total_duration_text)
        total_duration = int(duration_match.group(1)) if duration_match else 30
        
        # 计算关键指标
        hook_duration = 0
        for shot in shots:
            if shot.get("shot_number", 0) <= 2:
                shot_dur_text = shot.get("duration", "0秒")
                dur_match = re.search(r'(\d+)', shot_dur_text)
                hook_duration += int(dur_match.group(1)) if dur_match else 0
                break
        
        # 字幕密度计算
        total_chars = sum(len(shot.get("on_screen_text", "")) for shot in shots)
        subtitle_density = total_chars / max(total_duration, 1)
        
        report["versions"][version_name] = {
            "title": script.get("video_title", ""),
            "total_duration": total_duration,
            "shot_count": len(shots),
            "hook_duration": hook_duration,
            "subtitle_density": round(subtitle_density, 1),
            "style": script.get("overall_style", ""),
            "compliance_issues": script.get("compliance_report", {}).get("total_filtered", 0)
        }
    
    return report
