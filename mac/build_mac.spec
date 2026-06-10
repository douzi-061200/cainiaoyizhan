# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller 打包配置文件
用于将 AIGC爆款分镜生成工具 打包成 macOS 应用程序
"""

# 项目名称
project_name = "AIGC爆款分镜生成工具"

# 获取 FFmpeg 可执行文件路径（如果存在）
import os
import sys
import whisper
spec_dir = os.path.dirname(SPEC) if 'SPEC' in dir() else os.getcwd()

# 处理 bin 目录中的FFmpeg二进制文件
bin_dir = os.path.join(spec_dir, 'bin_mac')
ffmpeg_binaries = []
if os.path.exists(bin_dir):
    for root, dirs, files in os.walk(bin_dir):
        for file in files:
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

# tkinterdnd2 资源文件路径
try:
    import tkinterdnd2
    tkdnd_dir = os.path.dirname(tkinterdnd2.__file__)
    tkdnd_datas = []
    for root, dirs, files in os.walk(tkdnd_dir):
        for file in files:
            if file.endswith(('.tkl', '.py', '.so', '.dylib')):
                src_path = os.path.join(root, file)
                rel_path = os.path.relpath(root, tkdnd_dir)
                tkdnd_datas.append((src_path, os.path.join('tkinterdnd2', rel_path)))
except ImportError:
    tkdnd_datas = []

# 合并所有datas
all_datas = whisper_datas + tkdnd_datas

# 打包配置
a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=ffmpeg_binaries,
    datas=all_datas,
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
        'tkinterdnd2',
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
    cipher=None,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=project_name,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='resources/icon.icns',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name=project_name,
)

# macOS app bundle
app = BUNDLE(
    coll,
    name=f'{project_name}.app',
    icon='resources/icon.icns',
    bundle_identifier='com.aigc.storyboardtool',
    info_plist={
        'CFBundleName': project_name,
        'CFBundleDisplayName': project_name,
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'NSHighResolutionCapable': True,
        'LSUIElement': False,
    },
)
