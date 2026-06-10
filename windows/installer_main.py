"""
电商爆款视频分镜生成工具 - 安装程序
这个程序本身就是安装包，运行后会解压并安装软件
"""
import os
import sys
import zipfile
import tempfile
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

class InstallerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("电商爆款视频分镜生成工具 - 安装程序")
        self.root.geometry("600x500")
        self.root.resizable(False, False)
        
        self.install_path = tk.StringVar(value=r"C:\Program Files\电商爆款视频分镜生成工具")
        self.setup_ui()
    
    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        ttk.Label(main_frame, text="🎬 电商爆款视频分镜生成工具 v1.0", font=("", 16, "bold")).pack(pady=(0, 10))
        
        # 分隔线
        ttk.Separator(main_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        # 安装路径
        path_frame = ttk.LabelFrame(main_frame, text="安装路径", padding="10")
        path_frame.pack(fill=tk.X, pady=10)
        
        ttk.Entry(path_frame, textvariable=self.install_path).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(path_frame, text="浏览...", command=self.browse_path).pack(side=tk.RIGHT)
        
        # 安装信息
        info_frame = ttk.LabelFrame(main_frame, text="安装信息", padding="10")
        info_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        info_text = """
本安装程序将安装以下内容：

✅ 电商爆款视频分镜生成工具主程序
✅ FFmpeg 视频处理工具（内置）
✅ 所有必需的依赖库（torch、whisper等）
✅ 桌面和开始菜单快捷方式
✅ 卸载程序

系统要求：
- Windows 10/11 64位
- 建议 8GB 以上内存
- 建议 5GB 以上可用磁盘空间
        """
        info_label = ttk.Label(info_frame, text=info_text.strip(), justify=tk.LEFT, anchor="w")
        info_label.pack(fill=tk.BOTH, expand=True)
        
        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress = ttk.Progressbar(main_frame, variable=self.progress_var, maximum=100)
        self.progress.pack(fill=tk.X, pady=10)
        
        self.status_label = ttk.Label(main_frame, text="就绪")
        self.status_label.pack()
        
        # 按钮
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=10)
        
        self.install_btn = ttk.Button(btn_frame, text="🚀 开始安装", command=self.start_install)
        self.install_btn.pack(side=tk.RIGHT, padx=5)
        
        self.cancel_btn = ttk.Button(btn_frame, text="❌ 取消", command=self.root.destroy)
        self.cancel_btn.pack(side=tk.RIGHT, padx=5)
    
    def browse_path(self):
        path = filedialog.askdirectory(title="选择安装路径")
        if path:
            self.install_path.set(os.path.join(path, "电商爆款视频分镜生成工具"))
    
    def start_install(self):
        self.install_btn.config(state=tk.DISABLED)
        self.status_label.config(text="正在安装...")
        
        install_dir = self.install_path.get()
        
        try:
            # 创建安装目录
            self.status_label.config(text="正在创建安装目录...")
            self.progress_var.set(10)
            self.root.update()
            
            if not os.path.exists(install_dir):
                os.makedirs(install_dir)
            
            # 查找资源中的 zip 文件
            self.status_label.config(text="正在解压文件...")
            self.progress_var.set(30)
            self.root.update()
            
            # 获取资源路径
            if getattr(sys, 'frozen', False):
                # 打包后
                base_path = os.path.dirname(sys.executable)
            else:
                # 开发环境
                base_path = os.path.dirname(os.path.abspath(__file__))
            
            # 查找 zip 文件
            zip_file = os.path.join(base_path, "app_data.zip")
            if not os.path.exists(zip_file):
                # 尝试在当前目录
                zip_file = os.path.join(os.getcwd(), "app_data.zip")
            
            if os.path.exists(zip_file):
                with zipfile.ZipFile(zip_file, 'r') as zf:
                    files = zf.namelist()
                    total = len(files)
                    for i, file in enumerate(files):
                        zf.extract(file, install_dir)
                        progress = 30 + (i / total) * 50
                        self.progress_var.set(progress)
                        if i % 100 == 0:
                            self.status_label.config(text=f"正在解压... {i}/{total}")
                            self.root.update()
            else:
                # 尝试从 dist 目录复制
                dist_dir = os.path.join(base_path, "dist", "电商爆款视频分镜生成工具")
                if not os.path.exists(dist_dir):
                    dist_dir = os.path.join(os.path.dirname(base_path), "dist", "电商爆款视频分镜生成工具")
                
                if os.path.exists(dist_dir):
                    import shutil
                    for item in os.listdir(dist_dir):
                        s = os.path.join(dist_dir, item)
                        d = os.path.join(install_dir, item)
                        if os.path.isdir(s):
                            shutil.copytree(s, d, dirs_exist_ok=True)
                        else:
                            shutil.copy2(s, d)
                else:
                    messagebox.showerror("错误", "未找到安装文件！")
                    return
            
            # 创建快捷方式
            self.status_label.config(text="正在创建快捷方式...")
            self.progress_var.set(85)
            self.root.update()
            
            self.create_shortcut(install_dir)
            
            # 创建卸载程序
            self.progress_var.set(95)
            self.root.update()
            
            self.create_uninstaller(install_dir)
            
            # 完成
            self.progress_var.set(100)
            self.status_label.config(text="安装完成！")
            
            messagebox.showinfo("安装完成", f"安装成功！\n\n安装路径：{install_dir}")
            
            # 询问是否运行
            if messagebox.askyesno("安装完成", "是否立即运行程序？"):
                exe_path = os.path.join(install_dir, "电商爆款视频分镜生成工具.exe")
                if os.path.exists(exe_path):
                    os.startfile(exe_path)
            
            self.root.destroy()
            
        except Exception as e:
            messagebox.showerror("安装失败", f"安装过程中出现错误：\n{str(e)}")
            self.install_btn.config(state=tk.NORMAL)
            self.status_label.config(text="安装失败")
    
    def create_shortcut(self, install_dir):
        """创建快捷方式"""
        import ctypes
        import sys
        
        # 使用 PowerShell 创建快捷方式
        ps_script = f"""
$WshShell = New-Object -ComObject WScript.Shell

# 桌面快捷方式
$DesktopPath = [Environment]::GetFolderPath("Desktop")
$Shortcut = $WshShell.CreateShortcut("$DesktopPath\\电商爆款视频分镜生成工具.lnk")
$Shortcut.TargetPath = "{install_dir}\\电商爆款视频分镜生成工具.exe"
$Shortcut.WorkingDirectory = "{install_dir}"
$Shortcut.Save()

# 开始菜单快捷方式
$StartMenuPath = [Environment]::GetFolderPath("Programs")
$Shortcut = $WshShell.CreateShortcut("$StartMenuPath\\电商爆款视频分镜生成工具.lnk")
$Shortcut.TargetPath = "{install_dir}\\电商爆款视频分镜生成工具.exe"
$Shortcut.WorkingDirectory = "{install_dir}"
$Shortcut.Save()
"""
        subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-Command", ps_script], 
                      capture_output=True)
    
    def create_uninstaller(self, install_dir):
        """创建卸载程序"""
        uninstall_content = f"""@echo off
echo 正在卸载 电商爆款视频分镜生成工具...
rmdir /s /q "{install_dir}"
echo 卸载完成！
pause
"""
        uninstall_path = os.path.join(install_dir, "uninstall.bat")
        with open(uninstall_path, 'w', encoding='utf-8') as f:
            f.write(uninstall_content)

def main():
    # 检查是否以管理员身份运行
    try:
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
    except:
        is_admin = False
    
    root = tk.Tk()
    app = InstallerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
