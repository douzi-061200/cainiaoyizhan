"""
爆款分镜脚本生成器 - 智能风格适配增强版
功能：
1. 把完整爆款视频DNA + 用户新素材要求 + 自定义prompt 打包发给LLM
2. 智能风格适配：保持爆款骨架不变，根据用户素材自动选择最适合的外层风格皮肤
3. 生成专业级可直接用于拍摄/AI生成的电商视频分镜脚本
4. 素材缺口识别：分析分镜脚本需要的素材类型与用户实际素材的差距
5. 素材缺口补全：为识别出的缺口提供多种补全方案建议
"""

import os
import json
import httpx
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
from api_config import DEFAULT_API_URL, DOUBAO_DEFAULT_API_KEY, DOUBAO_DEFAULT_MODEL
from content_safety import run_full_safety_check


# ==================== 素材缺口分析 ====================

MATERIAL_GAP_TYPES = {
    "hook": "开头吸引镜头",
    "product_closeup": "商品特写镜头", 
    "usage_demo": "使用过程镜头",
    "comparison": "对比镜头",
    "cta": "结尾CTA镜头",
    "product_display": "产品展示镜头",
    "before_after": "效果对比镜头",
    "unboxing": "开箱展示镜头"
}

FILL_STRATEGIES = {
    "restructure": "结构重排：调整段落结构，降低对缺失镜头的依赖",
    "text_supplement": "文案/字幕补全：用文字信息代替部分画面表达",
    "packaging": "包装补全：使用标题条、卖点卡片、贴纸、转场等方式补足表达",
    "aigc_generation": "AIGC生成补全：生成封面图、背景图、补充画面、配音等内容",
    "reuse_existing": "现有素材重组复用：通过裁切、重复利用、局部放大、镜头重排等方式补足结果"
}


def analyze_shot_material_needs(shot_script: Dict[str, Any]) -> Dict[str, Any]:
    """分析单个镜头的素材需求"""
    scene_content = shot_script.get("scene_content", "").lower()
    shot_type = shot_script.get("shot_type", "")
    voiceover = shot_script.get("voiceover_text", "").lower()
    on_screen = shot_script.get("on_screen_text", "").lower()
    
    needs = []
    
    # 检测开头吸引镜头需求
    shot_num = shot_script.get("shot_number", 0)
    if shot_num == 1 or shot_num <= 2:
        needs.append("hook")
    
    # 检测商品特写镜头需求
    if "特写" in shot_type or "大特写" in shot_type or "closeup" in shot_type.lower():
        needs.append("product_closeup")
    if any(kw in scene_content for kw in ["特写", "展示产品", "产品细节", "近看"]):
        needs.append("product_closeup")
    
    # 检测使用过程镜头需求
    if any(kw in scene_content for kw in ["使用", "操作", "演示", "how", "使用过程", "实际操作"]):
        needs.append("usage_demo")
    if any(kw in voiceover for kw in ["使用", "操作", "演示", "怎么用", "使用方法"]):
        needs.append("usage_demo")
    
    # 检测对比镜头需求
    if any(kw in scene_content for kw in ["对比", "比较", "之前", "之后", "before", "after"]):
        needs.append("comparison")
        needs.append("before_after")
    if any(kw in on_screen for kw in ["对比", "比较", "vs"]):
        needs.append("comparison")
    
    # 检测CTA镜头需求
    if any(kw in voiceover for kw in ["购买", "下单", "点击", "链接", "限时", "优惠", "赶紧", "快"]):
        needs.append("cta")
    if any(kw in on_screen for kw in ["购买", "下单", "点击", "限时", "优惠"]):
        needs.append("cta")
    
    # 检测产品展示镜头需求
    if any(kw in scene_content for kw in ["展示", "产品", "外观", "设计"]):
        needs.append("product_display")
    
    # 检测开箱展示需求
    if any(kw in scene_content for kw in ["开箱", "打开", "包装"]):
        needs.append("unboxing")
    
    return list(set(needs))


