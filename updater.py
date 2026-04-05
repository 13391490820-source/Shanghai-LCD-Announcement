"""
LCD报站系统自动更新模块
支持检查更新、下载更新、应用更新
"""

import os
import sys
import json
import urllib.request
import urllib.error
import zipfile
import shutil
import tempfile
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time

# 当前版本号
CURRENT_VERSION = "2.5.0.0405"

def get_current_version():
    """获取当前版本号"""
    return CURRENT_VERSION

def compare_versions(v1, v2):
    """
    比较两个版本号
    返回: 1(v1>v2), 0(v1=v2), -1(v1<v2)
    """
    def normalize(v):
        parts = v.replace('V', '').replace('v', '').split('.')
        return [int(x) for x in parts]
    
    n1 = normalize(v1)
    n2 = normalize(v2)
    
    for i in range(max(len(n1), len(n2))):
        x1 = n1[i] if i < len(n1) else 0
        x2 = n2[i] if i < len(n2) else 0
        if x1 > x2:
            return 1
        elif x1 < x2:
            return -1
    return 0

class UpdateDialog:
    """更新提示对话框"""
    def __init__(self, parent, version_info, on_update, on_skip):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("发现新版本")
        self.dialog.geometry("450x350")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.on_update = on_update
        self.on_skip = on_skip
        
        # 版本信息
        current_ver = version_info.get('current_version', '未知')
        new_ver = version_info.get('version', '未知')
        
        # 标题
        title_label = tk.Label(
            self.dialog, 
            text="🎉 发现新版本！", 
            font=("微软雅黑", 16, "bold"),
            fg="#4CAF50"
        )
        title_label.pack(pady=15)
        
        # 版本信息框架
        info_frame = tk.Frame(self.dialog, padx=20, pady=10)
        info_frame.pack(fill=tk.X)
        
        tk.Label(info_frame, text=f"当前版本: V{current_ver}", font=("微软雅黑", 10)).pack(anchor=tk.W)
        tk.Label(info_frame, text=f"最新版本: V{new_ver}", font=("微软雅黑", 10), fg="#FF5722").pack(anchor=tk.W, pady=5)
        
        # 更新内容
        tk.Label(self.dialog, text="更新内容:", font=("微软雅黑", 10, "bold")).pack(anchor=tk.W, padx=20, pady=(10, 5))
        
        # 更新日志文本框
        changelog = version_info.get('changelog', '暂无更新说明')
        text_widget = tk.Text(self.dialog, height=8, width=50, font=("微软雅黑", 9))
        text_widget.pack(padx=20, pady=5)
        text_widget.insert(tk.END, changelog)
        text_widget.config(state=tk.DISABLED)
        
        # 按钮框架
        btn_frame = tk.Frame(self.dialog, pady=15)
        btn_frame.pack()
        
        tk.Button(
            btn_frame, 
            text="立即更新", 
            width=12, 
            bg="#4CAF50", 
            fg="white",
            font=("微软雅黑", 10, "bold"),
            command=self._on_update
        ).pack(side=tk.LEFT, padx=10)
        
        tk.Button(
            btn_frame, 
            text="稍后提醒", 
            width=12,
            font=("微软雅黑", 10),
            command=self._on_skip
        ).pack(side=tk.LEFT, padx=10)
        
        # 窗口居中
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')
        
    def _on_update(self):
        self.dialog.destroy()
        self.on_update()
        
    def _on_skip(self):
        self.dialog.destroy()
        self.on_skip()

class DownloadDialog:
    """下载进度对话框"""
    def __init__(self, parent):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("下载更新")
        self.dialog.geometry("400x150")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 标题
        self.title_label = tk.Label(
            self.dialog, 
            text="正在下载更新...", 
            font=("微软雅黑", 12, "bold")
        )
        self.title_label.pack(pady=15)
        
        # 进度条
        self.progress = ttk.Progressbar(self.dialog, length=350, mode='determinate')
        self.progress.pack(pady=10)
        
        # 状态标签
        self.status_label = tk.Label(self.dialog, text="准备下载...", font=("微软雅黑", 9))
        self.status_label.pack(pady=5)
        
        # 窗口居中
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')
        
        self.is_cancelled = False
        
    def update_progress(self, value, status_text=None):
        """更新进度"""
        self.progress['value'] = value
        if status_text:
            self.status_label.config(text=status_text)
        self.dialog.update_idletasks()
        
    def set_complete(self, message):
        """设置完成状态"""
        self.title_label.config(text=message)
        self.progress['value'] = 100
        self.status_label.config(text="完成")
        self.dialog.update_idletasks()
        
    def close(self):
        """关闭对话框"""
        self.dialog.destroy()

