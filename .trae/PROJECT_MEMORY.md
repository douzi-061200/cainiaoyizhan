# 项目完整对话记忆存档
# 生成时间：2026-06-01
# 用途：新对话开始时导入此文件以保持上下文

## 一、项目基本信息

### 项目名称
电商爆款视频分镜生成工具

### 项目位置
- Windows主项目：`d:\aigc爆款迁移_whm\`
- App目录：`d:\aigc爆款迁移_whm\app\`
- Mac打包目录：`d:\aigc爆款迁移_whm\mac-build\`

### Conda环境
- 环境名称：cainiao
- Python版本：3.12.13
- 环境路径：E:\miniforge\envs\cainiao

### API配置
- EP：ep-20260508213828-7ntjl
- APIKEY：ark-0a0ae159-729d-4b5d-9c2d-a5bf04824ff5-d42e3
- **重要：API Key 不可以上传到 GitHub，不可以泄露**

### 核心功能（已完成）
1. **第一步：DNA生成** - 分析样例视频，提取DNA特征
   - 视频提取音频
   - Whisper语音识别（使用large模型）
   - 场景检测
   - 结构分析
   - 生成DNA JSON文件

2. **第二步：分镜脚本生成** - DNA + 素材视频生成分镜
   - 加载DNA文件
   - 调用LLM生成分镜脚本
   - 输出storyboard.json

3. **第三步：视频生成**（用户已决定不做）

---

## 二、UI开发历史

### v1.0 - 初始版本
- 基础tkinter GUI
- 简单表单输入

### v2.0 - 科技感UI
- 深色主题 #0f0f23
- 霓虹配色 #e94560
- 卡片式布局
- 动态进度条
- 粒子背景动画

### v3.0 - 高分辨率优化
- 启用高DPI感知：`ctypes.windll.shcore.SetProcessDpiAwareness(1)`
- 分辨率：1400x950
- 使用Segoe UI、Microsoft YaHei UI等矢量字体
- 解决字体像素化问题

### v4.0 - 高级UI
- 进一步优化字体渲染
- 使用Cascadia Code等宽字体用于日志
- 更精致的布局

### v5.0 - 自定义边框+优雅动效
- 移除Windows默认标题栏：`overrideredirect(True)`
- 自定义标题栏（可拖拽移动窗口）
- 自定义窗口控制按钮（最小化、最大化、关闭）
- 星云效果背景动画：
  - 80颗闪烁星星（使用正弦波）
  - 3个星云云彩（红、蓝、紫）
- 深空主题：#050510

### v6.0 - KOOK风格UI
- **完全仿照KOOK（Discord）界面设计**
- 左侧图标侧边栏（72px宽）
  - 顶部圆形Logo（A图标）
  - 导航图标：DNA、视频、配置、输出
- 顶部标题栏（48px高）
  - 应用名称 + 版本号
  - 搜索框
  - 状态指示器（绿色圆点 + "就绪"）
  - 窗口控制按钮
- 内容区
  - Discord风格配色：#36393f（主内容），#2f3136（卡片），#202225（侧边栏/输入）
  - 圆角矩形卡片（radius=8）
  - 按钮使用Discord blurple色：#5865f2
  - 输入框深灰色背景
  - 绿色日志输出：#43b581
- 窗口尺寸：1200x800

### v7.0 - 深色高级圆润风格
- 深紫黑主题 `#0a0a0f`
- 卡片 `#1a1a25`，紫色强调 `#6c5ce7`
- 圆角设计：卡片圆角、按钮圆角、标题栏 Logo 圆形
- 交互细节：输入框聚焦紫色高亮、按钮 hover 变色
- 状态指示：标题栏绿色圆点 + 文字状态

### v8.0 - 高级质感UI（深色）
- 深蓝黑背景 `#0d0d0d`
- 紫色强调 `#6c5ce7`
- 精致卡片 + 微妙阴影
- 现代专业感

