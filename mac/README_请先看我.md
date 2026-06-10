# 🎬 AIGC爆款分镜生成工具 - Mac版打包包

## 一句话开始
👉 **打开终端，进入这个文件夹，然后运行：**
```bash
chmod +x 一键运行打包.command
./一键运行打包.command
```
就这么简单！脚本会全自动完成所有安装和打包工作。

---

## 📦 文件夹内容说明

| 文件/文件夹 | 说明 |
|------------|------|
| README_请先看我.md | 就是这个文件！先读我 |
| 一键运行打包.command | 【最重要】一键自动安装+打包脚本 |
| main.py | GUI主程序文件 |
| *.py | 其他所有核心功能模块 |
| build_mac.spec | PyInstaller打包配置 |
| requirements.txt | Python依赖清单 |
| bin_mac/ | 放mac版ffmpeg的目录（脚本会自动处理） |
| resources/ | 图标资源目录 |

---

## 🚀 详细步骤（3步搞定）

### 第1步：把整个 mac-build 文件夹 复制到你的 Mac 电脑上

随便放哪里都可以，比如「下载」文件夹或者「应用程序」文件夹

### 第2步：打开终端，进入这个文件夹

操作方法：
1. 打开「启动台」→「其他」→「终端」
2. 用 cd 命令进入文件夹，例如：
   ```bash
   cd /Users/你的用户名/Downloads/mac-build
   ```
   （或者更简单：在Finder中右键点击 mac-build 文件夹 → 选择「服务」→「位于终端中打开」）

### 第3步：给脚本加执行权限，然后运行
在终端输入：
```bash
chmod +x 一键运行打包.command
./一键运行打包.command
```

然后坐和放宽，脚本会自动：
- 检测/安装 Homebrew
- 检测/安装 Miniconda（Python环境）
- 安装所有需要的Python库（PyTorch, Whisper等）
- 下载FFmpeg
- 调用PyInstaller打包成 .app 应用

---

## ✨ 打包成功后的产物

生成好的 Mac 应用在：
```
dist/AIGC爆款分镜生成工具.app
```

### 首次运行注意事项
1. 右键点击 `.app` 文件，选择「打开」
2. 如果系统提示「无法打开，因为来自身份不明的开发者」，没关系：
   - 打开「系统设置」→「隐私与安全性」
   - 往下滑，会看到一个提示「已阻止使用...」
   - 点击「仍要打开」，输入你的Mac密码确认即可

---

## ⚠️ 系统要求
- macOS 10.14 (Mojave) 或更新版本
- 支持 Intel Mac 和 Apple Silicon (M1/M2/M3) Mac
- 需要稳定的网络连接（要下载Python包，大约几百MB）

---

## 🔧 万一出问题？

### 问题1：提示 command not found
检查你是否在正确的文件夹里，用 `ls` 命令查看当前目录的文件，确认能看到 `一键运行打包.command`

### 问题2：网络下载慢
建议连个稳定的代理/加速网络，PyTorch包比较大

### 问题3：应用打开后闪退
右键点击终端，直接运行 `conda activate cainiao` 然后 `python main.py` 看看报错信息

---

## 📝 版本信息
- 工具版本：v17.9 跨平台版
- Python版本：3.12
- 最后更新：2026-06-02