class AutoUpdateManager:
    """自动更新管理器"""
    def __init__(self, parent):
        self.parent = parent
        self.current_version = None
        self.update_url = None
        self.app_name = "LCD报站系统"
        self.version_info = None
        
    def init(self, current_version, update_url, app_name="LCD报站系统"):
        """初始化更新管理器"""
        self.current_version = current_version
        self.update_url = update_url
        self.app_name = app_name
        
    def check_update(self):
        """
        检查是否有新版本
        返回: (has_update, version_info)
        """
        try:
            # 设置请求超时
            req = urllib.request.Request(
                self.update_url,
                headers={'User-Agent': 'Mozilla/5.0'}
            )
            
            with urllib.request.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode('utf-8'))
                
            # 获取最新版本信息
            latest_version = data.get('version', '')
            
            # 比较版本
            if compare_versions(latest_version, self.current_version) > 0:
                self.version_info = {
                    'current_version': self.current_version,
                    'version': latest_version,
                    'download_url': data.get('download_url', ''),
                    'changelog': data.get('changelog', '暂无更新说明'),
                    'mandatory': data.get('mandatory', False),
                    'file_size': data.get('file_size', 0)
                }
                return True, self.version_info
            else:
                return False, None
                
        except urllib.error.URLError as e:
            print(f"检查更新失败(网络错误): {e}")
            return False, None
        except json.JSONDecodeError as e:
            print(f"检查更新失败(解析错误): {e}")
            return False, None
        except Exception as e:
            print(f"检查更新失败: {e}")
            return False, None
    
    def check_and_prompt(self, silent=False):
        """
        检查更新并提示用户
        silent: 静默模式，无更新时不提示
        """
        has_update, version_info = self.check_update()
        
        if has_update:
            def on_update():
                self._do_update(version_info)
                
            def on_skip():
                print("用户选择跳过本次更新")
                
            UpdateDialog(self.parent, version_info, on_update, on_skip)
        else:
            if not silent:
                messagebox.showinfo("检查更新", "当前已是最新版本！", parent=self.parent)
    
    def _do_update(self, version_info):
        """执行更新"""
        download_url = version_info.get('download_url', '')
        if not download_url:
            messagebox.showerror("更新错误", "下载链接无效！", parent=self.parent)
            return
        
        # 创建下载对话框
        download_dialog = DownloadDialog(self.parent)
        
        # 在新线程中执行下载
        def download_thread():
            try:
                self._download_and_install(download_url, download_dialog, version_info)
            except Exception as e:
                self.parent.after(0, lambda: self._on_download_error(str(e), download_dialog))
        
        threading.Thread(target=download_thread, daemon=True).start()
    
    def _download_and_install(self, download_url, dialog, version_info):
        """下载并安装更新"""
        try:
            # 判断是安装包还是压缩包
            is_installer = download_url.endswith('.exe')
            
            # 创建临时目录
            temp_dir = tempfile.mkdtemp()
            
            if is_installer:
                # 下载安装包
                file_name = 'update_setup.exe'
                file_path = os.path.join(temp_dir, file_name)
            else:
                # 下载压缩包
                file_name = 'update.zip'
                file_path = os.path.join(temp_dir, file_name)
            
            # 下载文件
            self.parent.after(0, lambda: dialog.update_progress(10, "正在连接服务器..."))
            
            req = urllib.request.Request(download_url, headers={'User-Agent': 'Mozilla/5.0'})
            
            with urllib.request.urlopen(req, timeout=60) as response:
                total_size = int(response.headers.get('Content-Length', 0))
                downloaded = 0
                chunk_size = 8192
                
                with open(file_path, 'wb') as f:
                    while True:
                        chunk = response.read(chunk_size)
                        if not chunk:
                            break
                        f.write(chunk)
                        downloaded += len(chunk)
                        
                        if total_size > 0:
                            progress = 10 + int((downloaded / total_size) * 70)
                            status = f"已下载: {downloaded//1024}KB / {total_size//1024}KB"
                            self.parent.after(0, lambda p=progress, s=status: dialog.update_progress(p, s))
            
            self.parent.after(0, lambda: dialog.update_progress(80, "正在准备安装..."))
            
            if is_installer:
                # 运行安装包
                self._run_installer(file_path, dialog)
            else:
                # 解压并替换文件
                self._extract_and_replace(file_path, temp_dir, version_info, dialog)
            
        except Exception as e:
            raise e
    
    def _run_installer(self, installer_path, dialog):
        """运行安装包"""
        self.parent.after(0, lambda: dialog.set_complete("下载完成，即将运行安装程序"))
        
        # 延迟后运行安装包
        self.parent.after(2000, lambda: self._execute_installer(installer_path))
    
    def _execute_installer(self, installer_path):
        """执行安装包"""
        try:
            # 关闭当前程序
            self.parent.quit()
            
            # 运行安装包（静默安装）
            subprocess.Popen(
                [installer_path, '/S'],
                shell=False
            )
            
            # 退出当前程序
            sys.exit(0)
        except Exception as e:
            messagebox.showerror("更新错误", f"运行安装程序失败: {e}", parent=self.parent)
    
    def _extract_and_replace(self, zip_path, temp_dir, version_info, dialog):
        """解压并替换文件（旧方式）"""
        # 解压更新包
        extract_dir = os.path.join(temp_dir, 'extracted')
        os.makedirs(extract_dir, exist_ok=True)
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        
        self.parent.after(0, lambda: dialog.update_progress(90, "正在准备安装..."))
        
        # 获取程序目录
        if getattr(sys, 'frozen', False):
            app_dir = os.path.dirname(sys.executable)
        else:
            app_dir = os.path.dirname(os.path.abspath(__file__))
        
        # 创建更新脚本
        self._create_update_script(extract_dir, app_dir, version_info)
        
        self.parent.after(0, lambda: dialog.set_complete("下载完成，即将安装更新"))
        
        # 延迟后执行更新
        self.parent.after(2000, lambda: self._execute_update(app_dir))
    
    def _create_update_script(self, source_dir, target_dir, version_info):
        """创建更新脚本"""
        script_content = f'''@echo off
chcp 65001 >nul
echo 正在安装更新，请稍候...
timeout /t 2 /nobreak >nul

:: 关闭主程序
taskkill /f /im "LCD报站系统.exe" 2>nul
taskkill /f /im "python.exe" 2>nul
timeout /t 1 /nobreak >nul

:: 备份当前版本
if not exist "{target_dir}\\backup" mkdir "{target_dir}\\backup"
xcopy "{target_dir}\\*.*" "{target_dir}\\backup\\" /s /e /y /q 2>nul

:: 复制新文件
xcopy "{source_dir}\\*.*" "{target_dir}\\" /s /e /y /q

:: 更新版本文件
echo {{"version": "{version_info['version']}", "update_time": "{time.strftime('%Y-%m-%d %H:%M:%S')}"}} > "{target_dir}\\version.json"

echo 更新完成！正在启动程序...
timeout /t 1 /nobreak >nul

:: 启动程序
start "" "{target_dir}\\LCD报站系统.exe"

:: 删除临时文件
rmdir /s /q "{source_dir}"
del "%~f0"
'''
        
        script_path = os.path.join(target_dir, 'update.bat')
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(script_content)
    
    def _execute_update(self, app_dir):
        """执行更新脚本"""
        script_path = os.path.join(app_dir, 'update.bat')
        if os.path.exists(script_path):
            # 隐藏地启动更新脚本
            subprocess.Popen(
                ['cmd', '/c', script_path],
                shell=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            # 退出当前程序
            self.parent.quit()
            sys.exit(0)
    
    def _on_download_error(self, error_msg, dialog):
        """下载错误处理"""
        dialog.close()
        messagebox.showerror("更新失败", f"下载更新时出错：\n{error_msg}", parent=self.parent)


class UpdatePublisher:
    """更新发布工具 - 用于创建更新包"""
    
    @staticmethod
    def create_update_package(source_dir, output_dir, version, changelog=""):
        """
        创建更新包
        source_dir: 源程序目录
        output_dir: 输出目录
        version: 版本号
        changelog: 更新日志
        """
        try:
            # 确保输出目录存在
            os.makedirs(output_dir, exist_ok=True)
            
            # 创建更新包文件名
            zip_filename = f"LCD报站系统_v{version}.zip"
            zip_path = os.path.join(output_dir, zip_filename)
            
            # 创建ZIP文件
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(source_dir):
                    # 排除不需要的文件
                    dirs[:] = [d for d in dirs if d not in ['backup', '__pycache__', '.git', 'temp']]
                    
                    for file in files:
                        if file.endswith(('.pyc', '.log', '.tmp')):
                            continue
                        if file == zip_filename:
                            continue
                            
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, source_dir)
                        zipf.write(file_path, arcname)
            
            # 获取文件大小
            file_size = os.path.getsize(zip_path)
            
            # 创建版本信息文件
            version_info = {
                "version": version,
                "changelog": changelog,
                "file_size": file_size,
                "update_time": time.strftime("%Y-%m-%d %H:%M:%S"),
                "download_url": f"https://your-server.com/updates/{zip_filename}"
            }
            
            version_json_path = os.path.join(output_dir, 'version.json')
            with open(version_json_path, 'w', encoding='utf-8') as f:
                json.dump(version_info, f, ensure_ascii=False, indent=2)
            
            print(f"✅ 更新包创建成功！")
            print(f"   文件: {zip_path}")
            print(f"   大小: {file_size // 1024} KB")
            print(f"   版本: {version}")
            
            return True, zip_path, version_json_path
            
        except Exception as e:
            print(f"❌ 创建更新包失败: {e}")
            return False, None, None


# 测试代码
if __name__ == "__main__":
    print(f"当前版本: {get_current_version()}")
    
    # 测试版本比较
    print(f"比较 2.3.0 和 2.3.1: {compare_versions('2.3.0', '2.3.1')}")  # -1
    print(f"比较 2.3.1 和 2.3.0: {compare_versions('2.3.1', '2.3.0')}")  # 1
    print(f"比较 2.3.0 和 2.3.0: {compare_versions('2.3.0', '2.3.0')}")  # 0
