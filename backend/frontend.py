import gradio as gr
import requests
import json

BACKEND_URL = "http://localhost:8000/api/v1"

def health_check():
    try:
        response = requests.get(f"{BACKEND_URL}/health")
        if response.status_code == 200:
            return "✅ 后端服务运行正常"
        else:
            return "❌ 后端服务异常"
    except Exception as e:
        return f"❌ 连接失败: {str(e)}"

def parse_video(files):
    if not files:
        return "请先上传视频文件"
    
    video_paths = [file.name for file in files]
    payload = {"video_files": video_paths}
    
    try:
        response = requests.post(f"{BACKEND_URL}/videos/parse", json=payload)
        if response.status_code == 200:
            results = response.json()
            result_str = "视频解析结果:\n\n"
            for i, video in enumerate(results, 1):
                result_str += f"视频 {i}:\n"
                result_str += f"  - 时长: {video.get('duration', '未知')}秒\n"
                result_str += f"  - 镜头数: {video.get('shot_count', '未知')}\n"
                result_str += f"  - 字幕概览: {video.get('subtitle_summary', '无')}\n"
                result_str += f"  - 封面风格: {video.get('cover_style', '未知')}\n\n"
            return result_str
        else:
            return f"解析失败: {response.text}"
    except Exception as e:
        return f"请求失败: {str(e)}"

def analyze_structure(duration, shot_count, subtitle_summary, cover_style):
    video_info = {
        "duration": duration,
        "shot_count": shot_count,
        "subtitle_summary": subtitle_summary,
        "cover_style": cover_style
    }
    
    try:
        response = requests.post(f"{BACKEND_URL}/structure/analyze", json=video_info)
        if response.status_code == 200:
            result = response.json()
            result_str = "结构分析结果:\n\n"
            
            if result.get("script_structure"):
                script = result["script_structure"]
                result_str += "📝 脚本/段落结构:\n"
                result_str += f"  - 开头 Hook: {script.get('hook', '未分析')}\n"
                result_str += f"  - 中段展开: {script.get('middle', '未分析')}\n"
                result_str += f"  - 结尾 CTA: {script.get('cta', '未分析')}\n\n"
            
            if result.get("rhythm_structure"):
                rhythm = result["rhythm_structure"]
                result_str += "🎵 节奏结构:\n"
                result_str += f"  - 镜头切换频率: {rhythm.get('shot_switch_frequency', '未分析')}\n"
                result_str += f"  - 段落快慢变化: {rhythm.get('paragraph_speed_changes', '未分析')}\n"
                result_str += f"  - 高潮位置: {rhythm.get('climax_position', '未分析')}\n\n"
            
            if result.get("packaging_structure"):
                packaging = result["packaging_structure"]
                result_str += "🎨 包装结构:\n"
                result_str += f"  - 字幕密度: {packaging.get('subtitle_density', '未分析')}\n"
                result_str += f"  - 标题条: {packaging.get('title_bar', '未分析')}\n"
                result_str += f"  - 贴纸: {packaging.get('stickers', '未分析')}\n"
                result_str += f"  - 转场: {packaging.get('transitions', '未分析')}\n"
                result_str += f"  - 封面风格: {packaging.get('cover_style', '未分析')}\n"
            
            return result_str
        else:
            return f"分析失败: {response.text}"
    except Exception as e:
        return f"请求失败: {str(e)}"

def validate_content(topic, selling_points, materials_text):
    materials = []
    if materials_text:
        for line in materials_text.split('\n'):
            if line.strip():
                parts = line.split(':', 1)
                if len(parts) == 2:
                    materials.append({"type": parts[0].strip(), "content": parts[1].strip()})
                else:
                    materials.append({"type": "text", "content": line.strip()})
    
    new_content = {
        "topic": topic,
        "product_selling_points": selling_points.split(',') if selling_points else [],
        "materials": materials
    }
    
    try:
        response = requests.post(f"{BACKEND_URL}/content/validate", json=new_content)
        if response.status_code == 200:
            result = response.json()
            return json.dumps(result, indent=2, ensure_ascii=False)
        else:
            return f"验证失败: {response.text}"
    except Exception as e:
        return f"请求失败: {str(e)}"

def generate_result(script_hook, script_middle, script_cta, 
                    rhythm_freq, rhythm_speed, rhythm_climax,
                    topic, selling_points, output_types):
    structure_analysis = {
        "script_structure": {
            "hook": script_hook,
            "middle": script_middle,
            "cta": script_cta
        },
        "rhythm_structure": {
            "shot_switch_frequency": rhythm_freq,
            "paragraph_speed_changes": rhythm_speed,
            "climax_position": rhythm_climax
        },
        "packaging_structure": None
    }
    
    new_content = {
        "topic": topic,
        "product_selling_points": selling_points.split(',') if selling_points else [],
        "materials": []
    }
    
    request_data = {
        "structure_analysis": structure_analysis,
        "new_content": new_content,
        "output_types": output_types
    }
    
    try:
        response = requests.post(f"{BACKEND_URL}/migrate/generate", json=request_data)
        if response.status_code == 200:
            result = response.json()
            return json.dumps(result, indent=2, ensure_ascii=False)
        else:
            return f"生成失败: {response.text}"
    except Exception as e:
        return f"请求失败: {str(e)}"