### v9.0 - 深色高级圆润风格（Canvas绘制）
- 使用Canvas绘制所有UI元素
- 圆角卡片、圆角按钮
- 状态指示器
- 问题：Canvas和Entry控件重叠导致显示问题

### v10.0 - Glassmorphism明亮风格
- **明亮模式**：极浅灰蓝背景 `#F8FAFC` + 白色卡片 `#FFFFFF`
- **科技极简风**：干净清爽，高效生产力工具感
- **配色**：
  - 背景色：`#F8FAFC`
  - 卡片背景：`#FFFFFF`
  - 主强调色：`#3B82F6` 科技蓝
  - 成功色：`#10B981`
  - 错误色：`#EF4444`
  - 主标题：`#1E293B`，次要文字：`#64748B`
- **布局**：左右分栏（左侧70%主工作区 + 右侧30%参数配置）
- **上传区域**：居中虚线边框卡片，带云上传图标，悬停变主色高亮
- **底部控制栏**：固定显示进度条、状态文字、"▶ 开始生成"主按钮
- **交互**：上传区域悬停边框变蓝、按钮悬停变深色

### v10.1 - 修复版
- 修复最大化按钮偏小（统一40x30矩形区域）
- 自定义提示移到产品参数卡片内
- 底部栏高度从70增加到82，"就绪"文字显示完整
- 最小化使用withdraw() + 底部恢复气泡

### v10.2 - 布局优化版
- 使用标准tkinter控件替代Canvas绘制
- 避免Canvas和Entry重叠
- 所有元素使用Frame布局
- 底部栏高度82，进度条和状态文字可见

### v11.0 - 纯Frame布局（无重叠）
- 完全使用Frame、Label、Entry、Button标准控件
- 无Canvas绘制，避免重叠问题
- 左侧上传区 + 右侧侧边栏 + 底部控制栏
- 所有文字和按钮显示完整

### v12.0 - 深色渐变 + 圆角设计
- **深色渐变背景**：深蓝紫色渐变（`#0c0c1d` → `#13132b` → `#1a1a3a`）
- **圆角按钮**："开始生成"按钮圆角矩形（半径10px）
- **圆角进度条**：圆角矩形（半径3px）
- **深色配色**：
  - 卡片背景：`#1c1c3a`
  - 输入框：`#14142e`
  - 主色调：`#7c3aed`（紫色）
- **问题**：渐变Canvas覆盖所有UI元素导致黑屏

### v13.0 - 动态布局修复版
- **修复渐变问题**：移除覆盖式Canvas，使用solid深色背景
- **动态布局**：标题栏和底部栏元素基于实时窗口宽度计算位置
- **最大化修复**：切换时调用`_redraw()`重新绘制所有canvas元素
- **窗口控制按钮**：
  - 位置：`w - 150`，按钮宽度40px，间距44px
  - 图标：Segoe UI字体（─ □ ✕）
  - hover效果：普通按钮变`#2a2a4a`，关闭按钮变红色
- **底部栏**：高度90px，防止文字截断
- **Fallback机制**：初始绘制时窗口宽度<100则使用INIT_W(1200)
- **延迟重绘**：`root.after(200, self._redraw)`确保正确尺寸

### v13.1 - 双上传框版
- 移除原有的单个拖拽/点击上传视频框
- 新增两个独立的上传框：样例视频上传框 + 素材视频上传框
- 将输入框光标颜色改为白色
- 界面布局：左侧主区域上方两个并排的上传卡片框

---

## 三、当前版本功能总览 (v17.8)

### 核心功能
1. ✅ 拖拽/点击上传视频，卡片显示文件路径
2. ✅ 视频路径同步显示在"预览"按钮左侧的文本框内
3. ✅ 每个上传卡片有"✕ 取消选择"按钮清除已选视频
4. ✅ "预览"按钮用系统播放器打开视频
5. ✅ API Key 输入框使用星号掩码保护隐私

