"""
内容安全与合规模块 - 版权与未成年人保护
功能：
1. 版权规避措施：素材使用建议、AIGC生成标注
2. 未成年人保护机制：敏感内容过滤、广告合规性、产品类别限制
"""

import re
from typing import Dict, Any, List, Optional


# ==================== 敏感词列表 ====================

# 暴力/色情/赌博/毒品等严重敏感词
SEVERE_SENSITIVE_WORDS = [
    "色情", "性爱", "裸露", "淫秽", "暴力", "血腥", "杀人", "自杀",
    "赌博", "赌场", "博彩", "六合彩", "毒品", "吸毒", "制毒", "贩毒",
    "恐怖", "暴乱", "邪教", "反动", "分裂", "颠覆"
]

# 未成年人不宜内容关键词
MINOR_INAPPROPRIATE_WORDS = [
    "抽烟", "吸烟", "饮酒", "喝酒", "酗酒", "纹身", "飙车",
    "早恋", "约炮", "一夜情", "性暗示", "软色情"
]

# 广告法禁用词（中国广告法规定）
ADVERTISING_BANNED_WORDS = [
    "国家级", "最高级", "最佳", "第一品牌", "唯一", "顶级",
    "极品", "终极", "绝无仅有", "万里挑一", "完美", "绝对",
    "100%", "零风险", "无效退款", "根治", "治愈", "永不复发",
    "最", "第一", "唯一", "绝对", "永久",
    "免费", "无副作用", "史上", "史上最低"
]

# 受限产品类别（需要特殊提示）
RESTRICTED_PRODUCT_CATEGORIES = {
    "tobacco": {
        "keywords": ["烟", "香烟", "烟草", "电子烟", "雪茄", "烟丝", "烟斗", "卷烟"],
        "name": "烟草制品",
        "warning": "烟草制品广告受严格限制，请确保内容符合《烟草广告管理暂行办法》相关规定"
    },
    "alcohol": {
        "keywords": ["酒", "白酒", "啤酒", "红酒", "洋酒", "葡萄酒", "黄酒", "米酒", "清酒", "威士忌", "伏特加"],
        "name": "酒类制品",
        "warning": "酒类广告不得出现饮酒动作，不得诱导、怂恿饮酒，请确保内容符合《广告法》相关规定"
    },
    "gaming": {
        "keywords": ["游戏", "手游", "网游", "端游", "电竞", "电竞比赛", "游戏账号", "游戏装备", "游戏充值"],
        "name": "游戏相关产品",
        "warning": "游戏广告需标注适龄提示，不得含有诱导未成年人充值消费的内容"
    },
    "medical": {
        "keywords": ["药", "药品", "治疗", "疗效", "处方", "医院", "医生", "医疗", "保健品", "保健品"],
        "name": "医疗/保健产品",
        "warning": "医疗广告需取得《医疗广告审查证明》，不得含有表示功效、安全性的断言或保证"
    },
    "financial": {
        "keywords": ["理财", "投资", "股票", "基金", "保险", "贷款", "借贷", "P2P", "区块链", "虚拟货币"],
        "name": "金融/投资产品",
        "warning": "金融产品广告需标注风险提示，不得承诺保本保收益"
    },
    "cosmetics": {
        "keywords": ["化妆品", "护肤品", "面膜", "精华", "面霜", "防晒", "美白", "祛斑", "抗皱", "祛痘"],
        "name": "化妆品",
        "warning": "化妆品广告不得宣称具有医疗作用，特殊化妆品需取得注册或备案"
    },
    "education": {
        "keywords": ["培训", "辅导", "补习", "提分", "保过", "名师", "升学", "考试", "证书", "考证"],
        "name": "教育培训",
        "warning": "教育培训广告不得含有对升学、考试、获得学位学历作出保证性承诺，不得利用科研单位、学术机构等名义作推荐证明"
    },
    "real_estate": {
        "keywords": ["房产", "楼盘", "买房", "购房", "房价", "学区房", "商铺", "公寓", "别墅", "地产"],
        "name": "房地产",
        "warning": "房地产广告不得含有升值或投资回报承诺，不得含有规划或建设中的交通、商业、文化教育设施误导宣传"
    }
}