def identify_material_gaps(
    script: Dict[str, Any], 
    user_video_materials: List[str] = None,
    user_image_materials: List[str] = None
) -> Dict[str, Any]:
    """
    任务5：素材缺口识别
    分析分镜脚本需要的素材类型与用户实际素材的差距
    """
    shots = script.get("shot_scripts", [])
    video_materials = user_video_materials or []
    image_materials = user_image_materials or []
    
    # 统计所有镜头需要的素材类型
    all_needs = []
    shot_needs_map = {}
    for shot in shots:
        needs = analyze_shot_material_needs(shot)
        all_needs.extend(needs)
        shot_needs_map[shot.get("shot_number", 0)] = {
            "shot_type": shot.get("shot_type", ""),
            "scene_content": shot.get("scene_content", "")[:50],
            "needs": needs
        }
    
    # 统计每种需求类型的数量
    need_counts = {}
    for need in all_needs:
        need_counts[need] = need_counts.get(need, 0) + 1
    
    # 计算用户素材充足度
    total_video = len(video_materials)
    total_image = len(image_materials)
    total_materials = total_video + total_image
    
    # 缺口分析结果
    gaps = []
    has_gap = False
    
    for gap_type, gap_name in MATERIAL_GAP_TYPES.items():
        count = need_counts.get(gap_type, 0)
        if count > 0:
            # 检查是否有对应素材
            has_material = False
            
            # 视频素材检查
            if gap_type in ["usage_demo", "hook", "cta", "product_display", "comparison", "before_after"]:
                if total_video >= count or total_video >= 1:
                    has_material = True
            
            # 图片素材检查
            if gap_type in ["product_closeup", "product_display", "unboxing"]:
                if total_image >= count or total_image >= 1:
                    has_material = True
            
            # 如果都没有，标记为缺口
            if not has_material:
                gaps.append({
                    "gap_type": gap_type,
                    "gap_name": gap_name,
                    "required_count": count,
                    "available_materials": total_materials,
                    "affected_shots": [
                        {"shot_number": num, **info} 
                        for num, info in shot_needs_map.items() 
                        if gap_type in info["needs"]
                    ],
                    "severity": "high" if count >= 2 else "medium"
                })
                has_gap = True
    
    # 总体评估
    total_shots = len(shots)
    gap_score = len(gaps) / max(len(MATERIAL_GAP_TYPES), 1)
    
    if gap_score == 0:
        sufficiency = "充足"
    elif gap_score < 0.3:
        sufficiency = "基本充足"
    elif gap_score < 0.6:
        sufficiency = "部分不足"
    else:
        sufficiency = "严重不足"
    
    return {
        "has_gap": has_gap,
        "sufficiency": sufficiency,
        "gap_score": round(gap_score, 2),
        "total_shots": total_shots,
        "total_video_materials": total_video,
        "total_image_materials": total_image,
        "need_statistics": need_counts,
        "gaps": gaps,
        "shot_needs_map": shot_needs_map
    }


