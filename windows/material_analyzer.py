"""
智能素材自动解析器
功能：用户只上传图片或视频，系统自动用视觉大模型分析，自动提取产品名称、产品特征、视觉风格等所有信息
完全不需要用户手动输入任何文字描述
"""

import json
import httpx
import base64
import os
import subprocess
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from api_config import DEFAULT_API_URL, DEFAULT_VISION_API_URL, DOUBAO_DEFAULT_API_KEY, DOUBAO_VISION_DEFAULT_MODEL
from ffmpeg_config import FFMPEG_PATH, FFPROBE_PATH


@dataclass
class SingleProductInfo:
    """单个商品的完整信息"""
    product_id: str
    product_name: str
    product_features: List[str]
    visual_style: str
    color_tone: str
    scene_description: str
    recommended_positions: List[str]
    use_priority: str


@dataclass
class AnalyzedMaterialResult:
    """智能素材自动解析结果（多商品版）"""
    all_products: List[SingleProductInfo]
    visual_style: str
    color_tone: str
    scene_description: str
    brand_guide_extracted: str
    materials: List[Dict[str, Any]]
    material_position_recommendations: List[Dict[str, Any]]


VISION_API_URL = DEFAULT_VISION_API_URL


def encode_image_to_base64(image_path: str) -> str:
    """把本地图片转成base64编码"""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def analyze_single_material(
    image_path: str,
    material_id: str,
    source_path: str,
    material_type: str,
    api_key: str = DOUBAO_DEFAULT_API_KEY,
    model: str = DOUBAO_VISION_DEFAULT_MODEL,
    api_url: str = DEFAULT_VISION_API_URL
) -> Dict[str, Any]:
    """用视觉大模型分析单个图片/视频关键帧，输出素材级结构化信息（支持任意 OpenAI 兼容 API）"""
    
    base64_image = encode_image_to_base64(image_path)
    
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
                    {
                        "type": "text",
                        "text": f"""你是一个专业的电商产品视觉分析师，请仔细分析这张用户素材图片，自动提取整体产品信息和这个素材本身的可用方式。

素材基础信息：
- material_id: {material_id}
- material_type: {material_type}
- source_path: {source_path}
- analyzed_image_path: {image_path}

请严格以JSON格式输出：
""" + """
{
  "all_products_in_image": [
    {
      "product_id": "product_1",
      "product_name": "画面中第1个商品的准确名称",
      "product_features": ["该商品的3-5个核心卖点特征"],
      "recommended_positions": ["推荐放置的爆款视频位置，从以下选项中选择：hook开头部分, 卖点部分第1个镜头, 卖点部分第2个镜头, 卖点部分第3个镜头, 卖点部分第4个镜头, 卖点部分第5个镜头, cta结尾部分"],
      "use_priority": "high/medium/low 三选一"
    }
  ],
  "visual_style": "这张图片的整体视觉风格描述",
  "color_tone": "这张图片的主色调色彩描述",
  "scene_description": "详细的画面场景描述，包括背景、光线、构图等",
  "brand_guide_extracted": "从图片中推断出的品牌调性和视觉规范建议",
  "product_role": "这个素材在电商视频里的角色，如产品包装图/产品特写/使用演示/场景氛围/人物口播/效果对比/优惠信息",
  "visible_elements": ["画面中清晰可见的元素，如产品、人物、包装、logo、使用场景、价格文字等"],
  "best_use": "最适合用于哪类分镜，如Hook吸引注意力/卖点展示/使用演示/细节特写/CTA促单",
  "recommended_shot_types": ["适合的镜头类型，从远景/中景/近景/大特写中选择1-3个"]
}
不要输出任何JSON以外的内容，直接输出JSON。"""
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ],
        "temperature": 0.3,
        "max_tokens": 2000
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
            
            data = json.loads(content)
            data.update({
                "material_id": material_id,
                "path": source_path,
                "analyzed_image_path": image_path,
                "type": material_type,
            })
            return data
    except Exception as e:
        print(f"分析图片失败: {str(e)}")
        return {
            "material_id": material_id,
            "path": source_path,
            "analyzed_image_path": image_path,
            "type": material_type,
            "all_products_in_image": [
                {
                    "product_id": "product_1",
                    "product_name": "未知产品",
                    "product_features": ["高品质", "设计精美"],
                    "recommended_positions": ["卖点部分第1个镜头"],
                    "use_priority": "medium"
                }
            ],
            "visual_style": "现代电商风",
            "color_tone": "明亮主色调",
            "scene_description": "产品展示图",
            "brand_guide_extracted": "现代简约风格",
            "product_role": "产品展示素材",
            "visible_elements": ["产品"],
            "best_use": "适合用于产品展示镜头",
            "recommended_shot_types": ["中景", "近景"]
        }


