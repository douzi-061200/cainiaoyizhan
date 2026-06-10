"""
创建安装程序脚本
这个脚本会被 PyInstaller 打包成一个独立的 exe 安装包
"""
import os
import sys
import zipfile
import tempfile
import subprocess
import shutil

def get_resource_path(filename):
    if getattr(sys, 'frozen', False):
        base_path = os.path.dirname(sys.executable)
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, filename)

def main():
    print("=" * 50)
    print("AIGC Setup")
    print("=" * 50)
    print()
    
    installer_zip = get_resource_path("app_data.zip")
    
    if not os.path.exists(installer_zip):
        print("Error: Installer data not found!")
        input("Press Enter to exit...")
        return
    
    zip_size_mb = os.path.getsize(installer_zip) / 1024 / 1024
    print("Found installer data (%.1f MB)" % zip_size_mb)
    print()
    
    install_dir = os.path.join(os.environ.get("ProgramFiles", "C:\\Program Files"), "AIGCApp")
    print("Default install path: " + install_dir)
    print()
    
    user_input = input("Enter install path (press Enter for default): ")
    if user_input.strip():
        install_dir = user_input.strip()
    
    print()
    print("Installing to: " + install_dir)
    print()
    
    if not os.path.exists(install_dir):
        os.makedirs(install_dir)
    
    print("Extracting files...")
    
    with zipfile.ZipFile(installer_zip, 'r') as zf:
        zf.extractall(install_dir)
    
    print()
    print("=" * 50)
    print("Installation Complete!")
    print("=" * 50)
    print()
    print("Install path: " + install_dir)
    print()
    
    print("Creating desktop shortcut...")
    try:
        import win32com.client
        shell = win32com.client.Dispatch("WScript.Shell")
        desktop = shell.SpecialFolders("Desktop")
        shortcut = shell.CreateShortcut(os.path.join(desktop, "AIGCApp.lnk"))
        shortcut.TargetPath = os.path.join(install_dir, "AIGCApp.exe")
        shortcut.WorkingDirectory = install_dir
        shortcut.Save()
    except:
        ps1_cmd = """$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut([Environment]::GetFolderPath('Desktop') + '\\AIGCApp.lnk'); $Shortcut.TargetPath = '%s'; $Shortcut.WorkingDirectory = '%s'; $Shortcut.Save()""" % (
            os.path.join(install_dir, "AIGCApp.exe"), install_dir
        )
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps1_cmd], 
                      capture_output=True)
    
    print("Creating start menu shortcut...")
    try:
        import win32com.client
        shell = win32com.client.Dispatch("WScript.Shell")
        start_menu = shell.SpecialFolders("Programs")
        shortcut = shell.CreateShortcut(os.path.join(start_menu, "AIGCApp.lnk"))
        shortcut.TargetPath = os.path.join(install_dir, "AIGCApp.exe")
        shortcut.WorkingDirectory = install_dir
        shortcut.Save()
    except:
        ps1_cmd = """$WshShell = New-Object -comObject WScript.Shell; $StartMenuPath = [Environment]::GetFolderPath('Programs'); $Shortcut = $WshShell.CreateShortcut($StartMenuPath + '\\AIGCApp.lnk'); $Shortcut.TargetPath = '%s'; $Shortcut.WorkingDirectory = '%s'; $Shortcut.Save()""" % (
            os.path.join(install_dir, "AIGCApp.exe"), install_dir
        )
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps1_cmd], 
                      capture_output=True)
    
    print("Creating uninstaller...")
    uninstall_path = os.path.join(install_dir, "uninstall.bat")
    with open(uninstall_path, 'w') as f:
        f.write('@echo off\n')
        f.write('echo Uninstalling AIGCApp...\n')
        f.write('rmdir /s /q "%s"\n' % install_dir)
        f.write('echo Uninstall complete!\n')
        f.write('pause\n')
    
    print()
    print("Success!")
    print()
    
    run_now = input("Run now? (Y/N): ")
    if run_now.upper() == 'Y':
        exe_path = os.path.join(install_dir, "AIGCApp.exe")
        if os.path.exists(exe_path):
            os.startfile(exe_path)
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