### 生成相关
6. ✅ 开始生成时按钮变为黯淡的"正在生成中，按下按钮停止生成"
7. ✅ 生成过程中可随时点击按钮停止
8. ✅ 产物输出路径：`用户指定路径/产品名称/`（产品名称由用户输入框决定）

### 其他
9. ✅ 历史记录管理（基于 history.json）
10. ✅ 本地配置持久化（settings.json）
11. ✅ 应用自定义图标（图标.jpg → icon.ico）
12. ✅ 修复组件销毁后的 NoneType 错误

---

## 四、文件结构

### 核心模块（app目录）
```
app/
── main.py                          # GUI主入口（v17.8 修复NoneType错误版）
── sample_analysis_pipeline.py      # DNA生成核心模块
├── script_generator.py              # 分镜脚本生成模块
├── icon.ico                         # 应用图标
├── settings.json                    # 本地配置文件
├── history.json                     # 历史记录文件
├── build.spec                       # PyInstaller打包配置
├── installer.iss                    # Inno Setup安装脚本
└── installer_output/                # 安装包输出目录
```

### 打包输出
- Windows安装包：`app\installer_output\AIGC爆款分镜生成工具_v1.0_Setup.exe` (257.06 MB)
- Mac打包文件：`mac-build\` 目录（包含所有源码+打包脚本）

---

## 五、打包流程

### Windows版本（已完成）
1. 使用PyInstaller打包成.exe
   ```powershell
   conda activate cainiao
   cd d:\aigc爆款迁移_whm\app
   pyinstaller --noconfirm build.spec
   ```
2. 使用Inno Setup生成安装包
   ```powershell
   & 'D:\develop\Inno Setup 6\ISCC.exe' 'd:\aigc爆款迁移_whm\app\installer.iss'
   ```
3. Inno Setup安装路径：`D:\develop\Inno Setup 6\`
4. 图标配置：`app\icon.ico`（从图标.jpg转换）

### 图标说明
- exe图标：已在PyInstaller打包时嵌入（`build.spec` 中 `icon='icon.ico'`）
- 安装包图标：已在Inno Setup配置中设置（`SetupIconFile=icon.ico`）
- 快捷方式图标：Windows会自动从exe提取图标（可能需要刷新图标缓存）

---

## 六、运行方式

### 开发环境运行
```powershell
conda activate cainiao
cd d:\aigc爆款迁移_whm\app
python main.py
```

### 用户使用
1. 双击`AIGC爆款分镜生成工具_v1.0_Setup.exe`
2. 选择安装路径（默认C:\Program Files\AIGC爆款分镜生成工具）
3. 安装完成后双击桌面快捷方式运行
4. 填写API Key、模型、上传视频
5. 点击"开始生成"

---

## 七、关键代码片段

### 动态布局核心
```python
def _ww(self):
    return self.root.winfo_width()

def _draw_title(self, c):
    w = self._ww()
    if w < 100:
        w = self.INIT_W
    # 所有元素基于w动态计算位置
    
def _redraw(self):
    self._draw_title(self.tc)
    self._draw_bottom(self.bc)
```

### 产品名输出文件夹
```python
# 根据产品名称创建输出子文件夹
product_name = self.prod_name.get().strip()
# 过滤 placeholder 值
placeholders = ["如：智能扫地机器人", "如：自动避障,超长续航,静音设计",
              "如：科技感、温馨家庭风", "补充说明或特殊要求（可选）"]
if not product_name or product_name in placeholders:
    product_name = "未命名产品"

base_dir = self.out_dir.get()
out = os.path.join(base_dir, product_name)
os.makedirs(out, exist_ok=True)
```

### 停止生成功能
```python
def _start_or_stop(self):
    if self.running:
        # 停止生成
        if messagebox.askokcancel("确认", "确定要停止生成吗？", parent=self.root):
            self.running = False
            self._prog(0, "已停止")
    else:
        self._start()