def analyze_single_image(
    image_path: str,
    api_key: str = DOUBAO_DEFAULT_API_KEY,
    model: str = DOUBAO_VISION_DEFAULT_MODEL
) -> Dict[str, Any]:
    """兼容旧接口：分析单张图片。"""
    return analyze_single_material(
        image_path=image_path,
        material_id="image_1",
        source_path=image_path,
        material_type="image",
        api_key=api_key,
        model=model
    )


def extract_keyframes_from_videos(
    video_paths: List[str],
    output_dir: str = "material_keyframes",
    max_frames_per_video: int = 10
) -> List[Dict[str, Any]]:
    """从用户视频素材中抽取关键帧，返回关键帧和原视频的映射关系。"""
    os.makedirs(output_dir, exist_ok=True)
    keyframes = []

    for video_idx, video_path in enumerate(video_paths):
        if not video_path:
            continue
        if not os.path.exists(video_path):
            print(f"视频素材不存在，跳过: {video_path}")
            continue

        video_name = os.path.splitext(os.path.basename(video_path))[0]
        frame_dir = os.path.join(output_dir, f"video_{video_idx + 1}_{video_name}")
        os.makedirs(frame_dir, exist_ok=True)

        duration = 0.0
        probe_cmd = [
            FFPROBE_PATH,
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "json",
            video_path,
        ]
        probe_result = subprocess.run(probe_cmd, capture_output=True, text=True, shell=False)
        if probe_result.returncode == 0:
            try:
                duration = float(json.loads(probe_result.stdout)["format"]["duration"])
            except Exception:
                duration = 0.0

        if duration > 0:
            sample_times = [
                duration * (i + 1) / (max_frames_per_video + 1)
                for i in range(max_frames_per_video)
            ]
        else:
            sample_times = [0.0]

        for frame_idx, sample_time in enumerate(sample_times):
            keyframe_path = os.path.join(frame_dir, f"keyframe_{frame_idx + 1}.jpg")
            cmd = [
                FFMPEG_PATH,
                "-ss", str(sample_time),
                "-i", video_path,
                "-vframes", "1",
                "-q:v", "2",
                "-y",
                keyframe_path,
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, shell=False)
            if result.returncode == 0 and os.path.exists(keyframe_path):
                keyframes.append({
                    "video_path": video_path,
                    "keyframe_path": keyframe_path,
                    "sample_time": round(sample_time, 2),
                    "video_index": video_idx,
                    "frame_index": frame_idx,
                })
            else:
                print(f"关键帧抽取失败，跳过: {video_path} @ {sample_time:.2f}s")

    return keyframes


