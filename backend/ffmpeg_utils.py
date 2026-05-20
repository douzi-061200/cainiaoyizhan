import subprocess
import json
import os

def get_video_info(video_path: str) -> dict:
    """
    使用FFmpeg获取视频元信息
    
    Args:
        video_path: 视频文件路径
        
    Returns:
        dict: 包含duration, fps, width, height, codec等信息
    """
    cmd = [
        'ffmpeg', '-i', video_path,
        '-v', 'quiet',
        '-print_format', 'json',
        '-show_streams', '-show_format'
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if result.returncode == 0:
            return json.loads(result.stdout)
    except Exception as e:
        print(f"获取视频信息失败: {str(e)}")
    
    return {}

def extract_frame(video_path: str, time: float, output_path: str) -> bool:
    """
    从视频中提取指定时间点的帧
    
    Args:
        video_path: 视频文件路径
        time: 时间点（秒）
        output_path: 输出图片路径
        
    Returns:
        bool: 是否成功
    """
    # 确保输出目录存在
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    cmd = [
        'ffmpeg', '-i', video_path,
        '-ss', str(time),
        '-vframes', '1',
        '-q:v', '2',
        output_path,
        '-y'
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, timeout=60)
        return result.returncode == 0
    except Exception as e:
        print(f"提取帧失败: {str(e)}")
        return False

def extract_audio(video_path: str, output_path: str) -> bool:
    """
    从视频中提取音频
    
    Args:
        video_path: 视频文件路径
        output_path: 输出音频路径（如output.wav）
        
    Returns:
        bool: 是否成功
    """
    # 确保输出目录存在
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    cmd = [
        'ffmpeg', '-i', video_path,
        '-vn', '-acodec', 'pcm_s16le',
        '-ar', '16000',
        '-ac', '1',
        output_path,
        '-y'
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, timeout=60)
        return result.returncode == 0
    except Exception as e:
        print(f"提取音频失败: {str(e)}")
        return False

def detect_scenes(video_path: str, threshold: float = 0.3) -> list:
    """
    使用FFmpeg检测场景切换（镜头切换）
    
    Args:
        video_path: 视频文件路径
        threshold: 场景检测阈值（0-1）
        
    Returns:
        list: 场景边界时间点列表
    """
    cmd = [
        'ffmpeg', '-i', video_path,
        '-filter:v', f'select=gt(scene\\,{threshold})',
        '-show_entries', 'frame=pts_time',
        '-of', 'csv=p=0',
        '-v', 'quiet'
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if result.returncode == 0:
            timestamps = result.stdout.strip().split('\n')
            return [float(t) for t in timestamps if t]
    except Exception as e:
        print(f"场景检测失败: {str(e)}")
    
    return []

def calculate_shots(video_path: str, threshold: float = 0.3) -> int:
    """
    计算视频镜头数量
    
    Args:
        video_path: 视频文件路径
        
    Returns:
        int: 镜头数量
    """
    scenes = detect_scenes(video_path, threshold)
    # 场景数 + 1 = 镜头数
    return len(scenes) + 1

def get_video_duration(video_path: str) -> float:
    """
    获取视频时长（秒）
    
    Args:
        video_path: 视频文件路径
        
    Returns:
        float: 视频时长
    """
    info = get_video_info(video_path)
    return float(info.get('format', {}).get('duration', 0))

def get_video_dimensions(video_path: str) -> tuple:
    """
    获取视频分辨率
    
    Args:
        video_path: 视频文件路径
        
    Returns:
        tuple: (width, height)
    """
    info = get_video_info(video_path)
    video_streams = [s for s in info.get('streams', []) if s.get('codec_type') == 'video']
    
    if video_streams:
        stream = video_streams[0]
        return stream.get('width', 0), stream.get('height', 0)
    
    return (0, 0)

def get_video_fps(video_path: str) -> float:
    """
    获取视频帧率
    
    Args:
        video_path: 视频文件路径
        
    Returns:
        float: 帧率
    """
    info = get_video_info(video_path)
    video_streams = [s for s in info.get('streams', []) if s.get('codec_type') == 'video']
    
    if video_streams:
        stream = video_streams[0]
        r_frame_rate = stream.get('r_frame_rate', '30/1')
        num, den = map(int, r_frame_rate.split('/'))
        return num / den
    
    return 30.0