```

---

## 八、已知问题和解决方案

### 问题1：NoneType对象错误
- **现象**：`'NoneType' object has no attribute 'write'`
- **原因**：`trace_add` 回调函数在组件被销毁后仍然尝试操作组件
- **解决**：为所有 `trace_add` 回调函数添加 `try-except` 异常处理

### 问题2：Python循环变量闭包问题
- **现象**：只有最后一个文本框能正确更新路径
- **原因**：循环中 `trace_add` 回调中的变量被覆盖
- **解决**：使用默认参数捕获当前迭代的对象（`txt=t, v=var`）

### 问题3：Canvas覆盖UI元素
- **现象**：使用`pack(fill=tk.BOTH, expand=True)`的Canvas会覆盖所有其他控件
- **解决**：使用`place(x=0, y=0)` + `lower()`将Canvas置于底层，或改用solid背景色

### 问题4：最大化后元素位置错误
- **现象**：窗口最大化后，标题栏按钮和底部栏元素位置不对
- **解决**：使用动态布局，基于`winfo_width()`实时计算位置，最大化后调用`_redraw()`重绘

### 问题5：初始窗口宽度为1
- **现象**：`winfo_width()`在窗口渲染前返回1，导致元素位置计算错误
- **解决**：添加fallback机制（宽度<100时使用INIT_W），并添加`after(200, _redraw)`延迟重绘

### 问题6：快捷方式图标不更新
- **现象**：安装后桌面快捷方式仍显示默认图标
- **原因**：Windows图标缓存未刷新
- **解决**：刷新Windows资源管理器或手动清除图标缓存

---

## 九、依赖列表

```
pyinstaller>=6.0.0
openai-whisper
torch
torchaudio
numpy
tiktoken
httpx
moviepy
pillow
tqdm
tkinterdnd2-universal
```

---

## 十、重要提醒

1. **API Key保密** - 不要将API Key硬编码到代码中，不要上传到GitHub
2. **Whisper模型** - 使用large模型获得更好的中文识别准确率
3. **FFmpeg内置** - 已将Windows版FFmpeg打包到应用中
4. **安装工具** - Inno Setup安装在`D:\develop\Inno Setup 6\`
5. **项目记忆实时更新** - 每次对话结束后，自动将对话内容追加到本文件

---

## 十一、版本更新记录

### v17.8 - 修复NoneType错误版（2026-06-02）
- 修复 `'NoneType' object has no attribute 'write'` 错误
- 为所有 `trace_add` 回调添加 try-except 异常处理
- 修复位置：_sentry、_entry_masked、文件路径输入行、上传卡片

### v17.7 - 产品名输出文件夹版（2026-06-02）
- 产物在用户指定的输出路径下生成以产品名称命名的子文件夹
- 过滤 placeholder 值，空产品名默认为"未命名产品"

### v17.6 - API Key 密码掩码版（2026-06-02）
- API Key 输入框使用星号掩码显示，保护用户隐私
- 新增 `_entry_masked` 方法，使用 tk.Entry 替代 tk.Text

### v17.5 - 停止生成功能版（2026-06-02）
- 生成中时按钮变为黯淡的"正在生成中，按下按钮停止生成"
- 用户可随时点击按钮停止生成
- 按钮状态随生成进度自动切换

### v17.4 - 取消选择功能版（2026-06-02）
- 上传卡片新增"✕ 取消选择"按钮
- 点击清除已选择的视频

### v17.3 - 文本框路径显示最终修复版（2026-06-02）
- 修复循环变量闭包问题
- 同时捕获 txt 和 v（var）到函数默认参数

### v17.2 - 文本框路径显示修复版（2026-06-02）
- 修复文本框路径显示闭包问题
- 使用默认参数捕获当前迭代的 t 对象

### v17.1 - 上传卡片路径显示版（2026-06-02）
- 拖拽上传卡片添加文件路径显示
- 使用 StringVar.trace_add() 自动更新
- 修复拖拽多个文件时的逻辑

### v17.0 - 去除登录系统版（2026-06-02）
- 移除用户认证系统
- 恢复使用 settings.json 和 history.json
- 删除 app/auth/ 目录

---

### v17.9 - 跨平台兼容版 + Mac打包系统（2026-06-02）
- 代码跨平台兼容性修复：
  - 移除Windows特有的ctypes.windll直接调用，改用platform.system()判断
  - 视频预览功能从os.startfile改为跨平台的subprocess调用（Windows用os.startfile，Mac用open，Linux用xdg-open）
  - 导入platform和subprocess模块替代ctypes
- 新增Mac完整打包支持：
  - `build_mac.spec` - Mac版PyInstaller配置文件，包含tkinterdnd2资源打包
  - `build_mac.sh` - Mac自动打包shell脚本（含环境自动检测和FFmpeg获取）
  - `bin_mac/` 目录 - 用于放置Mac版ffmpeg/ffprobe可执行文件
  - `MAC_BUILD_GUIDE.md` - 详细Mac打包说明文档
- 版本号更新为v17.9，支持Windows/Mac双平台运行

---

### v18.0 - 素材视频完整解析 + 4大核心Skill融合版（2026-06-08）
- 新增素材视频完整解析流水线 `material_analysis_pipeline.py`：
  - 对素材视频进行全方位智能解析
  - 步骤1：音频转写，识别素材视频里的所有旁白语音
  - 步骤2：视觉大模型分析关键帧
  - 步骤3：融合生成完整素材DNA（包含所有可用素材清单、产品信息、视觉风格、音频上下文关联）
- 增强版 `script_generator.py`：
  - 新增对完整素材DNA的支持
  - 将素材智能分析结果作为最高优先级信息源传入LLM
  - 强制优先使用素材里的真实画面，不再凭空想象
  - 自动继承素材的视觉风格、主色调、品牌调性
- 新增完整整合全流程演示脚本 `full_pipeline_demo.py`：
  - 一键完成：样例视频 → 样例DNA + 素材视频 → 素材DNA → 融合生成分镜脚本
- 新增 4大核心 Skill 体系融合：
  1. **material_transfer_skill** - 素材迁移智能评估：
     - 解析分镜脚本，提取5大槽位画面需求
     - 智能评估素材充足度（0-100分）
     - 自动找出缺失槽位，生成具体可执行的补全方案
     - 5种补全策略：现有素材重组/包装/字幕/AIGC/结构重排
  2. **scene_detector_skill** - 电商短视频风格分析：
     - 判定5大情绪风格分类
     - 逐个镜头分析其在视频中的营销作用
  3. **structure_analysis_skill** - 带货文案结构与策略解析：
     - 精准切分Hook/Selling Point/CTA三段式结构
     - 自动匹配爆款策略类型标签库
  4. **material_analyzer_skill** - 电商产品视觉分析：
     - 自动从图片/视频关键帧提取产品信息和卖点
     - 推荐最佳用途和放置位置
- 新增统一 Skill 管理中心 `skill_manager.py`：
  - 集中式注册管理所有Skill
  - 提供统一的调用入口
  - 预留扩展接口，未来可无缝接入更多能力

---

**存档完成时间**：2026-06-08
**最后版本**：v18.0（4大核心Skill融合版）
**新增大文件**：
- `material_analysis_pipeline.py`
- `material_transfer_skill.py`
- `full_pipeline_demo.py`
- `skill_manager.py`
**状态**：4大Skill已全部融合进入项目，素材视频可完整深度解析

---

## 十二、重要变更

### 2026-06-10 - 停止Mac端开发
- 之后的开发不再维护Mac版本
- 仅需关注Windows版本的开发和打包
- Mac打包目录 `mac-build/` 和 `mac/` 目录不再需要更新同步
