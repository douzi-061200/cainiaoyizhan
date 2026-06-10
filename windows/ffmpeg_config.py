"""
跨平台 FFmpeg 配置模块
自动在 Windows / macOS / Linux 系统上查找 ffmpeg 和 ffprobe 可执行文件
支持 PyInstaller 打包后使用内置的 FFmpeg
"""

import os
import sys
import shutil
from pathlib import Path


def get_resource_path(relative_path):
    """
    获取资源文件路径，支持 PyInstaller 打包后运行
    """
    if getattr(sys, 'frozen', False):
        # 打包后的运行环境
        base_path = Path(sys._MEIPASS)
    else:
        # 开发环境
        base_path = Path(__file__).parent.absolute()
    
    return base_path / relative_path


def get_ffmpeg_path() -> str:
    """
    自动查找并返回 ffmpeg 的完整路径
    
    查找顺序:
    1. 环境变量 FFMPEG_PATH
    2. PyInstaller 内置的 bin/ffmpeg (打包后)
    3. 当前项目目录下的 bin/ffmpeg (开发环境)
    4. 系统 PATH 中查找
    5. 常见安装位置
    """
    # 1. 优先检查环境变量
    env_ffmpeg = os.environ.get("FFMPEG_PATH", "")
    if env_ffmpeg and os.path.exists(env_ffmpeg):
        return env_ffmpeg
    
    # 2. 检查 PyInstaller 打包后的内置 bin 文件夹
    bundled_ffmpeg = get_resource_path("bin/ffmpeg.exe") if sys.platform == "win32" else get_resource_path("bin/ffmpeg")
    if bundled_ffmpeg.exists():
        return str(bundled_ffmpeg)
    
    # 3. 检查项目目录下的 bin 文件夹（开发环境）
    project_root = Path(__file__).parent.absolute()
    if sys.platform == "win32":
        local_ffmpeg = project_root / "bin" / "ffmpeg.exe"
        if local_ffmpeg.exists():
            return str(local_ffmpeg)
    else:
        local_ffmpeg = project_root / "bin" / "ffmpeg"
        if local_ffmpeg.exists():
            os.chmod(local_ffmpeg, 0o755)
            return str(local_ffmpeg)
    
    # 4. 检查系统 PATH
    ffmpeg_in_path = shutil.which("ffmpeg")
    if ffmpeg_in_path:
        return ffmpeg_in_path
    
    # 5. 常见安装位置
    common_paths = []
    if sys.platform == "win32":
        common_paths.extend([
            r"C:\ffmpeg\bin\ffmpeg.exe",
            r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
            str(Path.home() / "ffmpeg" / "bin" / "ffmpeg.exe"),
            str(Path.home() / "scoop" / "shims" / "ffmpeg.exe"),
        ])
    else:
        common_paths.extend([
            "/usr/local/bin/ffmpeg",
            "/usr/bin/ffmpeg",
            "/opt/homebrew/bin/ffmpeg",
            str(Path.home() / "homebrew" / "bin" / "ffmpeg"),
        ])
    
    for path in common_paths:
        if os.path.exists(path):
            return path
    
    # 最后兜底，直接返回 "ffmpeg"，由系统自动查找
    print("⚠️  警告: 未找到FFmpeg，尝试直接调用系统命令...")
    return "ffmpeg"


def get_ffprobe_path() -> str:
    """
    自动查找并返回 ffprobe 的完整路径
    
    查找顺序同 get_ffmpeg_path
    """
    # 1. 优先检查环境变量
    env_ffprobe = os.environ.get("FFPROBE_PATH", "")
    if env_ffprobe and os.path.exists(env_ffprobe):
        return env_ffprobe
    
    # 2. 检查 PyInstaller 打包后的内置 bin 文件夹
    bundled_ffprobe = get_resource_path("bin/ffprobe.exe") if sys.platform == "win32" else get_resource_path("bin/ffprobe")
    if bundled_ffprobe.exists():
        return str(bundled_ffprobe)
    
    # 3. 检查项目目录下的 bin 文件夹（开发环境）
    project_root = Path(__file__).parent.absolute()
    if sys.platform == "win32":
        local_ffprobe = project_root / "bin" / "ffprobe.exe"
        if local_ffprobe.exists():
            return str(local_ffprobe)
    else:
        local_ffprobe = project_root / "bin" / "ffprobe"
        if local_ffprobe.exists():
            os.chmod(local_ffprobe, 0o755)
            return str(local_ffprobe)
    
    # 4. 检查系统 PATH
    ffprobe_in_path = shutil.which("ffprobe")
    if ffprobe_in_path:
        return ffprobe_in_path
    
    # 5. 常见安装位置
    common_paths = []
    if sys.platform == "win32":
        common_paths.extend([
            r"C:\ffmpeg\bin\ffprobe.exe",
            r"C:\Program Files\ffmpeg\bin\ffprobe.exe",
            str(Path.home() / "ffmpeg" / "bin" / "ffprobe.exe"),
            str(Path.home() / "scoop" / "shims" / "ffprobe.exe"),
        ])
    else:
        common_paths.extend([
            "/usr/local/bin/ffprobe",
            "/usr/bin/ffprobe",
            "/opt/homebrew/bin/ffprobe",
            str(Path.home() / "homebrew" / "bin" / "ffprobe"),
        ])
    
    for path in common_paths:
        if os.path.exists(path):
            return path
    
    print("⚠️  警告: 未找到FFprobe，尝试直接调用系统命令...")
    return "ffprobe"


def get_system_temp_dir() -> str:
    """
    获取跨平台系统临时目录，替代硬编码的 /tmp
    """
    import tempfile
    return tempfile.gettempdir()


def ensure_dir_exists(path: str) -> str:
    """
    安全创建目录并返回路径
    """
    os.makedirs(path, exist_ok=True)
    return path


FFMPEG_PATH = get_ffmpeg_path()
FFPROBE_PATH = get_ffprobe_path()
SYSTEM_TEMP_DIR = get_system_temp_dir()

print(f"✅ FFmpeg 配置: {FFMPEG_PATH}")
print(f"✅ FFprobe 配置: {FFPROBE_PATH}")
print(f"✅ 系统临时目录: {SYSTEM_TEMP_DIR}")