def analyze_multiple_materials(
    image_paths: List[str],
    video_keyframe_paths: List[str] = None,
    video_paths: List[str] = None,
    keyframe_output_dir: str = "material_keyframes",
    max_frames_per_video: int = 3,
    api_key: str = DOUBAO_DEFAULT_API_KEY,
    model: str = DOUBAO_VISION_DEFAULT_MODEL
) -> AnalyzedMaterialResult:
    """
    批量分析多个图片素材和视频关键帧，智能融合所有分析结果
    自动生成最准确的产品信息
    """
    
    all_results = []
    material_items = []
    
    # 分析所有图片素材
    print(f"正在分析 {len(image_paths)} 张用户上传的图片素材...")
    for idx, img_path in enumerate(image_paths):
        print(f"  分析图片 {idx+1}/{len(image_paths)}: {img_path}")
        result = analyze_single_material(
            image_path=img_path,
            material_id=f"image_{idx + 1}",
            source_path=img_path,
            material_type="image",
            api_key=api_key,
            model=model
        )
        all_results.append(result)
        material_items.append(result)
    
    extracted_keyframes = []
    if video_paths and len(video_paths) > 0:
        print(f"正在从 {len(video_paths)} 个用户视频素材中抽取关键帧...")
        extracted_keyframes = extract_keyframes_from_videos(
            video_paths=video_paths,
            output_dir=keyframe_output_dir,
            max_frames_per_video=max_frames_per_video
        )
    
    # 分析所有视频关键帧
    mapped_keyframes = []
    if video_keyframe_paths:
        for idx, kf_path in enumerate(video_keyframe_paths):
            mapped_keyframes.append({
                "video_path": kf_path,
                "keyframe_path": kf_path,
                "sample_time": 0.0,
                "video_index": None,
                "frame_index": idx,
            })
    mapped_keyframes.extend(extracted_keyframes)

    if mapped_keyframes:
        print(f"正在分析 {len(mapped_keyframes)} 个视频关键帧...")
        for idx, item in enumerate(mapped_keyframes):
            kf_path = item["keyframe_path"]
            source_path = item["video_path"]
            print(f"  分析关键帧 {idx+1}/{len(mapped_keyframes)}: {kf_path}")
            result = analyze_single_material(
                image_path=kf_path,
                material_id=f"video_frame_{idx + 1}",
                source_path=source_path,
                material_type="video_keyframe",
                api_key=api_key,
                model=model
            )
            result["sample_time"] = item.get("sample_time", 0.0)
            all_results.append(result)
            material_items.append(result)
    
    # 智能融合所有分析结果
    print("正在智能融合所有分析结果...")
    
    # 取出现次数最多的产品名称
    product_names = [r.get("product_name", "") for r in all_results if r.get("product_name")]
    final_product_name = max(set(product_names), key=product_names.count) if product_names else "未知产品"
    
    # 合并所有产品特征，去重
    all_features = []
    for r in all_results:
        all_features.extend(r.get("product_features", []))
    unique_features = list(dict.fromkeys(all_features))
    final_product_features = unique_features[:6]  # 取前6个最核心的
    
    # 融合视觉风格
    visual_styles = [r.get("visual_style", "") for r in all_results if r.get("visual_style")]
    final_visual_style = "，".join(list(dict.fromkeys(visual_styles))) if visual_styles else "现代电商风"
    
    # 融合主色调
    color_tones = [r.get("color_tone", "") for r in all_results if r.get("color_tone")]
    final_color_tone = "，".join(list(dict.fromkeys(color_tones))) if color_tones else "明亮主色调"
    
    # 融合场景描述
    scene_descriptions = [
        f"{r.get('material_id', '')}: {r.get('scene_description', '')}，适合用途：{r.get('best_use', '')}"
        for r in all_results
        if r.get("scene_description")
    ]
    final_scene_description = "；".join(scene_descriptions) if scene_descriptions else "产品展示场景"
    
    # 融合品牌指南
    brand_guides = [r.get("brand_guide_extracted", "") for r in all_results if r.get("brand_guide_extracted")]
    final_brand_guide = "，".join(list(dict.fromkeys(brand_guides))) if brand_guides else "现代简约品牌风格"
    
    # 生成完整的素材位置推荐表
    position_recommendations = []
    for item in material_items:
        position_recommendations.append({
            "material_id": item.get("material_id", ""),
            "material_path": item.get("path", ""),
            "material_type": item.get("type", ""),
            "product_role": item.get("product_role", ""),
            "best_use": item.get("best_use", ""),
            "recommended_positions": ["卖点部分第1个镜头"],
            "use_priority": "high"
        })
    
    # 多商品智能分组融合
    all_products_dict = {}
    product_counter = 1
    
    for item in material_items:
        products_in_this_image = item.get("all_products_in_image", [])
        for prod in products_in_this_image:
            prod_name = prod.get("product_name", f"商品{product_counter}")
            if prod_name not in all_products_dict:
                all_products_dict[prod_name] = {
                    "product_id": f"product_{product_counter}",
                    "product_name": prod_name,
                    "product_features": [],
                    "visual_style": final_visual_style,
                    "color_tone": final_color_tone,
                    "scene_description": final_scene_description,
                    "recommended_positions": prod.get("recommended_positions", ["卖点部分第1个镜头"]),
                    "use_priority": prod.get("use_priority", "high")
                }
                product_counter += 1
            # 合并去重卖点
            for feat in prod.get("product_features", []):
                if feat not in all_products_dict[prod_name]["product_features"]:
                    all_products_dict[prod_name]["product_features"].append(feat)
    
    # 转换为SingleProductInfo列表
    all_products_list = []
    for prod_data in all_products_dict.values():
        all_products_list.append(SingleProductInfo(**prod_data))
    
    final_result = AnalyzedMaterialResult(
        all_products=all_products_list,
        visual_style=final_visual_style,
        color_tone=final_color_tone,
        scene_description=final_scene_description,
        brand_guide_extracted=final_brand_guide,
        materials=material_items,
        material_position_recommendations=position_recommendations
    )
    
    print("✅ 智能素材自动解析完成！")
    print(f"  共识别到 {len(final_result.all_products)} 个商品")
    for idx, prod in enumerate(final_result.all_products):
        print(f"    商品{idx+1}: {prod.product_name} - 卖点: {', '.join(prod.product_features)}")
    print(f"  视觉风格: {final_result.visual_style}")
    print(f"  可用素材数量: {len(final_result.materials)}")
    
    return final_result