with gr.Blocks(title="短视频结构迁移生成系统", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🎬 短视频结构迁移生成系统")
    gr.Markdown("基于样例视频结构分析，结合新内容生成新的短视频方案")
    
    with gr.Row():
        status = gr.Textbox(label="后端服务状态", value=health_check(), interactive=False)
        gr.Button("🔄 刷新状态").click(health_check, outputs=status)
    
    with gr.Tabs():
        with gr.TabItem("📤 样例视频输入与解析"):
            gr.Markdown("### 上传样例视频进行解析")
            with gr.Row():
                video_input = gr.File(file_count="multiple", file_types=["video"], label="上传视频文件")
            parse_btn = gr.Button("🚀 开始解析", variant="primary")
            parse_result = gr.Textbox(label="解析结果", lines=10)
            parse_btn.click(parse_video, inputs=video_input, outputs=parse_result)
        
        with gr.TabItem("🔍 结构拆解分析"):
            gr.Markdown("### 分析视频结构信息")
            with gr.Row():
                with gr.Column():
                    duration = gr.Number(label="视频时长(秒)", value=60)
                    shot_count = gr.Number(label="镜头数量", value=15)
                    subtitle_summary = gr.Textbox(label="字幕概览", placeholder="输入字幕或语音概览...")
                    cover_style = gr.Textbox(label="封面风格", placeholder="如：科技感、文艺风...")
            analyze_btn = gr.Button("🔍 分析结构", variant="primary")
            analyze_result = gr.Textbox(label="结构分析结果", lines=15)
            analyze_btn.click(analyze_structure, 
                            inputs=[duration, shot_count, subtitle_summary, cover_style],
                            outputs=analyze_result)
        
        with gr.TabItem("📥 新内容与素材输入"):
            gr.Markdown("### 输入新内容与素材")
            with gr.Row():
                with gr.Column():
                    topic = gr.Textbox(label="主题", placeholder="输入视频主题...")
                    selling_points = gr.Textbox(label="商品卖点", placeholder="多个卖点用逗号分隔...")
                    materials_text = gr.Textbox(label="素材列表", 
                                                placeholder="每行一个素材，格式: type:content\n如：image:产品图片.jpg\nvideo:演示视频.mp4\ntext:宣传文案...",
                                                lines=5)
            validate_btn = gr.Button("✅ 验证素材", variant="primary")
            validate_result = gr.Textbox(label="验证结果", lines=8)
            validate_btn.click(validate_content, 
                            inputs=[topic, selling_points, materials_text],
                            outputs=validate_result)
        
        with gr.TabItem("✨ 结构迁移与结果生成"):
            gr.Markdown("### 基于样例结构生成新方案")
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("#### 📝 脚本结构")
                    script_hook = gr.Textbox(label="开头 Hook", placeholder="吸引眼球的开头...")
                    script_middle = gr.Textbox(label="中段展开", placeholder="内容展开部分...")
                    script_cta = gr.Textbox(label="结尾 CTA", placeholder="行动号召...")
                with gr.Column(scale=1):
                    gr.Markdown("#### 🎵 节奏结构")
                    rhythm_freq = gr.Textbox(label="镜头切换频率", placeholder="如：快速、中等、缓慢")
                    rhythm_speed = gr.Textbox(label="段落快慢变化", placeholder="如：快慢快")
                    rhythm_climax = gr.Textbox(label="高潮位置", placeholder="如：00:45")
                with gr.Column(scale=1):
                    gr.Markdown("#### 📌 新内容")
                    topic_input = gr.Textbox(label="目标主题", placeholder="新视频主题...")
                    selling_points_input = gr.Textbox(label="卖点", placeholder="商品卖点...")
                    output_types = gr.CheckboxGroup(
                        choices=["script", "storyboard", "timeline", "packaging", "demo"],
                        label="输出类型",
                        value=["script", "storyboard"]
                    )
            generate_btn = gr.Button("✨ 生成方案", variant="primary")
            generate_result_output = gr.Textbox(label="生成结果", lines=15)
            generate_btn.click(generate_result,
                            inputs=[script_hook, script_middle, script_cta,
                                    rhythm_freq, rhythm_speed, rhythm_climax,
                                    topic_input, selling_points_input, output_types],
                            outputs=generate_result_output)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