def filter_sensitive_content(text: str) -> Dict[str, Any]:
    """
    合规性过滤 - 敏感词检测与替换
    返回过滤后的文本和检测到的敏感词列表
    """
    if not text:
        return {"filtered_text": "", "detected_words": [], "is_clean": True, "severity": "clean"}
    
    detected_words = []
    filtered_text = text
    
    # 检测严重敏感词
    for word in SEVERE_SENSITIVE_WORDS:
        if word in filtered_text:
            detected_words.append({
                "word": word,
                "type": "严重敏感词",
                "severity": "critical",
                "action": "blocked"
            })
            filtered_text = filtered_text.replace(word, "[内容已过滤]")
    
    # 检测未成年人不宜内容
    for word in MINOR_INAPPROPRIATE_WORDS:
        if word in filtered_text and word not in [w["word"] for w in detected_words]:
            detected_words.append({
                "word": word,
                "type": "未成年人不宜内容",
                "severity": "high",
                "action": "warn"
            })
    
    # 检测广告法禁用词
    for word in ADVERTISING_BANNED_WORDS:
        if word in filtered_text and word not in [w["word"] for w in detected_words]:
            detected_words.append({
                "word": word,
                "type": "广告法禁用词",
                "severity": "medium",
                "action": "replace"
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
                "绝对": "相当",
                "免费": "优惠"
            }
            if word in replacements:
                filtered_text = filtered_text.replace(word, replacements[word])
            else:
                filtered_text = filtered_text.replace(word, "[已修改]")
    
    # 确定整体严重程度
    if any(w["severity"] == "critical" for w in detected_words):
        severity = "critical"
    elif any(w["severity"] == "high" for w in detected_words):
        severity = "high"
    elif any(w["severity"] == "medium" for w in detected_words):
        severity = "medium"
    else:
        severity = "clean"
    
    is_clean = len(detected_words) == 0
    
    return {
        "filtered_text": filtered_text,
        "detected_words": detected_words,
        "is_clean": is_clean,
        "severity": severity
    }


def apply_compliance_filter_to_script(script: Dict[str, Any]) -> Dict[str, Any]:
    """
    对整个分镜脚本应用合规性过滤
    """
    compliance_report = {
        "total_filtered": 0,
        "critical_issues": 0,
        "high_issues": 0,
        "medium_issues": 0,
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
            for w in result["detected_words"]:
                if w["severity"] == "critical":
                    compliance_report["critical_issues"] += 1
                elif w["severity"] == "high":
                    compliance_report["high_issues"] += 1
                elif w["severity"] == "medium":
                    compliance_report["medium_issues"] += 1
    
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
                    for w in result["detected_words"]:
                        if w["severity"] == "critical":
                            compliance_report["critical_issues"] += 1
                        elif w["severity"] == "high":
                            compliance_report["high_issues"] += 1
                        elif w["severity"] == "medium":
                            compliance_report["medium_issues"] += 1
    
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
            for w in result["detected_words"]:
                if w["severity"] == "critical":
                    compliance_report["critical_issues"] += 1
                elif w["severity"] == "high":
                    compliance_report["high_issues"] += 1
                elif w["severity"] == "medium":
                    compliance_report["medium_issues"] += 1
    
    # 是否存在严重问题
    compliance_report["is_compliant"] = compliance_report["critical_issues"] == 0
    script["compliance_report"] = compliance_report
    
    return script


def detect_product_category(product_name: str, product_features: List[str] = None) -> Dict[str, Any]:
    """
    检测产品类别，判断是否属于受限类别
    """
    text_to_check = product_name + " " + " ".join(product_features or [])
    text_to_check = text_to_check.lower()
    
    detected_categories = []
    
    for category_id, category_info in RESTRICTED_PRODUCT_CATEGORIES.items():
        for keyword in category_info["keywords"]:
            if keyword.lower() in text_to_check:
                detected_categories.append({
                    "category_id": category_id,
                    "category_name": category_info["name"],
                    "matched_keyword": keyword,
                    "warning": category_info["warning"]
                })
                break
    
    return {
        "has_restricted_category": len(detected_categories) > 0,
        "detected_categories": detected_categories,
        "warnings": [c["warning"] for c in detected_categories]
    }


def add_aigc_watermark(script: Dict[str, Any]) -> Dict[str, Any]:
    """
    添加AIGC生成标注和水印标识
    """
    aigc_notice = {
        "aigc_generation_notice": "本分镜脚本由AIGC智能生成，仅供参考，使用前请人工审核",
        "generation_timestamp": None,
        "ai_model_used": None,
        "human_review_required": True
    }
    
    from datetime import datetime
    aigc_notice["generation_timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    script["aigc_notice"] = aigc_notice
    
    # 在拍摄备注中添加AIGC标注
    if script.get("shooting_notes"):
        script["shooting_notes"] = script["shooting_notes"] + "\n\n⚠️ 注意：本脚本由AI辅助生成，所有画面、文案、字幕均需人工审核确认后方可使用。"
    else:
        script["shooting_notes"] = "⚠️ 注意：本脚本由AI辅助生成，所有画面、文案、字幕均需人工审核确认后方可使用。"
    
    return script


def add_material_usage_advice(script: Dict[str, Any]) -> Dict[str, Any]:
    """
    添加素材使用建议
    """
    material_advice = {
        "material_usage_advice": {
            "recommendation": "建议优先使用您自己拍摄的素材或已获得授权的素材，避免版权争议",
            "tips": [
                "自有素材：使用您自己拍摄的产品实拍图、视频素材",
                "授权素材：使用已购买版权的商业素材库内容",
                "AI生成：如需使用AI生成的画面，请确保添加AIGC标识",
                "避免侵权：不要使用未经授权的他人作品、名人肖像等"
            ]
        }
    }
    
    script["material_advice"] = material_advice
    
    return script


def run_full_safety_check(
    script: Dict[str, Any],
    product_name: str = "",
    product_features: List[str] = None
) -> Dict[str, Any]:
    """
    运行完整的安全合规检查
    包含：敏感内容过滤、产品类别检测、AIGC标注、素材建议
    
    Args:
        script: 分镜脚本
        product_name: 产品名称
        product_features: 产品卖点列表
    
    Returns:
        安全合规报告
    """
    safety_report = {
        "overall_status": "pass",
        "issues": [],
        "warnings": [],
        "notices": []
    }
    
    # 1. 敏感内容过滤
    script = apply_compliance_filter_to_script(script)
    compliance = script.get("compliance_report", {})
    
    if compliance.get("critical_issues", 0) > 0:
        safety_report["overall_status"] = "blocked"
        safety_report["issues"].append(f"检测到 {compliance['critical_issues']} 个严重敏感词，内容已被过滤")
    
    if compliance.get("high_issues", 0) > 0:
        safety_report["overall_status"] = "warning"
        safety_report["warnings"].append(f"检测到 {compliance['high_issues']} 个未成年人不宜内容")
    
    if compliance.get("medium_issues", 0) > 0:
        safety_report["warnings"].append(f"检测到 {compliance['medium_issues']} 个广告法禁用词，已自动替换")
    
    # 2. 产品类别检测
    category_check = detect_product_category(product_name, product_features)
    if category_check["has_restricted_category"]:
        for warning in category_check["warnings"]:
            safety_report["warnings"].append(f"【产品类别提示】{warning}")
    
    # 3. AIGC标注
    script = add_aigc_watermark(script)
    safety_report["notices"].append("已添加AIGC生成标注，使用前请人工审核")
    
    # 4. 素材使用建议
    script = add_material_usage_advice(script)
    safety_report["notices"].append("已添加素材使用建议")
    
    script["safety_report"] = safety_report
    
    return script