def material_result_to_dict(result: AnalyzedMaterialResult) -> Dict[str, Any]:
    """将分析结果转换为可序列化字典（多商品版）"""
    return {
        "all_products": [
            {
                "product_id": p.product_id,
                "product_name": p.product_name,
                "product_features": p.product_features,
                "recommended_positions": p.recommended_positions,
                "use_priority": p.use_priority
            }
            for p in result.all_products
        ],
        "visual_style": result.visual_style,
        "color_tone": result.color_tone,
        "scene_description": result.scene_description,
        "brand_guide_extracted": result.brand_guide_extracted,
        "materials": result.materials,
        "material_position_recommendations": result.material_position_recommendations
    }


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="智能素材自动解析器 - 用户只上传图片/视频，系统自动提取所有产品信息")
    parser.add_argument("--images", default="", help="用户上传的图片素材路径，用逗号分隔多个")
    parser.add_argument("--videos", default="", help="用户上传的视频素材路径，用逗号分隔多个")
    parser.add_argument("--video-keyframes", default="", help="视频关键帧路径，用逗号分隔多个")
    parser.add_argument("--keyframe-output-dir", default="material_keyframes", help="视频关键帧输出目录")
    parser.add_argument("--max-frames-per-video", type=int, default=3, help="每个视频最多抽取几帧")
    parser.add_argument("--output", default="auto_analyzed_material_result.json", help="素材分析结果输出路径")
    parser.add_argument("--api-key", default=DOUBAO_DEFAULT_API_KEY, help="豆包 API Key")
    parser.add_argument("--model", default=DOUBAO_VISION_DEFAULT_MODEL, help="豆包视觉模型")
    
    args = parser.parse_args()
    
    image_list = [f.strip() for f in args.images.split(",") if f.strip()]
    video_list = [f.strip() for f in args.videos.split(",") if f.strip()]
    keyframe_list = []
    if args.video_keyframes:
        keyframe_list = [f.strip() for f in args.video_keyframes.split(",") if f.strip()]
    
    result = analyze_multiple_materials(
        image_paths=image_list,
        video_keyframe_paths=keyframe_list,
        video_paths=video_list,
        keyframe_output_dir=args.keyframe_output_dir,
        max_frames_per_video=args.max_frames_per_video,
        api_key=args.api_key,
        model=args.model
    )
    
    # 保存结果
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(material_result_to_dict(result), f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ 自动解析结果已保存到: {args.output}")
