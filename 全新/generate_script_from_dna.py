"""
轻量版分镜脚本生成Pipeline
功能：直接输入已经提取好的完整爆款DNA文件 + 用户素材 + 用户自定义prompt，直接输出最终爆款分镜脚本
"""

import os
import json
import argparse
from typing import List, Dict, Any

from material_analyzer import AnalyzedMaterialResult
from script_generator import generate_full_script


def generate_script_from_dna(
    dna_json_path: str,
    new_product_name: str,
    new_product_features: List[str],
    new_target_style: str = "",
    new_custom_prompt: str = "",
    new_product_image_materials: List[str] = None,
    new_product_video_materials: List[str] = None,
    output_path: str = "final_generated_hot_script.json",
    doubao_text_api_key: str = "",
    doubao_text_model: str = ""
) -> Dict[str, Any]:
    """
    轻量版：直接从完整爆款DNA生成分镜脚本
    
    Args:
        dna_json_path: 已经提取好的完整爆款DNA JSON文件路径
        new_product_name: 新产品名称
        new_product_features: 新产品核心卖点列表
        new_target_style: 用户指定的目标风格
        new_custom_prompt: 用户自定义额外要求
        new_product_image_materials: 新产品图片素材路径列表
        new_product_video_materials: 新产品视频素材路径列表
        output_path: 最终分镜脚本输出路径
        doubao_text_api_key: 豆包文本API Key
        doubao_text_model: 豆包文本模型ID
    
    Returns:
        最终生成的完整分镜脚本结果
    """
    
    print("="*80)
    print("🎬 轻量版爆款分镜脚本生成器 启动")
    print("="*80)
    print(f"输入完整DNA: {dna_json_path}")
    print(f"新产品名称: {new_product_name}")
    
    # 准备素材列表
    image_list = new_product_image_materials if new_product_image_materials else []
    video_list = new_product_video_materials if new_product_video_materials else []
    
    # 生成素材位置推荐表
    print("\n正在生成素材位置推荐表...")
    material_items = []
    position_recommendations = []
    
    # 处理图片素材
    for idx, img_path in enumerate(image_list):
        material_items.append({
            "material_id": f"image_{idx+1}",
            "path": img_path,
            "type": "image",
            "product_name": new_product_name,
            "product_features": new_product_features,
            "visual_style": "现代电商风",
            "color_tone": "明亮主色调",
            "scene_description": "产品展示图",
            "brand_guide_extracted": "现代简约风格",
            "product_role": "产品展示素材",
            "visible_elements": ["产品"],
            "best_use": "适合用于产品展示镜头",
            "recommended_shot_types": ["中景", "近景"],
            "use_priority": "high",
            "recommended_positions": ["卖点部分第1个镜头"]
        })
        position_recommendations.append({
            "material_id": f"image_{idx+1}",
            "material_path": img_path,
            "material_type": "image",
            "product_role": "产品展示素材",
            "best_use": "适合用于产品展示镜头",
            "recommended_positions": ["卖点部分第1个镜头"],
            "use_priority": "high"
        })
    
    # 处理视频素材
    for idx, vid_path in enumerate(video_list):
        material_items.append({
            "material_id": f"video_{idx+1}",
            "path": vid_path,
            "type": "video",
            "product_name": new_product_name,
            "product_features": new_product_features,
            "visual_style": "现代电商风",
            "color_tone": "明亮主色调",
            "scene_description": "产品视频素材",
            "brand_guide_extracted": "现代简约风格",
            "product_role": "产品视频素材",
            "visible_elements": ["产品"],
            "best_use": "适合用于产品展示镜头",
            "recommended_shot_types": ["中景", "近景"],
            "use_priority": "high",
            "recommended_positions": ["卖点部分第1个镜头"]
        })
        position_recommendations.append({
            "material_id": f"video_{idx+1}",
            "material_path": vid_path,
            "material_type": "video",
            "product_role": "产品视频素材",
            "best_use": "适合用于产品展示镜头",
            "recommended_positions": ["卖点部分第1个镜头"],
            "use_priority": "high"
        })
    
    print(f"  共 {len(position_recommendations)} 个素材，全部生成推荐位置")
    
    # 直接调用生成分镜脚本
    print("\n正在调用LLM智能生成分镜脚本...")
    final_script = generate_full_script(
        dna_json_path=dna_json_path,
        user_product_name=new_product_name,
        user_product_features=new_product_features,
        user_target_style=new_target_style,
        user_custom_prompt=new_custom_prompt,
        user_material_description=f"用户提供了 {len(material_items)} 个新产品素材",
        user_brand_guide="现代简约品牌风格",
        user_reference_links=[],
        user_image_material_paths=image_list,
        user_video_material_paths=video_list,
        material_position_recommendations=position_recommendations,
        output_path=output_path,
        api_key=doubao_text_api_key,
        model=doubao_text_model
    )
    
    print("\n" + "="*80)
    print("🎉 轻量版Pipeline 全部完成！")
    print("="*80)
    print(f"\n最终爆款分镜脚本已保存到: {output_path}")
    
    return final_script


if __name__ == "__main__":
    from api_config import DOUBAO_DEFAULT_API_KEY, DOUBAO_DEFAULT_MODEL
    
    parser = argparse.ArgumentParser(description="轻量版爆款分镜脚本生成器 - 直接输入DNA+素材+prompt，输出最终分镜脚本")
    parser.add_argument("--dna", required=True, help="已经提取好的完整爆款DNA JSON文件路径（必须提供）")
    parser.add_argument("--product-name", required=True, help="新产品名称（必须提供）")
    parser.add_argument("--product-features", required=True, help="新产品核心卖点，用逗号分隔多个（必须提供）")
    parser.add_argument("--target-style", default="", help="用户指定的目标风格，如高端轻奢风/科技感风/温馨生活化风")
    parser.add_argument("--custom-prompt", default="", help="用户自定义额外要求")
    parser.add_argument("--image-materials", default="", help="新产品图片素材路径，用逗号分隔多个")
    parser.add_argument("--video-materials", default="", help="新产品视频素材路径，用逗号分隔多个")
    parser.add_argument("--output", default="final_generated_hot_script.json", help="最终分镜脚本输出路径")
    parser.add_argument("--api-key", default=DOUBAO_DEFAULT_API_KEY, help="豆包文本API Key")
    parser.add_argument("--model", default=DOUBAO_DEFAULT_MODEL, help="豆包文本模型ID")
    
    args = parser.parse_args()
    
    # 解析列表
    features_list = [f.strip() for f in args.product_features.split(",") if f.strip()]
    image_mats = [f.strip() for f in args.image_materials.split(",") if f.strip()] if args.image_materials else []
    video_mats = [f.strip() for f in args.video_materials.split(",") if f.strip()] if args.video_materials else []
    
    # 运行轻量版Pipeline
    generate_script_from_dna(
        dna_json_path=args.dna,
        new_product_name=args.product_name,
        new_product_features=features_list,
        new_target_style=args.target_style,
        new_custom_prompt=args.custom_prompt,
        new_product_image_materials=image_mats,
        new_product_video_materials=video_mats,
        output_path=args.output,
        doubao_text_api_key=args.api_key,
        doubao_text_model=args.model
    )