def generate_fill_suggestions(gap_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    任务6：素材缺口补全（仅保留文案/字幕补全）
    只生成文案/字幕补全方案，系统自动执行
    """
    gaps = gap_analysis.get("gaps", [])
    suggestions = []
    
    for gap in gaps:
        gap_type = gap["gap_type"]
        gap_name = gap["gap_name"]
        severity = gap["severity"]
        
        # 只保留文案/字幕补全这一种方式
        gap_suggestions = [{
            "strategy": "text_supplement",
            "strategy_name": "文案/字幕补全",
            "description": f"可用详细的文字描述和醒目字幕代替{gap_name}的画面表达",
            "priority": "high"
        }]
        
        suggestions.append({
            "gap_type": gap_type,
            "gap_name": gap_name,
            "severity": severity,
            "suggestions": gap_suggestions,
            "auto_executed": True
        })
    
    return suggestions


def auto_execute_text_supplement(script: Dict[str, Any]) -> Dict[str, Any]:
    """
    自动执行文案/字幕补全
    识别缺口并自动为对应镜头添加醒目屏幕文字
    返回执行过程日志，在界面中完整展示
    """
    shot_scripts = script.get("shot_scripts", [])
    execution_logs = []
    
    execution_logs.append("=" * 70)
    execution_logs.append("[系统自动执行] 开始素材缺口文案/字幕补全...")
    execution_logs.append("=" * 70)
    
    supplement_count = 0
    
    gap_mapping = {
        "hook": "🔥 马上抓住眼球！",
        "product_closeup": "✨ 产品特写！核心细节尽收眼底",
        "usage_demo": "🎬 使用演示！一看就懂",
        "comparison": "📊 效果对比！直观感受差异",
        "cta": "🛒 马上行动！限时优惠进行中"
    }
    
    for i, shot in enumerate(shot_scripts):
        shot_number = shot.get("shot_number", i + 1)
        current_text = shot.get("on_screen_text", "").strip()
        scene_content = shot.get("scene_content", "")
        
        is_missing_closeup = "特写" in scene_content or ("细节" in scene_content and len(current_text) < 8)
        is_missing_hook = (i == 0 or shot_number == 1) and len(current_text) < 8
        is_missing_demo = ("演示" in scene_content or "使用" in scene_content) and len(current_text) < 10
        is_missing_cta = (i >= len(shot_scripts) - 2) and ("下单" in scene_content or "购买" in scene_content) and len(current_text) < 8
        
        if is_missing_closeup or is_missing_hook or is_missing_demo or is_missing_cta:
            if not current_text:
                if is_missing_hook:
                    new_text = "🔥 别划走！这款产品绝了！"
                elif is_missing_closeup:
                    new_text = "✨ 超强细节质感拉满"
                elif is_missing_demo:
                    new_text = "🎬 超简单上手，一看就会"
                elif is_missing_cta:
                    new_text = "🛒 限时优惠，马上抢！"
                else:
                    new_text = "💡 核心卖点"
            else:
                new_text = current_text + "  ✨ 卖点突出"
            
            shot["on_screen_text"] = new_text
            shot["supplement_executed"] = True
            shot["supplement_type"] = "文案/字幕补全"
            supplement_count += 1
            
            execution_logs.append(f"  ✅ 镜头{shot_number}: 自动补全屏幕文字 → 「{new_text}」")
    
    execution_logs.append("-" * 70)
    execution_logs.append(f"[完成] 共自动执行 {supplement_count} 个镜头的文案/字幕补全！")
    execution_logs.append("=" * 70)
    
    script["supplement_execution_logs"] = execution_logs
    script["supplement_executed_count"] = supplement_count
    
    return script


def integrate_gap_analysis_to_script(
    script: Dict[str, Any],
    user_video_materials: List[str] = None,
    user_image_materials: List[str] = None
) -> Dict[str, Any]:
    """将缺口分析结果集成到分镜脚本中 - 自动执行文案/字幕补全"""
    # 执行缺口识别
    gap_analysis = identify_material_gaps(script, user_video_materials, user_image_materials)
    
    # 生成补全建议
    fill_suggestions = generate_fill_suggestions(gap_analysis)
    
    # 自动执行文案/字幕补全
    script = auto_execute_text_supplement(script)
    
    # 将分析结果添加到脚本
    script["material_gap_analysis"] = gap_analysis
    script["fill_suggestions"] = fill_suggestions
    
    return script


@dataclass
class ShotScriptItem:
    """单条分镜脚本项"""
    shot_number: int
    duration: str
    shot_type: str
    camera_movement: str
    scene_content: str
    voiceover_text: str
    on_screen_text: str
    music_atmosphere: str


@dataclass
class GeneratedScript:
    """完整生成的分镜脚本"""
    video_title: str
    total_duration: str
    overall_style: str
    cover_concept: str
    style_adaptation_note: str
    shot_scripts: List[ShotScriptItem]
    shooting_notes: str


def build_smart_adaptation_prompt(
    full_dna: Dict[str, Any],
    all_products: List[Dict[str, Any]] = None,
    user_product_name: str = "",
    user_product_features: List[str] = None,
    user_target_style: str = "",
    user_custom_prompt: str = "",
    user_material_description: str = "",
    user_brand_guide: str = "",
    user_reference_links: List[str] = None,
    user_image_material_paths: List[str] = None,
    user_video_material_paths: List[str] = None,
    material_position_recommendations: List[Dict[str, Any]] = None
) -> str:
    """
    构建智能风格适配提示词
    核心逻辑：保持爆款骨架100%不变，外层风格完全根据用户素材和目标风格智能适配
    优先使用用户上传的真实素材，而不是凭空想象画面
    """
    
    # 先把样例DNA的「不可变爆款骨架」和「可灵活调整的风格皮肤」明确分开
    skeleton_info = f"""
## 🧱 【不可变爆款骨架 - 必须100%严格遵守，绝对不能改】
这些是从样例爆款视频里提取出来的经过验证的黄金爆款结构，必须严格保持：

1. 总时长节奏分配：
   - Hook钩子部分占比: {int(full_dna.get('hook_duration_ratio', 0.25) * 100)}%
   - 卖点展示部分占比: {int(full_dna.get('selling_point_duration_ratio', 0.5) * 100)}%
   - CTA行动号召部分占比: {int(full_dna.get('cta_duration_ratio', 0.25) * 100)}%

2. 镜头数量和镜头类型序列：
"""
    
    # 添加镜头骨架信息
    for idx, shot in enumerate(full_dna.get('shots', [])):
        skeleton_info += f"  镜头{idx+1}: 镜头类型必须是「{shot.get('shot_type', '中景')}」，情绪作用必须是「{shot.get('emotion_impact', '展示效果')}」\n"
    
    skeleton_info += f"""
3. 情绪节奏曲线：吸引注意力 → 建立信任 → 展示效果 → 促单转化
"""
    
    # 添加细粒度双向关联关系（多对多映射）
    relation_info = "\n## 🔗 【样例爆款细粒度台词-镜头关联关系 - 必须100%还原映射模式】\n"
    relation_info += "这是从样例爆款视频里提取出来的真实多对多关联细节，你生成新脚本时必须完全复刻这种映射模式：\n\n"
    
    # 先展示字幕关联镜头
    relation_info += "【字幕关联镜头】：\n"
    for sub in full_dna.get('subtitles', []):
        sub_text = sub.get('text', '')
        related_shots = [s+1 for s in sub.get('related_shot_ids', [])]
        if len(related_shots) > 1:
            relation_info += f"  台词「{sub_text}」 → 跨多个镜头: 镜头{', 镜头'.join(map(str, related_shots))}\n"
        else:
            relation_info += f"  台词「{sub_text}」 → 对应镜头{related_shots[0] if related_shots else '-'}\n"
    
    relation_info += "\n【镜头关联字幕】：\n"
    for shot in full_dna.get('shots', []):
        shot_id = shot.get('shot_id', 0) + 1
        related_subs = [full_dna.get('subtitles', [])[s].get('text', '') if s < len(full_dna.get('subtitles', [])) else '' for s in shot.get('related_subtitle_ids', [])]
        if len(related_subs) > 1:
            relation_info += f"  镜头{shot_id} → 包含多句台词: {', '.join(related_subs)}\n"
        else:
            relation_info += f"  镜头{shot_id} → 对应台词: {related_subs[0] if related_subs else '-'}\n"
    
    relation_info += "\n⚠️ 重要规则：生成新脚本时必须完全复刻这种映射模式！比如样例里有一句台词跨2个镜头，新脚本里对应的新台词也必须跨2个镜头；样例里一个镜头包含3句台词，新脚本里对应的新镜头也必须包含3句台词。"
    
    skeleton_info += relation_info
    
    # 可灵活调整的风格皮肤部分
    skin_info = f"""
## 🎨 【可灵活调整的风格皮肤 - 根据用户素材自动智能适配】
这些部分完全不需要拘泥于样例视频的原始风格，你要根据用户提供的新产品和目标风格，自动选择最适合的表现方式：

- 样例原始封面风格参考：主色调{full_dna.get('cover_style', {}).get('main_color_tone', '明亮暖色调')}，视觉风格{full_dna.get('cover_style', {}).get('visual_style', '活力带货风')}
- 样例原始整体情绪风格：{full_dna.get('advanced_style', {}).get('overall_mood_style', '活力风')}
- 样例原始镜头切换速度参考：{full_dna.get('advanced_style', {}).get('shot_change_speed', '适中')}
- 样例原始字幕信息密度参考：{full_dna.get('advanced_style', {}).get('subtitle_density', '字幕适中')}

⚠️ 重要智能适配规则：
1. 镜头切换速度完全自由调整：根据目标风格自动选择，比如科技感快消品可以用快速切换，高端轻奢产品可以用舒缓慢节奏切换
2. 字幕信息密度完全自由调整：根据目标风格自动适配，比如干货教程类可以用高密度多信息字幕，高端氛围感产品可以用极简低密度字幕
3. 镜头切换速度和字幕信息密度必须与整体目标风格高度统一，形成协调的视觉节奏
- 以上样例原始风格仅供参考，你完全可以根据用户的新素材和目标风格进行升级优化，选出最适合新产品的风格！
"""
    
    # 多商品展示规则部分
    multi_products_part = ""
    if all_products and len(all_products) > 0:
        multi_products_part += """
## 🛍️ 【多商品展示规则 - 必须严格遵守】
本次视频包含多个商品，生成分镜脚本时必须按照以下规则安排展示：

"""
        for idx, prod in enumerate(all_products):
            multi_products_part += f"- 商品{idx+1}：{prod.get('product_name', '')}，核心卖点：{', '.join(prod.get('product_features', []))}\n"
        
        multi_products_part += "\n⚠️ 重要规则：每个商品都必须分配至少2-3个镜头来完整展示，确保所有商品都有足够的曝光时间，不会漏掉任何一个商品！"
    
    # 新产品信息 + 用户素材完整展示
    product_info = f"""
## 🆕 本次要生成的新产品信息
- 产品名称: {user_product_name if user_product_name else '多商品组合套装'}
- 产品核心卖点: {', '.join(user_product_features) if user_product_features else '无特殊卖点'}
"""
    
    # 用户素材描述
    if user_material_description:
        product_info += f"""
## 📸 用户提供的素材描述
{user_material_description}
"""
    
    # 用户品牌指南
    if user_brand_guide:
        product_info += f"""
## 🏷️ 用户提供的品牌指南
{user_brand_guide}
"""
    
    # 用户参考链接
    if user_reference_links and len(user_reference_links) > 0:
        product_info += f"""
## 🔗 用户提供的参考链接
{', '.join(user_reference_links)}
"""
    
    # 用户上传的图片素材
    if user_image_material_paths and len(user_image_material_paths) > 0:
        product_info += f"""
## 🖼️ 用户上传的图片素材（优先使用！）
以下是用户已经准备好的真实产品图片素材，生成分镜脚本时必须优先使用这些素材，不要凭空想象画面：
{', '.join(user_image_material_paths)}
"""
    
    # 用户上传的视频素材
    if user_video_material_paths and len(user_video_material_paths) > 0:
        product_info += f"""
## 🎥 用户上传的视频素材（优先使用！）
以下是用户已经准备好的真实产品视频素材，生成分镜脚本时必须优先使用这些素材，不要凭空想象画面：
{', '.join(user_video_material_paths)}
"""
    
    # 用户目标风格
    style_part = f"""
## 🎯 用户指定的目标风格
{user_target_style if user_target_style else '用户没有指定特定风格，请你根据产品类型自动判断最适合的电商视频风格'}
"""
    
    # 素材位置强制推荐表
    position_recommendation_part = ""
    if material_position_recommendations and len(material_position_recommendations) > 0:
        position_recommendation_part += """
## 📍 【素材位置强制推荐表 - 必须优先遵守】
以下是视觉大模型智能分析后推荐的素材放置位置，生成分镜脚本时必须优先按照推荐的位置来安排对应的素材，不能乱序放置：

"""
        for rec in material_position_recommendations:
            position_recommendation_part += f"- 素材「{rec.get('material_path', '')}」（类型：{rec.get('material_type', '')}，用途：{rec.get('best_use', '')}）推荐放置位置：{', '.join(rec.get('recommended_positions', []))}\n"
        
        position_recommendation_part += "\n⚠️ 重要规则：高优先级的素材必须优先放在推荐的对应位置，确保素材使用效果最大化！"
    
    # 用户自定义prompt
    custom_part = f"""
## 💡 用户自定义额外要求
{user_custom_prompt if user_custom_prompt else '无额外特殊要求，按照智能适配原则正常生成'}
"""
    
    # 最终完整提示词
    full_prompt = f"""你是一个拥有15年经验的顶级电商短视频导演，专门负责爆款带货视频的分镜脚本创作。
你的核心能力是：**保持经过验证的爆款骨架100%不变，外层风格完全根据用户的新产品和目标风格进行智能适配**，生成一个既保证爆款转化率、又完全适配新产品风格的专业级竖屏电商带货分镜脚本。

{skeleton_info}
{skin_info}
{multi_products_part}
{product_info}
{position_recommendation_part}
{style_part}
{custom_part}

## 输出要求
请以严格JSON格式输出完整分镜脚本，字段定义如下：
```json
{{
  "video_title": "给这个新电商视频起一个爆款标题",
  "total_duration": "预估总时长，比如28秒",
  "overall_style": "最终确定的整体视频风格一句话总结",
  "cover_concept": "新视频的封面创意描述，适配新产品风格",
  "style_adaptation_note": "说明你是如何从样例爆款骨架智能适配到新产品风格的，比如：保持了原有的25%/50%/25%节奏占比，把原始活力风升级为更适合高端美妆的轻奢风",
  "material_usage_plan": "整体素材使用规划说明，明确说明如何优先使用用户上传的真实素材",
  "shot_scripts": [
    {{
      "shot_number": 1,
      "duration": "6秒",
      "shot_type": "近景/中景/远景/大特写",
      "camera_movement": "镜头运动方式，比如固定不动/缓慢推近/快速拉远",
      "scene_content": "详细的画面场景描述，人物动作、产品展示细节",
      "voiceover_text": "这一段的口播台词文案",
      "on_screen_text": "屏幕上叠加的醒目字幕文字",
      "music_atmosphere": "这一段的背景音乐和氛围描述",
      "use_material": "明确指定这个镜头优先使用用户上传的哪个素材文件路径"
    }}
  ],
  "shooting_notes": "给拍摄人员的整体注意事项，灯光、演员状态、后期调色参考"
}}
```

重要规则：
1. 【骨架绝对不能动】严格遵守Hook/卖点/CTA的时长占比，镜头数量和镜头类型序列完全对齐样例骨架
2. 【优先使用用户真实素材】如果用户上传了图片或视频素材，必须100%优先使用这些真实素材，不要凭空想象画面，每个镜头都要明确指定使用哪个素材文件
3. 【风格完全自由】外层的画面表现、口播语气、音乐氛围、封面设计、镜头切换速度、字幕信息密度，完全根据用户新产品和目标风格智能优化，不需要拘泥于样例原始风格
4. 情绪节奏曲线必须完整：吸引注意力 → 建立信任 → 展示效果 → 促单转化
5. 镜头切换速度和字幕信息密度必须与整体目标风格高度协调统一，形成流畅的视觉节奏
6. 口播文案要适配目标风格，比如高端轻奢产品就用沉稳专业的语气，平价快消品就用活力热情的语气
7. 不要输出任何JSON以外的内容，直接输出JSON
"""
    
    return full_prompt


def call_doubao_generate_script(
    prompt: str,
    api_key: str = DOUBAO_DEFAULT_API_KEY,
    model: str = DOUBAO_DEFAULT_MODEL,
    api_url: str = DEFAULT_API_URL
) -> Dict[str, Any]:
    """调用LLM生成分镜脚本（支持任意 OpenAI 兼容 API）"""
    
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
            
            return json.loads(content)
    except Exception as e:
        print(f"生成分镜脚本失败: {str(e)}")
        return {
            "video_title": "爆款电商带货视频",
            "total_duration": "30秒",
            "overall_style": "活力风抖音竖屏带货",
            "cover_concept": "产品大特写+醒目促销文字",
            "style_adaptation_note": "保持了样例爆款骨架，智能适配新产品风格",
            "shot_scripts": [],
            "shooting_notes": "使用明亮暖光，演员表情生动有感染力"
        }


def generate_full_script(
    dna_json_path: str,
    all_products: List[Dict[str, Any]] = None,
    user_product_name: str = "",
    user_product_features: List[str] = None,
    user_target_style: str = "",
    user_custom_prompt: str = "",
    user_material_description: str = "",
    user_brand_guide: str = "",
    user_reference_links: List[str] = None,
    user_image_material_paths: List[str] = None,
    user_video_material_paths: List[str] = None,
    material_position_recommendations: List[Dict[str, Any]] = None,
    output_path: str = "generated_script.json",
    api_key: str = DOUBAO_DEFAULT_API_KEY,
    model: str = DOUBAO_DEFAULT_MODEL,
    api_url: str = DEFAULT_API_URL
) -> Dict[str, Any]:
    """
    完整生成分镜脚本主函数 - 智能风格适配版
    
    Args:
        dna_json_path: dna_fusion输出的完整爆款DNA JSON路径
        user_product_name: 新产品名称
        user_product_features: 新产品核心卖点列表
        user_target_style: 用户指定的目标风格（如高端轻奢风/科技感风/温馨生活化风等）
        user_custom_prompt: 用户自定义额外要求
        user_material_description: 用户提供的素材描述（产品实拍图、视频素材、道具清单等）
        user_brand_guide: 用户提供的品牌指南（品牌色、品牌调性、视觉规范等）
        user_reference_links: 用户提供的参考链接列表（参考视频、参考图片链接等）
        user_image_material_paths: 用户上传的图片素材文件路径列表
        user_video_material_paths: 用户上传的视频素材文件路径列表
        output_path: 生成脚本输出路径
    
    Returns:
        完整生成的分镜脚本文档
    """
    
    print(f"正在加载样例爆款DNA: {dna_json_path}")
    with open(dna_json_path, "r", encoding="utf-8") as f:
        full_dna = json.load(f)
    
    print("正在构建智能风格适配提示词...")
    prompt = build_smart_adaptation_prompt(
        full_dna=full_dna,
        all_products=all_products if all_products else [],
        user_product_name=user_product_name,
        user_product_features=user_product_features,
        user_target_style=user_target_style,
        user_custom_prompt=user_custom_prompt,
        user_material_description=user_material_description,
        user_brand_guide=user_brand_guide,
        user_reference_links=user_reference_links if user_reference_links else [],
        user_image_material_paths=user_image_material_paths if user_image_material_paths else [],
        user_video_material_paths=user_video_material_paths if user_video_material_paths else [],
        material_position_recommendations=material_position_recommendations if material_position_recommendations else []
    )
    
    print("正在调用LLM智能生成分镜脚本...")
    result_script = call_doubao_generate_script(prompt, api_key=api_key, model=model, api_url=api_url)
    
    # 素材缺口分析（任务5 & 任务6）
    print("正在进行素材缺口识别分析...")
    result_script = integrate_gap_analysis_to_script(
        result_script,
        user_video_material_paths if user_video_material_paths else [],
        user_image_material_paths if user_image_material_paths else []
    )
    
    # 安全合规检查（版权与未成年人保护）
    print("正在进行内容安全合规检查...")
    result_script = run_full_safety_check(
        result_script,
        product_name=user_product_name,
        product_features=user_product_features if user_product_features else []
    )
    
    # 保存结果
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result_script, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 智能适配版爆款分镜脚本已生成并保存到: {output_path}")
    
    # 打印缺口分析结果
    gap_analysis = result_script.get("material_gap_analysis", {})
    if gap_analysis.get("has_gap"):
        print(f"\n⚠️  素材充足度评估: {gap_analysis.get('sufficiency', '未知')}")
        print(f"缺口得分: {gap_analysis.get('gap_score', 0)}")
        gaps = gap_analysis.get("gaps", [])
        if gaps:
            print(f"\n识别出 {len(gaps)} 个素材缺口:")
            for gap in gaps:
                print(f"  - {gap['gap_name']} (严重程度: {gap['severity']})")
    
    # 打印补全建议
    fill_suggestions = result_script.get("fill_suggestions", [])
    if fill_suggestions:
        print(f"\n💡 补全建议:")
        for suggestion in fill_suggestions:
            print(f"\n  针对「{suggestion['gap_name']}」:")
            for s in suggestion.get("suggestions", []):
                print(f"    • [{s['strategy_name']}] {s['description']}")
    
    # 打印预览
    print("\n" + "="*70)
    print("🎬 智能风格适配版 爆款分镜脚本预览")
    print("="*70)
    print(f"\n视频标题: {result_script.get('video_title', '')}")
    print(f"预估时长: {result_script.get('total_duration', '')}")
    print(f"最终适配风格: {result_script.get('overall_style', '')}")
    print(f"\n🧠 风格适配说明: {result_script.get('style_adaptation_note', '')}")
    print(f"\n🖼️  封面创意: {result_script.get('cover_concept', '')}")
    print(f"\n📝 分镜详情:")
    
    for shot in result_script.get('shot_scripts', []):
        print(f"\n--- 分镜 {shot.get('shot_number', 0)} | {shot.get('duration', '')} | {shot.get('shot_type', '')} ---")
        print(f"镜头运动: {shot.get('camera_movement', '')}")
        print(f"画面内容: {shot.get('scene_content', '')}")
        print(f"口播文案: {shot.get('voiceover_text', '')}")
        print(f"屏幕字幕: {shot.get('on_screen_text', '')}")
        print(f"音乐氛围: {shot.get('music_atmosphere', '')}")
    
    print(f"\n📌 拍摄注意事项: {result_script.get('shooting_notes', '')}")
    
    # 打印安全合规报告
    safety_report = result_script.get("safety_report", {})
    if safety_report:
        status = safety_report.get("overall_status", "unknown")
        status_icon = "✅" if status == "pass" else "⚠️" if status == "warning" else "❌"
        print(f"\n{status_icon} 安全合规状态: {status}")
        if safety_report.get("issues"):
            for issue in safety_report["issues"]:
                print(f"  ❌ {issue}")
        if safety_report.get("warnings"):
            for warning in safety_report["warnings"]:
                print(f"  ⚠️ {warning}")
        if safety_report.get("notices"):
            for notice in safety_report["notices"]:
                print(f"  ️ {notice}")
    
    # 打印产品类别提示
    category_check = result_script.get("category_check", {})
    if category_check.get("has_restricted_category"):
        print(f"\n📦 产品类别提示：")
        for cat in category_check["detected_categories"]:
            print(f"  类别: {cat['category_name']} | {cat['warning']}")
    
    return result_script


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="智能风格适配版爆款分镜脚本生成器 - 优先使用用户真实素材")
    parser.add_argument("--dna", required=True, help="dna_fusion输出的完整爆款DNA JSON路径")
    parser.add_argument("--product-name", required=True, help="新产品名称")
    parser.add_argument("--product-features", required=True, help="产品核心卖点，用逗号分隔多个")
    parser.add_argument("--target-style", default="", help="用户指定的目标风格，如高端轻奢风/科技感风/温馨生活化风")
    parser.add_argument("--custom-prompt", default="", help="用户自定义额外要求")
    parser.add_argument("--material-description", default="", help="用户提供的素材描述（产品实拍图、视频素材、道具清单等）")
    parser.add_argument("--brand-guide", default="", help="用户提供的品牌指南（品牌色、品牌调性、视觉规范等）")
    parser.add_argument("--reference-links", default="", help="用户提供的参考链接，用逗号分隔多个")
    parser.add_argument("--image-materials", default="", help="用户上传的图片素材文件路径，用逗号分隔多个")
    parser.add_argument("--video-materials", default="", help="用户上传的视频素材文件路径，用逗号分隔多个")
    parser.add_argument("--position-recommendations-json", default="", help="material_analyzer输出的素材位置推荐JSON文件路径")
    parser.add_argument("--output", default="generated_script.json", help="生成脚本输出JSON路径")
    parser.add_argument("--api-key", default=DOUBAO_DEFAULT_API_KEY, help="豆包 API Key")
    parser.add_argument("--model", default=DOUBAO_DEFAULT_MODEL, help="豆包文本模型")
    
    args = parser.parse_args()
    
    features_list = [f.strip() for f in args.product_features.split(",")]
    
    reference_links_list = []
    if args.reference_links:
        reference_links_list = [l.strip() for l in args.reference_links.split(",")]
    
    image_materials_list = []
    if args.image_materials:
        image_materials_list = [m.strip() for m in args.image_materials.split(",")]
    
    video_materials_list = []
    if args.video_materials:
        video_materials_list = [m.strip() for m in args.video_materials.split(",")]
    
    # 读取素材位置推荐JSON文件
    position_recommendations_list = []
    if args.position_recommendations_json and os.path.exists(args.position_recommendations_json):
        with open(args.position_recommendations_json, "r", encoding="utf-8") as f:
            import json
            material_result = json.load(f)
            position_recommendations_list = material_result.get("material_position_recommendations", [])
    
    generate_full_script(
        dna_json_path=args.dna,
        user_product_name=args.product_name,
        user_product_features=features_list,
        user_target_style=args.target_style,
        user_custom_prompt=args.custom_prompt,
        user_material_description=args.material_description,
        user_brand_guide=args.brand_guide,
        user_reference_links=reference_links_list,
        user_image_material_paths=image_materials_list,
        user_video_material_paths=video_materials_list,
        material_position_recommendations=position_recommendations_list,
        output_path=args.output,
        api_key=args.api_key,
        model=args.model
    )
