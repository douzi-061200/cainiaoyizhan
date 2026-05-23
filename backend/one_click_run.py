"""
超级简单一键运行版分镜脚本生成器（全自动多商品识别版）
使用方法：只需要修改下面几个配置变量，然后直接运行这个文件就行！
系统会自动从你上传的图片/视频素材里分析出所有商品，完全不需要手动输入！
"""

import os
import sys

# ========================================
# 👇 只需要修改这里的配置，其他什么都不用管
# ========================================

# 1. 已经提取好的完整爆款DNA文件路径
DNA_FILE_PATH = "sample_pipeline_results/main_video_69454902000000001f00cf16/main_video_69454902000000001f00cf16_final_complete_dna.json"

# 2. 新产品图片素材路径，多个用逗号分开，没有就留空
IMAGE_MATERIALS = ""

# 3. 新产品视频素材路径，多个用逗号分开，没有就留空
VIDEO_MATERIALS = "测试用例/main_video_691c3731000000001b026151.mp4"

# 4. 你想要的目标风格，比如：高端轻奢风 / 科技感风 / 温馨生活化风
TARGET_STYLE = "温馨化生活风"

# 5. 你的自定义额外要求，没有就留空
CUSTOM_PROMPT = ""

# 6. 最终分镜脚本输出保存路径
OUTPUT_SCRIPT_PATH = "my_final_generated_script.json"

# ========================================
# 下面的代码不用动，直接运行就行
# ========================================

print("="*80)
print("🚀 全自动多商品爆款分镜脚本生成器 启动")
print("="*80)

# 解析素材列表
image_list = [f.strip() for f in IMAGE_MATERIALS.split(",") if f.strip()] if IMAGE_MATERIALS else []
video_list = [f.strip() for f in VIDEO_MATERIALS.split(",") if f.strip()] if VIDEO_MATERIALS else []

# 导入API配置
from 样例拆解.api_config import DOUBAO_DEFAULT_API_KEY, DOUBAO_DEFAULT_MODEL

# 自动分析素材
all_products = []
position_recommendations = []

if len(image_list) > 0 or len(video_list) > 0:
    print("\n正在自动分析用户上传的素材，识别所有商品...")
    from material_analyzer import analyze_multiple_materials, material_result_to_dict
    
    # 调用智能素材分析器
    material_result = analyze_multiple_materials(
        image_paths=image_list,
        video_paths=video_list,
        api_key=DOUBAO_DEFAULT_API_KEY,
        model=DOUBAO_DEFAULT_MODEL
    )
    
    all_products = [
        {
            "product_id": p.product_id,
            "product_name": p.product_name,
            "product_features": p.product_features,
            "recommended_positions": p.recommended_positions,
            "use_priority": p.use_priority
        }
        for p in material_result.all_products
    ]
    position_recommendations = material_result.material_position_recommendations
    
    print(f"\n✅ 多商品自动识别完成！")
    print(f"  共识别到 {len(all_products)} 个商品：")
    for idx, prod in enumerate(all_products):
        print(f"    商品{idx+1}: {prod['product_name']} - 卖点: {', '.join(prod['product_features'])}")
    print(f"  自动生成素材位置推荐: {len(position_recommendations)} 个")
else:
    print("\n⚠️  没有上传任何素材，使用默认单商品信息")
    all_products = [
        {
            "product_id": "product_1",
            "product_name": "全新电商产品",
            "product_features": ["高品质", "设计精美"],
            "recommended_positions": ["卖点部分第1个镜头"],
            "use_priority": "high"
        }
    ]
    position_recommendations = []

# 导入生成分镜脚本函数
from script_generator import generate_full_script

# 直接生成分镜脚本
print("\n正在调用LLM智能生成分镜脚本...")
final_script = generate_full_script(
    dna_json_path=DNA_FILE_PATH,
    all_products=all_products,
    user_product_name="多商品组合套装",
    user_product_features=["高品质", "设计精美"],
    user_target_style=TARGET_STYLE,
    user_custom_prompt=CUSTOM_PROMPT,
    user_material_description=f"用户提供了 {len(position_recommendations)} 个新产品素材，共识别到 {len(all_products)} 个商品",
    user_brand_guide="现代简约品牌风格",
    user_reference_links=[],
    user_image_material_paths=image_list,
    user_video_material_paths=video_list,
    material_position_recommendations=position_recommendations,
    output_path=OUTPUT_SCRIPT_PATH,
    api_key=DOUBAO_DEFAULT_API_KEY,
    model=DOUBAO_DEFAULT_MODEL
)

print("\n" + "="*80)
print("🎉 全自动多商品爆款分镜脚本生成 全部完成！")
print("="*80)
print(f"\n最终爆款分镜脚本已保存到: {OUTPUT_SCRIPT_PATH}")
