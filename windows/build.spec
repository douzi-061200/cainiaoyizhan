# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller 打包配置文件
用于将 电商爆款视频分镜生成工具 打包成 Windows 可执行文件
"""

# 项目名称
project_name = "电商爆款视频分镜生成工具"

# 获取 FFmpeg 可执行文件路径（如果存在）
import os
import whisper
spec_dir = os.path.dirname(SPEC) if 'SPEC' in dir() else os.getcwd()
bin_dir = os.path.join(spec_dir, 'bin')
ffmpeg_binaries = []
if os.path.exists(bin_dir):
    for root, dirs, files in os.walk(bin_dir):
        for file in files:
            if file.endswith(('.exe', '.dll')):
                src_path = os.path.join(root, file)
                rel_path = os.path.relpath(root, spec_dir)
                ffmpeg_binaries.append((src_path, rel_path))

# 获取 Whisper 资源文件路径
whisper_dir = os.path.dirname(whisper.__file__)
whisper_assets = os.path.join(whisper_dir, 'assets')
whisper_datas = []
if os.path.exists(whisper_assets):
    for root, dirs, files in os.walk(whisper_assets):
        for file in files:
            src_path = os.path.join(root, file)
            rel_path = os.path.relpath(root, whisper_dir)
            whisper_datas.append((src_path, os.path.join('whisper', rel_path)))

# 打包配置
a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=ffmpeg_binaries,
    datas=whisper_datas,
    hiddenimports=[
        'whisper',
        'whisper.audio',
        'whisper.decoding',
        'whisper.tokenizer',
        'whisper.transcribe',
        'whisper.utils',
        'httpx',
        'httpcore',
        'numpy',
        'torch',
        'tiktoken',
        'tiktoken_ext',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter.test',
        'matplotlib',
        'scipy',
        'pandas',
        'pytest',
        'tensorflow',
        'tensorboard',
        'jupyter',
        'notebook',
        'IPython',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='电商爆款视频分镜生成工具',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # 不显示控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico',  # 可以添加图标文件路径
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='电商爆款视频分镜生成工具',
)
