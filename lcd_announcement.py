import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext, colorchooser
import tkinter as tk
import tkinter.font as tkfont
import tkinter.simpledialog as simpledialog
# 强制导入pygame
import pygame
pygame.mixer.init()
PYGAME_AVAILABLE = True

import os
import sys
import json
import re
import traceback
import random
from datetime import datetime
# 尝试导入Pillow，如果失败则使用备用方案
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("警告：Pillow未安装，图片显示功能将不可用。")
    print("请安装Pillow以启用图片显示：pip install Pillow")

import urllib.request
import urllib.error

# 导入自动更新模块（如果存在）
try:
    from updater import AutoUpdateManager, get_current_version
    UPDATE_AVAILABLE = True
except ImportError:
    UPDATE_AVAILABLE = False
    print("提示：未找到更新模块 updater.py，自动更新功能已禁用")

# ========== 路径配置 ==========

# 获取程序运行目录
if getattr(sys, 'frozen', False):
    # 打包成exe的情况
    BASE_DIR = os.path.dirname(sys.executable)
else:
    # 正常运行的情况
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BG_DIR = os.path.join(BASE_DIR, "lcd_backgrounds")          
AUDIO_DIR = os.path.join(BASE_DIR, "audio")                 
LINE_DB_DIR = os.path.join(BASE_DIR, "line_database")
LINE_CONFIG_DIR = os.path.join(BASE_DIR, "line_configs")     # 线路配置保存目录
CONFIG_FILE = os.path.join(BASE_DIR, "lcd_config.json")     # 全局配置保存文件
UPDATE_CONFIG_FILE = os.path.join(BASE_DIR, "update_config.json")  # 更新配置保存文件
INIT_BG_NAME = "初始化.png"
OUT_BG_NAME = "出站进站.png"
ARRIVE_BG_NAME = "出站进站.png"

# 默认更新配置
DEFAULT_UPDATE_CONFIG = {
    "enabled": False,  # 默认禁用自动更新
    "update_url": "",  # 更新服务器地址，为空时不检查更新
    "auto_check": False,  # 启动时是否自动检查
    "last_check": ""  # 上次检查时间
}

def load_update_config():
    """加载更新配置"""
    try:
        if os.path.exists(UPDATE_CONFIG_FILE):
            with open(UPDATE_CONFIG_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
                # 合并默认配置
                for key, value in DEFAULT_UPDATE_CONFIG.items():
                    if key not in config:
                        config[key] = value
                return config
    except Exception as e:
        print(f"加载更新配置失败: {e}")
    return DEFAULT_UPDATE_CONFIG.copy()

def save_update_config(config):
    """保存更新配置"""
    try:
        with open(UPDATE_CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"保存更新配置失败: {e}")
        return False

# 默认配置 - 20个文本框配置项
DEFAULT_CONFIG = {
    "text_box_1": {  # 1：线路名称（非初始化界面显示）
        "font_name": "方正综艺简体",
        "font_size": 30,
        "font_color": "#FFFFFF",
        "bg_color": "#47D45A",
        "x": 591,    # LCD宽度1180的中心位置
        "y": 28,     # 顶部位置
        "anchor": "center"
    },
    "text_box_2": {  # 2：下一站（仅显示名称，无前缀）
        "font_name": "方正综艺简体",
        "font_size": 65,
        "font_color": "#47D45A",
        "bg_color": "#FFFFFF",
        "x": 605,   # 右上角位置
        "y": 140,
        "anchor": "center"
    },
    "text_box_3": {  # 3：公司信息/当前站点
        "font_name": "方正综艺简体",
        "font_size": 30,
        "font_color": "#47D45A",
        "bg_color": "#FFFFFF",
        "x": 249,    # 左上角位置
        "y": 32,
        "anchor": "center"
    },
    "text_box_4": {
        "font_name": "方正综艺简体",
        "font_size": 25,
        "font_color": "#47D45A",
        "bg_color": "#FFFFFF",
        "x": 604,
        "y": 225,
        "anchor": "center"
    },
    "text_box_5": {  # 5：线路终点（仅显示名称，无前缀）
        "font_name": "方正综艺简体",
        "font_size": 30,
        "font_color": "#47D45A",
        "bg_color": "#FFFFFF",
        "x": 954,
        "y": 33,
        "anchor": "center"
    },
    "text_box_6": {  # 6：初始化专用（同步线路名称）
        "font_name": "方正综艺简体",
        "font_size": 40,
        "font_color": "#FFFFFF",
        "bg_color": "#47D45A",
        "x": 837,
        "y": 187,
        "anchor": "center"
    },
    "text_box_7": {  # 7：线路名称2
        "font_name": "方正综艺简体",
        "font_size": 35,
        "font_color": "#FFFFFF",
        "bg_color": "#47D45A",
        "x": 184,
        "y": 32,
        "anchor": "center"
    },
    "text_box_8": {  # 8：公司信息2
        "font_name": "方正综艺简体",
        "font_size": 23,
        "font_color": "#FFFFFF",
        "bg_color": "#47D45A",
        "x": 189,
        "y": 80,
        "anchor": "center"
    },
    "text_box_9": {  # 9：服务热线
        "font_name": "方正综艺简体",
        "font_size": 16,
        "font_color": "#FFFFFF",
        "bg_color": "#47D45A",
        "x": 185,
        "y": 112,
        "anchor": "center"
    },
    "text_box_10": {  # 10：眼
        "font_name": "方正综艺简体",
        "font_size": 16,
        "font_color": "#FFFFFF",
        "bg_color": "#47D45A",
        "x": 185,
        "y": 143,
        "anchor": "center"
    },
    "text_box_11": {  # 11：时间
        "font_name": "方正综艺简体",
        "font_size": 17,
        "font_color": "#FFFFFF",
        "bg_color": "#47D45A",
        "x": 153,
        "y": 250,
        "anchor": "center"
    },
    "text_box_12": {  # 12：时间1
        "font_name": "方正综艺简体",
        "font_size": 17,
        "font_color": "#FFFFFF",
        "bg_color": "#47D45A",
        "x": 260,
        "y": 251,
        "anchor": "center"
    },
    "text_box_13": {  # 13
        "font_name": "方正综艺简体",
        "font_size": 16,
        "font_color": "#FFFFFF",
        "bg_color": "#47D45A",
        "x": 186,
        "y": 211,
        "anchor": "center"
    },
    "text_box_14": {  # 14
        "font_name": "方正综艺简体",
        "font_size": 17,
        "font_color": "#FFFFFF",
        "bg_color": "#47D45A",
        "x": 150,
        "y": 175,
        "anchor": "center"
    },
    "text_box_15": {  # 15
        "font_name": "方正综艺简体",
        "font_size": 17,
        "font_color": "#FFFFFF",
        "bg_color": "#47D45A",
        "x": 260,
        "y": 175,
        "anchor": "center"
    },
    "text_box_16": {  # 16
        "font_name": "方正综艺简体",
        "font_size": 20,
        "font_color": "#ff0000",
        "bg_color": "#FFFFFF",
        "x": 100,
        "y": 175,
        "anchor": "center"
    },
    "text_box_17": {  # 17
        "font_name": "方正综艺简体",
        "font_size": 20,
        "font_color": "#47D45A",
        "bg_color": "#FFFFFF",
        "x": 207,
        "y": 175,
        "anchor": "center"
    },
    "text_box_18": {  # 18
        "font_name": "方正综艺简体",
        "font_size": 20,
        "font_color": "#ff0000",
        "bg_color": "#FFFFFF",
        "x": 100,
        "y": 250,
        "anchor": "center"
    },
    "text_box_19": {  # 19
        "font_name": "方正综艺简体",
        "font_size": 20,
        "font_color": "#47D45A",
        "bg_color": "#FFFFFF",
        "x": 207,
        "y": 250,
        "anchor": "center"
    },
    "text_box_21": {  # 21：5.png界面 - 中文站名1
        "font_name": "方正综艺简体",
        "font_size": 18,
        "font_color": "#BFBFBF",
        "bg_color": "#FFFFFF",
        "x": 280,
        "y": 189,
        "anchor": "center"
    },
    "text_box_22": {  # 22：5.png界面 - 英文站名1
        "font_name": "@方正综艺简体",
        "font_size": 13,
        "font_color": "#BFBFBF",
        "bg_color": "#FFFFFF",
        "x": 280,
        "y": 216,
        "anchor": "center"
    },
    "text_box_23": {  # 23：5.png界面 - 中文站名2
        "font_name": "方正综艺简体",
        "font_size": 30,
        "font_color": "#ED7D31",
        "bg_color": "#FFFFFF",
        "x": 592,
        "y": 207,
        "anchor": "center"
    },
    "text_box_24": {  # 24：5.png界面 - 英文站名2
        "font_name": "@方正综艺简体",
        "font_size": 20,
        "font_color": "#ED7D31",
        "bg_color": "#FFFFFF",
        "x": 586,
        "y": 244,
        "anchor": "center"
    },

    "text_box_25": {  # 25：5.png界面 - 中文站名3
        "font_name": "方正综艺简体",
        "font_size": 18,
        "font_color": "#47D45A",
        "bg_color": "#FFFFFF",
        "x": 921,
        "y": 189,
        "anchor": "center"
    },
    "text_box_26": {  # 26：5.png界面 - 英文站名3
        "font_name": "@方正综艺简体",
        "font_size": 13,
        "font_color": "#47D45A",
        "bg_color": "#FFFFFF",
        "x": 928,
        "y": 216,
        "anchor": "center"
    },
    "text_box_27": {  # 27：4.png界面 - 中文站名1（上一站）
        "font_name": "方正综艺简体",
        "font_size": 18,
        "font_color": "#BFBFBF",
        "bg_color": "#FFFFFF",
        "x": 280,
        "y": 189,
        "anchor": "center"
    },
    "text_box_28": {  # 28：4.png界面 - 英文站名1（上一站）
        "font_name": "@方正综艺简体",
        "font_size": 13,
        "font_color": "#BFBFBF",
        "bg_color": "#FFFFFF",
        "x": 280,
        "y": 216,
        "anchor": "center"
    },
    "text_box_29": {  # 29：4.png界面 - 中文站名2（本站）
        "font_name": "方正综艺简体",
        "font_size": 30,
        "font_color": "#ED7D31",
        "bg_color": "#FFFFFF",
        "x": 592,
        "y": 207,
        "anchor": "center"
    },
    "text_box_30": {  # 30：4.png界面 - 英文站名2（本站）
        "font_name": "@方正综艺简体",
        "font_size": 20,
        "font_color": "#ED7D31",
        "bg_color": "#FFFFFF",
        "x": 586,
        "y": 244,
        "anchor": "center"
    },
    "text_box_31": {  # 31：4.png界面 - 中文站名3（下一站）
        "font_name": "方正综艺简体",
        "font_size": 18,
        "font_color": "#47D45A",
        "bg_color": "#FFFFFF",
        "x": 921,
        "y": 189,
        "anchor": "center"
    },
    "text_box_32": {  # 32：4.png界面 - 英文站名3（下一站）
        "font_name": "@方正综艺简体",
        "font_size": 13,
        "font_color": "#47D45A",
        "bg_color": "#FFFFFF",
        "x": 928,
        "y": 216,
        "anchor": "center"
    },
    "text_box_33": {  # 33：文本框1.1出（下\n一\n站，出站时显示）
        "font_name": "方正综艺简体",
        "font_size": 30,
        "font_color": "#47D45A",
        "bg_color": "#FFFFFF",
        "x": 200,
        "y": 150,
        "anchor": "center"
    },
    "text_box_34": {  # 34：文本框1.2英（Next stop is，出站时显示）
        "font_name": "方正综艺简体",
        "font_size": 18,
        "font_color": "#47D45A",
        "bg_color": "#FFFFFF",
        "x": 200,
        "y": 235,
        "anchor": "center"
    },
    "text_box_35": {  # 35：文本框1.3进（到\n了，进站时显示）
        "font_name": "方正综艺简体",
        "font_size": 30,
        "font_color": "#47D45A",
        "bg_color": "#FFFFFF",
        "x": 1033,
        "y": 171,
        "anchor": "center"
    },
    "dynamic_text_box_1": {  # 动态文本框1：竖版站点显示
        "font_name": "方正综艺简体",
        "font_size": 13,
        "font_color": "#000000",
        "bg_color": "#FFFFFF",
        "x": 310,
        "y": 64,
        "anchor": "center",
        "spacing": 25
    }
}

class LineEditWindow:
    """线路和站点编辑窗口"""
    def __init__(self, parent, line_name=None):
        self.parent = parent
        self.line_name = line_name
        self.is_new_line = line_name is None
        self.current_selected_index = None
        
        # 创建窗口
        self.edit_win = tk.Toplevel(parent.root)
        self.edit_win.title(f"{'新建线路' if self.is_new_line else '编辑线路'} - {line_name}")
        self.edit_win.geometry("700x680")
        self.edit_win.resizable(True, True)
        self.bg_color = self.edit_win.cget("bg")
        
        # 主容器
        main_frame = tk.Frame(self.edit_win, bg=self.bg_color, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 第一步：线路信息设置
        line_info_frame = tk.LabelFrame(main_frame, text="线路信息设置", font=("宋体", 10, "bold"), bg=self.bg_color, padx=10, pady=10)
        line_info_frame.pack(fill=tk.X, pady=10)
        
        # 线路名称输入
        tk.Label(line_info_frame, text="线路名称：", bg=self.bg_color).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.line_name_var = tk.StringVar(value=line_name if line_name else "")
        self.line_name_entry = tk.Entry(line_info_frame, textvariable=self.line_name_var, width=30, font=("宋体", 11))
        self.line_name_entry.grid(row=0, column=1, sticky=tk.W, pady=5)
        
        # 公司信息输入
        tk.Label(line_info_frame, text="公司信息：", bg=self.bg_color).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.company_info_var = tk.StringVar(value="")
        self.company_info_entry = tk.Entry(line_info_frame, textvariable=self.company_info_var, width=30, font=("宋体", 11))
        self.company_info_entry.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        # 报站器类型输入
        tk.Label(line_info_frame, text="报站器类型：", bg=self.bg_color).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.announcer_type_var = tk.StringVar(value="")
        self.announcer_type_entry = tk.Entry(line_info_frame, textvariable=self.announcer_type_var, width=30, font=("宋体", 11))
        self.announcer_type_entry.grid(row=2, column=1, sticky=tk.W, pady=5)
        
        # 采集车号输入
        tk.Label(line_info_frame, text="采集车号：", bg=self.bg_color).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.vehicle_number_var = tk.StringVar(value="")
        self.vehicle_number_entry = tk.Entry(line_info_frame, textvariable=self.vehicle_number_var, width=30, font=("宋体", 11))
        self.vehicle_number_entry.grid(row=3, column=1, sticky=tk.W, pady=5)
        
        # 第二步：站点信息设置
        station_frame = tk.LabelFrame(main_frame, text="站点信息设置", font=("宋体", 10, "bold"), bg=self.bg_color, padx=10, pady=10)
        station_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # 站点类型选择
        self.station_type = tk.StringVar(value="upper")
        
        # 站点列表和操作区域
        station_content_frame = tk.Frame(station_frame, bg=self.bg_color)
        station_content_frame.pack(fill=tk.BOTH, expand=True)
        
        # 左侧：站点列表（滚动框）
        left_frame = tk.Frame(station_content_frame, bg=self.bg_color)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.station_listbox = tk.Listbox(left_frame, width=30, height=15, font=("宋体", 11), relief=tk.GROOVE, bd=1)
        self.station_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.station_listbox.yview, relief=tk.GROOVE, bd=1)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.station_listbox.config(yscrollcommand=scrollbar.set)
        
        # 右侧：操作按钮
        right_frame = tk.Frame(station_content_frame, bg=self.bg_color, width=150)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5)
        
        # 上移按钮
        self.btn_move_up = tk.Button(right_frame, text="上移", width=10, height=1, font=("宋体", 11), command=self.move_up, bg="#fff3e0", fg="#ef6c00", relief=tk.RAISED, bd=1)
        self.btn_move_up.pack(fill=tk.X, pady=3)
        
        # 下移按钮
        self.btn_move_down = tk.Button(right_frame, text="下移", width=10, height=1, font=("宋体", 11), command=self.move_down, bg="#fff3e0", fg="#ef6c00", relief=tk.RAISED, bd=1)
        self.btn_move_down.pack(fill=tk.X, pady=3)
        
        # 删除按钮
        self.btn_delete = tk.Button(right_frame, text="删除", width=10, height=1, font=("宋体", 11), command=self.delete_station, bg="#ffebee", fg="#c62828", relief=tk.RAISED, bd=1)
        self.btn_delete.pack(fill=tk.X, pady=3)
        
        # 当前选中项编辑区
        tk.Label(right_frame, text="当前选中项编辑区", bg=self.bg_color, font=("宋体", 10)).pack(pady=5)
        self.selected_station_var = tk.StringVar(value="")
        self.selected_station_entry = tk.Entry(right_frame, textvariable=self.selected_station_var, width=15, font=("宋体", 11))
        self.selected_station_entry.pack(fill=tk.X, pady=3)
        
        # 添加车站
        tk.Label(right_frame, text="添加车站", bg=self.bg_color, font=("宋体", 10)).pack(pady=5)
        self.new_station_var = tk.StringVar(value="请输入车站名称")
        self.new_station_entry = tk.Entry(right_frame, textvariable=self.new_station_var, width=15, font=("宋体", 11))
        self.new_station_entry.pack(fill=tk.X, pady=3)
        
        self.btn_add_station = tk.Button(right_frame, text="添加", width=10, height=1, font=("宋体", 11), command=self.add_station, bg="#e8f5e8", fg="#2e7d32", relief=tk.RAISED, bd=1)
        self.btn_add_station.pack(fill=tk.X, pady=3)
        
        # 当前共有车站数量
        self.station_count_var = tk.StringVar(value="当前共有车站数量：0")
        tk.Label(right_frame, textvariable=self.station_count_var, bg=self.bg_color, font=("宋体", 10)).pack(pady=5)
        
        # 读取上行/下行车站列表按钮
        self.btn_toggle_station_type = tk.Button(right_frame, text="读取下行车站列表", width=15, height=1, font=("宋体", 11), command=self.toggle_station_type, bg="#e3f2fd", fg="#1976d2", relief=tk.RAISED, bd=1)
        self.btn_toggle_station_type.pack(fill=tk.X, pady=5)
        
        # 保存并关闭窗口按键
        self.btn_save = tk.Button(right_frame, text="保存并关闭窗口", width=15, height=1, font=("宋体", 11), command=self.save_and_close, bg="#4CAF50", fg="white", relief=tk.RAISED, bd=1)
        self.btn_save.pack(fill=tk.X, pady=5)
        
        # 重新读取车站按键
        self.btn_reload_stations = tk.Button(right_frame, text="重新读取车站", width=15, height=1, font=("宋体", 11), command=self.reload_stations, bg="#2196F3", fg="white", relief=tk.RAISED, bd=1)
        self.btn_reload_stations.pack(fill=tk.X, pady=5)
        
        # 绑定事件
        self.station_listbox.bind("<<ListboxSelect>>", self.on_station_select)
        self.station_listbox.bind("<Double-Button-1>", self.on_station_double_click)
        
        # 加载线路信息
        self.load_line_info()
        
    def load_line_info(self):
        """加载线路信息"""
        if not self.is_new_line:
            # 尝试加载现有线路信息
            # 首先尝试使用传入的线路名称
            file_path = os.path.join(LINE_DB_DIR, f"{self.line_name}.txt")
            
            # 如果文件不存在，尝试遍历文件夹找到正确的文件
            if not os.path.exists(file_path):
                print(f"文件 {file_path} 不存在，尝试查找正确的线路文件")
                for file_name in os.listdir(LINE_DB_DIR):
                    if file_name.endswith(".txt"):
                        try:
                            with open(os.path.join(LINE_DB_DIR, file_name), "r", encoding="utf-8") as f:
                                first_line = f.readline().strip()
                                if first_line == self.line_name:
                                    file_path = os.path.join(LINE_DB_DIR, file_name)
                                    print(f"找到线路文件：{file_path}")
                                    break
                        except:
                            pass
            
            if os.path.exists(file_path):
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        lines = [l.strip() for l in f.readlines() if l.strip()]
                    
                    if lines:
                        # 解析线路名称
                        line_name = lines[0]
                        # 检查是否有"线路名="格式的线路名称
                        for line in lines:
                            if line.startswith("线路名="):
                                line_name = line.replace("线路名=", "").strip()
                                break
                        self.line_name_var.set(line_name)
                        
                        # 解析其他信息
                        upper_stations = []
                        lower_stations = []
                        company_info = ""
                        announcer_type = ""
                        vehicle_number = ""
                        
                        # 解析不同格式的站点信息
                        upper_cn_stations = []
                        upper_en_stations = []
                        lower_cn_stations = []
                        lower_en_stations = []
                        
                        for line in lines:
                            if line.startswith("上行车站="):
                                stations_str = line.replace("上行车站=", "").strip()
                                upper_cn_stations = [s.strip() for s in stations_str.split("|") if s.strip()]
                            elif line.startswith("下行车站="):
                                stations_str = line.replace("下行车站=", "").strip()
                                lower_cn_stations = [s.strip() for s in stations_str.split("|") if s.strip()]
                            elif line.startswith("上行车站英文="):
                                stations_str = line.replace("上行车站英文=", "").strip()
                                upper_en_stations = [s.strip() for s in stations_str.split("|") if s.strip()]
                            elif line.startswith("下行车站英文="):
                                stations_str = line.replace("下行车站英文=", "").strip()
                                lower_en_stations = [s.strip() for s in stations_str.split("|") if s.strip()]
                            elif line.startswith("上行中文站名："):
                                stations_str = line.replace("上行中文站名：", "").strip()
                                stations_str = stations_str.replace("，", "|")
                                upper_cn_stations = [s.strip() for s in stations_str.split("|") if s.strip()]
                            elif line.startswith("下行中文站名："):
                                stations_str = line.replace("下行中文站名：", "").strip()
                                stations_str = stations_str.replace("，", "|")
                                lower_cn_stations = [s.strip() for s in stations_str.split("|") if s.strip()]
                            elif line.startswith("公司信息："):
                                company_info = line.replace("公司信息：", "").strip()
                            elif line.startswith("所属公司="):
                                company_info = line.replace("所属公司=", "").strip()
                            elif line.startswith("报站器类型="):
                                announcer_type = line.replace("报站器类型=", "").strip()
                            elif line.startswith("采集车号="):
                                vehicle_number = line.replace("采集车号=", "").strip()
                        
                        # 构建上行站点列表
                        upper_stations = []
                        max_len = max(len(upper_cn_stations), len(upper_en_stations))
                        for i in range(max_len):
                            cn_name = upper_cn_stations[i] if i < len(upper_cn_stations) else ""
                            en_name = upper_en_stations[i] if i < len(upper_en_stations) else ""
                            if cn_name:
                                upper_stations.append({"cn_name": cn_name, "en_name": en_name})
                        
                        # 构建下行站点列表
                        lower_stations = []
                        max_len = max(len(lower_cn_stations), len(lower_en_stations))
                        for i in range(max_len):
                            cn_name = lower_cn_stations[i] if i < len(lower_cn_stations) else ""
                            en_name = lower_en_stations[i] if i < len(lower_en_stations) else ""
                            if cn_name:
                                lower_stations.append({"cn_name": cn_name, "en_name": en_name})
                        
                        # 如果没有通过上述方式解析到站点，尝试解析旧格式（站点名称直接列出）
                        if not upper_stations:
                            for line in lines[1:]:
                                # 跳过公司信息等非站点行
                                if not (line.startswith("公司信息：") or line.startswith("服务热线") or "首班车" in line or "末班车" in line or "方向" in line):
                                    upper_stations.append(line.strip())
                        
                        self.company_info_var.set(company_info)
                        self.announcer_type_var.set(announcer_type)
                        self.vehicle_number_var.set(vehicle_number)
                        self.upper_stations = upper_stations
                        self.lower_stations = lower_stations if lower_stations else upper_stations[::-1]
                        
                        # 加载上行站点
                        self.load_stations()
                except Exception as e:
                    print(f"加载线路信息失败：{e}")
                    self.upper_stations = []
                    self.lower_stations = []
        else:
            # 新建线路，检查是否存在模板文件
            template_file = os.path.join(LINE_DB_DIR, "[线路模板].txt")
            if os.path.exists(template_file):
                try:
                    with open(template_file, "r", encoding="utf-8") as f:
                        template_content = f.read()
                    
                    # 解析模板内容
                    lines = [l.strip() for l in template_content.split("\n") if l.strip()]
                    if lines:
                        # 解析公司信息
                        company_info = ""
                        for line in lines:
                            if line.startswith("公司信息："):
                                company_info = line.replace("公司信息：", "").strip()
                                break
                        
                        self.company_info_var.set(company_info)
                except Exception as e:
                    print(f"加载模板文件失败：{e}")
            
            # 初始化站点列表
            self.upper_stations = []
            self.lower_stations = []
        
    def load_stations(self):
        """加载站点列表"""
        self.station_listbox.delete(0, tk.END)
        stations = self.upper_stations if self.station_type.get() == "upper" else self.lower_stations
        for station in stations:
            # 只显示中文名称
            if isinstance(station, dict):
                self.station_listbox.insert(tk.END, station.get("cn_name", ""))
            else:
                self.station_listbox.insert(tk.END, station)
        self.update_station_count()
        
    def switch_station_type(self):
        """切换站点类型"""
        self.load_stations()
        self.selected_station_var.set("")
        
    def __init__(self, parent, line_name=None):
        self.parent = parent
        self.line_name = line_name
        self.is_new_line = line_name is None
        self.current_selected_index = None
        
        # 创建窗口
        self.edit_win = tk.Toplevel(parent.root)
        self.edit_win.title(f"{'新建线路' if self.is_new_line else '编辑线路'} - {line_name}")
        self.edit_win.geometry("700x650")
        self.edit_win.resizable(True, True)
        self.bg_color = self.edit_win.cget("bg")
        
        # 主容器
        main_frame = tk.Frame(self.edit_win, bg=self.bg_color, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 第一步：线路信息设置
        line_info_frame = tk.LabelFrame(main_frame, text="线路信息设置", font=("宋体", 10, "bold"), bg=self.bg_color, padx=10, pady=10)
        line_info_frame.pack(fill=tk.X, pady=10)
        
        # 线路名称输入
        tk.Label(line_info_frame, text="线路名称：", bg=self.bg_color).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.line_name_var = tk.StringVar(value=line_name if line_name else "")
        self.line_name_entry = tk.Entry(line_info_frame, textvariable=self.line_name_var, width=30, font=("宋体", 11))
        self.line_name_entry.grid(row=0, column=1, sticky=tk.W, pady=5)
        
        # 公司信息输入
        tk.Label(line_info_frame, text="公司信息：", bg=self.bg_color).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.company_info_var = tk.StringVar(value="")
        self.company_info_entry = tk.Entry(line_info_frame, textvariable=self.company_info_var, width=30, font=("宋体", 11))
        self.company_info_entry.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        # 报站器类型输入
        tk.Label(line_info_frame, text="报站器类型：", bg=self.bg_color).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.announcer_type_var = tk.StringVar(value="")
        self.announcer_type_entry = tk.Entry(line_info_frame, textvariable=self.announcer_type_var, width=30, font=("宋体", 11))
        self.announcer_type_entry.grid(row=2, column=1, sticky=tk.W, pady=5)
        
        # 采集车号输入
        tk.Label(line_info_frame, text="采集车号：", bg=self.bg_color).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.vehicle_number_var = tk.StringVar(value="")
        self.vehicle_number_entry = tk.Entry(line_info_frame, textvariable=self.vehicle_number_var, width=30, font=("宋体", 11))
        self.vehicle_number_entry.grid(row=3, column=1, sticky=tk.W, pady=5)
        
        # 第二步：站点信息设置
        station_frame = tk.LabelFrame(main_frame, text="站点信息设置", font=("宋体", 10, "bold"), bg=self.bg_color, padx=10, pady=10)
        station_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # 站点类型选择
        self.station_type = tk.StringVar(value="upper")
        
        # 站点列表和操作区域
        station_content_frame = tk.Frame(station_frame, bg=self.bg_color)
        station_content_frame.pack(fill=tk.BOTH, expand=True)
        
        # 左侧：站点列表（滚动框）
        left_frame = tk.Frame(station_content_frame, bg=self.bg_color)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.station_listbox = tk.Listbox(left_frame, width=30, height=15, font=("宋体", 11), relief=tk.GROOVE, bd=1)
        self.station_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.station_listbox.yview, relief=tk.GROOVE, bd=1)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.station_listbox.config(yscrollcommand=scrollbar.set)
        
        # 右侧：操作按钮
        right_frame = tk.Frame(station_content_frame, bg=self.bg_color, width=150)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5)
        
        # 上移按钮
        self.btn_move_up = tk.Button(right_frame, text="上移", width=10, height=1, font=("宋体", 11), command=self.move_up, bg="#fff3e0", fg="#ef6c00", relief=tk.RAISED, bd=1)
        self.btn_move_up.pack(fill=tk.X, pady=3)
        
        # 下移按钮
        self.btn_move_down = tk.Button(right_frame, text="下移", width=10, height=1, font=("宋体", 11), command=self.move_down, bg="#fff3e0", fg="#ef6c00", relief=tk.RAISED, bd=1)
        self.btn_move_down.pack(fill=tk.X, pady=3)
        
        # 删除按钮
        self.btn_delete = tk.Button(right_frame, text="删除", width=10, height=1, font=("宋体", 11), command=self.delete_station, bg="#ffebee", fg="#c62828", relief=tk.RAISED, bd=1)
        self.btn_delete.pack(fill=tk.X, pady=3)
        
        # 当前选中项编辑区
        tk.Label(right_frame, text="当前选中项编辑区", bg=self.bg_color, font=("宋体", 10)).pack(pady=5)
        self.selected_station_var = tk.StringVar(value="")
        self.selected_station_entry = tk.Entry(right_frame, textvariable=self.selected_station_var, width=15, font=("宋体", 11))
        self.selected_station_entry.pack(fill=tk.X, pady=3)
        
        # 添加车站
        tk.Label(right_frame, text="添加车站", bg=self.bg_color, font=("宋体", 10)).pack(pady=5)
        self.new_station_var = tk.StringVar(value="请输入车站名称")
        self.new_station_entry = tk.Entry(right_frame, textvariable=self.new_station_var, width=15, font=("宋体", 11))
        self.new_station_entry.pack(fill=tk.X, pady=3)
        
        self.btn_add_station = tk.Button(right_frame, text="添加", width=10, height=1, font=("宋体", 11), command=self.add_station, bg="#e8f5e8", fg="#2e7d32", relief=tk.RAISED, bd=1)
        self.btn_add_station.pack(fill=tk.X, pady=3)
        
        # 当前共有车站数量
        self.station_count_var = tk.StringVar(value="当前共有车站数量：0")
        tk.Label(right_frame, textvariable=self.station_count_var, bg=self.bg_color, font=("宋体", 10)).pack(pady=5)
        
        # 读取上行/下行车站列表按钮
        self.btn_toggle_station_type = tk.Button(right_frame, text="读取下行车站列表", width=15, height=1, font=("宋体", 11), command=self.toggle_station_type, bg="#e3f2fd", fg="#1976d2", relief=tk.RAISED, bd=1)
        self.btn_toggle_station_type.pack(fill=tk.X, pady=5)
        
        # 保存并关闭窗口按键
        self.btn_save = tk.Button(right_frame, text="保存并关闭窗口", width=15, height=1, font=("宋体", 11), command=self.save_and_close, bg="#4CAF50", fg="white", relief=tk.RAISED, bd=1)
        self.btn_save.pack(fill=tk.X, pady=5)
        
        # 重新读取车站按键
        self.btn_reload_stations = tk.Button(right_frame, text="重新读取车站", width=15, height=1, font=("宋体", 11), command=self.reload_stations, bg="#2196F3", fg="white", relief=tk.RAISED, bd=1)
        self.btn_reload_stations.pack(fill=tk.X, pady=5)
        
        # 绑定事件
        self.station_listbox.bind("<<ListboxSelect>>", self.on_station_select)
        self.station_listbox.bind("<Double-Button-1>", self.on_station_double_click)
        
        # 加载线路信息
        self.load_line_info()
    
    def on_station_select(self, event):
        """处理站点选择事件"""
        try:
            # 先保存当前编辑的站点名称
            if self.current_selected_index is not None:
                new_name = self.selected_station_var.get().strip()
                if new_name:
                    stations = self.upper_stations if self.station_type.get() == "upper" else self.lower_stations
                    if stations and 0 <= self.current_selected_index < len(stations):
                        if isinstance(stations[self.current_selected_index], dict):
                            stations[self.current_selected_index]["cn_name"] = new_name
                        else:
                            stations[self.current_selected_index] = {"cn_name": new_name, "en_name": ""}
                        # 更新列表框显示
                        self.station_listbox.delete(self.current_selected_index)
                        self.station_listbox.insert(self.current_selected_index, new_name)
                        # 自动保存到文件
                        self.save_stations()
            
            selected_index = self.station_listbox.curselection()
            if selected_index:
                self.current_selected_index = selected_index[0]
                station = self.station_listbox.get(self.current_selected_index)
                self.selected_station_var.set(station)
            else:
                self.current_selected_index = None
                self.selected_station_var.set("")
        except Exception as e:
            print(f"处理站点选择事件失败：{e}")
    
    def save_stations(self):
        """保存站点信息到文件"""
        try:
            line_name = self.line_name_var.get().strip()
            if not line_name:
                return
            
            company_info = self.company_info_var.get().strip()
            announcer_type = self.announcer_type_var.get().strip()
            vehicle_number = self.vehicle_number_var.get().strip()
            
            # 构建线路文件内容
            content = [line_name]
            if company_info:
                content.append(f"所属公司={company_info}")
            if announcer_type:
                content.append(f"报站器类型={announcer_type}")
            if vehicle_number:
                content.append(f"采集车号={vehicle_number}")
            if self.upper_stations:
                # 构建上行车站中文名称字符串
                upper_cn_stations = []
                upper_en_stations = []
                for station in self.upper_stations:
                    if isinstance(station, dict):
                        upper_cn_stations.append(station.get("cn_name", ""))
                        upper_en_stations.append(station.get("en_name", ""))
                    else:
                        upper_cn_stations.append(station)
                        upper_en_stations.append("")
                content.append(f"上行车站={'|'.join(upper_cn_stations)}")
                content.append(f"上行车站英文={'|'.join(upper_en_stations)}")
            if self.lower_stations:
                # 构建下行车站中文名称字符串
                lower_cn_stations = []
                lower_en_stations = []
                for station in self.lower_stations:
                    if isinstance(station, dict):
                        lower_cn_stations.append(station.get("cn_name", ""))
                        lower_en_stations.append(station.get("en_name", ""))
                    else:
                        lower_cn_stations.append(station)
                        lower_en_stations.append("")
                content.append(f"下行车站={'|'.join(lower_cn_stations)}")
                content.append(f"下行车站英文={'|'.join(lower_en_stations)}")
            
            # 保存到文件
            file_path = os.path.join(LINE_DB_DIR, f"{line_name}.txt")
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("\n".join(content))
            
            # 更新主程序的线路数据
            self.parent.load_all_line_data()
        except Exception as e:
            print(f"保存站点信息失败：{e}")
    
    def reload_stations(self):
        """重新从线路信息文件夹中读取车站信息"""
        try:
            line_name = self.line_name_var.get().strip()
            if not line_name:
                return
            
            # 重新加载线路信息
            self.load_line_info()
            
            # 显示成功提示
            from tkinter import messagebox
            messagebox.showinfo("成功", "车站信息已重新读取", parent=self.edit_win)
        except Exception as e:
            print(f"重新读取车站信息失败：{e}")
            from tkinter import messagebox
            messagebox.showerror("错误", f"重新读取车站信息失败：{str(e)}", parent=self.edit_win)
        
    def move_up(self):
        """上移站点"""
        try:
            selected_index = self.station_listbox.curselection()
            if selected_index and selected_index[0] > 0:
                index = selected_index[0]
                stations = self.upper_stations if self.station_type.get() == "upper" else self.lower_stations
                stations[index], stations[index-1] = stations[index-1], stations[index]
                self.load_stations()
                self.station_listbox.selection_set(index-1)
                self.on_station_select(None)
                # 自动保存到文件
                self.save_stations()
        except Exception as e:
            print(f"上移站点失败：{e}")
        
    def move_down(self):
        """下移站点"""
        try:
            selected_index = self.station_listbox.curselection()
            stations = self.upper_stations if self.station_type.get() == "upper" else self.lower_stations
            if selected_index and selected_index[0] < len(stations) - 1:
                index = selected_index[0]
                stations[index], stations[index+1] = stations[index+1], stations[index]
                self.load_stations()
                self.station_listbox.selection_set(index+1)
                self.on_station_select(None)
                # 自动保存到文件
                self.save_stations()
        except Exception as e:
            print(f"下移站点失败：{e}")
        
    def delete_station(self):
        """删除站点"""
        try:
            selected_index = self.station_listbox.curselection()
            if selected_index:
                index = selected_index[0]
                stations = self.upper_stations if self.station_type.get() == "upper" else self.lower_stations
                del stations[index]
                self.load_stations()
                self.selected_station_var.set("")
                self.current_selected_index = None
                # 自动保存到文件
                self.save_stations()
        except Exception as e:
            print(f"删除站点失败：{e}")
        
    def add_station(self):
        """添加站点"""
        try:
            station_name = self.new_station_var.get().strip()
            if station_name and station_name != "请输入车站名称":
                stations = self.upper_stations if self.station_type.get() == "upper" else self.lower_stations
                # 添加为字典格式，包含中英文名称
                stations.append({"cn_name": station_name, "en_name": ""})
                self.load_stations()
                self.new_station_var.set("请输入车站名称")
                # 自动保存到文件
                self.save_stations()
        except Exception as e:
            print(f"添加站点失败：{e}")
        
    def toggle_station_type(self):
        """切换车站类型并读取列表"""
        try:
            current_type = self.station_type.get()
            
            # 显示确认对话框
            from tkinter import messagebox
            if current_type == "upper":
                message = "读取下行车站将清空现有的列表，确定吗？"
            else:
                message = "读取上行车站将清空现有的列表，确定吗？"
            
            confirm = messagebox.askyesno("确认读取", message, parent=self.edit_win)
            if not confirm:
                return
            
            # 清空现有列表
            if current_type == "upper":
                # 切换到下行站点
                self.station_type.set("lower")
                # 从上行站点倒置生成下行站点
                self.lower_stations = self.upper_stations[::-1]
                self.load_stations()
                # 更新按钮文本
                self.btn_toggle_station_type.config(text="读取上行车站列表")
            else:
                # 切换到上行站点
                self.station_type.set("upper")
                self.load_stations()
                # 更新按钮文本
                self.btn_toggle_station_type.config(text="读取下行车站列表")
            
            # 重置选中索引
            self.current_selected_index = None
            self.selected_station_var.set("")
            
            # 自动保存
            self.save_stations()
        except Exception as e:
            print(f"切换车站类型失败：{e}")
    
    def on_station_double_click(self, event):
        """处理站点双击事件，显示英文站名输入框"""
        try:
            selected_index = self.station_listbox.curselection()
            if selected_index:
                index = selected_index[0]
                stations = self.upper_stations if self.station_type.get() == "upper" else self.lower_stations
                if stations:
                    # 获取当前站点
                    station = stations[index]
                    # 检查是否是字典格式（包含中英文名称）
                    if isinstance(station, dict):
                        cn_name = station.get("cn_name", "")
                        en_name = station.get("en_name", "")
                    else:
                        cn_name = station
                        en_name = ""
                    
                    # 弹出输入框让用户输入英文站名
                    from tkinter import simpledialog
                    new_en_name = simpledialog.askstring("英文站名", f"在此输入该站的英文站名：\n{cn_name}", initialvalue=en_name, parent=self.edit_win)
                    
                    if new_en_name is not None:
                        # 更新站点信息
                        if isinstance(station, dict):
                            station["en_name"] = new_en_name
                        else:
                            # 转换为字典格式
                            stations[index] = {"cn_name": cn_name, "en_name": new_en_name}
                        # 自动保存到文件
                        self.save_stations()
        except Exception as e:
            print(f"处理站点双击事件失败：{e}")
        
    def update_station_count(self):
        """更新车站数量"""
        stations = self.upper_stations if self.station_type.get() == "upper" else self.lower_stations
        self.station_count_var.set(f"当前共有车站数量：{len(stations)}")
        
    def save_and_close(self):
        """保存并关闭窗口"""
        try:
            line_name = self.line_name_var.get().strip()
            if not line_name:
                messagebox.showwarning("警告", "请输入线路名称！", parent=self.edit_win)
                return
            
            company_info = self.company_info_var.get().strip()
            
            # 构建线路文件内容
            content = [line_name]
            if company_info:
                content.append(f"所属公司={company_info}")
            announcer_type = self.announcer_type_var.get().strip()
            if announcer_type:
                content.append(f"报站器类型={announcer_type}")
            vehicle_number = self.vehicle_number_var.get().strip()
            if vehicle_number:
                content.append(f"采集车号={vehicle_number}")
            if self.upper_stations:
                # 构建上行车站中文名称字符串
                upper_cn_stations = []
                upper_en_stations = []
                for station in self.upper_stations:
                    if isinstance(station, dict):
                        upper_cn_stations.append(station.get("cn_name", ""))
                        upper_en_stations.append(station.get("en_name", ""))
                    else:
                        upper_cn_stations.append(station)
                        upper_en_stations.append("")
                content.append(f"上行车站={'|'.join(upper_cn_stations)}")
                content.append(f"上行车站英文={'|'.join(upper_en_stations)}")
            if self.lower_stations:
                # 构建下行车站中文名称字符串
                lower_cn_stations = []
                lower_en_stations = []
                for station in self.lower_stations:
                    if isinstance(station, dict):
                        lower_cn_stations.append(station.get("cn_name", ""))
                        lower_en_stations.append(station.get("en_name", ""))
                    else:
                        lower_cn_stations.append(station)
                        lower_en_stations.append("")
                content.append(f"下行车站={'|'.join(lower_cn_stations)}")
                content.append(f"下行车站英文={'|'.join(lower_en_stations)}")
            
            # 保存到文件
            file_path = os.path.join(LINE_DB_DIR, f"{line_name}.txt")
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("\n".join(content))
            
            # 更新主程序的线路数据
            self.parent.load_all_line_data()
            
            messagebox.showinfo("成功", f"线路 '{line_name}' 保存成功！", parent=self.edit_win)
            self.edit_win.destroy()
        except Exception as e:
            messagebox.showerror("错误", f"保存线路失败：{str(e)}", parent=self.edit_win)


class LineAddEditWindow:
    """线路添加与编辑窗口"""
    def __init__(self, parent):
        self.parent = parent
        self.line_data_dict = parent.line_data_dict
        self.previous_line = parent.current_line.get()  # 保存之前选择的线路
        
        # 调整窗口大小，确保所有按钮都能显示出来
        self.edit_win = tk.Toplevel(parent.root)
        self.edit_win.title("线路添加与编辑")
        self.edit_win.geometry("450x350")  # 缩小窗口尺寸
        self.edit_win.resizable(False, False)
        self.bg_color = self.edit_win.cget("bg")
        
        # 主容器，设置较小的边距
        main_frame = tk.Frame(self.edit_win, bg=self.bg_color, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 顶部：当前线路列表
        top_frame = tk.Frame(main_frame, bg=self.bg_color)
        top_frame.pack(fill=tk.X, pady=(5, 15))
        
        tk.Label(top_frame, text="当前线路列表", font=("黑体", 10, "bold"), bg=self.bg_color).grid(row=0, column=0, sticky=tk.W, pady=5)
        
        # 右侧：操作按钮（向右移动）
        right_frame = tk.Frame(top_frame, bg=self.bg_color, width=140)
        right_frame.grid(row=1, column=3, padx=10, pady=5, sticky=tk.NS)  # 移到第四列，减少间距
        
        # 长条形按钮
        button_width = 12
        button_height = 1  # 调整按钮高度，与文本框一致
        button_font = ("宋体", 11, "bold")  # 确保字体大小与文本框一致
        
        # 创建一个垂直框架来放置按钮，确保它们垂直排列
        button_frame = tk.Frame(right_frame, bg=self.bg_color)
        button_frame.pack(fill=tk.Y, expand=True, pady=5)
        
        self.btn_add_line = tk.Button(button_frame, text="添加线路", width=button_width, height=button_height, font=button_font, command=self.add_line, bg="#e3f2fd", fg="#1976d2", relief=tk.RAISED, bd=1)
        self.btn_add_line.pack(fill=tk.X, pady=3)
        
        self.btn_create_line = tk.Button(button_frame, text="制作线路", width=button_width, height=button_height, font=button_font, command=self.create_line, bg="#e8f5e8", fg="#2e7d32", relief=tk.RAISED, bd=1)
        self.btn_create_line.pack(fill=tk.X, pady=3)
        
        self.btn_delete_line = tk.Button(button_frame, text="删除所选线路", width=button_width, height=button_height, font=button_font, command=self.delete_line, bg="#ffebee", fg="#c62828", relief=tk.RAISED, bd=1)
        self.btn_delete_line.pack(fill=tk.X, pady=3)
        
        self.btn_move_up = tk.Button(button_frame, text="上移", width=button_width, height=button_height, font=button_font, command=self.move_up, bg="#fff3e0", fg="#ef6c00", relief=tk.RAISED, bd=1)
        self.btn_move_up.pack(fill=tk.X, pady=3)
        
        self.btn_move_down = tk.Button(button_frame, text="下移", width=button_width, height=button_height, font=button_font, command=self.move_down, bg="#fff3e0", fg="#ef6c00", relief=tk.RAISED, bd=1)
        self.btn_move_down.pack(fill=tk.X, pady=3)
        
        # 编辑线路号区域（设置在下移键的正下方）
        # 在右侧按钮框架中添加文本输入框，确保它正好位于下移键正下方
        self.line_name_var = tk.StringVar(value="编辑线路号区域")
        self.line_name_entry = tk.Entry(button_frame, textvariable=self.line_name_var, width=button_width, font=button_font, relief=tk.GROOVE, bd=1)
        self.line_name_entry.pack(fill=tk.X, pady=3)
        
        # 调整线路列表框大小，使其顶部与添加线路顶部齐平，底部与编辑线路号区域齐平
        self.line_listbox = tk.Listbox(top_frame, width=30, height=10, font=("宋体", 11), relief=tk.GROOVE, bd=1)
        self.line_listbox.grid(row=1, column=0, padx=5, pady=5, columnspan=2, sticky=tk.NS)  # 占用两列，设置sticky=tk.NS使其高度自适应
        
        # 滚动条
        scrollbar = tk.Scrollbar(top_frame, orient=tk.VERTICAL, command=self.line_listbox.yview, relief=tk.GROOVE, bd=1)
        scrollbar.grid(row=1, column=2, sticky=tk.NS, pady=5)  # 滚动条移到第三列，设置sticky=tk.NS使其高度自适应
        self.line_listbox.config(yscrollcommand=scrollbar.set)
        
        # 底部：确定和取消按钮（整体适当放大）
        bottom_frame = tk.Frame(main_frame, bg=self.bg_color)
        bottom_frame.pack(fill=tk.X, pady=10)  # 减少pady值，使按钮上移
        
        # 创建一个容器来放置按钮，使它们更靠近
        button_container = tk.Frame(bottom_frame, bg=self.bg_color)
        button_container.pack(side=tk.TOP, pady=5)  # 减少pady值，使按钮上移
        
        self.btn_ok = tk.Button(button_container, text="确定", width=12, height=1, font=("宋体", 11, "bold"), command=self.save_and_close, bg="#4CAF50", fg="white", relief=tk.RAISED, bd=1)
        self.btn_ok.pack(side=tk.LEFT, padx=10, pady=5)
        
        self.btn_cancel = tk.Button(button_container, text="取消", width=12, height=1, font=("宋体", 11, "bold"), command=self.edit_win.destroy, bg="#f44336", fg="white", relief=tk.RAISED, bd=1)
        self.btn_cancel.pack(side=tk.LEFT, padx=10, pady=5)
        
        # 绑定列表框选择事件
        self.line_listbox.bind("<<ListboxSelect>>", self.on_line_select)
        
        # 加载线路列表
        self.load_line_list()
        
        # 尝试选中之前的线路
        if self.previous_line in self.line_data_dict:
            for i, line_name in enumerate(self.line_data_dict.keys()):
                if line_name == self.previous_line:
                    self.line_listbox.selection_set(i)
                    self.line_name_var.set(line_name)
                    break
    
    def on_line_select(self, event):
        """处理线路选择事件"""
        try:
            selected_index = self.line_listbox.curselection()
            if selected_index:
                line_name = self.line_listbox.get(selected_index[0])
                self.line_name_var.set(line_name)
                # 选中线路后，将制作线路按钮改为编辑线路
                self.btn_create_line.config(text="编辑线路", bg="#e3f2fd", fg="#1976d2")
            else:
                # 没有选中线路时，恢复为制作线路
                self.btn_create_line.config(text="制作线路", bg="#e8f5e8", fg="#2e7d32")
        except Exception as e:
            print(f"处理线路选择事件失败：{e}")
        
    def load_line_list(self):
        """加载线路列表"""
        self.line_listbox.delete(0, tk.END)
        for line_name in self.line_data_dict.keys():
            self.line_listbox.insert(tk.END, line_name)
        
    def add_line(self):
        """添加线路"""
        try:
            import json
            new_line_name = simpledialog.askstring("添加线路", "请输入新线路名称：", parent=self.edit_win)
            if not new_line_name or not new_line_name.strip():
                return
            if new_line_name in self.line_data_dict:
                messagebox.showwarning("警告", "该线路已存在！", parent=self.edit_win)
                return
            
            # 弹出模板选择弹窗
            class TemplateDialog(tk.Toplevel):
                def __init__(self, parent):
                    super().__init__(parent)
                    self.title("选择模板")
                    self.geometry("350x200")  # 增大弹窗大小，确保按钮显示
                    self.resizable(False, False)
                    self.grab_set()  # 模态窗口
                    
                    tk.Label(self, text="请选择模板：", font=("黑体", 12)).pack(pady=20)
                    
                    self.template_var = tk.StringVar(value="凯伦模板1")
                    template_frame = tk.Frame(self)
                    template_frame.pack(pady=10)
                    
                    tk.Radiobutton(template_frame, text="凯伦模板1", variable=self.template_var, value="凯伦模板1").pack(anchor=tk.W, padx=20)
                    tk.Radiobutton(template_frame, text="凯伦模板2", variable=self.template_var, value="凯伦模板2").pack(anchor=tk.W, padx=20)
                    
                    button_frame = tk.Frame(self)
                    button_frame.pack(pady=20)
                    
                    tk.Button(button_frame, text="保存", command=self.save, width=10).pack(side=tk.LEFT, padx=10)
                    tk.Button(button_frame, text="取消", command=self.cancel, width=10).pack(side=tk.RIGHT, padx=10)
                    
                    self.result = None
                
                def save(self):
                    self.result = self.template_var.get()
                    self.destroy()
                
                def cancel(self):
                    self.result = None
                    self.destroy()
            
            dialog = TemplateDialog(self.edit_win)
            self.edit_win.wait_window(dialog)
            selected_template = dialog.result
            
            if not selected_template:
                return
            
            # ========== 自动创建线路所需文件夹和文件 ==========
            try:
                # 1. 在audio文件夹创建线路音频文件夹
                line_audio_dir = os.path.join(AUDIO_DIR, new_line_name)
                if not os.path.exists(line_audio_dir):
                    os.makedirs(line_audio_dir)
                    print(f"创建音频文件夹：{line_audio_dir}")
                
                # 2. 在line_configs文件夹创建线路配置文件
                line_config_file = os.path.join(LINE_CONFIG_DIR, f"{new_line_name}.json")
                if not os.path.exists(line_config_file):
                    default_config = {}
                    # 复制DEFAULT_CONFIG中的默认配置
                    for key, value in DEFAULT_CONFIG.items():
                        default_config[key] = value.copy()
                    with open(line_config_file, "w", encoding="utf-8") as f:
                        json.dump(default_config, f, ensure_ascii=False, indent=4)
                    print(f"创建线路配置文件：{line_config_file}")
                
                # 3. 在line_database文件夹创建线路模板文件
                line_db_file = os.path.join(LINE_DB_DIR, f"{new_line_name}.txt")
                if not os.path.exists(line_db_file):
                    # 创建默认模板内容
                    template_content = f"""[线路]
线路名={new_line_name}
报站器类型=
发布日期=
采集日期=
采集车号=
编写者=
线路版本号=
所属公司=
线路简介=
电话=服务热线：
上行方向
【->】
首班车：【】
末班车：【】
下行方向
【->】
首班车：【】
末班车：【】
【上行】
上行车站=
上行车站英文=
【下行】
下行车站=
下行车站英文=
[报站器提示语]
提示语1=【无】
提示语2=【无】
提示语3=【无】
提示语4=【无】
提示语5=【无】
"""
                    with open(line_db_file, "w", encoding="utf-8") as f:
                        f.write(template_content)
                    print(f"创建线路数据库文件：{line_db_file}")
                
            except Exception as e:
                print(f"创建线路文件夹/文件失败：{e}")
                messagebox.showwarning("警告", f"创建线路文件夹失败：{str(e)}", parent=self.edit_win)
            # ========== 自动创建结束 ==========
            
            # 检查是否存在线路模板文件
            template_file = os.path.join(LINE_DB_DIR, "[线路模板].txt")
            if os.path.exists(template_file):
                # 使用模板文件创建新线路
                with open(template_file, "r", encoding="utf-8") as f:
                    template_content = f.read()
                
                # 替换模板中的线路名称
                new_content = template_content.replace("[线路模板]", new_line_name)
                
                # 保存新线路文件（覆盖默认创建的模板）
                new_file_path = os.path.join(LINE_DB_DIR, f"{new_line_name}.txt")
                with open(new_file_path, "w", encoding="utf-8") as f:
                    f.write(new_content)
                
                # 解析新线路数据
                line_data = {
                    "line_name": new_line_name,
                    "upper_stations": [],
                    "lower_stations": [],
                    "current_station_type": "upper",
                    "stations": [],
                    "company_info": ""
                }
                
                # 尝试解析模板中的站点信息
                lines = new_content.split("\n")
                for line in lines:
                    if line.startswith("上行车站="):
                        stations_str = line.replace("上行车站=", "").split("|")[0]
                        stations = [s.strip() for s in stations_str.split(",") if s.strip()]
                        line_data["upper_stations"] = [{"cn_name": s, "en_name": s.upper()} for s in stations]
                        line_data["lower_stations"] = line_data["upper_stations"][::-1]  # 下行站点为上行站点的倒置
                        line_data["stations"] = line_data["upper_stations"]  # 默认使用上行站点
                    elif line.startswith("公司信息："):
                        line_data["company_info"] = line.replace("公司信息：", "").strip()
                
                # 添加到线路数据字典
                self.line_data_dict[new_line_name] = line_data
                
                # 更新线路列表
                self.load_line_list()
                
                # 保存线路与模板的关联
                if not hasattr(self, 'line_template_map'):
                    self.line_template_map = {}
                self.line_template_map[new_line_name] = selected_template
                
                # 保存到文件
                import json
                template_map_file = os.path.join(LINE_CONFIG_DIR, "line_template_map.json")
                with open(template_map_file, "w", encoding="utf-8") as f:
                    json.dump(self.line_template_map, f, ensure_ascii=False, indent=4)
                
                messagebox.showinfo("成功", f"线路 '{new_line_name}' 创建成功！\n\n已自动创建：\n- 音频文件夹\n- 配置文件\n- 线路模板\n\n模板：{selected_template}", parent=self.edit_win)
            else:
                # 如果没有[线路模板].txt，使用默认创建的模板
                new_file_path = os.path.join(LINE_DB_DIR, f"{new_line_name}.txt")
                
                # 解析新线路数据
                line_data = {
                    "line_name": new_line_name,
                    "upper_stations": [
                        {"cn_name": "站点1", "en_name": "ZHANDIAN1"},
                        {"cn_name": "站点2", "en_name": "ZHANDIAN2"},
                        {"cn_name": "站点3", "en_name": "ZHANDIAN3"},
                        {"cn_name": "站点4", "en_name": "ZHANDIAN4"},
                        {"cn_name": "站点5", "en_name": "ZHANDIAN5"}
                    ],
                    "lower_stations": [],
                    "current_station_type": "upper",
                    "stations": [],
                    "company_info": "上海公交公司"
                }
                line_data["lower_stations"] = line_data["upper_stations"][::-1]
                line_data["stations"] = line_data["upper_stations"]
                
                # 添加到线路数据字典
                self.line_data_dict[new_line_name] = line_data
                
                # 更新线路列表
                self.load_line_list()
                
                # 保存线路与模板的关联
                if not hasattr(self, 'line_template_map'):
                    self.line_template_map = {}
                self.line_template_map[new_line_name] = selected_template
                
                # 保存到文件
                import json
                template_map_file = os.path.join(LINE_CONFIG_DIR, "line_template_map.json")
                with open(template_map_file, "w", encoding="utf-8") as f:
                    json.dump(self.line_template_map, f, ensure_ascii=False, indent=4)
                
                messagebox.showinfo("成功", f"线路 '{new_line_name}' 创建成功！\n\n已自动创建：\n- 音频文件夹\n- 配置文件\n- 线路模板\n\n（未找到[线路模板].txt，使用默认模板）\n\n模板：{selected_template}", parent=self.edit_win)
        except Exception as e:
            messagebox.showerror("错误", f"添加线路失败：{str(e)}", parent=self.edit_win)
    
    def create_line(self):
        """制作线路或编辑线路"""
        try:
            selected_index = self.line_listbox.curselection()
            if selected_index:
                # 选中了线路，执行编辑线路操作
                line_name = self.line_listbox.get(selected_index[0])
                # 打开线路编辑弹窗
                LineEditWindow(self.parent, line_name)
            else:
                # 没有选中线路，执行制作线路操作
                # 打开线路编辑弹窗，新建线路
                LineEditWindow(self.parent)
        except Exception as e:
            messagebox.showerror("错误", f"操作失败：{str(e)}", parent=self.edit_win)
    
    def delete_line(self):
        """删除所选线路"""
        try:
            selected_index = self.line_listbox.curselection()
            if not selected_index:
                messagebox.showwarning("警告", "请先选择要删除的线路！", parent=self.edit_win)
                return
            
            line_name = self.line_listbox.get(selected_index[0])
            if messagebox.askyesno("确认", f"确定要删除线路 '{line_name}' 吗？", parent=self.edit_win):
                # 删除线路文件
                file_path = os.path.join(LINE_DB_DIR, f"{line_name}.txt")
                if os.path.exists(file_path):
                    os.remove(file_path)
                
                # 从线路数据字典中删除
                if line_name in self.line_data_dict:
                    del self.line_data_dict[line_name]
                
                # 从线路与模板的关联数据中删除
                if hasattr(self, 'line_template_map') and line_name in self.line_template_map:
                    del self.line_template_map[line_name]
                    # 保存更新后的线路与模板的关联数据
                    line_template_map_file = os.path.join(BASE_DIR, "line_template_map.json")
                    with open(line_template_map_file, "w", encoding="utf-8") as f:
                        json.dump(self.line_template_map, f, ensure_ascii=False, indent=4)
                    print(f"已删除线路 '{line_name}' 与模板的关联")
                
                # 更新线路列表
                self.load_line_list()
                
                # 更新线路选择框的选项
                if hasattr(self, 'parent') and hasattr(self.parent, 'on_main_template_select'):
                    self.parent.on_main_template_select(None)
                
                messagebox.showinfo("成功", f"线路 '{line_name}' 删除成功！", parent=self.edit_win)
        except Exception as e:
            messagebox.showerror("错误", f"删除线路失败：{str(e)}", parent=self.edit_win)
    
    def move_up(self):
        """上移线路"""
        try:
            selected_index = self.line_listbox.curselection()
            if not selected_index or selected_index[0] == 0:
                return
            
            line_name = self.line_listbox.get(selected_index[0])
            prev_index = selected_index[0] - 1
            prev_line_name = self.line_listbox.get(prev_index)
            
            # 交换位置
            line_list = list(self.line_data_dict.keys())
            line_list[selected_index[0]], line_list[prev_index] = line_list[prev_index], line_list[selected_index[0]]
            
            # 重新构建线路数据字典
            new_line_data_dict = {}
            for line in line_list:
                new_line_data_dict[line] = self.line_data_dict[line]
            
            self.line_data_dict.clear()
            self.line_data_dict.update(new_line_data_dict)
            
            # 更新线路列表
            self.load_line_list()
            self.line_listbox.selection_set(prev_index)
        except Exception as e:
            print(f"上移线路失败：{e}")
    
    def move_down(self):
        """下移线路"""
        try:
            selected_index = self.line_listbox.curselection()
            if not selected_index or selected_index[0] == self.line_listbox.size() - 1:
                return
            
            line_name = self.line_listbox.get(selected_index[0])
            next_index = selected_index[0] + 1
            next_line_name = self.line_listbox.get(next_index)
            
            # 交换位置
            line_list = list(self.line_data_dict.keys())
            line_list[selected_index[0]], line_list[next_index] = line_list[next_index], line_list[selected_index[0]]
            
            # 重新构建线路数据字典
            new_line_data_dict = {}
            for line in line_list:
                new_line_data_dict[line] = self.line_data_dict[line]
            
            self.line_data_dict.clear()
            self.line_data_dict.update(new_line_data_dict)
            
            # 更新线路列表
            self.load_line_list()
            self.line_listbox.selection_set(next_index)
        except Exception as e:
            print(f"下移线路失败：{e}")
    
    def save_and_close(self):
        """保存并关闭"""
        # 更新主程序的线路列表
        self.parent.line_name_list = list(self.line_data_dict.keys())
        
        # 保存之前的线路方向
        previous_direction = None
        if hasattr(self.parent.current_line_data, 'current_station_type'):
            previous_direction = self.parent.current_line_data.current_station_type
        elif 'current_station_type' in self.parent.current_line_data:
            previous_direction = self.parent.current_line_data['current_station_type']
        
        if self.parent.line_name_list:
            # 优先使用之前选择的线路，如果存在的话
            if self.previous_line in self.line_data_dict:
                self.parent.current_line.set(self.previous_line)
                self.parent.current_line_data = self.parent.line_data_dict[self.previous_line]
            else:
                # 如果之前的线路不存在，使用第一个线路
                self.parent.current_line.set(self.parent.line_name_list[0])
                self.parent.current_line_data = self.parent.line_data_dict[self.parent.line_name_list[0]]
            
            # 保留之前的线路方向
            if previous_direction and previous_direction in ['upper', 'lower']:
                self.parent.current_line_data['current_station_type'] = previous_direction
                if previous_direction == 'upper':
                    self.parent.current_line_data["stations"] = self.parent.current_line_data.get("upper_stations", []) or self.parent.current_line_data.get("stations", [])
                else:
                    self.parent.current_line_data["stations"] = self.parent.current_line_data.get("lower_stations", []) or self.parent.current_line_data.get("stations", [])
            else:
                # 默认使用上行
                self.parent.current_line_data["stations"] = self.parent.current_line_data.get("upper_stations", []) or self.parent.current_line_data.get("stations", [])
            
            self.parent.text_vars["text_var_3"].set(self.parent.current_line_data.get("company_info", "公司信息"))
        
        # 更新线路选择下拉框
        self.parent.line_combobox['values'] = self.parent.line_name_list
        
        messagebox.showinfo("成功", "线路编辑完成！", parent=self.edit_win)
        self.edit_win.destroy()

class LCDAnnouncementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("LCD屏模拟报站系统 版本号：V2.5.0.0405_beta")
        self.root.geometry("1200x450")
        self.root.resizable(False, False)
        
        self.is_init_interface = False
        self.root.update()
        
        # 加载配置文件
        self.config = self.load_config()
        
        # 初始化文本框的配置（1-35 + 动态文本框1）
        self.text_box_configs = {}
        for i in range(1, 36):
            key = f"text_box_{i}"
            # 跳过text_box_20（已删除）
            if key == "text_box_20":
                continue
            # 使用DEFAULT_CONFIG中的默认配置
            self.text_box_configs[key] = DEFAULT_CONFIG[key].copy()
            # 从配置文件更新（如果有）
            self.text_box_configs[key].update(self.config.get(key, {}))
        
        # 初始化动态文本框1配置
        self.text_box_configs["dynamic_text_box_1"] = DEFAULT_CONFIG["dynamic_text_box_1"].copy()
        self.text_box_configs["dynamic_text_box_1"].update(self.config.get("dynamic_text_box_1", {}))
        
        # 全局状态
        self.current_line = tk.StringVar()
        self.current_line.trace_add("write", self.sync_line_name_to_box6)
        self.current_line_data = {}
        self.current_station_idx = 0
        self.is_playing = False
        self.current_audio = None
        self.init_bg_image = None
        self.out_bg_image = None
        self.arrive_bg_image = None
        self.volume_var = tk.StringVar(value="100%")
        
        # 文本框相关变量
        self.dragging = False
        self.drag_start_x = 0
        self.drag_start_y = 0
        self.active_text_box = 1
        self.text_boxes = {}
        self.text_vars = {}
        self.dragging_box = None
        
        # 初始化文本变量（1-35 + 888）
        for i in range(1, 36):
            var_key = f"text_var_{i}"
            self.text_vars[var_key] = tk.StringVar()
            if i == 1 or i == 6:
                self.text_vars[var_key].set("默认线路")
            elif i == 2:
                self.text_vars[var_key].set("未知")  # 仅名称，无前缀
            elif i == 3:
                self.text_vars[var_key].set("公司信息")
            elif i == 4:
                self.text_vars[var_key].set("CURRENT STATION")
            elif i == 5:
                self.text_vars[var_key].set("未知")  # 仅名称，无前缀
            elif i == 16 or i == 18:
                # 文本框16和18：默认内容"首"
                self.text_vars[var_key].set("首")
            elif i == 17 or i == 19:
                # 文本框17和19：默认内容"末"
                self.text_vars[var_key].set("末")
            elif i >= 7 and i <= 20:
                # 其他新文本框，默认值为1-14
                self.text_vars[var_key].set(str(i - 6))
            elif i >= 21 and i <= 32:
                # 新增的12个文本框，用于4.png和5.png界面
                if i % 2 == 1:
                    # 中文站名
                    self.text_vars[var_key].set("中文站名")
                else:
                    # 英文站名
                    self.text_vars[var_key].set("English Station")
            elif i == 33:
                # 文本框33：默认内容"下一站"，换行显示
                self.text_vars[var_key].set("下\n一\n站")
            elif i == 34:
                # 文本框34：默认内容"Next stop is"
                self.text_vars[var_key].set("Next stop is")
            elif i == 35:
                # 文本框35：默认内容"到了"，换行显示
                self.text_vars[var_key].set("到\n了")
        
        # 锁定状态
        self.is_locked = False
        
        # 温度插件配置
        self.temp_text_box = None  # 温度文本框对象
        self.temp_update_interval = 600000  # 10分钟更新一次
        self.current_temp = 25  # 默认温度
        self.temp_config = {
            "font_name": "方正综艺简体",
            "font_size": 24,
            "font_color": "#47D45A",  # 绿色字体
            "bg_color": "#FFFFFF",     # 白色背景
            "border_color": "#47D45A", # 绿色边框
            "border_width": 2,         # 边框宽度
            "x": 1100,  # 右下角X坐标（LCD宽度1180 - 边距80）
            "y": 240,   # 右下角Y坐标（LCD高度280 - 边距40）
            "anchor": "center"
        }
        
        # 同步加载资源
        self.init_all_dirs()
        self.generate_default_line_configs()
        self.load_all_line_data()
        
        # 构建UI（main_template_var在build_ui中创建）
        self.build_ui()
        
        # 加载默认模板配置
        default_template = self.main_template_var.get()
        print(f"加载默认模板：{default_template}")
        self.load_template(default_template)
        
        # 加载背景图片（需要在build_ui之后，因为main_template_var此时才创建）
        self.load_default_backgrounds()
        
        # 确保工具栏使用的是加载模板后的配置
        if hasattr(self, 'toolbar_window') and self.toolbar_window and self.toolbar_window.winfo_exists():
            # 更新工具栏中的控件值
            self.update_toolbar_values()
        print("程序初始化完成")
        
        # 初始化创建所有6个文本框（但先隐藏）
        self.ensure_all_text_boxes_created()
        self.hide_all_text_boxes()  # 新增：启动时隐藏所有文本框
        
        # 初始化文本框内容（仅赋值，不显示）
        self.update_text_box_1()
        self.update_text_box_2()
        self.update_text_box_3()
        self.update_text_box_4()
        self.update_text_box_5()
        self.sync_line_name_to_box6()
        self.update_new_text_boxes()  # 新增：初始化14个新文本框的内容
        self.update_station_combos()
        
        # 启动温度更新定时器
        self.update_temperature()
        
        self.root.update_idletasks()
        
        # 程序启动时不显示任何文本框（注释原有的显示逻辑）
        # self.show_only_boxes_1_to_5()

        # ===== 新增：默认锁定 =====
        self.is_locked = True
        # 直接设置锁定状态，不调用toggle_lock()
        # 注意：控件在toggle_toolbar中创建，这里只设置标志位
        # 控件状态将在创建时根据is_locked设置
        
        # ===== 绑定键盘快捷键 =====
        # F1-F5：服务语1-5
        self.root.bind_all("<F1>", lambda event: self.button_operate(lambda: self.play_service_audio(1)))
        self.root.bind_all("<F2>", lambda event: self.button_operate(lambda: self.play_service_audio(2)))
        self.root.bind_all("<F3>", lambda event: self.button_operate(lambda: self.play_service_audio(3)))
        self.root.bind_all("<F4>", lambda event: self.button_operate(lambda: self.play_service_audio(4)))
        self.root.bind_all("<F5>", lambda event: self.button_operate(lambda: self.play_service_audio(5)))
        # F7：上下行切换
        self.root.bind_all("<F7>", lambda event: self.switch_upper_lower())
        # F8：停止
        self.root.bind_all("<F8>", lambda event: self.button_operate(self.stop_play))
        # F9：进站
        self.root.bind_all("<F9>", lambda event: self.button_operate(self.arrive_station))
        # F10：出站
        self.root.bind_all("<F10>", lambda event: self.button_operate(self.depart_station))
        # F11：重复
        self.root.bind_all("<F11>", lambda event: self.button_operate(self.repeat_play))
        self.btn_font_color_picker.config(state="disabled")
        self.btn_apply_font_color.config(state="disabled")
        self.btn_up.config(state="disabled")
        self.btn_left.config(state="disabled")
        self.btn_right.config(state="disabled")
        self.btn_down.config(state="disabled")
        self.btn_reset.config(state="disabled")
        
        for i in range(1, 7):
            box_key = f"text_box_{i}"
            if box_key in self.text_boxes:
                text_box = self.text_boxes[box_key]
                text_box.unbind("<Button-1>")
                text_box.unbind("<B1-Motion>")
                text_box.unbind("<ButtonRelease-1>")
        
        # 默认显示初始化背景
        self.switch_to_init_bg()
        # 显示文本框6（线路名称）
        self.show_only_box6()
        
        # 初始化循环相关变量
        self.background_loop_counter = 0
        self.background_loop_running = False
        self.current_loop = None  # 当前循环类型：None, 'depart', 'arrive'
        self.loop_step = 0  # 循环步骤
        self.loop_after_id = None  # 循环定时器ID
        # 程序启动时不自动启动循环，只显示初始化界面

        # ===== 初始化自动更新功能 =====
        if UPDATE_AVAILABLE:
            self.init_auto_update()

    def init_auto_update(self):
        """初始化自动更新功能"""
        try:
            # 加载更新配置
            self.update_config = load_update_config()

            # 如果更新功能被禁用或没有配置更新URL，则不启用
            if not self.update_config.get("enabled", False):
                print("自动更新功能已禁用（可在配置中启用）")
                return

            update_url = self.update_config.get("update_url", "")
            if not update_url:
                print("自动更新功能未配置（请在配置中设置更新服务器地址）")
                return

            self.update_manager = AutoUpdateManager(self.root)
            self.update_manager.init(
                current_version=get_current_version(),
                update_url=update_url,
                app_name="LCD报站系统"
            )

            # 如果启用了自动检查，启动3秒后自动检查更新（静默模式）
            if self.update_config.get("auto_check", False):
                self.root.after(3000, lambda: self.update_manager.check_and_prompt(silent=True))

            print("自动更新功能已启用")
        except Exception as e:
            print(f"自动更新初始化失败: {e}")

    def manual_check_update(self):
        """手动检查更新"""
        if not UPDATE_AVAILABLE:
            messagebox.showinfo("提示", "自动更新模块未加载", parent=self.root)
            return

        # 加载配置
        config = load_update_config()
        update_url = config.get("update_url", "")

        if not update_url:
            # 提示用户配置更新服务器
            if messagebox.askyesno("更新配置", "尚未配置更新服务器地址。\n\n是否现在配置？", parent=self.root):
                self.open_update_config_dialog()
            return

        # 确保更新管理器已初始化
        if not hasattr(self, 'update_manager') or self.update_manager is None:
            try:
                self.update_manager = AutoUpdateManager(self.root)
                self.update_manager.init(
                    current_version=get_current_version(),
                    update_url=update_url,
                    app_name="LCD报站系统"
                )
            except Exception as e:
                messagebox.showerror("错误", f"初始化更新功能失败: {e}", parent=self.root)
                return

        self.update_manager.check_and_prompt(silent=False)

    def open_update_config_dialog(self):
        """打开更新配置对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("更新配置")
        dialog.geometry("450x250")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        # 加载当前配置
        config = load_update_config()

        # 启用自动更新
        var_enabled = tk.BooleanVar(value=config.get("enabled", False))
        chk_enabled = tk.Checkbutton(dialog, text="启用自动更新功能", variable=var_enabled)
        chk_enabled.pack(anchor=tk.W, padx=20, pady=10)

        # 更新服务器地址
        frame_url = tk.Frame(dialog)
        frame_url.pack(fill=tk.X, padx=20, pady=5)
        tk.Label(frame_url, text="更新服务器地址:").pack(anchor=tk.W)
        entry_url = tk.Entry(frame_url, width=50)
        entry_url.pack(fill=tk.X, pady=5)
        entry_url.insert(0, config.get("update_url", ""))

        # 自动检查选项
        var_auto_check = tk.BooleanVar(value=config.get("auto_check", False))
        chk_auto_check = tk.Checkbutton(dialog, text="启动时自动检查更新", variable=var_auto_check)
        chk_auto_check.pack(anchor=tk.W, padx=20, pady=5)

        # 提示信息
        tk.Label(dialog, text="提示: 更新服务器地址指向包含版本信息的JSON文件URL",
                fg="gray", font=("宋体", 9)).pack(anchor=tk.W, padx=20, pady=5)

        def save_config():
            new_config = {
                "enabled": var_enabled.get(),
                "update_url": entry_url.get().strip(),
                "auto_check": var_auto_check.get(),
                "last_check": config.get("last_check", "")
            }
            if save_update_config(new_config):
                messagebox.showinfo("成功", "配置已保存！", parent=dialog)
                dialog.destroy()
                # 重新初始化更新功能
                self.init_auto_update()
            else:
                messagebox.showerror("错误", "保存配置失败！", parent=dialog)

        # 按钮
        frame_btn = tk.Frame(dialog)
        frame_btn.pack(pady=15)
        tk.Button(frame_btn, text="保存", width=12, command=save_config).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_btn, text="取消", width=12, command=dialog.destroy).pack(side=tk.LEFT, padx=5)

        # 窗口居中
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

    def start_background_loop(self):
        """启动背景循环播放"""
        try:
            if not self.background_loop_running:
                return
            
            # 取消之前的定时器（防止多个定时器同时运行）
            if hasattr(self, 'loop_after_id') and self.loop_after_id:
                try:
                    self.root.after_cancel(self.loop_after_id)
                    self.loop_after_id = None
                except:
                    pass
            
            if self.current_loop == 'depart':
                # 出站循环
                if self.loop_step == 0:
                    # 步骤1：显示出站界面，14秒
                    self.switch_to_out_bg()
                    self.hide_all_text_boxes()
                    self.show_only_boxes_1_to_5()
                    self.loop_step = 1
                    print(f"出站循环 - 步骤0：出站界面，14秒后切换")
                    self.loop_after_id = self.root.after(14000, self.start_background_loop)
                elif self.loop_step == 1:
                    # 步骤2：显示动画2视频或5.png，14秒
                    # 直接使用5.png，不播放视频
                    template_bg_dir = self.get_template_bg_dir()
                    bg_path = os.path.join(template_bg_dir, "5.png")
                    if not os.path.exists(bg_path):
                        bg_path = os.path.join(BG_DIR, "5.png")
                    
                    if os.path.exists(bg_path):
                        try:
                            from PIL import Image, ImageTk
                            # 使用PIL加载并调整图片尺寸
                            image = Image.open(bg_path)
                            # 凯伦模板2背景图片调整为与凯伦模板1一致（1024x272）
                            image = image.resize((1024, 272), Image.LANCZOS)
                            test_bg_image = ImageTk.PhotoImage(image)
                            print(f"已调整5.png尺寸为凯伦模板1尺寸（1024x272）：{bg_path}")
                        except Exception as e:
                            print(f"PIL加载失败，使用tk.PhotoImage：{e}")
                            test_bg_image = tk.PhotoImage(file=bg_path)
                        self.lcd_bg_container.config(image=test_bg_image, text="")
                        self.lcd_bg_container.image = test_bg_image
                        self.is_init_interface = False
                        
                        # 隐藏所有文本框
                        self.hide_all_text_boxes()
                        
                        # 显示文本框1、3、5以及新添加的文本框27-32（与4.png保持一致）
                        boxes_to_show = [1, 3, 5, 27, 28, 29, 30, 31, 32]
                        for i in boxes_to_show:
                            box_key = f"text_box_{i}"
                            if box_key in self.text_boxes:
                                self.text_boxes[box_key].place(
                                    x=self.text_box_configs[box_key]["x"],
                                    y=self.text_box_configs[box_key]["y"],
                                    anchor=tk.CENTER
                                )
                                self.text_boxes[box_key].lift()
                        
                        # 更新文本框内容
                        self.update_text_box_1()
                        self.update_text_box_3()
                        self.update_text_box_5()
                        self.update_new_text_boxes()
                    else:
                        # 如果没有5.png，显示默认出站背景
                        self.switch_to_out_bg()
                        self.is_init_interface = False
                        
                        # 隐藏所有文本框
                        self.hide_all_text_boxes()
                        
                        # 显示文本框1、3、5
                        boxes_to_show = [1, 3, 5]
                        for i in boxes_to_show:
                            box_key = f"text_box_{i}"
                            if box_key in self.text_boxes:
                                self.text_boxes[box_key].place(
                                    x=self.text_box_configs[box_key]["x"],
                                    y=self.text_box_configs[box_key]["y"],
                                    anchor=tk.CENTER
                                )
                                self.text_boxes[box_key].lift()
                        
                        # 更新文本框内容
                        self.update_text_box_1()
                        self.update_text_box_3()
                        self.update_text_box_5()
                    
                    self.loop_step = 2
                    print(f"出站循环 - 步骤1：5.png界面，14秒后切换")
                    self.loop_after_id = self.root.after(14000, self.start_background_loop)
                elif self.loop_step == 2:
                    # 步骤3：显示出站界面，5秒
                    self.switch_to_out_bg()
                    self.hide_all_text_boxes()
                    self.show_only_boxes_1_to_5()
                    self.loop_step = 3
                    print(f"出站循环 - 步骤2：出站界面，5秒后切换")
                    self.loop_after_id = self.root.after(5000, self.start_background_loop)
                elif self.loop_step == 3:
                    # 步骤4：显示初始化界面，完成一次循环
                    self.switch_to_init_bg()
                    self.show_only_box6()
                    self.loop_step = 0  # 重置步骤，开始下一次循环
                    print(f"出站循环 - 步骤3：初始化界面，10秒后开始下一次循环")
                    self.loop_after_id = self.root.after(10000, self.start_background_loop)
            elif self.current_loop == 'arrive':
                # 进站循环
                if self.loop_step == 0:
                    # 步骤1：显示进站界面，18秒
                    self.switch_to_arrive_bg()
                    self.hide_all_text_boxes()
                    self.show_only_boxes_1_to_5()
                    self.loop_step = 1
                    print(f"进站循环 - 步骤0：进站界面，18秒后切换")
                    self.loop_after_id = self.root.after(18000, self.start_background_loop)
                elif self.loop_step == 1:
                    # 步骤2：显示4.png界面，14秒
                    # 检查4.png是否存在
                    template_bg_dir = self.get_template_bg_dir()
                    bg_path = os.path.join(template_bg_dir, "4.png")
                    if not os.path.exists(bg_path):
                        bg_path = os.path.join(BG_DIR, "4.png")
                    if os.path.exists(bg_path):
                        try:
                            from PIL import Image, ImageTk
                            # 使用PIL加载并调整图片尺寸
                            image = Image.open(bg_path)
                            # 凯伦模板2背景图片调整为与凯伦模板1一致（1024x272）
                            image = image.resize((1024, 272), Image.LANCZOS)
                            test_bg_image = ImageTk.PhotoImage(image)
                            print(f"已调整4.png尺寸为凯伦模板1尺寸（1024x272）：{bg_path}")
                        except Exception as e:
                            print(f"PIL加载失败，使用tk.PhotoImage：{e}")
                            test_bg_image = tk.PhotoImage(file=bg_path)
                        self.lcd_bg_container.config(image=test_bg_image, text="")
                        self.lcd_bg_container.image = test_bg_image  # 保持引用，防止被垃圾回收
                        self.is_init_interface = False
                        
                        # 隐藏所有文本框
                        self.hide_all_text_boxes()
                        
                        # 显示文本框1、3、5以及新添加的文本框27-32
                        boxes_to_show = [1, 3, 5, 27, 28, 29, 30, 31, 32]
                        for i in boxes_to_show:
                            box_key = f"text_box_{i}"
                            if box_key in self.text_boxes:
                                self.text_boxes[box_key].place(
                                    x=self.text_box_configs[box_key]["x"],
                                    y=self.text_box_configs[box_key]["y"],
                                    anchor=tk.CENTER
                                )
                                self.text_boxes[box_key].lift()
                        
                        # 更新文本框内容
                        self.update_text_box_1()
                        self.update_text_box_3()
                        self.update_text_box_5()
                        self.update_new_text_boxes()
                    else:
                        # 如果4.png不存在，显示进站界面
                        self.switch_to_arrive_bg()
                        self.hide_all_text_boxes()
                        self.show_only_boxes_1_to_5()
                    self.loop_step = 2
                    print(f"进站循环 - 步骤1：4.png界面，14秒后切换")
                    self.loop_after_id = self.root.after(14000, self.start_background_loop)
                elif self.loop_step == 2:
                    # 步骤3：显示进站界面，10秒
                    self.switch_to_arrive_bg()
                    self.hide_all_text_boxes()
                    self.show_only_boxes_1_to_5()
                    self.loop_step = 3
                    print(f"进站循环 - 步骤2：进站界面，10秒后切换")
                    self.loop_after_id = self.root.after(10000, self.start_background_loop)
                elif self.loop_step == 3:
                    # 步骤4：显示3.png界面，9秒
                    # 检查3.png是否存在
                    template_bg_dir = self.get_template_bg_dir()
                    bg_path = os.path.join(template_bg_dir, "3.png")
                    if not os.path.exists(bg_path):
                        bg_path = os.path.join(BG_DIR, "3.png")
                    if os.path.exists(bg_path):
                        try:
                            from PIL import Image, ImageTk
                            # 使用PIL加载并调整图片尺寸
                            image = Image.open(bg_path)
                            # 凯伦模板2背景图片调整为与凯伦模板1一致（1024x272）
                            image = image.resize((1024, 272), Image.LANCZOS)
                            test_bg_image = ImageTk.PhotoImage(image)
                            print(f"已调整3.png尺寸为凯伦模板1尺寸（1024x272）：{bg_path}")
                        except Exception as e:
                            print(f"PIL加载失败，使用tk.PhotoImage：{e}")
                            test_bg_image = tk.PhotoImage(file=bg_path)
                        self.lcd_bg_container.config(image=test_bg_image, text="")
                        self.lcd_bg_container.image = test_bg_image  # 保持引用，防止被垃圾回收
                        self.is_init_interface = False
                        
                        # 隐藏所有文本框
                        self.hide_all_text_boxes()
                        
                        # 更新文本框7-19的内容
                        self.update_new_text_boxes()
                        
                        # 动态创建竖版文本框
                        self.create_vertical_station_text_boxes()
                        
                        # 显示文本框7-19
                        for i in range(7, 20):  # 7-19，共13个文本框
                            box_key = f"text_box_{i}"
                            if box_key in self.text_boxes:
                                self.text_boxes[box_key].place(
                                    x=self.text_box_configs[box_key]["x"],
                                    y=self.text_box_configs[box_key]["y"],
                                    anchor=tk.CENTER
                                )
                                self.text_boxes[box_key].lift()
                    else:
                        # 如果3.png不存在，显示进站界面
                        self.switch_to_arrive_bg()
                        self.hide_all_text_boxes()
                        self.show_only_boxes_1_to_5()
                    self.loop_step = 4
                    self.loop_after_id = self.root.after(9000, self.start_background_loop)
                elif self.loop_step == 4:
                    # 步骤5：显示初始化界面，完成一次循环
                    self.switch_to_init_bg()
                    self.show_only_box6()
                    self.loop_step = 0  # 重置步骤，开始下一次循环
                    self.loop_after_id = self.root.after(10000, self.start_background_loop)
            else:
                # 默认循环：初始化界面和3.png界面
                if self.background_loop_counter % 2 == 0:
                    # 显示初始化界面
                    self.switch_to_init_bg()
                    self.show_only_box6()
                else:
                    # 显示3.png界面
                    # 检查3.png是否存在
                    template_bg_dir = self.get_template_bg_dir()
                    bg_path = os.path.join(template_bg_dir, "3.png")
                    if not os.path.exists(bg_path):
                        bg_path = os.path.join(BG_DIR, "3.png")
                    if os.path.exists(bg_path):
                        try:
                            from PIL import Image, ImageTk
                            # 使用PIL加载并调整图片尺寸
                            image = Image.open(bg_path)
                            # 凯伦模板2背景图片调整为与凯伦模板1一致（1024x272）
                            image = image.resize((1024, 272), Image.LANCZOS)
                            test_bg_image = ImageTk.PhotoImage(image)
                            print(f"已调整3.png尺寸为凯伦模板1尺寸（1024x272）：{bg_path}")
                        except Exception as e:
                            print(f"PIL加载失败，使用tk.PhotoImage：{e}")
                            test_bg_image = tk.PhotoImage(file=bg_path)
                        self.lcd_bg_container.config(image=test_bg_image, text="")
                        self.lcd_bg_container.image = test_bg_image  # 保持引用，防止被垃圾回收
                        self.is_init_interface = False
                        
                        # 隐藏所有文本框
                        self.hide_all_text_boxes()
                        
                        # 更新文本框7-19的内容
                        self.update_new_text_boxes()
                        
                        # 动态创建竖版文本框
                        self.create_vertical_station_text_boxes()
                        
                        # 显示文本框7-19
                        for i in range(7, 20):  # 7-19，共13个文本框
                            box_key = f"text_box_{i}"
                            if box_key in self.text_boxes:
                                self.text_boxes[box_key].place(
                                    x=self.text_box_configs[box_key]["x"],
                                    y=self.text_box_configs[box_key]["y"],
                                    anchor=tk.CENTER
                                )
                                self.text_boxes[box_key].lift()
                    else:
                        # 如果3.png不存在，显示初始化界面
                        self.switch_to_init_bg()
                        self.show_only_box6()
                
                # 增加计数器
                self.background_loop_counter += 1
                
                # 10秒后再次切换
                self.loop_after_id = self.root.after(10000, self.start_background_loop)
        except Exception as e:
            print(f"背景循环播放失败：{e}")

    def sync_line_name_to_box6(self, *args):
        """线路名称变化时同步更新文本框1和6"""
        try:
            line_name = self.current_line.get() or "默认线路"
            self.text_vars["text_var_1"].set(line_name)
            self.text_vars["text_var_6"].set(line_name)
        except Exception as e:
            print(f"同步线路名称到文本框6失败：{e}")

    def show_only_box6(self):
        """仅显示文本框6"""
        try:
            for i in range(1, 6):
                box_key = f"text_box_{i}"
                if box_key in self.text_boxes:
                    self.text_boxes[box_key].place_forget()
            if "text_box_6" in self.text_boxes:
                self.text_boxes["text_box_6"].place(
                    x=self.text_box_configs["text_box_6"]["x"],
                    y=self.text_box_configs["text_box_6"]["y"],
                    anchor=tk.CENTER
                )
                self.text_boxes["text_box_6"].lift()
        except Exception as e:
            print(f"仅显文本框6失败：{e}")

    def show_only_boxes_1_to_5(self):
        """仅显示文本框1-5"""
        try:
            if "text_box_6" in self.text_boxes:
                self.text_boxes["text_box_6"].place_forget()
            for i in range(1, 6):
                box_key = f"text_box_{i}"
                if box_key in self.text_boxes:
                    self.text_boxes[box_key].place(
                        x=self.text_box_configs[box_key]["x"],
                        y=self.text_box_configs[box_key]["y"],
                        anchor=tk.CENTER
                    )
                    self.text_boxes[box_key].lift()
            
            # 出站时显示文本框33和34（1.1出和1.2英）
            if self.current_loop == 'depart':
                # 文本框33：下一站
                if "text_box_33" in self.text_boxes:
                    self.text_boxes["text_box_33"].place(
                        x=self.text_box_configs["text_box_33"]["x"],
                        y=self.text_box_configs["text_box_33"]["y"],
                        anchor=tk.CENTER
                    )
                    self.text_boxes["text_box_33"].lift()
                # 文本框34：Next stop is
                if "text_box_34" in self.text_boxes:
                    self.text_boxes["text_box_34"].place(
                        x=self.text_box_configs["text_box_34"]["x"],
                        y=self.text_box_configs["text_box_34"]["y"],
                        anchor=tk.CENTER
                    )
                    self.text_boxes["text_box_34"].lift()
            # 进站时显示文本框35（1.3进）
            elif self.current_loop == 'arrive':
                if "text_box_35" in self.text_boxes:
                    self.text_boxes["text_box_35"].place(
                        x=self.text_box_configs["text_box_35"]["x"],
                        y=self.text_box_configs["text_box_35"]["y"],
                        anchor=tk.CENTER
                    )
                    self.text_boxes["text_box_35"].lift()
        except Exception as e:
            print(f"仅显文本框1-5失败：{e}")

    def hide_all_text_boxes(self):
        """隐藏所有文本框（核心方法）"""
        try:
            # 隐藏所有文本框，无论编号是多少
            for box_key in list(self.text_boxes.keys()):
                if box_key in self.text_boxes:
                    try:
                        self.text_boxes[box_key].place_forget()  # 隐藏文本框（不是删除，只是不显示）
                    except:
                        pass

        except Exception as e:
            print(f"隐藏文本框失败：{e}")

    def create_blinking_circle(self):
        """创建闪烁圆形（仅在5.png/动画2背景显示）"""
        try:
            # 如果已存在，先销毁
            self.stop_blinking_circle()
            
            size = self.blinking_circle_config["size"]
            self.blinking_circle = tk.Canvas(
                self.lcd_frame,
                width=size,
                height=size,
                bg="#FFFFFF",
                highlightthickness=0
            )
            
            # 绘制圆形
            color = self.blinking_circle_config["color"]
            self.blinking_circle.create_oval(
                2, 2, size-2, size-2,
                fill=color,
                outline=color
            )
            
            # 初始显示
            self.blinking_circle.place(
                x=self.blinking_circle_config["x"],
                y=self.blinking_circle_config["y"],
                anchor=tk.CENTER
            )
            self.is_blinking_visible = True
            
            # 开始闪烁
            self.blink_circle()
            
        except Exception as e:
            print(f"创建闪烁圆形失败：{e}")

    def blink_circle(self):
        """闪烁圆形动画"""
        try:
            if self.blinking_circle and self.blinking_circle.winfo_exists():
                if self.is_blinking_visible:
                    # 隐藏圆形
                    self.blinking_circle.place_forget()
                    self.is_blinking_visible = False
                else:
                    # 显示圆形
                    self.blinking_circle.place(
                        x=self.blinking_circle_config["x"],
                        y=self.blinking_circle_config["y"],
                        anchor=tk.CENTER
                    )
                    self.is_blinking_visible = True
                
                # 定时下一次闪烁，保存after_id以便取消
                self.blink_after_id = self.root.after(self.blinking_circle_config["blink_interval"], self.blink_circle)
        except Exception as e:
            print(f"闪烁圆形动画失败：{e}")

    def stop_blinking_circle(self):
        """停止闪烁圆形"""
        try:
            # 取消待执行的闪烁定时器
            if hasattr(self, 'blink_after_id') and self.blink_after_id:
                try:
                    self.root.after_cancel(self.blink_after_id)
                    self.blink_after_id = None
                except:
                    pass
            # 销毁圆形控件
            if hasattr(self, 'blinking_circle') and self.blinking_circle and self.blinking_circle.winfo_exists():
                self.blinking_circle.destroy()
                self.blinking_circle = None
            # 重置闪烁状态
            self.is_blinking_visible = False
        except Exception as e:
            print(f"停止闪烁圆形失败：{e}")

    def switch_to_init_bg(self):
        """切换到初始化背景"""
        try:
            self.is_init_interface = True
            if self.init_bg_image:
                self.lcd_bg_container.config(image=self.init_bg_image, text="")
            else:
                self.lcd_bg_container.config(image="", text="初始化状态", font=("黑体", 28), fg="white", bg="black")
            # 隐藏所有文本框
            self.hide_all_text_boxes()
            # 显示温度文本框
            self.create_temp_text_box()
        except Exception as e:
            print(f"切换初始化背景失败：{e}")

    def switch_to_out_bg(self):
        """切换到出站背景"""
        try:
            self.is_init_interface = False
            if self.out_bg_image:
                self.lcd_bg_container.config(image=self.out_bg_image, text="")
            else:
                self.lcd_bg_container.config(image="", text="出站状态", font=("黑体", 28), fg="white", bg="black")
            self.sync_text_box_1_position()
            # 隐藏所有文本框
            self.hide_all_text_boxes()
            # 显示温度文本框
            self.create_temp_text_box()
        except Exception as e:
            print(f"切换出站背景失败：{e}")

    def switch_to_arrive_bg(self):
        """切换到进站背景"""
        try:
            self.is_init_interface = False
            if self.arrive_bg_image:
                self.lcd_bg_container.config(image=self.arrive_bg_image, text="")
            else:
                self.lcd_bg_container.config(image="", text="进站状态", font=("黑体", 28), fg="white", bg="black")
            self.sync_text_box_1_position()
            # 隐藏所有文本框
            self.hide_all_text_boxes()
            # 显示温度文本框
            self.create_temp_text_box()
        except Exception as e:
            print(f"切换进站背景失败：{e}")

    def refresh_current_background(self):
        """根据当前状态刷新背景显示"""
        try:
            # 根据当前界面状态刷新对应的背景
            if self.is_init_interface:
                self.switch_to_init_bg()
            else:
                # 检查当前显示的是出站还是进站背景
                current_bg = self.lcd_bg_container.cget("image")
                if current_bg and current_bg == str(self.out_bg_image):
                    self.switch_to_out_bg()
                elif current_bg and current_bg == str(self.arrive_bg_image):
                    self.switch_to_arrive_bg()
                else:
                    # 默认刷新为初始化背景
                    self.switch_to_init_bg()
            print("背景已刷新")
        except Exception as e:
            print(f"刷新背景失败：{e}")



    def create_temp_text_box(self):
        """创建温度文本框（在背景右下角显示）"""
        try:
            # 如果已存在，先销毁
            if self.temp_text_box and self.temp_text_box.winfo_exists():
                self.temp_text_box.destroy()
            
            # 创建温度文本框（使用Frame作为边框容器）
            temp_text = f"{self.current_temp}℃"
            
            # 创建外框Frame（绿色边框）
            self.temp_text_box = tk.Frame(
                self.lcd_frame,
                bg=self.temp_config["border_color"],  # 边框颜色
                padx=self.temp_config["border_width"],
                pady=self.temp_config["border_width"]
            )
            
            # 创建内部Label（显示温度文字）
            inner_label = tk.Label(
                self.temp_text_box,
                text=temp_text,
                font=(self.temp_config["font_name"], self.temp_config["font_size"]),
                fg=self.temp_config["font_color"],
                bg=self.temp_config["bg_color"],
                anchor=self.temp_config["anchor"]
            )
            inner_label.pack()
            
            # 放置外框在右下角
            self.temp_text_box.place(
                x=self.temp_config["x"],
                y=self.temp_config["y"],
                anchor=tk.CENTER
            )
            self.temp_text_box.lift()
            
        except Exception as e:
            print(f"创建温度文本框失败：{e}")

    def load_config(self):
        """加载配置文件"""
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                print(f"加载配置失败，使用默认配置：{e}")
                return DEFAULT_CONFIG
        else:
            try:
                with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                    json.dump(DEFAULT_CONFIG, f, ensure_ascii=False, indent=4)
            except Exception as e:
                print(f"创建默认配置失败：{e}")
            return DEFAULT_CONFIG

    def load_line_config(self, line_name):
        """加载指定线路的配置"""
        try:
            line_config_file = os.path.join(LINE_CONFIG_DIR, f"{line_name}.json")
            if os.path.exists(line_config_file):
                with open(line_config_file, "r", encoding="utf-8") as f:
                    line_config = json.load(f)
                # 完全替换文本框配置，而不是只更新
                self.text_box_configs = line_config.copy()
                # 加载温度文本框配置（如果存在）
                if "temp_config" in line_config:
                    self.temp_config.update(line_config["temp_config"])
                    print(f"已加载 {line_name} 的温度文本框配置")
                # 更新所有文本框的位置和样式
                self.apply_text_box_configs()
                # 重新创建竖版站点文本框，应用新的配置（包括间距）
                self.create_vertical_station_text_boxes()
                # 更新工具栏中的控件值
                self.update_toolbar_values()
                print(f"已加载 {line_name} 的文本框配置")
                return True
            else:
                print(f"未找到 {line_name} 的配置文件，使用默认配置")
                return False
        except Exception as e:
            print(f"加载线路配置失败：{e}")
            return False
    
    def auto_save_line_config(self):
        """自动保存当前线路的配置到线路配置文件"""
        try:
            current_line_name = self.current_line.get()
            if current_line_name:
                line_config_file = os.path.join(LINE_CONFIG_DIR, f"{current_line_name}.json")
                with open(line_config_file, "w", encoding="utf-8") as f:
                    json.dump(self.text_box_configs, f, ensure_ascii=False, indent=4)
                print(f"已自动保存 {current_line_name} 的文本框配置")
        except Exception as e:
            print(f"自动保存配置失败：{e}")
    
    def apply_text_box_configs(self):
        """应用文本框配置到所有文本框"""
        for box_key, config in self.text_box_configs.items():
            if box_key in self.text_boxes:
                try:
                    self.text_boxes[box_key].config(
                        font=(config["font_name"], config["font_size"]),
                        fg=config["font_color"],
                        bg=config["bg_color"]
                    )
                    self.text_boxes[box_key].place(
                        x=config["x"],
                        y=config["y"],
                        anchor=config["anchor"]
                    )
                except Exception as e:
                    print(f"应用配置到 {box_key} 失败：{e}")
    
    def save_config(self):
        """保存配置到文件（按线路保存）"""
        try:
            current_line_name = self.current_line.get()
            if current_line_name:
                # 按线路保存配置
                line_config_file = os.path.join(LINE_CONFIG_DIR, f"{current_line_name}.json")
                with open(line_config_file, "w", encoding="utf-8") as f:
                    json.dump(self.text_box_configs, f, ensure_ascii=False, indent=4)
                messagebox.showinfo("成功", f"{current_line_name} 的文本框配置已保存！")
            else:
                messagebox.showwarning("警告", "请先选择线路！")
        except Exception as e:
            messagebox.showerror("错误", f"配置保存失败：{str(e)}")

    def init_all_dirs(self):
        """初始化所有必要文件夹"""
        print(f"BASE_DIR: {BASE_DIR}")
        print(f"LINE_DB_DIR: {LINE_DB_DIR}")
        for dir_path in [BG_DIR, AUDIO_DIR, LINE_DB_DIR, LINE_CONFIG_DIR]:
            print(f"检查文件夹：{dir_path}")
            if not os.path.exists(dir_path):
                try:
                    os.makedirs(dir_path)
                    print(f"创建文件夹：{dir_path}")
                except Exception as e:
                    print(f"创建文件夹失败 {dir_path}：{e}")
            else:
                print(f"文件夹已存在：{dir_path}")
                # 列出文件夹中的文件
                if os.path.isdir(dir_path):
                    files = os.listdir(dir_path)
                    print(f"文件夹中的文件：{files}")

    def generate_default_line_configs(self):
        """生成默认线路配置文件"""
        default_lines = [
            {"file_name": "奉贤21路.txt", "line_name": "奉贤21路",
             "stations": [{"cn_name": "南桥汽车站", "en_name": "NANQIAOQICHEZHAN"}, 
                          {"cn_name": "百联南桥", "en_name": "BAILIANNANQIAO"}, 
                          {"cn_name": "奉浦大道", "en_name": "FENGPUDA DAO"}],
             "company_info": "奉贤公交运营有限公司"}
        ]
        for line in default_lines:
            file_path = os.path.join(LINE_DB_DIR, line["file_name"])
            if not os.path.exists(file_path):
                try:
                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write(line["line_name"] + "\n")
                        stations = [s["cn_name"] for s in line["stations"]]
                        f.write("\n".join(stations) + "\n")
                        f.write(f"公司信息：{line['company_info']}")
                except Exception as e:
                    print(f"创建默认线路失败 {file_path}：{e}")

    def get_template_bg_dir(self):
        """获取当前模板的背景图片目录"""
        current_template = getattr(self, 'main_template_var', None)
        if current_template:
            template_name = current_template.get()
            if template_name and template_name != "默认":
                template_bg_dir = os.path.join(BG_DIR, template_name)
                if os.path.exists(template_bg_dir):
                    return template_bg_dir
        return BG_DIR
    
    def load_default_backgrounds(self):
        """加载背景图（支持模板子文件夹）"""
        try:
            # 获取当前模板的背景目录
            template_bg_dir = self.get_template_bg_dir()
            print(f"当前背景目录：{template_bg_dir}")
            
            # 辅助函数：加载并调整背景图片
            def load_and_resize_bg(bg_path):
                try:
                    from PIL import Image, ImageTk
                    # 使用PIL加载图片
                    image = Image.open(bg_path)
                    
                    # 凯伦模板2背景图片调整为与凯伦模板1一致（1024x272）
                    target_size = (1024, 272)
                    
                    # 调整图片尺寸
                    image = image.resize(target_size, Image.LANCZOS)
                    return ImageTk.PhotoImage(image)
                except Exception as e:
                    print(f"PIL加载失败，尝试使用tk.PhotoImage：{e}")
                    # 回退到tk.PhotoImage
                    try:
                        return tk.PhotoImage(file=bg_path)
                    except Exception as e2:
                        print(f"tk.PhotoImage加载失败：{e2}")
                        return None
            
            # 初始化背景图
            init_bg_path = os.path.join(template_bg_dir, INIT_BG_NAME)
            if os.path.exists(init_bg_path):
                self.init_bg_image = load_and_resize_bg(init_bg_path)
                if self.init_bg_image:
                    print(f"成功加载初始化背景图：{init_bg_path}")
                else:
                    self.init_bg_image = None
                    print(f"加载初始化背景图失败：{init_bg_path}")
            else:
                # 如果模板目录中没有，尝试从默认目录加载
                init_bg_path_default = os.path.join(BG_DIR, INIT_BG_NAME)
                if os.path.exists(init_bg_path_default):
                    self.init_bg_image = load_and_resize_bg(init_bg_path_default)
                    if self.init_bg_image:
                        print(f"从默认目录加载初始化背景图：{init_bg_path_default}")
                    else:
                        self.init_bg_image = None
                        print(f"加载默认初始化背景图失败：{init_bg_path_default}")
                else:
                    self.init_bg_image = None
                    print(f"未找到初始化背景图")
            
            # 出站背景图
            out_bg_path = os.path.join(template_bg_dir, OUT_BG_NAME)
            if os.path.exists(out_bg_path):
                self.out_bg_image = load_and_resize_bg(out_bg_path)
                if self.out_bg_image:
                    print(f"成功加载出站背景图：{out_bg_path}")
                else:
                    self.out_bg_image = None
                    print(f"加载出站背景图失败：{out_bg_path}")
            else:
                out_bg_path_default = os.path.join(BG_DIR, OUT_BG_NAME)
                if os.path.exists(out_bg_path_default):
                    self.out_bg_image = load_and_resize_bg(out_bg_path_default)
                    if self.out_bg_image:
                        print(f"从默认目录加载出站背景图：{out_bg_path_default}")
                    else:
                        self.out_bg_image = None
                        print(f"加载默认出站背景图失败：{out_bg_path_default}")
                else:
                    self.out_bg_image = None
                    print(f"未找到出站背景图")
            
            # 进站背景图
            arrive_bg_path = os.path.join(template_bg_dir, ARRIVE_BG_NAME)
            if os.path.exists(arrive_bg_path):
                self.arrive_bg_image = load_and_resize_bg(arrive_bg_path)
                if self.arrive_bg_image:
                    print(f"成功加载进站背景图：{arrive_bg_path}")
                else:
                    self.arrive_bg_image = None
                    print(f"加载进站背景图失败：{arrive_bg_path}")
            else:
                arrive_bg_path_default = os.path.join(BG_DIR, ARRIVE_BG_NAME)
                if os.path.exists(arrive_bg_path_default):
                    self.arrive_bg_image = load_and_resize_bg(arrive_bg_path_default)
                    if self.arrive_bg_image:
                        print(f"从默认目录加载进站背景图：{arrive_bg_path_default}")
                    else:
                        self.arrive_bg_image = None
                        print(f"加载默认进站背景图失败：{arrive_bg_path_default}")
                else:
                    self.arrive_bg_image = None
                    print(f"未找到进站背景图")
                
        except Exception as e:
            print(f"加载背景图失败：{e}")
            messagebox.showwarning("警告", f"加载背景图失败：{str(e)}")

    def load_all_line_data(self):
        """加载所有线路数据（适配单行逗号分隔的上行/下行站名格式）"""
        self.line_data_dict = {}
        self.line_name_list = []
        
        # 处理文件夹不存在的情况
        if not os.path.exists(LINE_DB_DIR):
            print("线路数据库文件夹不存在，创建默认测试数据")
            self.line_data_dict = {
                "测试线路": {
                    "line_name": "测试线路",
                    "upper_stations": [  # 上行站点（中文+英文）
                        {"cn_name": "测试站1", "en_name": "Test Station 1"},
                        {"cn_name": "测试站2", "en_name": "Test Station 2"},
                        {"cn_name": "测试站3", "en_name": "Test Station 3"}
                    ],
                    "lower_stations": [  # 下行站点（上行倒置）
                        {"cn_name": "测试站3", "en_name": "Test Station 3"},
                        {"cn_name": "测试站2", "en_name": "Test Station 2"},
                        {"cn_name": "测试站1", "en_name": "Test Station 1"}
                    ],
                    "current_station_type": "upper",  # 默认使用上行
                    "stations": [],  # 兼容原有字段，默认指向当前选中的上行/下行
                    "company_info": "测试公司信息"
                }
            }
            self.line_name_list = ["测试线路"]
            self.current_line.set("测试线路")
            self.current_line_data = self.line_data_dict["测试线路"]
            self.current_line_data["stations"] = self.current_line_data["upper_stations"]
            self.text_vars["text_var_3"].set("测试公司信息")
            return
        
        # 遍历线路文件
        for file_name in os.listdir(LINE_DB_DIR):
            if file_name.endswith(".txt"):
                file_path = os.path.join(LINE_DB_DIR, file_name)
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        lines = [l.strip() for l in f.readlines() if l.strip()]
                        if len(lines) < 1:
                            continue
                        
                        # 解析核心字段
                        line_name = lines[0]  # 第一行固定为线路名称
                        # 如果第一行是"[线路]"，则使用文件名作为线路名称
                        if line_name == "[线路]":
                            # 从文件名中提取线路名称（去掉.txt扩展名）
                            line_name = os.path.splitext(file_name)[0]
                            print(f"使用文件名作为线路名称：{line_name}")
                        # 如果线路名已经存在，添加文件名后缀以避免覆盖
                        if line_name in self.line_data_dict:
                            # 从文件名中提取后缀（如"1"）
                            file_base_name = os.path.splitext(file_name)[0]
                            if file_base_name != line_name:
                                line_name = file_base_name
                                print(f"线路名已存在，使用文件名作为线路名称：{line_name}")
                            else:
                                # 如果文件名和线路名相同，添加数字后缀
                                suffix = 1
                                while f"{line_name}{suffix}" in self.line_data_dict:
                                    suffix += 1
                                line_name = f"{line_name}{suffix}"
                                print(f"线路名已存在，添加后缀：{line_name}")
                        upper_cn_str = ""     # 上行中文站名（逗号分隔字符串）
                        upper_en_str = ""     # 上行英文站名（逗号分隔字符串）
                        company_info = ""
                        
                        # 逐行解析配置
                        for line in lines[1:]:
                            if line.startswith("上行中文站名："):
                                upper_cn_str = line.replace("上行中文站名：", "").strip()
                                # 兼容中文逗号，统一转为英文逗号
                                upper_cn_str = upper_cn_str.replace("，", ",")
                            elif line.startswith("上行英文站名："):
                                upper_en_str = line.replace("上行英文站名：", "").strip()
                                upper_en_str = upper_en_str.replace("，", ",")
                            elif line.startswith("公司信息："):
                                company_info = line.replace("公司信息：", "").strip()
                            elif line.startswith("所属公司="):
                                company_info = line.replace("所属公司=", "").strip()
                            elif line.startswith("服务热线："):
                                service_hotline = line.replace("服务热线：", "").strip()
                            elif line.startswith("上行方向："):
                                upper_direction = line.replace("上行方向：", "").strip()
                            elif line.startswith("下行方向："):
                                lower_direction = line.replace("下行方向：", "").strip()
                            elif line.startswith("上行首班车："):
                                upper_first_bus = line.replace("上行首班车：", "").strip()
                            elif line.startswith("上行末班车："):
                                upper_last_bus = line.replace("上行末班车：", "").strip()
                            elif line.startswith("下行首班车："):
                                lower_first_bus = line.replace("下行首班车：", "").strip()
                            elif line.startswith("下行末班车："):
                                lower_last_bus = line.replace("下行末班车：", "").strip()
                            # 新增：支持"上行车站="和"下行车站="格式
                            elif line.startswith("上行车站="):
                                # 提取上行车站，使用|分隔
                                upper_cn_str = line.replace("上行车站=", "").strip()
                                # 替换|为逗号
                                upper_cn_str = upper_cn_str.replace("|", ",")
                            elif line.startswith("上行车站英文="):
                                # 提取上行车站英文，使用|分隔
                                upper_en_str = line.replace("上行车站英文=", "").strip()
                                # 替换|为逗号
                                upper_en_str = upper_en_str.replace("|", ",")
                            elif line.startswith("下行车站="):
                                # 提取下行车站，使用|分隔
                                lower_cn_str = line.replace("下行车站=", "").strip()
                                # 替换|为逗号
                                lower_cn_str = lower_cn_str.replace("|", ",")
                            elif line.startswith("下行车站英文="):
                                # 提取下行车站英文，使用|分隔
                                lower_en_str = line.replace("下行车站英文=", "").strip()
                                # 替换|为逗号
                                lower_en_str = lower_en_str.replace("|", ",")
                            elif line.startswith("线路名="):
                                # 提取线路名
                                line_name = line.replace("线路名=", "").strip()
                        
                        # 拆分逗号分隔的站点列表（去空值）
                        upper_cn_list = [s.strip() for s in upper_cn_str.split(",") if s.strip()]
                        upper_en_list = [s.strip() for s in upper_en_str.split(",") if s.strip()]
                        
                        # 处理下行站点
                        lower_cn_list = []
                        lower_en_list = []
                        if 'lower_cn_str' in locals() and lower_cn_str:
                            lower_cn_list = [s.strip() for s in lower_cn_str.split(",") if s.strip()]
                        if 'lower_en_str' in locals() and lower_en_str:
                            lower_en_list = [s.strip() for s in lower_en_str.split(",") if s.strip()]
                        
                        # 处理中英文数量不一致的情况（补全）
                        max_len = max(len(upper_cn_list), len(upper_en_list))
                        upper_stations = []
                        for i in range(max_len):
                            # 中文缺失则补默认名称
                            cn_name = upper_cn_list[i] if i < len(upper_cn_list) else f"未命名站点{i+1}"
                            # 英文缺失则用中文大写拼音补全
                            en_name = upper_en_list[i] if i < len(upper_en_list) else cn_name.upper()
                            upper_stations.append({"cn_name": cn_name, "en_name": en_name})
                        
                        # 处理下行站点：优先使用文件中直接提供的下行站点信息
                        lower_stations = []
                        if lower_cn_list and lower_en_list:
                            # 有直接提供的下行站点信息
                            max_len_lower = max(len(lower_cn_list), len(lower_en_list))
                            for i in range(max_len_lower):
                                cn_name = lower_cn_list[i] if i < len(lower_cn_list) else f"未命名站点{i+1}"
                                en_name = lower_en_list[i] if i < len(lower_en_list) else cn_name.upper()
                                lower_stations.append({"cn_name": cn_name, "en_name": en_name})
                        else:
                            # 自动倒置上行站点顺序（中文+英文同步）
                            lower_stations = upper_stations[::-1]
                        
                        # 解析服务热线、首班车、末班车等信息（如果之前没有解析到）
                        if 'service_hotline' not in locals():
                            service_hotline = ""
                        if 'upper_direction' not in locals():
                            upper_direction = ""
                        if 'lower_direction' not in locals():
                            lower_direction = ""
                        if 'upper_first_bus' not in locals():
                            upper_first_bus = ""
                        if 'upper_last_bus' not in locals():
                            upper_last_bus = ""
                        if 'lower_first_bus' not in locals():
                            lower_first_bus = ""
                        if 'lower_last_bus' not in locals():
                            lower_last_bus = ""
                        
                        # 标记当前解析的是上行还是下行
                        current_direction = None
                        
                        # 逐行解析其他信息
                        for i, line in enumerate(lines):
                            line = line.strip()
                            if "电话=" in line:
                                # 提取服务热线（电话=后面的内容）
                                service_hotline = line.split("=", 1)[1].strip()
                            elif "上行方向=" in line:
                                # 提取上行方向（上行方向=后面的内容）
                                upper_direction = line.split("=", 1)[1].strip()
                                current_direction = "upper"
                            elif "下行方向=" in line:
                                # 提取下行方向（下行方向=后面的内容）
                                lower_direction = line.split("=", 1)[1].strip()
                                current_direction = "lower"
                            elif "首班车=" in line:
                                # 根据当前方向提取首班车
                                if current_direction == "upper":
                                    upper_first_bus = line.split("=", 1)[1].strip()
                                elif current_direction == "lower":
                                    lower_first_bus = line.split("=", 1)[1].strip()
                            elif "末班车=" in line:
                                # 根据当前方向提取末班车
                                if current_direction == "upper":
                                    upper_last_bus = line.split("=", 1)[1].strip()
                                elif current_direction == "lower":
                                    lower_last_bus = line.split("=", 1)[1].strip()
                            # 兼容旧格式
                            elif "【服务热线" in line:
                                # 提取服务热线
                                start = line.find("【") + 1
                                end = line.find("】")
                                if start < end:
                                    service_hotline = line[start:end]
                            elif line == "上行方向":
                                # 读取上行方向
                                if i + 1 < len(lines):
                                    next_line = lines[i + 1].strip()
                                    if "【" in next_line and "】" in next_line:
                                        start = next_line.find("【") + 1
                                        end = next_line.find("】")
                                        if start < end:
                                            upper_direction = next_line[start:end]
                            elif line == "下行方向":
                                # 读取下行方向
                                if i + 1 < len(lines):
                                    next_line = lines[i + 1].strip()
                                    if "【" in next_line and "】" in next_line:
                                        start = next_line.find("【") + 1
                                        end = next_line.find("】")
                                        if start < end:
                                            lower_direction = next_line[start:end]
                            elif "首班车：" in line and "上行方向" in "".join(lines[:i]):
                                # 读取上行首班车
                                if "【" in line and "】" in line:
                                    start = line.find("【") + 1
                                    end = line.find("】")
                                    if start < end:
                                        upper_first_bus = line[start:end]
                            elif "末班车：" in line and "上行方向" in "".join(lines[:i]):
                                # 读取上行末班车
                                if "【" in line and "】" in line:
                                    start = line.find("【") + 1
                                    end = line.find("】")
                                    if start < end:
                                        upper_last_bus = line[start:end]
                            elif "首班车：" in line and "下行方向" in "".join(lines[:i]):
                                # 读取下行首班车
                                if "【" in line and "】" in line:
                                    start = line.find("【") + 1
                                    end = line.find("】")
                                    if start < end:
                                        lower_first_bus = line[start:end]
                            elif "末班车：" in line and "下行方向" in "".join(lines[:i]):
                                # 读取下行末班车
                                if "【" in line and "】" in line:
                                    start = line.find("【") + 1
                                    end = line.find("】")
                                    if start < end:
                                        lower_last_bus = line[start:end]
                        
                        # 打印调试信息
                        print(f"调试信息 - 线路：{line_name}")
                        print(f"服务热线：{service_hotline}")
                        print(f"上行方向：{upper_direction}")
                        print(f"上行首班车：{upper_first_bus}")
                        print(f"上行末班车：{upper_last_bus}")
                        print(f"下行方向：{lower_direction}")
                        print(f"下行首班车：{lower_first_bus}")
                        print(f"下行末班车：{lower_last_bus}")
                        
                        # 组装线路数据（兼容原有逻辑）
                        line_data = {
                            "line_name": line_name,
                            "upper_stations": upper_stations,  # 上行站点列表
                            "lower_stations": lower_stations,  # 下行站点列表（上行倒置）
                            "current_station_type": "upper",   # 默认选中上行
                            "stations": upper_stations,        # 兼容原有stations字段
                            "company_info": company_info,
                            "service_hotline": service_hotline,
                            "upper_direction": upper_direction,
                            "lower_direction": lower_direction,
                            "upper_first_bus": upper_first_bus,
                            "upper_last_bus": upper_last_bus,
                            "lower_first_bus": lower_first_bus,
                            "lower_last_bus": lower_last_bus
                        }
                        
                        # 打印调试信息
                        print(f"解析线路 {line_name} 信息：")
                        print(f"  服务热线: {service_hotline}")
                        print(f"  上行方向: {upper_direction}")
                        print(f"  上行首班车: {upper_first_bus}")
                        print(f"  上行末班车: {upper_last_bus}")
                        print(f"  下行方向: {lower_direction}")
                        print(f"  下行首班车: {lower_first_bus}")
                        print(f"  下行末班车: {lower_last_bus}")
                        print(f"  上行站点数量: {len(upper_stations)}")
                        print(f"  下行站点数量: {len(lower_stations)}")
                        if upper_stations:
                            print(f"  上行首站: {upper_stations[0]['cn_name']}")
                            print(f"  上行末站: {upper_stations[-1]['cn_name']}")
                        if lower_stations:
                            print(f"  下行首站: {lower_stations[0]['cn_name']}")
                            print(f"  下行末站: {lower_stations[-1]['cn_name']}")
                        
                        # 检查线路名称是否为空
                        if line_name.strip():
                            self.line_data_dict[line_name] = line_data
                            self.line_name_list.append(line_name)
                        else:
                            print(f"跳过空线路名称的文件：{file_name}")
                        
                except Exception as e:
                    print(f"加载线路失败 {file_path}：{e}")
                    continue
        
        # 不设置默认线路，仅显示空白初始化界面
        # 当用户选择线路后才显示线路信息
        self.current_line.set("请选择线路")
        self.current_line_data = {
            "line_name": "",
            "direction": "上行",
            "upper_stations": [],
            "lower_stations": [],
            "stations": [],
            "company_info": "",
            "service_hotline": "",
            "first_time": "",
            "last_time": "",
            "reverse_first_time": "",
            "reverse_last_time": "",
            "base_station": "",
            "terminal_station": ""
        }
        self.text_vars["text_var_3"].set("")
        
        # 定义模板1和模板2的线路
        self.template1_lines = ["奉贤21路", "虹桥枢纽4路", "虹桥枢纽7路"]
        self.template2_lines = ["576路"]
        
        # 按模板分组线路
        self.template1_line_names = [line for line in self.line_name_list if line in self.template1_lines]
        self.template2_line_names = [line for line in self.line_name_list if line in self.template2_lines]
        
        # 加载线路与模板的关联数据
        import json
        template_map_file = os.path.join(LINE_CONFIG_DIR, "line_template_map.json")
        self.line_template_map = {}
        if os.path.exists(template_map_file):
            try:
                with open(template_map_file, "r", encoding="utf-8") as f:
                    self.line_template_map = json.load(f)
                print(f"已加载线路与模板的关联数据：{self.line_template_map}")
            except Exception as e:
                print(f"加载线路与模板关联数据失败：{e}")
        
        # 初始显示请选择线路
        if hasattr(self, 'line_combobox'):
            self.line_combobox['values'] = ["请选择线路"]
            print("已更新线路选择下拉框为初始状态")
        
        # 更新站点选择框，确保在没选择线路时显示为空
        if hasattr(self, 'current_station_combo') and hasattr(self, 'next_station_combo'):
            self.current_station_combo['values'] = []
            self.next_station_combo['values'] = []
            self.current_station_var.set("")
            self.next_station_var.set("")
            print("已更新站点选择框为初始状态")
        
        print(f"线路加载完成，共 {len(self.line_name_list)} 条线路")
        print(f"线路列表：{self.line_name_list}")

    def toggle_toolbar(self):
        """切换工具栏选择菜单的显示/隐藏"""
        try:
            # 创建一个弹出菜单
            tool_menu = tk.Menu(self.root, tearoff=0)
            
            # 文本框工具选项
            def open_textbox_toolbar():
                # 检查工具栏窗口是否存在且有效
                if not hasattr(self, 'toolbar_window') or not self.toolbar_window or not self.toolbar_window.winfo_exists():
                    # 重新创建工具栏窗口
                    self.toolbar_window = tk.Toplevel(self.root)
                    self.toolbar_window.title("文本框控制工具栏")
                    self.toolbar_window.geometry("350x500")
                    self.toolbar_window.resizable(False, False)
                    
                    # 创建工具栏内容
                    toolbar_frame = tk.Frame(self.toolbar_window, bg="#f0f0f0", relief=tk.RAISED, bd=2)
                    toolbar_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
                    
                    # 字体选择
                    tk.Label(toolbar_frame, text="字体：", bg="#f0f0f0").grid(row=0, column=0, padx=5, pady=3, sticky=tk.W)
                    self.font_var = tk.StringVar(value=self.text_box_configs[f"text_box_{self.active_text_box}"]["font_name"])
                    try:
                        self.font_list = [font for font in tkfont.families() if "宋体" in font or "黑体" in font or "综艺" in font or "微软雅黑" in font]
                        if not self.font_list:
                            self.font_list = ["宋体", "黑体", "微软雅黑"]
                    except:
                        self.font_list = ["宋体", "黑体", "微软雅黑"]
                    
                    self.font_combobox = ttk.Combobox(toolbar_frame, textvariable=self.font_var, values=self.font_list, width=15)
                    self.font_combobox.grid(row=0, column=1, padx=5, pady=3, sticky=tk.W)
                    self.font_combobox.bind("<<ComboboxSelected>>", self.update_font)
                    
                    # 字号调整
                    tk.Label(toolbar_frame, text="字号：", bg="#f0f0f0").grid(row=1, column=0, padx=5, pady=3, sticky=tk.W)
                    self.font_size_var = tk.StringVar(value=str(self.text_box_configs[f"text_box_{self.active_text_box}"]["font_size"]))
                    self.font_size_entry = tk.Entry(toolbar_frame, textvariable=self.font_size_var, width=8)
                    self.font_size_entry.grid(row=1, column=1, padx=5, pady=3, sticky=tk.W)
                    self.btn_apply_size = tk.Button(toolbar_frame, text="应用字号", bg="white", command=self.update_font_size)
                    self.btn_apply_size.grid(row=1, column=2, padx=5, pady=3, sticky=tk.W)
                    
                    # 字体颜色
                    tk.Label(toolbar_frame, text="字体颜色：", bg="#f0f0f0").grid(row=2, column=0, padx=5, pady=3, sticky=tk.W)
                    self.font_color_var = tk.StringVar(value=self.text_box_configs[f"text_box_{self.active_text_box}"]["font_color"])
                    self.font_color_entry = tk.Entry(toolbar_frame, textvariable=self.font_color_var, width=10)
                    self.font_color_entry.grid(row=2, column=1, padx=5, pady=3, sticky=tk.W)
                    self.btn_font_color_picker = tk.Button(toolbar_frame, text="调色盘", bg="white", command=self.choose_font_color)
                    self.btn_font_color_picker.grid(row=2, column=2, padx=5, pady=3, sticky=tk.W)
                    
                    # 应用颜色按钮与第二行对齐
                    self.btn_apply_font_color = tk.Button(toolbar_frame, text="应用颜色", bg="white", command=self.update_font_color)
                    self.btn_apply_font_color.grid(row=3, column=2, padx=5, pady=3, sticky=tk.W)
                    
                    # 文本框选择区
                    tk.Label(toolbar_frame, text="文本框：", bg="#f0f0f0").grid(row=4, column=0, padx=5, pady=3, sticky=tk.W)
                    self.active_box_var = tk.StringVar(value=f"文本框 1 (线路名称)")
                    box_options = [
                        "文本框 1 (线路名称)",
                        "文本框 2 (下一站)",
                        "文本框 3 (公司信息)",
                        "文本框 4 (英文站名)",
                        "文本框 5 (终点站)",
                        "文本框 6 (初始化线路名称)",
                        "文本框 7 (线路名称2)",
                        "文本框 8 (公司信息2)",
                        "文本框 9",
                        "文本框 10",
                        "文本框 11",
                        "文本框 12",
                        "文本框 13",
                        "文本框 14",
                        "文本框 15",
                        "文本框 16",
                        "文本框 17",
                        "文本框 18",
                        "文本框 19",
                        "文本框 20",
                        "文本框 21",
                        "文本框 22",
                        "文本框 23",
                        "文本框 24",
                        "文本框 25",
                        "文本框 26",
                        "文本框 27",
                        "文本框 28",
                        "文本框 29",
                        "文本框 30",
                        "文本框 31",
                        "文本框 32",
                        "文本框 33",
                        "文本框 34",
                        "文本框 35"
                    ]
                    self.box_combobox = ttk.Combobox(toolbar_frame, textvariable=self.active_box_var, values=box_options, width=20, state="readonly")
                    self.box_combobox.grid(row=4, column=1, padx=5, pady=3, sticky=tk.W, columnspan=2)
                    self.box_combobox.bind("<<ComboboxSelected>>", self.on_box_select)
                    
                    # 锁定按钮 - 根据当前is_locked状态设置显示
                    if self.is_locked:
                        self.btn_lock = tk.Button(toolbar_frame, text="🔓 解锁", bg="#4CAF50", command=self.toggle_lock)
                        # 如果已锁定，禁用相关控件
                        self.box_combobox.config(state="disabled")
                    else:
                        self.btn_lock = tk.Button(toolbar_frame, text="🔒 锁定", bg="#ff9800", command=self.toggle_lock)
                    self.btn_lock.grid(row=5, column=0, padx=5, pady=5, sticky=tk.W, columnspan=3)
                    
                    # 保存配置按钮
                    self.btn_save_config = tk.Button(toolbar_frame, text="💾 保存配置", bg="#2196f3", command=self.save_config)
                    self.btn_save_config.grid(row=6, column=0, padx=5, pady=5, sticky=tk.W, columnspan=3)
                    
                    # 恢复默认配置按钮
                    self.btn_reset = tk.Button(toolbar_frame, text="🔄 恢复默认", bg="#4caf50", command=self.reset_to_default)
                    self.btn_reset.grid(row=7, column=0, padx=5, pady=5, sticky=tk.W, columnspan=3)
                
                # 显示工具栏窗口
                self.root.update_idletasks()
                # 获取工具按钮的位置
                btn_x = self.btn_toolbar.winfo_x()
                btn_y = self.btn_toolbar.winfo_y()
                btn_height = self.btn_toolbar.winfo_height()
                # 获取主窗口的位置
                root_x = self.root.winfo_x()
                root_y = self.root.winfo_y()
                # 计算工具栏窗口的位置（工具按钮下方）
                toolbar_width = 400
                toolbar_height = 650
                toolbar_x = root_x + btn_x + 100 + 10
                toolbar_y = root_y + btn_y + btn_height + 5
                self.toolbar_window.geometry(f"{toolbar_width}x{toolbar_height}+{toolbar_x}+{toolbar_y}")
                self.toolbar_window.deiconify()
            
            # 添加文本框工具选项
            tool_menu.add_command(label="文本框工具", command=open_textbox_toolbar)
            
            # 在工具按钮上显示菜单
            tool_menu.post(self.btn_toolbar.winfo_rootx(), self.btn_toolbar.winfo_rooty() + self.btn_toolbar.winfo_height())
        except Exception as e:
            print(f"打开工具栏失败：{e}")
            messagebox.showwarning("警告", f"打开工具栏失败：{str(e)}")

    def toggle_console(self):
        """切换LCD屏控制台的显示/隐藏"""
        # 不需要隐藏其他窗口，只管理当前窗口
        if self.console_window.state() == 'withdrawn':
            # 显示控制台窗口
            self.root.update_idletasks()
            root_x = self.root.winfo_x()
            root_y = self.root.winfo_y()
            root_height = self.root.winfo_height()
            console_width = 1200
            console_height = 150
            console_x = root_x
            console_y = root_y + root_height + 10
            self.console_window.geometry(f"{console_width}x{console_height}+{console_x}+{console_y}")
            self.console_window.deiconify()
        else:
            # 隐藏控制台窗口
            self.console_window.withdraw()

    def open_line_edit(self):
        """打开线路编辑窗口"""
        try:
            # 不需要隐藏其他窗口，只管理当前窗口
            
            # 检查线路编辑窗口是否已经打开
            if hasattr(self, 'line_edit_window') and self.line_edit_window:
                # 如果窗口已经打开，将其置于最前面
                try:
                    self.line_edit_window.edit_win.lift()
                    return
                except:
                    # 如果窗口已损坏，清理引用
                    self.line_edit_window = None
            
            # 强制更新UI，确保旧窗口完全销毁
            self.root.update_idletasks()
            
            # 创建新的线路编辑窗口并保存引用
            self.line_edit_window = LineAddEditWindow(self)
        except Exception as e:
            print(f"打开线路编辑窗口失败：{e}")
            messagebox.showerror("错误", f"打开线路编辑失败：{str(e)}", parent=self.root)

    def open_test_menu(self):
        """打开测试菜单"""
        try:
            # 创建一个弹出菜单
            test_menu = tk.Menu(self.root, tearoff=0)
            test_menu.add_command(label="3.png", command=lambda: self.test_background("3.png"))
            test_menu.add_command(label="4.png", command=lambda: self.test_background("4.png"))
            test_menu.add_command(label="5.png", command=lambda: self.test_background("5.png"))
            test_menu.add_separator()
            # 动态文本框平均分工具 - 仅在3.png界面有效
            if hasattr(self, 'is_debug_mode') and self.is_debug_mode:
                # 检查当前是否显示3.png
                is_3png_active = False
                if hasattr(self, 'lcd_bg_container') and hasattr(self.lcd_bg_container, 'image'):
                    # 通过检查背景图片判断是否是3.png
                    bg_filename = getattr(self, '_current_bg_filename', '')
                    is_3png_active = (bg_filename == "3.png")
                
                if is_3png_active:
                    test_menu.add_command(label="动态文本框平均分工具", command=self.open_average_tool_window)
                else:
                    test_menu.add_command(label="动态文本框平均分工具", command=lambda: messagebox.showwarning("提示", "请先切换到3.png界面", parent=self.root))
            else:
                test_menu.add_command(label="动态文本框平均分工具", command=lambda: messagebox.showwarning("提示", "请先改为调试模式", parent=self.root))
            
            # 在测试区域按钮上显示菜单
            test_menu.post(self.btn_test_area.winfo_rootx(), self.btn_test_area.winfo_rooty() + self.btn_test_area.winfo_height())
        except Exception as e:
            print(f"打开测试菜单失败：{e}")
            messagebox.showerror("错误", f"打开测试菜单失败：{str(e)}", parent=self.root)
    
    def toggle_debug_mode(self):
        """切换线路调试模式"""
        self.is_debug_mode = not self.is_debug_mode
        
        if self.is_debug_mode:
            # 暂停自动背景循环
            self.background_loop_running = False
            # 按钮变红
            self.btn_debug_mode.config(bg="red", text="调试中...")
            print("线路调试模式已开启，背景循环已暂停")
        else:
            # 恢复自动背景循环
            self.background_loop_running = True
            # 按钮变绿
            self.btn_debug_mode.config(bg="#4CAF50", fg="white", text="线路调试")
            print("线路调试模式已关闭，背景循环已恢复")
            
            # 重新启动循环
            self.start_background_loop()

    def open_average_tool_window(self):
        """打开动态文本框平均分工具窗口"""
        try:
            # 检查是否在调试模式
            if not hasattr(self, 'is_debug_mode') or not self.is_debug_mode:
                messagebox.showwarning("提示", "请先改为调试模式", parent=self.root)
                return
            
            # 检查是否显示3.png
            bg_filename = getattr(self, '_current_bg_filename', '')
            if bg_filename != "3.png":
                messagebox.showwarning("提示", "请先切换到3.png界面", parent=self.root)
                return
            
            # 如果窗口已存在，先关闭
            if hasattr(self, 'average_tool_window') and self.average_tool_window:
                try:
                    self.average_tool_window.destroy()
                except:
                    pass
            
            # 创建新窗口
            self.average_tool_window = tk.Toplevel(self.root)
            self.average_tool_window.title("动态文本框平均分工具")
            self.average_tool_window.geometry("550x500")
            self.average_tool_window.resizable(False, False)
            self.average_tool_window.transient(self.root)
            self.average_tool_window.grab_set()
            
            # 标题
            title_label = tk.Label(self.average_tool_window, text="动态文本框平均分工具", 
                                   font=("黑体", 16, "bold"))
            title_label.pack(pady=15)
            
            # 获取当前线路信息
            current_line_name = self.current_line.get() if hasattr(self, 'current_line') else "未选择"
            
            # 获取上下行站点数据
            upper_stations = []
            lower_stations = []
            
            if hasattr(self, 'current_line_data'):
                upper_stations = self.current_line_data.get('upper_stations', [])
                lower_stations = self.current_line_data.get('lower_stations', [])
            
            upper_count = len(upper_stations)
            lower_count = len(lower_stations)
            
            # 当前线路
            tk.Label(self.average_tool_window, text=f"当前线路：{current_line_name}", 
                     font=("宋体", 11)).pack(anchor="w", padx=30, pady=5)
            
            # 上行站点总数
            tk.Label(self.average_tool_window, text=f"上行站点总数：{upper_count}", 
                     font=("宋体", 11)).pack(anchor="w", padx=30, pady=5)
            
            # 下行站点总数
            tk.Label(self.average_tool_window, text=f"下行站点总数：{lower_count}", 
                     font=("宋体", 11)).pack(anchor="w", padx=30, pady=5)
            
            # 计算默认平均分
            def calculate_default_blocks(station_count):
                """计算默认分块数量"""
                if station_count < 30:
                    return "", ""  # 不需要平均分
                elif station_count <= 42:
                    # 平均分成2块
                    block1 = station_count // 2
                    block2 = station_count - block1
                    return str(block1), str(block2)
                else:
                    # 大于42站，平均分成3块
                    block_size = station_count // 3
                    remainder = station_count % 3
                    if remainder == 0:
                        return str(block_size), str(block_size)
                    elif remainder == 1:
                        return str(block_size + 1), str(block_size)
                    else:
                        return str(block_size + 1), str(block_size + 1)
            
            # 获取默认值
            upper_default1, upper_default2 = calculate_default_blocks(upper_count)
            lower_default1, lower_default2 = calculate_default_blocks(lower_count)
            
            # 上行分块设置框架
            upper_frame = tk.Frame(self.average_tool_window)
            upper_frame.pack(anchor="w", padx=30, pady=5, fill="x")
            
            tk.Label(upper_frame, text="上行第一块站点数：", 
                     font=("宋体", 11)).pack(side=tk.LEFT)
            upper_block1_entry = tk.Entry(upper_frame, width=8, font=("宋体", 11))
            upper_block1_entry.pack(side=tk.LEFT, padx=5)
            upper_block1_entry.insert(0, upper_default1)
            if upper_count < 30:
                upper_block1_entry.config(state="disabled")
            
            tk.Label(upper_frame, text="  第二块：", 
                     font=("宋体", 11)).pack(side=tk.LEFT)
            upper_block2_entry = tk.Entry(upper_frame, width=8, font=("宋体", 11))
            upper_block2_entry.pack(side=tk.LEFT, padx=5)
            upper_block2_entry.insert(0, upper_default2)
            if upper_count < 30:
                upper_block2_entry.config(state="disabled")
            
            # 下行分块设置框架
            lower_frame = tk.Frame(self.average_tool_window)
            lower_frame.pack(anchor="w", padx=30, pady=5, fill="x")
            
            tk.Label(lower_frame, text="下行第一块站点数：", 
                     font=("宋体", 11)).pack(side=tk.LEFT)
            lower_block1_entry = tk.Entry(lower_frame, width=8, font=("宋体", 11))
            lower_block1_entry.pack(side=tk.LEFT, padx=5)
            lower_block1_entry.insert(0, lower_default1)
            if lower_count < 30:
                lower_block1_entry.config(state="disabled")
            
            tk.Label(lower_frame, text="  第二块：", 
                     font=("宋体", 11)).pack(side=tk.LEFT)
            lower_block2_entry = tk.Entry(lower_frame, width=8, font=("宋体", 11))
            lower_block2_entry.pack(side=tk.LEFT, padx=5)
            lower_block2_entry.insert(0, lower_default2)
            if lower_count < 30:
                lower_block2_entry.config(state="disabled")
            
            # 提示信息
            if upper_count < 30 and lower_count < 30:
                tip_text = "提示：当前站点数小于30，无需平均分，请自行调节间隔"
                tk.Label(self.average_tool_window, text=tip_text, 
                         font=("宋体", 10), fg="red").pack(pady=10)
            else:
                tip_text = "提示：站点数≥30时可手动设置分块数量，留空则使用自动计算值"
                tk.Label(self.average_tool_window, text=tip_text, 
                         font=("宋体", 10), fg="gray").pack(pady=10)
            
            # 按钮框架
            btn_frame = tk.Frame(self.average_tool_window)
            btn_frame.pack(pady=15)
            
            def apply_average_settings():
                """应用平均分设置"""
                try:
                    # 获取输入值
                    upper_b1 = upper_block1_entry.get().strip()
                    upper_b2 = upper_block2_entry.get().strip()
                    lower_b1 = lower_block1_entry.get().strip()
                    lower_b2 = lower_block2_entry.get().strip()
                    
                    # 保存到线路配置
                    if not hasattr(self, 'current_line_data'):
                        messagebox.showwarning("警告", "请先选择线路", parent=self.average_tool_window)
                        return
                    
                    # 获取当前线路名称
                    line_name = self.current_line.get()
                    if not line_name or line_name == "请选择模板":
                        messagebox.showwarning("警告", "请先选择线路", parent=self.average_tool_window)
                        return
                    
                    # 验证并保存上行配置
                    upper_config = None
                    if upper_count >= 30:
                        # 解析输入值
                        ub1 = int(upper_b1) if upper_b1 else int(upper_default1)
                        ub2 = int(upper_b2) if upper_b2 else int(upper_default2)
                        
                        # 验证总数是否等于站点数
                        if ub1 + ub2 != upper_count:
                            messagebox.showerror("错误", 
                                f"上行分块总数 ({ub1}+{ub2}={ub1+ub2}) 必须等于上行站点总数 ({upper_count})", 
                                parent=self.average_tool_window)
                            return
                        
                        upper_config = {'block1': ub1, 'block2': ub2}
                    
                    # 验证并保存下行配置
                    lower_config = None
                    if lower_count >= 30:
                        # 解析输入值
                        lb1 = int(lower_b1) if lower_b1 else int(lower_default1)
                        lb2 = int(lower_b2) if lower_b2 else int(lower_default2)
                        
                        # 验证总数是否等于站点数
                        if lb1 + lb2 != lower_count:
                            messagebox.showerror("错误", 
                                f"下行分块总数 ({lb1}+{lb2}={lb1+lb2}) 必须等于下行站点总数 ({lower_count})", 
                                parent=self.average_tool_window)
                            return
                        
                        lower_config = {'block1': lb1, 'block2': lb2}
                    
                    # 保存到内存
                    if 'average_config' not in self.current_line_data:
                        self.current_line_data['average_config'] = {}
                    
                    if upper_config:
                        self.current_line_data['average_config']['upper'] = upper_config
                    if lower_config:
                        self.current_line_data['average_config']['lower'] = lower_config
                    
                    # 保存到线路JSON文件
                    line_config_file = os.path.join(LINE_CONFIG_DIR, f"{line_name}.json")
                    line_config = {}
                    
                    # 读取现有配置
                    if os.path.exists(line_config_file):
                        try:
                            with open(line_config_file, 'r', encoding='utf-8') as f:
                                line_config = json.load(f)
                        except:
                            pass
                    
                    # 更新平均分配置
                    line_config['average_config'] = self.current_line_data['average_config']
                    
                    # 保存到文件
                    with open(line_config_file, 'w', encoding='utf-8') as f:
                        json.dump(line_config, f, ensure_ascii=False, indent=4)
                    
                    messagebox.showinfo("成功", f"平均分设置已应用并保存到 [{line_name}.json]！", parent=self.average_tool_window)
                    print(f"平均分设置已保存到文件：上行 {upper_config}, 下行 {lower_config}")
                    
                    # 刷新显示
                    self.create_vertical_station_text_boxes()
                    
                except ValueError as ve:
                    messagebox.showerror("错误", f"输入值无效，请输入数字：{str(ve)}", parent=self.average_tool_window)
                except Exception as e:
                    messagebox.showerror("错误", f"应用设置失败：{str(e)}", parent=self.average_tool_window)
            
            tk.Button(btn_frame, text="应用设置", width=12, bg="#4CAF50", fg="white",
                     command=apply_average_settings).pack(side=tk.LEFT, padx=10)
            tk.Button(btn_frame, text="关闭", width=10, 
                     command=self.average_tool_window.destroy).pack(side=tk.LEFT, padx=10)
            
        except Exception as e:
            print(f"打开平均分工具窗口失败：{e}")
            messagebox.showerror("错误", f"打开工具窗口失败：{str(e)}", parent=self.root)

    def on_main_template_select(self, event):
        """主窗口选择模板"""
        try:
            selected_template = self.main_template_var.get()
            
            # 同步更新文本框控制工具栏中的模板选择（如果已创建）
            if hasattr(self, 'template_var'):
                self.template_var.set(selected_template)
            
            if selected_template == "凯伦模板1":
                # 凯伦模板1使用默认配置
                if hasattr(self, 'box_combobox') and self.box_combobox.winfo_exists():
                    self.box_combobox.config(values=self.box_options_kailun1)
                # 默认选择第一个文本框
                self.active_box_var.set("文本框 1 (线路名称)")
                self.active_text_box = 1
                # 更新工具栏显示
                self.update_toolbar_values()
                # 重新加载背景图片（从凯伦模板1文件夹）
                self.load_default_backgrounds()
                # 更新线路选择框，显示模板1的线路
                if hasattr(self, 'line_combobox'):
                    # 构建线路选择框的选项，移除分隔符
                    # 包含预设的模板1线路和通过add_line方法新增的模板1线路
                    template1_lines = self.template1_line_names.copy()
                    if hasattr(self, 'line_template_map'):
                        for line, template in self.line_template_map.items():
                            # 确保线路名称是字符串且不为空
                            if isinstance(line, str) and line.strip() and template == "凯伦模板1" and line not in template1_lines:
                                template1_lines.append(line)
                    line_options = ["请选择线路"] + template1_lines
                    self.line_combobox['values'] = line_options
                    self.current_line.set("请选择线路")
                    print(f"已更新线路选择下拉框，显示模板1线路：{template1_lines}")
            else:
                # 加载保存的模板配置
                self.load_template(selected_template)
                # 更新线路选择框，显示模板2的线路
                if hasattr(self, 'line_combobox'):
                    # 构建线路选择框的选项，移除分隔符
                    # 包含预设的模板2线路和通过add_line方法新增的模板2线路
                    template2_lines = self.template2_line_names.copy()
                    if hasattr(self, 'line_template_map'):
                        for line, template in self.line_template_map.items():
                            # 确保线路名称是字符串且不为空
                            if isinstance(line, str) and line.strip() and template == "凯伦模板2" and line not in template2_lines:
                                template2_lines.append(line)
                    line_options = ["请选择线路"] + template2_lines
                    self.line_combobox['values'] = line_options
                    self.current_line.set("请选择线路")
                    print(f"已更新线路选择下拉框，显示模板2线路：{template2_lines}")
            
            # 刷新当前显示的背景
            self.refresh_current_background()
            print(f"主窗口已选择模板：{selected_template}")
        except Exception as e:
            print(f"主窗口选择模板失败：{e}")
    
    def create_template_context_menu(self, widget):
        """创建模板右键菜单"""
        context_menu = tk.Menu(self.root, tearoff=0)
        # 添加删除当前选中模板的选项
        template_name = widget.get()
        if template_name and template_name != "默认":
            context_menu.add_command(label=f"删除模板 '{template_name}'", command=lambda: self.delete_template(widget))
        # 添加删除其他模板的选项
        for template in widget['values']:
            if template != "默认" and template != template_name:
                context_menu.add_command(label=f"删除模板 '{template}'", command=lambda t=template: self.delete_template_by_name(t))
        return context_menu
    
    def on_template_right_click(self, event, widget):
        """模板下拉框右键点击事件"""
        menu = self.create_template_context_menu(widget)
        menu.post(event.x_root, event.y_root)
    
    def delete_template_by_name(self, template_name):
        """通过模板名称删除模板"""
        try:
            if not template_name or template_name == "默认":
                return
            
            # 询问确认
            if not messagebox.askyesno("确认删除", f"确定要删除模板 '{template_name}' 吗？", parent=self.root):
                return
            
            # 删除模板配置文件
            template_file = os.path.join(BASE_DIR, "templates", f"{template_name}.json")
            if os.path.exists(template_file):
                os.remove(template_file)
            
            # 从主窗口模板列表中移除
            main_values = list(self.main_template_combo['values'])
            if template_name in main_values:
                main_values.remove(template_name)
                self.main_template_combo['values'] = main_values
            
            # 从工具栏模板列表中移除
            if hasattr(self, 'template_combobox') and self.template_combobox.winfo_exists():
                toolbar_values = list(self.template_combobox['values'])
                if template_name in toolbar_values:
                    toolbar_values.remove(template_name)
                    self.template_combobox['values'] = toolbar_values
            
            # 如果当前选中的是被删除的模板，切换到默认模板
            if self.main_template_var.get() == template_name:
                self.main_template_var.set("默认")
                if hasattr(self, 'template_var'):
                    self.template_var.set("默认")
                
                # 清空显示内容
                self.hide_all_text_boxes()
                if hasattr(self, 'temp_text_box') and self.temp_text_box:
                    try:
                        self.temp_text_box.place_forget()
                    except:
                        pass
                self.stop_blinking_circle()
                self.lcd_bg_container.config(image="", text="", bg="black")
            
            print(f"模板 '{template_name}' 已删除")
            messagebox.showinfo("删除成功", f"模板 '{template_name}' 已删除！")
            
        except Exception as e:
            print(f"删除模板失败：{e}")
            messagebox.showerror("错误", f"删除模板失败：{str(e)}")
    
    def delete_template(self, widget):
        """删除模板"""
        try:
            template_name = widget.get()
            if not template_name or template_name == "默认":
                return
            
            # 询问确认
            if not messagebox.askyesno("确认删除", f"确定要删除模板 '{template_name}' 吗？", parent=self.root):
                return
            
            # 删除模板配置文件
            template_file = os.path.join(BASE_DIR, "templates", f"{template_name}.json")
            if os.path.exists(template_file):
                os.remove(template_file)
            
            # 从主窗口模板列表中移除
            main_values = list(self.main_template_combo['values'])
            if template_name in main_values:
                main_values.remove(template_name)
                self.main_template_combo['values'] = main_values
            
            # 从工具栏模板列表中移除
            if hasattr(self, 'template_combobox') and self.template_combobox.winfo_exists():
                toolbar_values = list(self.template_combobox['values'])
                if template_name in toolbar_values:
                    toolbar_values.remove(template_name)
                    self.template_combobox['values'] = toolbar_values
            
            # 选择默认模板
            self.main_template_var.set("默认")
            if hasattr(self, 'template_var'):
                self.template_var.set("默认")
            
            # 清空显示内容
            self.hide_all_text_boxes()
            if hasattr(self, 'temp_text_box') and self.temp_text_box:
                try:
                    self.temp_text_box.place_forget()
                except:
                    pass
            self.stop_blinking_circle()
            self.lcd_bg_container.config(image="", text="", bg="black")
            
            print(f"模板 '{template_name}' 已删除")
            messagebox.showinfo("删除成功", f"模板 '{template_name}' 已删除！")
            
        except Exception as e:
            print(f"删除模板失败：{e}")
            messagebox.showerror("错误", f"删除模板失败：{str(e)}")
    
    def load_template(self, template_name):
        """加载保存的模板配置"""
        try:
            template_file = os.path.join(BASE_DIR, "templates", f"{template_name}.json")
            if not os.path.exists(template_file):
                print(f"模板文件不存在：{template_file}")
                # 复制凯伦模板1的配置
                print(f"正在复制凯伦模板1的配置到 {template_name}...")
                # 使用默认配置（凯伦模板1的配置）
                self.text_box_configs = {}
                for i in range(1, 36):
                    key = f"text_box_{i}"
                    self.text_box_configs[key] = DEFAULT_CONFIG[key].copy()
                # 复制动态文本框1配置
                if "dynamic_text_box_1" in DEFAULT_CONFIG:
                    self.text_box_configs["dynamic_text_box_1"] = DEFAULT_CONFIG["dynamic_text_box_1"].copy()
                # 保存到新模板文件
                template_dir = os.path.join(BASE_DIR, "templates")
                if not os.path.exists(template_dir):
                    os.makedirs(template_dir)
                template_config = {
                    "text_box_configs": self.text_box_configs,
                    "temp_config": self.temp_config,
                    "blinking_circle_config": getattr(self, 'blinking_circle_config', {})
                }
                with open(template_file, "w", encoding="utf-8") as f:
                    json.dump(template_config, f, ensure_ascii=False, indent=4)
                print(f"已复制凯伦模板1的配置到 {template_name}")
            
            with open(template_file, "r", encoding="utf-8") as f:
                template_config = json.load(f)
            
            # 加载文本框配置
            if "text_box_configs" in template_config:
                # 完全替换文本框配置，而不是只更新
                self.text_box_configs = template_config["text_box_configs"].copy()
            
            # 加载温度配置
            if "temp_config" in template_config and hasattr(self, 'temp_config'):
                self.temp_config.update(template_config["temp_config"])
            
            # 加载闪烁圆形配置
            if "blinking_circle_config" in template_config and hasattr(self, 'blinking_circle_config'):
                self.blinking_circle_config.update(template_config["blinking_circle_config"])
            
            # 更新文本框选择框（使用凯伦模板1的选项，因为文本框结构相同）
            if hasattr(self, 'box_combobox') and self.box_combobox.winfo_exists():
                self.box_combobox.config(values=self.box_options_kailun1)
            
            # 默认选择第一个文本框
            if hasattr(self, 'active_box_var'):
                self.active_box_var.set("文本框 1 (线路名称)")
            self.active_text_box = 1
            
            # 更新工具栏显示
            self.update_toolbar_values()
            
            # 应用配置到所有文本框
            self.apply_text_box_configs()
            
            # 重新加载背景图片（从模板对应的文件夹）
            self.load_default_backgrounds()
            # 刷新当前显示的背景
            self.refresh_current_background()
            
            print(f"已加载模板：{template_name}")
            
        except Exception as e:
            print(f"加载模板失败：{e}")
            messagebox.showerror("错误", f"加载模板失败：{str(e)}")

    def update_toolbar_values(self):
        """更新工具栏显示值"""
        try:
            if isinstance(self.active_text_box, int):
                box_key = f"text_box_{self.active_text_box}"
                if box_key in self.text_box_configs:
                    config = self.text_box_configs[box_key]
                    self.x_var.set(str(config["x"]))
                    self.y_var.set(str(config["y"]))
                    self.bg_color_var.set(config["bg_color"])
        except Exception as e:
            print(f"更新工具栏值失败：{e}")

    def create_new_template(self):
        """新建模板 - 先输入模板名称，然后清空当前显示内容"""
        try:
            # 1. 先弹出输入框，让用户输入模板名称
            template_name = simpledialog.askstring("新建模板", "请输入新模板名称：", parent=self.root)
            if not template_name:
                return  # 用户取消输入
            
            # 检查模板名称是否已存在
            if template_name in self.template_combobox['values']:
                messagebox.showwarning("警告", f"模板 '{template_name}' 已存在！", parent=self.root)
                return
            
            # 2. 停止背景循环
            self.background_loop_running = False
            if hasattr(self, 'loop_after_id') and self.loop_after_id:
                try:
                    self.root.after_cancel(self.loop_after_id)
                    self.loop_after_id = None
                except:
                    pass
            
            # 3. 隐藏所有文本框
            self.hide_all_text_boxes()
            
            # 4. 隐藏温度文本框
            if hasattr(self, 'temp_text_box') and self.temp_text_box:
                try:
                    self.temp_text_box.place_forget()
                except:
                    pass
            
            # 5. 隐藏闪烁圆形
            self.stop_blinking_circle()
            
            # 6. 清空LCD背景（显示黑色背景或默认背景）
            self.lcd_bg_container.config(image="", text="", bg="black")
            
            # 7. 重置线路信息（但不删除线路数据）
            self.current_line.set("请选择线路")
            self.current_line_data = {}
            self.current_station_idx = 0
            
            # 8. 更新站点下拉框
            self.update_station_combos()
            
            # 9. 添加到模板列表
            # 更新主窗口的模板选择框
            main_values = list(self.main_template_combo['values'])
            if template_name not in main_values:
                main_values.append(template_name)
                self.main_template_combo['values'] = main_values
            self.main_template_var.set(template_name)
            
            # 更新文本框控制工具栏中的模板选择框
            if hasattr(self, 'template_combobox') and self.template_combobox.winfo_exists():
                toolbar_values = list(self.template_combobox['values'])
                if template_name not in toolbar_values:
                    toolbar_values.append(template_name)
                    self.template_combobox['values'] = toolbar_values
                self.template_var.set(template_name)
            
            # 10. 创建模板配置文件
            template_config = {
                "name": template_name,
                "text_box_configs": {},
                "temp_config": self.temp_config.copy() if hasattr(self, 'temp_config') else {},
                "blinking_circle_config": getattr(self, 'blinking_circle_config', {})
            }
            template_dir = os.path.join(BASE_DIR, "templates")
            if not os.path.exists(template_dir):
                os.makedirs(template_dir)
            template_file = os.path.join(template_dir, f"{template_name}.json")
            with open(template_file, "w", encoding="utf-8") as f:
                json.dump(template_config, f, ensure_ascii=False, indent=4)
            
            # 11. 显示提示信息
            print(f"已创建新模板：{template_name}")
            messagebox.showinfo("新建模板", f"模板 '{template_name}' 已创建！\n所有显示内容已清空，请重新配置。\n\n背景图片请放入 '{template_name}' 文件夹中。")
            
        except Exception as e:
            print(f"新建模板失败：{e}")
            messagebox.showerror("错误", f"新建模板失败：{str(e)}")

    def save_template(self):
        """保存当前配置到已选中的模板"""
        try:
            # 获取当前选中的模板名称
            template_name = self.main_template_var.get()
            
            if not template_name or template_name == "默认":
                messagebox.showwarning("警告", "请先选择一个模板！", parent=self.root)
                return
            
            # 保存当前文本框配置
            template_config = {
                "name": template_name,
                "text_box_configs": self.text_box_configs.copy(),
                "temp_config": self.temp_config.copy() if hasattr(self, 'temp_config') else {},
                "blinking_circle_config": self.blinking_circle_config.copy() if hasattr(self, 'blinking_circle_config') else {}
            }
            
            # 保存到模板配置文件
            template_dir = os.path.join(BASE_DIR, "templates")
            if not os.path.exists(template_dir):
                os.makedirs(template_dir)
            
            template_file = os.path.join(template_dir, f"{template_name}.json")
            with open(template_file, "w", encoding="utf-8") as f:
                json.dump(template_config, f, ensure_ascii=False, indent=4)
            
            print(f"模板 '{template_name}' 已保存到：{template_file}")
            messagebox.showinfo("保存成功", f"模板 '{template_name}' 已保存！")
            
        except Exception as e:
            print(f"保存模板失败：{e}")
            messagebox.showerror("错误", f"保存模板失败：{str(e)}")

    def update_font(self, event=None):
        """更新当前选中文本框的字体（修复AttributeError核心方法）"""
        if self.is_locked:
            return
        try:
            new_font = self.font_var.get()
            config = self.text_box_configs[f"text_box_{self.active_text_box}"]
            config["font_name"] = new_font
            self.create_text_box(self.active_text_box)
            self.auto_save_line_config()
        except Exception as e:
            print(f"更新字体失败：{e}")
            messagebox.showwarning("警告", f"更新字体失败：{str(e)}")

    def on_template_select(self, event):
        """选择模板（文本框控制工具栏）"""
        try:
            selected_template = self.template_var.get()
            
            # 同步更新主窗口的模板选择
            self.main_template_var.set(selected_template)
            
            if selected_template == "凯伦模板1":
                # 更新文本框选择框为凯伦模板1的选项（检查控件是否存在）
                if hasattr(self, 'box_combobox') and self.box_combobox.winfo_exists():
                    self.box_combobox.config(values=self.box_options_kailun1)
                # 默认选择第一个文本框
                self.active_box_var.set("文本框 1 (线路名称)")
                self.active_text_box = 1
                # 更新工具栏显示
                self.update_toolbar_values()
                print(f"已切换到模板：{selected_template}")
            else:
                # 加载保存的模板配置
                self.load_template(selected_template)
        except Exception as e:
            print(f"选择模板失败：{e}")

    def on_box_select(self, event):
        """切换编辑的文本框"""
        try:
            selected = self.active_box_var.get()
            
            # 检查是否是动态文本框1
            if "动态文本框1" in selected:
                self.active_text_box = "dynamic_text_box_1"
                # 更新动态文本框1的调整控件值
                config = self.text_box_configs["dynamic_text_box_1"]
                self.dyn_x_var.set(str(config.get("x", 310)))
                self.dyn_y_var.set(str(config.get("y", 64)))
                self.dyn_font_size_var.set(str(config.get("font_size", 13)))
                self.dyn_spacing_var.set(str(config.get("spacing", 25)))
                self.background_loop_running = False
                return
            
            # 提取文本框编号
            parts = selected.split(" ")
            self.active_text_box = int(parts[1])
            
            # 确保文本框有配置
            box_key = f"text_box_{self.active_text_box}"
            if box_key not in self.text_box_configs:
                # 为文本框创建默认配置
                self.text_box_configs[box_key] = {
                    "font_name": "方正综艺简体",
                    "font_size": 20,
                    "font_color": "#000000",
                    "bg_color": "#FFFFFF",
                    "x": 500,
                    "y": 150,
                    "anchor": "center"
                }
            
            config = self.text_box_configs[box_key]
            self.font_var.set(config["font_name"])
            self.font_size_var.set(str(config["font_size"]))
            self.x_var.set(str(config["x"]))
            self.y_var.set(str(config["y"]))
            self.bg_color_var.set(config["bg_color"])
            self.font_color_var.set(config["font_color"])
            
            # 检查是否是文本框33、34、35
            box_num = self.active_text_box
            
            # 如果是文本框33或34，仅在出站时显示
            if box_num == 33 or box_num == 34:
                if self.current_loop != 'depart':
                    # 不在出站模式，隐藏并跳过显示
                    if box_key in self.text_boxes:
                        self.text_boxes[box_key].place_forget()
                    self.background_loop_running = False
                    return
            # 如果是文本框35，仅在进站时显示
            elif box_num == 35:
                if self.current_loop != 'arrive':
                    # 不在进站模式，隐藏并跳过显示
                    if box_key in self.text_boxes:
                        self.text_boxes[box_key].place_forget()
                    self.background_loop_running = False
                    return
            
            # 重新显示并置顶选中的文本框
            if box_key in self.text_boxes:
                self.text_boxes[box_key].place(
                    x=config["x"],
                    y=config["y"],
                    anchor=tk.CENTER
                )
                self.text_boxes[box_key].lift()
            
            # 暂停背景循环，避免自动切换覆盖选择
            self.background_loop_running = False
        except Exception as e:
            print(f"切换文本框失败：{e}")
            self.active_text_box = 1

    def on_text_box_click(self, event, box_num):
        """文本框点击事件，自动跳转到工具栏选择框"""
        # 更新当前活动文本框
        self.active_text_box = box_num
        
        # 更新工具栏中的文本框选择
        if hasattr(self, 'active_box_var'):
            # 根据box_num获取对应的文本框名称
            if box_num <= 35:
                if box_num == 1:
                    display_name = "文本框 1 (线路名称)"
                elif box_num == 2:
                    display_name = "文本框 2 (下一站)"
                elif box_num == 3:
                    display_name = "文本框 3 (公司信息)"
                elif box_num == 4:
                    display_name = "文本框 4 (英文站名)"
                elif box_num == 5:
                    display_name = "文本框 5 (线路终点)"
                elif box_num == 6:
                    display_name = "文本框 6 (初始化专用)"
                elif box_num == 7:
                    display_name = "文本框 7 (线路名称)"
                elif box_num == 8:
                    display_name = "文本框 8 (公司信息)"
                elif box_num == 9:
                    display_name = "文本框 9 (服务热线)"
                elif box_num == 10:
                    display_name = "文本框 10 (上行方向)"
                elif box_num == 11:
                    display_name = "文本框 11 (下行方向)"
                elif box_num == 12:
                    display_name = "文本框 12 (上行首班车)"
                elif box_num == 13:
                    display_name = "文本框 13 (上行末班车)"
                elif box_num == 14:
                    display_name = "文本框 14 (下行首班车)"
                elif box_num == 15:
                    display_name = "文本框 15 (下行末班车)"
                elif box_num == 21:
                    display_name = "文本框 21 (5.png中文站名1)"
                elif box_num == 22:
                    display_name = "文本框 22 (5.png英文站名1)"
                elif box_num == 23:
                    display_name = "文本框 23 (5.png中文站名2)"
                elif box_num == 24:
                    display_name = "文本框 24 (5.png英文站名2)"
                elif box_num == 25:
                    display_name = "文本框 25 (5.png中文站名3)"
                elif box_num == 26:
                    display_name = "文本框 26 (5.png英文站名3)"
                elif box_num == 27:
                    display_name = "文本框 27 (4.png中文站名1-上一站)"
                elif box_num == 28:
                    display_name = "文本框 28 (4.png英文站名1-上一站)"
                elif box_num == 29:
                    display_name = "文本框 29 (4.png中文站名2-本站)"
                elif box_num == 30:
                    display_name = "文本框 30 (4.png英文站名2-本站)"
                elif box_num == 31:
                    display_name = "文本框 31 (4.png中文站名3-下一站)"
                elif box_num == 32:
                    display_name = "文本框 32 (4.png英文站名3-下一站)"
                elif box_num == 33:
                    display_name = "文本框 33 (1.1出-下一站)"
                elif box_num == 34:
                    display_name = "文本框 34 (1.2英-Next stop is)"
                elif box_num == 35:
                    display_name = "文本框 35 (1.3进-到了)"
                else:
                    display_name = f"文本框 {box_num}"
                
                self.active_box_var.set(display_name)
                
                # 更新工具栏中的其他控件值
                if hasattr(self, 'font_var') and hasattr(self, 'font_size_var') and hasattr(self, 'x_var') and hasattr(self, 'y_var') and hasattr(self, 'bg_color_var') and hasattr(self, 'font_color_var'):
                    box_key = f"text_box_{box_num}"
                    if box_key in self.text_box_configs:
                        config = self.text_box_configs[box_key]
                        self.font_var.set(config["font_name"])
                        self.font_size_var.set(str(config["font_size"]))
                        self.x_var.set(str(config["x"]))
                        self.y_var.set(str(config["y"]))
                        self.bg_color_var.set(config["bg_color"])
                        self.font_color_var.set(config["font_color"])

    def start_drag(self, event, box_num):
        """开始拖拽"""
        if self.is_locked: return
        try:
            self.dragging = True
            self.drag_start_x = event.x
            self.drag_start_y = event.y
            self.dragging_box = box_num
        except Exception as e:
            print(f"开始拖拽失败：{e}")
            self.dragging = False

    def do_drag(self, event):
        """拖拽文本框（优化版本，减少卡顿和重影）"""
        if self.is_locked or not self.dragging or self.dragging_box is None: 
            return
        
        try:
            box_num = self.dragging_box
            box_key = f"text_box_{box_num}"
            
            if box_key not in self.text_boxes:
                return
                
            text_box = self.text_boxes[box_key]
            config = self.text_box_configs[box_key]
            
            # 计算偏移量
            dx = event.x - self.drag_start_x
            dy = event.y - self.drag_start_y
            
            # 只有当移动距离超过阈值时才更新（减少频繁更新导致的卡顿）
            if abs(dx) < 2 and abs(dy) < 2:
                return
            
            # 获取当前位置
            current_x = config.get("x", 0)
            current_y = config.get("y", 0)
            
            new_x = current_x + dx
            new_y = current_y + dy
            
            # 限制在LCD区域内
            new_x = max(0, min(1180, new_x))
            new_y = max(0, min(280, new_y))
            
            # 更新位置
            text_box.place(x=new_x, y=new_y, anchor=tk.CENTER)
            
            # 更新配置
            config["x"] = new_x
            config["y"] = new_y
            
            # 更新起始位置（避免累积误差）
            self.drag_start_x = event.x
            self.drag_start_y = event.y
            
            # 只在拖拽结束时更新坐标显示
            # if box_num == self.active_text_box:
            #     self.x_var.set(str(new_x))
            #     self.y_var.set(str(new_y))
        except Exception as e:
            print(f"拖拽文本框失败：{e}")

    def stop_drag(self, event):
        """停止拖拽"""
        self.dragging = False
        self.dragging_box = None
        self.auto_save_line_config()

    def adjust_position(self, dx, dy):
        """微调位置"""
        if self.is_locked: return
        
        try:
            current_x = int(self.x_var.get())
            current_y = int(self.y_var.get())
            new_x = max(0, min(1180, current_x + dx))
            new_y = max(0, min(280, current_y + dy))
            
            config = self.text_box_configs[f"text_box_{self.active_text_box}"]
            config["x"] = new_x
            config["y"] = new_y
            self.x_var.set(str(new_x))
            self.y_var.set(str(new_y))
            
            box_key = f"text_box_{self.active_text_box}"
            if box_key in self.text_boxes:
                self.text_boxes[box_key].place(x=new_x, y=new_y, anchor=tk.CENTER)
            self.auto_save_line_config()
        except ValueError:
            messagebox.showwarning("警告", "坐标必须为数字！")
        except Exception as e:
            print(f"微调位置失败：{e}")

    def update_position(self):
        """应用坐标"""
        if self.is_locked: return
        
        try:
            new_x = int(self.x_var.get())
            new_y = int(self.y_var.get())
            
            if 0 <= new_x <= 1180 and 0 <= new_y <= 280:
                # 更新普通文本框的位置
                config = self.text_box_configs[f"text_box_{self.active_text_box}"]
                config["x"] = new_x
                config["y"] = new_y
                
                box_key = f"text_box_{self.active_text_box}"
                if box_key in self.text_boxes:
                    self.text_boxes[box_key].place(x=new_x, y=new_y, anchor=tk.CENTER)
                self.auto_save_line_config()
            else:
                messagebox.showwarning("警告", "坐标超出LCD区域范围（X:0-1180, Y:0-280）！")
        except ValueError:
            messagebox.showwarning("警告", "坐标必须为有效数字！")
        except Exception as e:
            print(f"应用坐标失败：{e}")

    def update_font_size(self):
        """更新字号"""
        if self.is_locked: return
        
        try:
            new_size = int(self.font_size_var.get())
            if new_size > 0 and new_size <= 200:
                config = self.text_box_configs[f"text_box_{self.active_text_box}"]
                config["font_size"] = new_size
                self.create_text_box(self.active_text_box)
                self.auto_save_line_config()
            else:
                messagebox.showwarning("警告", "字号必须为1-200之间的数字！")
        except ValueError:
            messagebox.showwarning("警告", "字号必须为有效数字！")
        except Exception as e:
            print(f"更新字号失败：{e}")
            messagebox.showwarning("警告", f"更新字号失败：{str(e)}")

    def choose_font_color(self):
        """选择字体颜色"""
        if self.is_locked: return
        try:
            color_code = colorchooser.askcolor(
                initialcolor=self.text_box_configs[f"text_box_{self.active_text_box}"]["font_color"],
                title="选择文本框字体颜色"
            )[1]
            if color_code:
                self.font_color_var.set(color_code)
                config = self.text_box_configs[f"text_box_{self.active_text_box}"]
                config["font_color"] = color_code
                self.create_text_box(self.active_text_box)
                self.auto_save_line_config()
        except Exception as e:
            print(f"选择字体颜色失败：{e}")
            messagebox.showwarning("警告", f"选择字体颜色失败：{str(e)}")

    def update_font_color(self):
        """应用字体颜色"""
        if self.is_locked: return
        try:
            color_code = self.font_color_var.get().strip()
            if not color_code.startswith("#"):
                color_code = "#" + color_code
            valid_chars = "0123456789ABCDEFabcdef"
            if len(color_code) == 7 and all(c in valid_chars for c in color_code[1:]):
                config = self.text_box_configs[f"text_box_{self.active_text_box}"]
                config["font_color"] = color_code
                self.create_text_box(self.active_text_box)
                self.auto_save_line_config()
            else:
                messagebox.showwarning("警告", "无效的颜色代码！请输入 #RRGGBB 格式（如 #FF0000）")
                self.font_color_var.set(self.text_box_configs[f"text_box_{self.active_text_box}"]["font_color"])
        except Exception as e:
            print(f"应用字体颜色失败：{e}")
            messagebox.showwarning("警告", f"应用字体颜色失败：{str(e)}")

    def choose_bg_color(self):
        """选择背景色"""
        if self.is_locked: return
        
        try:
            color_code = colorchooser.askcolor(
                initialcolor=self.text_box_configs[f"text_box_{self.active_text_box}"]["bg_color"],
                title="选择文本框背景色"
            )[1]
            
            if color_code:
                self.bg_color_var.set(color_code)
                config = self.text_box_configs[f"text_box_{self.active_text_box}"]
                config["bg_color"] = color_code
                self.create_text_box(self.active_text_box)
        except Exception as e:
            print(f"选择背景色失败：{e}")
            messagebox.showwarning("警告", f"选择背景色失败：{str(e)}")

    def update_bg_color(self):
        """应用背景色"""
        if self.is_locked: return
        
        try:
            color_code = self.bg_color_var.get().strip()
            if not color_code.startswith("#"):
                color_code = "#" + color_code
            
            valid_chars = "0123456789ABCDEFabcdef"
            if len(color_code) == 7 and all(c in valid_chars for c in color_code[1:]):
                config = self.text_box_configs[f"text_box_{self.active_text_box}"]
                config["bg_color"] = color_code
                self.create_text_box(self.active_text_box)
            else:
                messagebox.showwarning("警告", "无效的颜色代码！请输入 #RRGGBB 格式（如 #FF0000）")
                self.bg_color_var.set(self.text_box_configs[f"text_box_{self.active_text_box}"]["bg_color"])
        except Exception as e:
            print(f"应用背景色失败：{e}")
            messagebox.showwarning("警告", f"应用背景色失败：{str(e)}")

    def toggle_lock(self):
        """切换锁定状态"""
        try:
            self.is_locked = not self.is_locked
            
            # 检查控件是否存在的辅助函数
            def widget_exists(widget_name):
                return hasattr(self, widget_name) and getattr(self, widget_name).winfo_exists()
            
            if self.is_locked:
                self.btn_lock.config(text="🔓 解锁", bg="#4CAF50")
                if widget_exists('box_combobox'):
                    self.box_combobox.config(state="disabled")
                if widget_exists('font_combobox'):
                    self.font_combobox.config(state="disabled")
                if widget_exists('font_size_entry'):
                    self.font_size_entry.config(state="disabled")
                if widget_exists('btn_apply_size'):
                    self.btn_apply_size.config(state="disabled")
                if widget_exists('x_entry'):
                    self.x_entry.config(state="disabled")
                if widget_exists('y_entry'):
                    self.y_entry.config(state="disabled")
                if widget_exists('btn_apply_pos'):
                    self.btn_apply_pos.config(state="disabled")
                if widget_exists('bg_color_entry'):
                    self.bg_color_entry.config(state="disabled")
                if widget_exists('btn_color_picker'):
                    self.btn_color_picker.config(state="disabled")
                if widget_exists('btn_apply_bg_color'):
                    self.btn_apply_bg_color.config(state="disabled")
                if widget_exists('font_color_entry'):
                    self.font_color_entry.config(state="disabled")
                if widget_exists('btn_font_color_picker'):
                    self.btn_font_color_picker.config(state="disabled")
                if widget_exists('btn_apply_font_color'):
                    self.btn_apply_font_color.config(state="disabled")
                if widget_exists('btn_up'):
                    self.btn_up.config(state="disabled")
                if widget_exists('btn_left'):
                    self.btn_left.config(state="disabled")
                if widget_exists('btn_right'):
                    self.btn_right.config(state="disabled")
                if widget_exists('btn_down'):
                    self.btn_down.config(state="disabled")
                if widget_exists('btn_reset'):
                    self.btn_reset.config(state="disabled")
                
                for i in range(1, 21):
                    box_key = f"text_box_{i}"
                    if box_key in self.text_boxes:
                        text_box = self.text_boxes[box_key]
                        text_box.unbind("<Button-1>")
                        text_box.unbind("<B1-Motion>")
                        text_box.unbind("<ButtonRelease-1>")
            else:
                self.btn_lock.config(text="🔒 锁定", bg="#ff9800")
                if widget_exists('box_combobox'):
                    self.box_combobox.config(state="readonly")
                if widget_exists('font_combobox'):
                    self.font_combobox.config(state="readonly")
                if widget_exists('font_size_entry'):
                    self.font_size_entry.config(state="normal")
                if widget_exists('btn_apply_size'):
                    self.btn_apply_size.config(state="normal")
                if widget_exists('x_entry'):
                    self.x_entry.config(state="normal")
                if widget_exists('y_entry'):
                    self.y_entry.config(state="normal")
                if widget_exists('btn_apply_pos'):
                    self.btn_apply_pos.config(state="normal")
                if widget_exists('bg_color_entry'):
                    self.bg_color_entry.config(state="normal")
                if widget_exists('btn_color_picker'):
                    self.btn_color_picker.config(state="normal")
                if widget_exists('btn_apply_bg_color'):
                    self.btn_apply_bg_color.config(state="normal")
                if widget_exists('font_color_entry'):
                    self.font_color_entry.config(state="normal")
                if widget_exists('btn_font_color_picker'):
                    self.btn_font_color_picker.config(state="normal")
                if widget_exists('btn_apply_font_color'):
                    self.btn_apply_font_color.config(state="normal")
                if widget_exists('btn_up'):
                    self.btn_up.config(state="normal")
                if widget_exists('btn_left'):
                    self.btn_left.config(state="normal")
                if widget_exists('btn_right'):
                    self.btn_right.config(state="normal")
                if widget_exists('btn_down'):
                    self.btn_down.config(state="normal")
                if widget_exists('btn_reset'):
                    self.btn_reset.config(state="normal")
                
                for i in range(1, 21):
                    box_key = f"text_box_{i}"
                    if box_key in self.text_boxes:
                        text_box = self.text_boxes[box_key]
                        text_box.bind("<Button-1>", lambda e, num=i: self.start_drag(e, num))
                        text_box.bind("<B1-Motion>", self.do_drag)
                        text_box.bind("<ButtonRelease-1>", self.stop_drag)
        except Exception as e:
            print(f"切换锁定状态失败：{e}")
            messagebox.showwarning("警告", f"切换锁定状态失败：{str(e)}")

    def reset_to_default(self):
        """恢复默认配置"""
        if self.is_locked: return
        
        try:
            default_config = DEFAULT_CONFIG[f"text_box_{self.active_text_box}"]
            self.text_box_configs[f"text_box_{self.active_text_box}"] = default_config.copy()
            
            self.font_var.set(default_config["font_name"])
            self.font_size_var.set(str(default_config["font_size"]))
            self.x_var.set(str(default_config["x"]))
            self.y_var.set(str(default_config["y"]))
            self.bg_color_var.set(default_config["bg_color"])
            self.font_color_var.set(default_config["font_color"])
            
            self.create_text_box(self.active_text_box)
            messagebox.showinfo("提示", f"文本框 {self.active_text_box} 已恢复默认配置！")
        except Exception as e:
            print(f"恢复默认配置失败：{e}")
            messagebox.showwarning("警告", f"恢复默认配置失败：{str(e)}")

    def build_ui(self):
        """构建UI界面"""
        # 主窗口顶部工具栏
        self.top_toolbar = tk.Frame(self.root, bd=0)
        self.top_toolbar.pack(fill=tk.X, padx=10, pady=2)
        
        # 左侧按钮区域
        left_frame = tk.Frame(self.top_toolbar)
        left_frame.pack(side=tk.LEFT, padx=5, pady=2)
        
        # 工具栏按钮
        self.btn_toolbar = tk.Button(left_frame, text="工具栏", width=8, height=1, font=("宋体", 9), command=self.toggle_toolbar, bd=1)
        self.btn_toolbar.pack(side=tk.LEFT, padx=3, pady=1)
        
        # LCD屏控制台按钮
        self.btn_console = tk.Button(left_frame, text="LCD屏控制台", width=12, height=1, font=("宋体", 9), command=self.toggle_console, bd=1)
        self.btn_console.pack(side=tk.LEFT, padx=3, pady=1)
        
        # 制作线路按钮
        def create_line_menu():
            # 创建一个弹出菜单
            create_menu = tk.Menu(self.root, tearoff=0)
            
            # 编辑线路选项
            def edit_line():
                self.open_line_edit()
            
            # 添加选项
            create_menu.add_command(label="编辑线路", command=edit_line)
            
            # 在制作线路按钮上显示菜单
            create_menu.post(self.btn_create_line.winfo_rootx(), self.btn_create_line.winfo_rooty() + self.btn_create_line.winfo_height())
        
        self.btn_create_line = tk.Button(left_frame, text="制作线路", width=10, height=1, font=("宋体", 9), command=create_line_menu, bd=1)
        self.btn_create_line.pack(side=tk.LEFT, padx=3, pady=1)
        
        # 插件调整区按钮
        self.btn_plugin_adjust = tk.Button(left_frame, text="插件调整区", width=10, height=1, font=("宋体", 9), command=self.open_plugin_adjust_window, bd=1, bg="#E8F5E9", fg="#2E7D32")
        self.btn_plugin_adjust.pack(side=tk.LEFT, padx=3, pady=1)
        
        # 测试区域按钮
        self.btn_test_area = tk.Button(left_frame, text="测试区域", width=10, height=1, font=("宋体", 9, "bold"), command=self.open_test_menu, bd=1)
        self.btn_test_area.pack(side=tk.LEFT, padx=3, pady=1)
        
        # 线路调试模式按钮
        self.btn_debug_mode = tk.Button(left_frame, text="线路调试", width=10, height=1, font=("宋体", 9, "bold"), bg="#4CAF50", fg="white", command=self.toggle_debug_mode, bd=1)
        self.btn_debug_mode.pack(side=tk.LEFT, padx=3, pady=1)
        self.is_debug_mode = False  # 调试模式默认关闭
        
        # 选择模板下拉框
        tk.Label(left_frame, text="选择模板：", font=('宋体', 9, 'bold')).pack(side=tk.LEFT, padx=3, pady=1)
        self.main_template_var = tk.StringVar(value="凯伦模板1")
        
        # 加载已保存的模板列表
        template_dir = os.path.join(BASE_DIR, "templates")
        template_options = ["凯伦模板1"]  # 默认包含凯伦模板1
        
        if os.path.exists(template_dir):
            try:
                for file_name in os.listdir(template_dir):
                    if file_name.endswith('.json'):
                        template_name = file_name[:-5]  # 去除 .json 后缀
                        if template_name not in template_options:
                            template_options.append(template_name)
                print(f"已加载模板：{template_options}")
            except Exception as e:
                print(f"加载模板列表失败：{e}")
        
        self.main_template_combo = ttk.Combobox(left_frame, textvariable=self.main_template_var, values=template_options, width=12, state="readonly")
        self.main_template_combo.pack(side=tk.LEFT, padx=3, pady=1)
        self.main_template_combo.bind("<<ComboboxSelected>>", self.on_main_template_select)
        self.main_template_combo.bind("<Button-3>", lambda event: self.on_template_right_click(event, self.main_template_combo))
        
        # 新建模板按钮
        self.btn_new_template = tk.Button(left_frame, text="新建模板", width=10, height=1, font=("宋体", 9, "bold"), bg="#2196F3", fg="white", command=self.create_new_template, bd=1)
        self.btn_new_template.pack(side=tk.LEFT, padx=3, pady=1)
        
        # 保存模板按钮
        self.btn_save_template = tk.Button(left_frame, text="保存模板", width=10, height=1, font=("宋体", 9, "bold"), bg="#4CAF50", fg="white", command=self.save_template, bd=1)
        self.btn_save_template.pack(side=tk.LEFT, padx=3, pady=1)

        # 检查更新按钮
        self.btn_check_update = tk.Button(left_frame, text="检查更新", width=10, height=1, font=("宋体", 9), command=self.manual_check_update, bd=1, bg="#FF9800", fg="white")
        self.btn_check_update.pack(side=tk.LEFT, padx=3, pady=1)

        # 更新配置按钮
        self.btn_update_config = tk.Button(left_frame, text="更新配置", width=10, height=1, font=("宋体", 9), command=self.open_update_config_dialog, bd=1, bg="#2196F3", fg="white")
        self.btn_update_config.pack(side=tk.LEFT, padx=3, pady=1)

        # 版权信息
        copyright_frame = tk.Frame(self.top_toolbar)
        copyright_frame.pack(side=tk.RIGHT, padx=10, pady=2)
        copyright_label = tk.Label(copyright_frame, text="版权所有：@蕃斗花园牛爷爷\n本程序受知识产权保护，请勿盗用侵权！", font=("宋体", 9, "bold"), fg="red")
        copyright_label.pack()
        
        # 实时时间和日期显示
        self.time_label = tk.Label(copyright_frame, font=("黑体", 13, "bold"), fg="blue")
        self.time_label.pack(pady=2)
        self.update_time()

        # LCD模拟区（主窗口）
        self.lcd_frame = tk.Frame(self.root, bg="black", width=1180, height=280)
        self.lcd_frame.pack(pady=12, padx=10, fill=tk.NONE, expand=False)
        self.lcd_frame.pack_propagate(False)
        
        # 版本号显示
        version_frame = tk.Frame(self.root, width=1180, height=30)
        version_frame.pack(pady=5, padx=10, fill=tk.NONE, expand=False)
        version_frame.pack_propagate(False)

        # 从version.json读取版本号
        try:
            if UPDATE_AVAILABLE:
                current_ver = get_current_version()
                version_text = f"版本号：V{current_ver}"
            else:
                version_text = "版本号：V2.5.0.0405_beta"
        except:
            version_text = "版本号：V2.5.0.0405_beta"

        version_label = tk.Label(version_frame, text=version_text, font=("黑体", 15, "bold"), fg="black", anchor=tk.W)
        version_label.pack(fill=tk.X, padx=10, pady=5)
        
        # 底层：背景图容器
        self.lcd_bg_container = tk.Label(self.lcd_frame, bg="black", width=1180, height=280)
        self.lcd_bg_container.place(x=0, y=0, relwidth=1, relheight=1)
        
        # 创建文本框控制工具栏窗口（右侧）
        self.toolbar_window = tk.Toplevel(self.root)
        self.toolbar_window.title("文本框控制工具栏")
        self.toolbar_window.geometry("350x500")  # 增大窗口大小以容纳新的工具栏行
        self.toolbar_window.resizable(False, False)
        self.toolbar_window.withdraw()  # 默认隐藏工具栏窗口
        
        # 工具栏内容
        toolbar_frame = tk.Frame(self.toolbar_window, bg="#f0f0f0", relief=tk.RAISED, bd=2)
        toolbar_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 字体选择
        tk.Label(toolbar_frame, text="字体：", bg="#f0f0f0").grid(row=0, column=0, padx=5, pady=3, sticky=tk.W)
        self.font_var = tk.StringVar(value=self.text_box_configs[f"text_box_{self.active_text_box}"]["font_name"])
        try:
            self.font_list = [font for font in tkfont.families() if "宋体" in font or "黑体" in font or "综艺" in font or "微软雅黑" in font]
            if not self.font_list:
                self.font_list = ["宋体", "黑体", "微软雅黑"]
        except:
            self.font_list = ["宋体", "黑体", "微软雅黑"]
        
        self.font_combobox = ttk.Combobox(toolbar_frame, textvariable=self.font_var, values=self.font_list, width=15)
        self.font_combobox.grid(row=0, column=1, padx=5, pady=3, sticky=tk.W)
        self.font_combobox.bind("<<ComboboxSelected>>", self.update_font)
        
        # 字号调整
        tk.Label(toolbar_frame, text="字号：", bg="#f0f0f0").grid(row=1, column=0, padx=5, pady=3, sticky=tk.W)
        self.font_size_var = tk.StringVar(value=str(self.text_box_configs[f"text_box_{self.active_text_box}"]["font_size"]))
        self.font_size_entry = tk.Entry(toolbar_frame, textvariable=self.font_size_var, width=8)
        self.font_size_entry.grid(row=1, column=1, padx=5, pady=3, sticky=tk.W)
        self.btn_apply_size = tk.Button(toolbar_frame, text="应用字号", bg="white", command=self.update_font_size)
        self.btn_apply_size.grid(row=1, column=2, padx=5, pady=3, sticky=tk.W)
        
        # 字体颜色
        tk.Label(toolbar_frame, text="字体颜色：", bg="#f0f0f0").grid(row=2, column=0, padx=5, pady=3, sticky=tk.W)
        self.font_color_var = tk.StringVar(value=self.text_box_configs[f"text_box_{self.active_text_box}"]["font_color"])
        self.font_color_entry = tk.Entry(toolbar_frame, textvariable=self.font_color_var, width=10)
        self.font_color_entry.grid(row=2, column=1, padx=5, pady=3, sticky=tk.W)
        self.btn_font_color_picker = tk.Button(toolbar_frame, text="调色盘", bg="white", command=self.choose_font_color)
        self.btn_font_color_picker.grid(row=2, column=2, padx=5, pady=3, sticky=tk.W)
        
        # 应用颜色按钮与第二行对齐
        self.btn_apply_font_color = tk.Button(toolbar_frame, text="应用颜色", bg="white", command=self.update_font_color)
        self.btn_apply_font_color.grid(row=3, column=2, padx=5, pady=3, sticky=tk.W)
        
        # 应用颜色按钮
        self.btn_apply_font_color = tk.Button(toolbar_frame, text="应用颜色", bg="white", command=self.update_font_color)
        self.btn_apply_font_color.grid(row=3, column=2, padx=5, pady=3, sticky=tk.W)
        
        # 选择模板下拉框（在文本框选择框上方）
        tk.Label(toolbar_frame, text="选择模板：", bg="#f0f0f0", font=("宋体", 10, "bold")).grid(row=4, column=0, padx=5, pady=3, sticky=tk.W)
        self.template_var = tk.StringVar(value="凯伦模板1")
        template_options = ["凯伦模板1"]
        self.template_combobox = ttk.Combobox(toolbar_frame, textvariable=self.template_var, values=template_options, width=20, state="readonly")
        self.template_combobox.grid(row=4, column=1, padx=5, pady=3, sticky=tk.W, columnspan=2)
        self.template_combobox.bind("<<ComboboxSelected>>", self.on_template_select)
        
        # 文本框选择区
        tk.Label(toolbar_frame, text="文本框：", bg="#f0f0f0").grid(row=5, column=0, padx=5, pady=3, sticky=tk.W)
        self.active_box_var = tk.StringVar(value=f"文本框 1 (线路名称)")
        self.box_options_kailun1 = [
            "文本框 1 (线路名称)",
            "文本框 2 (下一站)",
            "文本框 3 (公司信息)",
            "文本框 4 (英文站名)",
            "文本框 5 (线路终点)",
            "文本框 6 (初始化专用)",
            "文本框 7 (线路名称)",
            "文本框 8 (公司信息)",
            "文本框 9 (服务热线)",
            "文本框 10 (上行方向)",
            "文本框 11 (下行方向)",
            "文本框 12 (上行首班车)",
            "文本框 13 (上行末班车)",
            "文本框 14 (下行首班车)",
            "文本框 15 (下行末班车)",
            "文本框 16",
            "文本框 17",
            "文本框 18",
            "文本框 19",
            "文本框 20",
            "文本框 21 (5.png中文站名1)",
            "文本框 22 (5.png英文站名1)",
            "文本框 23 (5.png中文站名2)",
            "文本框 24 (5.png英文站名2)",
            "文本框 25 (5.png中文站名3)",
            "文本框 26 (5.png英文站名3)",
            "文本框 27 (4.png中文站名1-上一站)",
            "文本框 28 (4.png英文站名1-上一站)",
            "文本框 29 (4.png中文站名2-本站)",
            "文本框 30 (4.png英文站名2-本站)",
            "文本框 31 (4.png中文站名3-下一站)",
            "文本框 32 (4.png英文站名3-下一站)",
            "文本框 33 (1.1出-下一站)",
            "文本框 34 (1.2英-Next stop is)",
            "文本框 35 (1.3进-到了)",
            "动态文本框1 (竖版站点)"
        ]
        self.box_combobox = ttk.Combobox(toolbar_frame, textvariable=self.active_box_var, values=self.box_options_kailun1, width=20, state="readonly")
        self.box_combobox.grid(row=5, column=1, padx=5, pady=3, sticky=tk.W, columnspan=2)
        self.box_combobox.bind("<<ComboboxSelected>>", self.on_box_select)
        
        # XY坐标
        tk.Label(toolbar_frame, text="X坐标：", bg="#f0f0f0").grid(row=6, column=0, padx=5, pady=3, sticky=tk.W)
        self.x_var = tk.StringVar(value=str(self.text_box_configs[f"text_box_{self.active_text_box}"]["x"]))
        self.x_entry = tk.Entry(toolbar_frame, textvariable=self.x_var, width=8)
        self.x_entry.grid(row=6, column=1, padx=5, pady=3, sticky=tk.W)
        
        tk.Label(toolbar_frame, text="Y坐标：", bg="#f0f0f0").grid(row=7, column=0, padx=5, pady=3, sticky=tk.W)
        self.y_var = tk.StringVar(value=str(self.text_box_configs[f"text_box_{self.active_text_box}"]["y"]))
        self.y_entry = tk.Entry(toolbar_frame, textvariable=self.y_var, width=8)
        self.y_entry.grid(row=7, column=1, padx=5, pady=3, sticky=tk.W)
        
        self.btn_apply_pos = tk.Button(toolbar_frame, text="应用坐标", bg="white", command=self.update_position)
        self.btn_apply_pos.grid(row=8, column=1, padx=5, pady=3, sticky=tk.W)
        
        # 微调按钮（移动至右侧）
        微调_frame = tk.Frame(toolbar_frame, bg="#f0f0f0")
        微调_frame.grid(row=6, column=2, rowspan=3, padx=5, pady=3, sticky=tk.W)
        self.btn_up = tk.Button(微调_frame, text="↑", width=3, bg="white", command=lambda: self.adjust_position(0, -5))
        self.btn_up.grid(row=0, column=1, padx=2, pady=1)
        self.btn_left = tk.Button(微调_frame, text="←", width=3, bg="white", command=lambda: self.adjust_position(-5, 0))
        self.btn_left.grid(row=1, column=0, padx=2, pady=1)
        self.btn_down = tk.Button(微调_frame, text="↓", width=3, bg="white", command=lambda: self.adjust_position(0, 5))
        self.btn_down.grid(row=1, column=1, padx=2, pady=1)
        self.btn_right = tk.Button(微调_frame, text="→", width=3, bg="white", command=lambda: self.adjust_position(5, 0))
        self.btn_right.grid(row=1, column=2, padx=2, pady=1)

        # 背景色设置
        tk.Label(toolbar_frame, text="背景色：", bg="#f0f0f0").grid(row=9, column=0, padx=5, pady=3, sticky=tk.W)
        self.bg_color_var = tk.StringVar(value=self.text_box_configs[f"text_box_{self.active_text_box}"]["bg_color"])
        self.bg_color_entry = tk.Entry(toolbar_frame, textvariable=self.bg_color_var, width=10)
        self.bg_color_entry.grid(row=9, column=1, padx=5, pady=3, sticky=tk.W)
        
        self.btn_color_picker = tk.Button(toolbar_frame, text="调色盘", bg="white", command=self.choose_bg_color)
        self.btn_color_picker.grid(row=9, column=2, padx=5, pady=3, sticky=tk.W)
        
        self.btn_apply_bg_color = tk.Button(toolbar_frame, text="应用背景色", bg="white", command=self.update_bg_color)
        self.btn_apply_bg_color.grid(row=10, column=2, padx=5, pady=3, sticky=tk.W)
        
        # 锁定/解锁按钮
        self.btn_lock = tk.Button(toolbar_frame, text="🔒 锁定", bg="#ff9800", fg="white", width=10, command=self.toggle_lock)
        self.btn_lock.grid(row=11, column=0, padx=5, pady=3, sticky=tk.W)

        # 动态文本框1专用调整区域
        dynamic_frame = tk.LabelFrame(toolbar_frame, text="动态文本框1调整", bg="#f0f0f0", font=("宋体", 9))
        dynamic_frame.grid(row=12, column=0, padx=5, pady=5, sticky=tk.W, columnspan=3)
        
        # 文本框间隔
        tk.Label(dynamic_frame, text="间隔：", bg="#f0f0f0").grid(row=0, column=0, padx=5, pady=3, sticky=tk.W)
        self.dyn_spacing_var = tk.StringVar(value=str(self.text_box_configs["dynamic_text_box_1"].get("spacing", 25)))
        self.dyn_spacing_entry = tk.Entry(dynamic_frame, textvariable=self.dyn_spacing_var, width=8)
        self.dyn_spacing_entry.grid(row=0, column=1, padx=5, pady=3, sticky=tk.W)
        self.btn_dyn_apply_spacing = tk.Button(dynamic_frame, text="应用间隔", bg="white", command=self.update_dynamic_text_box_1_spacing)
        self.btn_dyn_apply_spacing.grid(row=0, column=2, padx=5, pady=3, sticky=tk.W)
        
        # 动态文本框X坐标
        tk.Label(dynamic_frame, text="X坐标：", bg="#f0f0f0").grid(row=1, column=0, padx=5, pady=3, sticky=tk.W)
        self.dyn_x_var = tk.StringVar(value=str(self.text_box_configs["dynamic_text_box_1"].get("x", 310)))
        self.dyn_x_entry = tk.Entry(dynamic_frame, textvariable=self.dyn_x_var, width=8)
        self.dyn_x_entry.grid(row=1, column=1, padx=5, pady=3, sticky=tk.W)
        
        # 动态文本框Y坐标
        tk.Label(dynamic_frame, text="Y坐标：", bg="#f0f0f0").grid(row=2, column=0, padx=5, pady=3, sticky=tk.W)
        self.dyn_y_var = tk.StringVar(value=str(self.text_box_configs["dynamic_text_box_1"].get("y", 64)))
        self.dyn_y_entry = tk.Entry(dynamic_frame, textvariable=self.dyn_y_var, width=8)
        self.dyn_y_entry.grid(row=2, column=1, padx=5, pady=3, sticky=tk.W)
        
        self.btn_dyn_apply_pos = tk.Button(dynamic_frame, text="应用位置", bg="white", command=self.update_dynamic_text_box_1_position)
        self.btn_dyn_apply_pos.grid(row=2, column=2, padx=5, pady=3, sticky=tk.W)
        
        # 动态文本框字体大小
        tk.Label(dynamic_frame, text="字体大小：", bg="#f0f0f0").grid(row=3, column=0, padx=5, pady=3, sticky=tk.W)
        self.dyn_font_size_var = tk.StringVar(value=str(self.text_box_configs["dynamic_text_box_1"].get("font_size", 13)))
        self.dyn_font_size_entry = tk.Entry(dynamic_frame, textvariable=self.dyn_font_size_var, width=8)
        self.dyn_font_size_entry.grid(row=3, column=1, padx=5, pady=3, sticky=tk.W)
        self.btn_dyn_apply_font = tk.Button(dynamic_frame, text="应用字体", bg="white", command=self.update_dynamic_text_box_1_font)
        self.btn_dyn_apply_font.grid(row=3, column=2, padx=5, pady=3, sticky=tk.W)

        # 保存/恢复默认按钮（向上移动）
        self.btn_save_config = tk.Button(toolbar_frame, text="保存配置", bg="#4CAF50", fg="white", command=self.save_config)
        self.btn_save_config.grid(row=16, column=1, padx=5, pady=3, sticky=tk.W)
        
        self.btn_reset = tk.Button(toolbar_frame, text="恢复默认", bg="#f44336", fg="white", command=self.reset_to_default)
        self.btn_reset.grid(row=16, column=2, padx=5, pady=3, sticky=tk.W)
        

        
        # 创建LCD屏控制台窗口（下方）
        self.console_window = tk.Toplevel(self.root)
        self.console_window.title("LCD屏控制台")
        # 设置LCD控制台宽度与主程序窗口一致（1200像素）
        self.console_window.geometry("1200x180")
        self.console_window.resizable(False, False)
        # 默认显示控制台窗口
        self.console_window.deiconify()
        
        # 控制台内容
        self.console_frame = tk.Frame(self.console_window, relief=tk.GROOVE, bd=2, bg="white")
        self.console_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        tk.Label(self.console_frame, text="LCD屏控制台", font=("黑体", 14), bg="white").grid(row=0, column=0, columnspan=12, pady=6)

        # 第一行按钮
        self.btn_depart = tk.Button(self.console_frame, text="出站 (F10)", width=10, command=lambda: self.button_operate(self.depart_station), bg="white")
        self.btn_depart.grid(row=1, column=0, padx=4, pady=4)
        self.btn_repeat = tk.Button(self.console_frame, text="重复 (F11)", width=10, command=lambda: self.button_operate(self.repeat_play), bg="white")
        self.btn_repeat.grid(row=1, column=1, padx=4, pady=4)
        self.btn_service1 = tk.Button(self.console_frame, text="服务语1 (F1)", width=10, command=lambda: self.button_operate(lambda: self.play_service_audio(1)), bg="white")
        self.btn_service1.grid(row=1, column=2, padx=4, pady=4)
        self.btn_service3 = tk.Button(self.console_frame, text="服务语3 (F3)", width=10, command=lambda: self.button_operate(lambda: self.play_service_audio(3)), bg="white")
        self.btn_service3.grid(row=1, column=3, padx=4, pady=4)
        self.btn_service5 = tk.Button(self.console_frame, text="服务语5 (F5)", width=10, command=lambda: self.button_operate(lambda: self.play_service_audio(5)), bg="white")
        self.btn_service5.grid(row=1, column=4, padx=4, pady=4)

        # 线路选择
        tk.Label(self.console_frame, text="线路选择：", font=("黑体", 10), bg="white").grid(row=1, column=5, padx=4, pady=4)
        self.line_combobox = ttk.Combobox(self.console_frame, textvariable=self.current_line, width=10, values=["请选择线路"], state="readonly")
        self.line_combobox.grid(row=1, column=6, padx=4, pady=4)
        self.line_combobox.bind("<<ComboboxSelected>>", self.on_line_change)

        # 线路简介按钮
        self.btn_line_info = tk.Button(self.console_frame, text="线路简介", width=8, command=self.show_line_info, bg="white")
        self.btn_line_info.grid(row=1, column=7, padx=4, pady=4)

        self.btn_change_bg = tk.Button(self.console_frame, text="切换背景", width=8, command=lambda: self.button_operate(self.change_lcd_bg), bg="white")
        self.btn_change_bg.grid(row=1, column=8, padx=4, pady=4)

        # 第二行按钮
        self.btn_arrive = tk.Button(self.console_frame, text="进站 (F9)", width=9, command=lambda: self.button_operate(self.arrive_station), bg="white")
        self.btn_arrive.grid(row=2, column=0, padx=4, pady=4)
        self.btn_stop = tk.Button(self.console_frame, text="停止 (F8)", width=9, command=lambda: self.button_operate(self.stop_play), bg="white")
        self.btn_stop.grid(row=2, column=1, padx=4, pady=4)
        self.btn_service2 = tk.Button(self.console_frame, text="服务语2 (F2)", width=9, command=lambda: self.button_operate(lambda: self.play_service_audio(2)), bg="white")
        self.btn_service2.grid(row=2, column=2, padx=4, pady=4)
        self.btn_service4 = tk.Button(self.console_frame, text="服务语4 (F4)", width=9, command=lambda: self.button_operate(lambda: self.play_service_audio(4)), bg="white")
        self.btn_service4.grid(row=2, column=3, padx=4, pady=4)
        self.btn_init = tk.Button(self.console_frame, text="初始化", width=9, command=self.init_lcd, bg="white")
        self.btn_init.grid(row=2, column=4, padx=4, pady=4)
        # 上行/下行切换按钮
        self.line_type_var = tk.StringVar(value="上行 (F7)")
        self.btn_switch_line_type = tk.Button(
            self.console_frame, 
            textvariable=self.line_type_var, 
            width=9, 
            command=self.switch_upper_lower,
            bg="white"
        )
        self.btn_switch_line_type.grid(row=2, column=5, padx=4, pady=4)
        self.btn_exit = tk.Button(self.console_frame, text="退出系统", width=9, command=self.exit_system, bg="white")
        self.btn_exit.grid(row=2, column=6, padx=4, pady=4)

        # 音量调节滚轮
        tk.Label(self.console_frame, text="音量：", font=("黑体", 10), bg="white").grid(row=2, column=7, padx=(10,2), pady=4, sticky=tk.E)
        
        # 音量滑动条（水平滚轮）
        self.volume_scale = ttk.Scale(
            self.console_frame,
            from_=0,  # 最小音量
            to=100,   # 最大音量
            orient=tk.HORIZONTAL,  # 水平滚轮（左右滑动）
            length=70,  # 滚轮长度
            command=self.on_volume_change  # 滑动时触发的方法
        )
        self.volume_scale.set(100)  # 默认音量100%
        self.volume_scale.grid(row=2, column=8, padx=5, pady=4)
        
        # 音量百分比显示标签
        self.volume_var = tk.StringVar(value="100%")
        self.volume_label = tk.Label(self.console_frame, textvariable=self.volume_var, font=("黑体", 10), bg="white", width=6)
        self.volume_label.grid(row=2, column=9, padx=2, pady=4)

        # 本站/下站选择框
        station_frame = tk.Frame(self.console_frame, bg="white")
        # 调整位置，使其在1200像素宽度内显示
        station_frame.grid(row=0, column=10, padx=10, pady=6, rowspan=3)

        tk.Label(station_frame, text="本站：", bg="white").grid(row=0, column=0, padx=2, pady=2)
        self.current_station_var = tk.StringVar()
        self.current_station_combo = ttk.Combobox(station_frame, textvariable=self.current_station_var, width=12, state="readonly")
        self.current_station_combo.grid(row=0, column=1, padx=2, pady=2)
        self.current_station_combo.bind("<<ComboboxSelected>>", self.on_station_change)

        tk.Label(station_frame, text="下站：", bg="white").grid(row=1, column=0, padx=2, pady=2)
        self.next_station_var = tk.StringVar()
        self.next_station_combo = ttk.Combobox(station_frame, textvariable=self.next_station_var, width=12, state="readonly")
        self.next_station_combo.grid(row=1, column=1, padx=2, pady=2)
        self.next_station_combo.bind("<<ComboboxSelected>>", self.on_next_station_change)
        
        # 调整窗口位置
        self.root.update_idletasks()
        root_x = self.root.winfo_x()
        root_y = self.root.winfo_y()
        root_width = self.root.winfo_width()
        root_height = self.root.winfo_height()
        
        # 将工具栏窗口放置在主窗口右侧
        toolbar_width = 400
        toolbar_height = 500
        toolbar_x = root_x + root_width + 10
        toolbar_y = root_y
        self.toolbar_window.geometry(f"{toolbar_width}x{toolbar_height}+{toolbar_x}+{toolbar_y}")
        
        # 将控制台窗口放置在主窗口下方
        console_width = 1200
        console_height = 180
        console_x = root_x
        console_y = root_y + root_height + 10
        self.console_window.geometry(f"{console_width}x{console_height}+{console_x}+{console_y}")

    def update_time(self):
        """更新实时时间"""
        import time
        current_time = time.strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.config(text=current_time)
        # 每1秒更新一次
        self.root.after(1000, self.update_time)

    def update_station_combos(self):
        """更新站点选择框"""
        try:
            stations = self.current_line_data.get("stations", [])
            station_names = [s["cn_name"] for s in stations]
            
            self.current_station_combo['values'] = station_names
            self.next_station_combo['values'] = station_names
            
            if station_names:
                self.current_station_var.set(station_names[0])
                if len(station_names) > 1:
                    self.next_station_var.set(station_names[1])
                else:
                    self.next_station_var.set("已到终点")
        except Exception as e:
            print(f"更新站点选择框失败：{e}")

    def ensure_all_text_boxes_created(self):
        """确保所有文本框被创建（1-35）"""
        # 创建1-35文本框
        for i in range(1, 36):
            box_key = f"text_box_{i}"
            if box_key not in self.text_boxes:
                try:
                    self.create_text_box(i)
                    print(f"成功创建文本框 {i}")
                except Exception as e:
                    print(f"创建文本框 {i} 失败：{e}")
                    self.create_fallback_text_box(i)
        
        missing_boxes = []
        for i in range(1, 36):
            if f"text_box_{i}" not in self.text_boxes:
                missing_boxes.append(i)
        
        if missing_boxes:
            print(f"警告：以下文本框创建失败：{missing_boxes}")
        else:
            print("所有35个文本框创建成功（1-35）")

    def create_fallback_text_box(self, box_num):
        """兜底创建文本框"""
        box_key = f"text_box_{box_num}"
        var_key = f"text_var_{box_num}"
        
        font_size = 120 if box_num in [1,6] else 40
        text_box = tk.Label(
            self.lcd_frame,
            textvariable=self.text_vars[var_key],
            font=("宋体", font_size),
            fg="#FFFFFF",
            bg="#000000",
            anchor=tk.CENTER
        )
        
        default_pos = {
            1: (590, 50),
            2: (1000, 50),
            3: (180, 50),
            4: (590, 140),
            5: (590, 230),
            6: (590, 50)
        }
        
        x, y = default_pos.get(box_num, (590, 50))
        text_box.place(x=x, y=y, anchor=tk.CENTER)
        
        text_box.bind("<Button-1>", lambda e, num=box_num: self.start_drag(e, num))
        text_box.bind("<B1-Motion>", self.do_drag)
        text_box.bind("<ButtonRelease-1>", self.stop_drag)
        
        self.text_boxes[box_key] = text_box

    def create_text_box(self, box_num):
        """创建指定文本框"""
        # 跳过文本框20的创建
        if box_num == 20:
            # 如果文本框已存在，销毁它
            box_key = f"text_box_{box_num}"
            if box_key in self.text_boxes:
                try:
                    self.text_boxes[box_key].destroy()
                    del self.text_boxes[box_key]
                except:
                    pass
            return
        
        box_key = f"text_box_{box_num}"
        var_key = f"text_var_{box_num}"
        
        if box_key in self.text_boxes:
            try:
                self.text_boxes[box_key].destroy()
            except:
                pass
        
        try:
            # 正常创建文本框
            config = self.text_box_configs[box_key]
            
            text_box = tk.Label(
                self.lcd_frame,
                textvariable=self.text_vars[var_key],
                font=(config["font_name"], config["font_size"]),
                fg=config["font_color"],
                bg=config["bg_color"],
                relief="flat",
                bd=0,
                highlightthickness=0,
                anchor=tk.CENTER
            )
            
            # 点击事件先调用 on_text_box_click，再调用 start_drag
            def on_click(e, num=box_num):
                self.on_text_box_click(e, num)
                self.start_drag(e, num)
            
            text_box.bind("<Button-1>", on_click)
            text_box.bind("<B1-Motion>", self.do_drag)
            text_box.bind("<ButtonRelease-1>", self.stop_drag)
            
            text_box.place(
                x=config["x"],
                y=config["y"],
                anchor=tk.CENTER
            )
            
            self.text_boxes[box_key] = text_box
            
        except Exception as e:
            print(f"创建文本框 {box_num} 出错：{e}")
            raise

    def edit_text_box(self, box_num):
        """编辑文本框内容"""
        try:
            var_key = f"text_var_{box_num}"
            current_text = self.text_vars[var_key].get()
            new_text = simpledialog.askstring(f"编辑文本框 {box_num}", "请输入新内容：", 
                                         initialvalue=current_text, parent=self.root)
            if new_text is not None:
                self.text_vars[var_key].set(new_text)
        except Exception as e:
            print(f"编辑文本框失败：{e}")

    def lift_all_text_boxes(self):
        """将所有文本框置顶显示"""
        try:
            for i in range(1, 36):
                box_key = f"text_box_{i}"
                if box_key in self.text_boxes:
                    self.text_boxes[box_key].lift()
        except Exception as e:
            print(f"文本框置顶失败：{e}")

    def rebuild_all_text_boxes(self):
        """重建所有文本框"""
        try:
            for box_key in list(self.text_boxes.keys()):
                try:
                    self.text_boxes[box_key].destroy()
                except:
                    pass
            self.text_boxes.clear()
            
            for i in range(1, 36):
                self.create_text_box(i)
                
            missing_boxes = []
            for i in range(1, 36):
                if f"text_box_{i}" not in self.text_boxes:
                    missing_boxes.append(i)
            
            if missing_boxes:
                print(f"警告：重建文本框时缺失 {missing_boxes}，使用兜底创建")
                for i in missing_boxes:
                    self.create_fallback_text_box(i)
        except Exception as e:
            print(f"重建文本框失败：{e}")

    def sync_text_box_1_position(self):
        """同步文本框1的位置"""
        try:
            config = self.text_box_configs["text_box_1"]
            target_x = config["x"]
            target_y = config["y"]
            
            if "text_box_1" in self.text_boxes:
                self.text_boxes["text_box_1"].place(x=target_x, y=target_y, anchor=tk.CENTER)
                if self.active_text_box == 1:
                    self.x_var.set(str(target_x))
                    self.y_var.set(str(target_y))
        except Exception as e:
            print(f"同步文本框1位置失败：{e}")

    def update_text_box_1(self):
        """更新线路名称文本框"""
        try:
            line_name = self.current_line.get()
            self.text_vars["text_var_1"].set(line_name)
        except Exception as e:
            print(f"更新文本框1失败：{e}")
            self.text_vars["text_var_1"].set("1号线")

    def update_text_box_2(self):
        """更新本站文本框（仅显示名称，无前缀）"""
        try:
            current_station = self.get_current_station()
            current_station_name = current_station.get("cn_name", "未知")
            
            # 去除括号内容进行长度计算
            name_without_brackets = re.sub(r'[（）()【】\[\]【】]', '', current_station_name)
            text_length = len(name_without_brackets)
            
            # 检查是否需要缩小字体
            box_key = "text_box_2"
            base_size = 65
            
            if text_length > 7:
                # 文字超过7个字时，自动调整字体大小
                new_size = int(base_size * 7 / text_length)
                new_size = max(new_size, 20)  # 最小字体20
                self.text_box_configs[box_key]["font_size"] = new_size
                if box_key in self.text_boxes:
                    self.text_boxes[box_key].config(font=(self.text_box_configs[box_key]["font_name"], new_size))
            else:
                # 恢复默认字体大小
                self.text_box_configs[box_key]["font_size"] = base_size
                if box_key in self.text_boxes:
                    self.text_boxes[box_key].config(font=(self.text_box_configs[box_key]["font_name"], base_size))
            
            self.text_vars["text_var_2"].set(current_station_name)  # 仅名称，无前缀
        except Exception as e:
            print(f"更新文本框2失败：{e}")
            self.text_vars["text_var_2"].set("未知")

    def update_text_box_3(self):
        """更新公司信息文本框"""
        try:
            company_info = self.current_line_data.get("company_info", "公司信息")
            self.text_vars["text_var_3"].set(company_info)
        except Exception as e:
            print(f"更新文本框3失败：{e}")
            self.text_vars["text_var_3"].set("公司信息")

    # ---------------- 原有代码：update_text_box_4 方法 ----------------
    def update_text_box_4(self):
        """更新本站英文文本框（关联文本框2的本站中文名称）"""
        try:
            # 获取当前站点信息
            current_station = self.get_current_station()
            current_station_en = current_station.get("en_name", "CURRENT STATION")
            self.text_vars["text_var_4"].set(current_station_en)
        except Exception as e:
            print(f"更新文本框4失败：{e}")
            self.text_vars["text_var_4"].set("CURRENT STATION")

    # ---------------- 新增：switch_upper_lower 方法（逐行复制） ----------------
    def switch_upper_lower(self):
        """切换上行/下行站点（核心方法，点击按钮触发）"""
        try:
            # 1. 获取当前线路的站点类型（默认是上行）
            current_type = self.current_line_data.get("current_station_type", "upper")
            
            # 2. 判断并切换站点类型
            if current_type == "upper":
                # 切换为下行：站点列表替换为下行（上行倒置后的列表）
                self.current_line_data["current_station_type"] = "lower"
                self.current_line_data["stations"] = self.current_line_data["lower_stations"]
                self.line_type_var.set("下行 (F7)")  # 按钮文字改为“下行 (F7)”
            else:
                # 切换为上行：站点列表替换为上行
                self.current_line_data["current_station_type"] = "upper"
                self.current_line_data["stations"] = self.current_line_data["upper_stations"]
                self.line_type_var.set("上行 (F7)")  # 按钮文字改回“上行 (F7)”
            
            # 3. 同步更新界面，保证切换后数据一致
            self.current_station_idx = 0  # 切换后默认选中第一个站点
            self.update_station_combos()  # 更新站点下拉框的选项列表
            self.update_text_box_2()      # 更新文本框2（下一站中文）
            self.update_text_box_4()      # 更新文本框4（下一站英文）
            self.update_text_box_5()      # 更新文本框5（线路终点）
            self.update_new_text_boxes()  # 更新文本框7-19
            
            # 4. 更新动态文本框1（竖版站点显示）
            # 无论当前是否显示的是3.png界面，都重新创建站点文本框
            # 以确保它们显示正确的上下行站点
            self.create_vertical_station_text_boxes()
            
            # 5. 不弹窗提示，直接更新界面
            pass
        
        # 异常处理：防止线路数据异常导致切换失败
        except KeyError as e:
            print(f"切换失败：缺少关键字段 {e}")
            messagebox.showwarning("警告", f"切换失败：线路数据不完整（缺少{e}字段）", parent=self.root)
        except Exception as e:
            print(f"切换上行/下行失败：{e}")
            messagebox.showwarning("警告", f"切换失败：{str(e)}", parent=self.root)



    def update_text_box_5(self):
        """文本框5：仅显示终点站名称（无前缀）"""
        try:
            stations = self.current_line_data.get("stations", [])
            if stations:
                station_name = stations[-1]["cn_name"]  # 仅名称，无前缀
                self.text_vars["text_var_5"].set(station_name)
                
                # 自动调整字体大小
                box_key = "text_box_5"
                text_length = len(station_name)
                if text_length > 7:
                    # 字数超过7个时，自动调整字体大小
                    base_size = 30
                    new_size = int(base_size * 7 / text_length)
                    new_size = max(new_size, 15)  # 最小字体15
                    self.text_box_configs[box_key]["font_size"] = new_size
                    if box_key in self.text_boxes:
                        self.text_boxes[box_key].config(font=(self.text_box_configs[box_key]["font_name"], new_size))
                else:
                    # 恢复默认字体大小
                    base_size = 30
                    self.text_box_configs[box_key]["font_size"] = base_size
                    if box_key in self.text_boxes:
                        self.text_boxes[box_key].config(font=(self.text_box_configs[box_key]["font_name"], base_size))
            else:
                self.text_vars["text_var_5"].set("未知")
        except Exception as e:
            print(f"文本框5更新失败：{e}")
            self.text_vars["text_var_5"].set("未知")

    def adjust_english_font(self):
        """自动调整英文文本框字体大小，根据左右文本框坐标判断是否相互遮挡"""
        try:
            # 4.png界面文本框坐标配置
            # 左侧：文本框27(中文x=280,y=214) 和 文本框28(英文x=280,y=246)
            # 中间：文本框29(中文x=592,y=207) 和 文本框30(英文x=586,y=244)
            # 右侧：文本框31(中文x=921,y=216) 和 文本框32(英文x=928,y=246)
            
            # 左侧英文文本框28
            self.check_and_adjust_overlap("text_box_27", "text_box_28", "text_box_29")
            # 中间英文文本框30
            self.check_and_adjust_overlap("text_box_29", "text_box_30", "text_box_31")
            # 右侧英文文本框32
            self.check_and_adjust_overlap("text_box_31", "text_box_32", None)
        except Exception as e:
            print(f"调整英文字体失败：{e}")
    
    def check_and_adjust_overlap(self, left_box, center_box, right_box):
        """检查并调整中间文本框与左右文本框是否重叠"""
        try:
            if center_box not in self.text_boxes:
                return
            
            center_config = self.text_box_configs[center_box]
            center_x = center_config["x"]
            center_y = center_config["y"]
            center_size = center_config.get("font_size", 20)
            
            # 获取中间文本框的文字长度
            box_num = int(center_box.split("_")[-1])
            center_text = self.text_vars[f"text_var_{box_num}"].get()
            text_length = len(center_text)
            
            # 估算文字宽度（英文约为 font_size * 0.5，竖排文字）
            char_width = center_size * 0.5
            total_width = text_length * char_width
            
            # 检查与左边文本框的距离
            min_distance = 10  # 最小间距
            if left_box in self.text_box_configs:
                left_x = self.text_box_configs[left_box]["x"]
                left_y = self.text_box_configs[left_box]["y"]
                left_size = self.text_box_configs[left_box].get("font_size", 18)
                
                # 如果y坐标接近（在同一行或相邻行），检查x方向距离
                if abs(center_y - left_y) < 30:
                    left_text = self.text_vars[f"text_var_{int(left_box.split('_')[-1])}"].get()
                    left_length = len(left_text)
                    left_width = left_size * 0.5 * left_length
                    left_boundary = left_x + left_width / 2
                    center_left_boundary = center_x - total_width / 2
                    
                    if center_left_boundary < left_boundary + min_distance:
                        # 左边有遮挡，调整字体大小
                        available_width = center_x - left_x - left_width / 2 - min_distance
                        if available_width > 0:
                            new_size = int(available_width / (text_length * 0.5))
                            new_size = max(new_size, 10)
                            center_config["font_size"] = new_size
                            self.text_boxes[center_box].config(font=(center_config["font_name"], new_size))
                            return
            
            # 检查与右边文本框的距离
            if right_box and right_box in self.text_box_configs:
                right_x = self.text_box_configs[right_box]["x"]
                right_y = self.text_box_configs[right_box]["y"]
                right_size = self.text_box_configs[right_box].get("font_size", 18)
                
                # 如果y坐标接近，检查x方向距离
                if abs(center_y - right_y) < 30:
                    right_text = self.text_vars[f"text_var_{int(right_box.split('_')[-1])}"].get()
                    right_length = len(right_text)
                    right_width = right_size * 0.5 * right_length
                    right_boundary = right_x - right_width / 2
                    center_right_boundary = center_x + total_width / 2
                    
                    if center_right_boundary > right_boundary - min_distance:
                        # 右边有遮挡，调整字体大小
                        available_width = right_x - center_x - right_width / 2 - min_distance
                        if available_width > 0:
                            new_size = int(available_width / (text_length * 0.5))
                            new_size = max(new_size, 10)
                            center_config["font_size"] = new_size
                            self.text_boxes[center_box].config(font=(center_config["font_name"], new_size))
                            return
            
            # 没有遮挡，恢复默认字体大小
            default_sizes = {
                "text_box_28": 13,
                "text_box_30": 20,
                "text_box_32": 13
            }
            default_size = default_sizes.get(center_box, 20)
            center_config["font_size"] = default_size
            self.text_boxes[center_box].config(font=(center_config["font_name"], default_size))
        except Exception as e:
            print(f"检查重叠失败：{e}")

    def update_new_text_boxes(self):
        """更新20个新文本框的内容"""
        try:
            # 文本框7：线路名称（与文本框1一致）
            line_name = self.current_line.get() or "默认线路"
            self.text_vars["text_var_7"].set(line_name)
            
            # 文本框8：公司信息（与文本框3一致）
            company_info = self.current_line_data.get("company_info", "公司信息")
            self.text_vars["text_var_8"].set(company_info)
            
            # 文本框9：服务热线
            service_hotline = self.current_line_data.get("service_hotline", "")
            self.text_vars["text_var_9"].set(service_hotline)
            
            # 文本框10：上行方向
            upper_direction = self.current_line_data.get("upper_direction", "")
            self.text_vars["text_var_10"].set(upper_direction)
            
            # 文本框11：上行首班车
            upper_first_bus = self.current_line_data.get("upper_first_bus", "")
            self.text_vars["text_var_11"].set(upper_first_bus)
            
            # 文本框12：上行末班车
            upper_last_bus = self.current_line_data.get("upper_last_bus", "")
            self.text_vars["text_var_12"].set(upper_last_bus)
            
            # 文本框13：下行方向
            lower_direction = self.current_line_data.get("lower_direction", "")
            self.text_vars["text_var_13"].set(lower_direction)
            
            # 文本框14：下行首班车
            lower_first_bus = self.current_line_data.get("lower_first_bus", "")
            self.text_vars["text_var_14"].set(lower_first_bus)
            
            # 文本框15：下行末班车
            lower_last_bus = self.current_line_data.get("lower_last_bus", "")
            self.text_vars["text_var_15"].set(lower_last_bus)
            
            # 文本框16-19：保持默认值（首/末）
            # 文本框20：保持默认值（5）
            self.text_vars["text_var_20"].set("5")
            
            # 文本框21-32：显示线路的站名和英文站名（上一站、本站、下一站）
            stations = self.current_line_data.get("stations", [])
            if stations:
                # 获取当前站点索引
                current_station = self.current_station_var.get()
                station_names = [s["cn_name"] for s in stations]
                current_idx = 0
                if current_station in station_names:
                    current_idx = station_names.index(current_station)
                
                # 计算上一站、本站、下一站的索引
                prev_idx = current_idx - 1 if current_idx > 0 else 0
                next_idx = current_idx + 1 if current_idx < len(stations) - 1 else current_idx
                next_next_idx = current_idx + 2 if current_idx < len(stations) - 2 else next_idx
                
                # 5.png界面的3个站点（上一站、本站、下一站）
                # 上一站
                self.text_vars["text_var_21"].set(stations[prev_idx]["cn_name"])
                self.text_vars["text_var_22"].set(stations[prev_idx]["en_name"])
                # 本站
                self.text_vars["text_var_23"].set(stations[current_idx]["cn_name"])
                self.text_vars["text_var_24"].set(stations[current_idx]["en_name"])
                # 下一站
                self.text_vars["text_var_25"].set(stations[next_idx]["cn_name"])
                self.text_vars["text_var_26"].set(stations[next_idx]["en_name"])
                
                # 4.png界面的3个站点（上一站、本站、下一站）
                # 上一站
                self.text_vars["text_var_27"].set(stations[prev_idx]["cn_name"])
                self.text_vars["text_var_28"].set(stations[prev_idx]["en_name"])
                # 本站
                self.text_vars["text_var_29"].set(stations[current_idx]["cn_name"])
                self.text_vars["text_var_30"].set(stations[current_idx]["en_name"])
                # 下一站
                self.text_vars["text_var_31"].set(stations[next_idx]["cn_name"])
                self.text_vars["text_var_32"].set(stations[next_idx]["en_name"])
                
                # 自动调整英文文本框字体，确保不遮挡
                self.adjust_english_font()
        except Exception as e:
            print(f"更新新文本框失败：{e}")

    def update_dynamic_text_box_1(self):
        """更新动态文本框1 - 竖版站点显示（平均分+省略号）"""
        try:
            # 1. 先销毁旧的动态文本框1
            keys_to_delete = []
            for key in self.text_boxes.keys():
                if key.startswith("dynamic_text_box_1_"):
                    keys_to_delete.append(key)
            for key in keys_to_delete:
                if key in self.text_boxes:
                    try:
                        self.text_boxes[key].destroy()
                    except:
                        pass
                    del self.text_boxes[key]

            # 2. 获取当前线路 & 站点
            stations = self.current_line_data.get("stations", [])
            if not stations:
                return

            # 3. 获取配置
            config = self.text_box_configs["dynamic_text_box_1"]
            base_x = config.get("x", 310)
            base_y = config.get("y", 64)
            font_size = config.get("font_size", 13)
            spacing = config.get("spacing", 40)  # 增加间距，避免站点名称重叠
            font_name = config.get("font_name", "方正综艺简体")

            total = len(stations)
            current_idx = self.current_station_idx

            # 计算中间分界点（平均分配）
            mid_point = (total + 1) // 2

            # 确定当前显示哪一部分
            if current_idx < mid_point:
                # 显示前半部分 + 省略号 + 终点站
                display_stations = stations[:mid_point]
                show_ellipsis = True
            else:
                # 显示后半部分
                display_stations = stations[mid_point:]
                show_ellipsis = False

            # 绘制显示的站点
            for i, station in enumerate(display_stations):
                box_key = f"dynamic_text_box_1_{i+1}"
                # 过滤站名中的丨符号
                station_name = station["cn_name"].replace("丨", "").replace("|", "")
                vertical_text = "\n".join(station_name)
                
                text_box = tk.Label(
                    self.lcd_frame, text=vertical_text,
                    font=(font_name, font_size),
                    fg="black", bg="#FFFFFF", anchor=tk.N
                )
                
                pos_x = base_x + i * spacing
                pos_y = base_y
                text_box.place(x=pos_x, y=pos_y, anchor=tk.N)
                text_box.lift()
                self.text_boxes[box_key] = text_box

            # 如果是前半部分，添加省略号和终点站
            if show_ellipsis and total > 0:
                # 省略号
                ellipsis_key = "dynamic_text_box_1_ellipsis"
                ellipsis_text = "\n.\n.\n."
                ellipsis_box = tk.Label(
                    self.lcd_frame, text=ellipsis_text,
                    font=(font_name, font_size),
                    fg="black", bg="#FFFFFF", anchor=tk.N
                )
                ellipsis_x = base_x + len(display_stations) * spacing
                ellipsis_box.place(x=ellipsis_x, y=base_y, anchor=tk.N)
                ellipsis_box.lift()
                self.text_boxes[ellipsis_key] = ellipsis_box
                
                # 终点站
                last_box_key = "dynamic_text_box_1_last"
                last_name = stations[-1]["cn_name"].replace("丨", "").replace("|", "")
                last_vertical = "\n".join(last_name)
                last_box = tk.Label(
                    self.lcd_frame, text=last_vertical,
                    font=(font_name, font_size),
                    fg="black", bg="#FFFFFF", anchor=tk.N
                )
                last_x = ellipsis_x + spacing
                last_box.place(x=last_x, y=base_y, anchor=tk.N)
                last_box.lift()
                self.text_boxes[last_box_key] = last_box

        except Exception as e:
            print(f"动态文本框1更新失败：{e}")

    def update_dynamic_text_box_1_spacing(self):
        """更新动态文本框1的间隔"""
        try:
            new_spacing = int(self.dyn_spacing_var.get())
            self.text_box_configs["dynamic_text_box_1"]["spacing"] = new_spacing
            # 重新创建站点文本框以应用新间隔
            self.create_vertical_station_text_boxes()
            self.auto_save_line_config()
        except ValueError:
            messagebox.showwarning("警告", "间隔必须为有效数字！")
        except Exception as e:
            print(f"更新动态文本框1间隔失败：{e}")

    def update_dynamic_text_box_1_position(self):
        """更新动态文本框1的位置"""
        try:
            new_x = int(self.dyn_x_var.get())
            new_y = int(self.dyn_y_var.get())
            self.text_box_configs["dynamic_text_box_1"]["x"] = new_x
            self.text_box_configs["dynamic_text_box_1"]["y"] = new_y
            # 重新创建站点文本框以应用新位置
            self.create_vertical_station_text_boxes()
            self.auto_save_line_config()
        except ValueError:
            messagebox.showwarning("警告", "坐标必须为有效数字！")
        except Exception as e:
            print(f"更新动态文本框1位置失败：{e}")

    def update_dynamic_text_box_1_font(self):
        """更新动态文本框1的字体大小"""
        try:
            new_size = int(self.dyn_font_size_var.get())
            self.text_box_configs["dynamic_text_box_1"]["font_size"] = new_size
            # 重新创建站点文本框以应用新字体
            self.create_vertical_station_text_boxes()
            self.auto_save_line_config()
        except ValueError:
            messagebox.showwarning("警告", "字体大小必须为有效数字！")
        except Exception as e:
            print(f"更新动态文本框1字体失败：{e}")

    def update_font(self, event=None):
        """更新当前选中文本框的字体（修复AttributeError核心方法）"""
        if self.is_locked:
            return
        try:
            new_font = self.font_var.get()
            config = self.text_box_configs[f"text_box_{self.active_text_box}"]
            config["font_name"] = new_font
            self.create_text_box(self.active_text_box)
            self.auto_save_line_config()
        except Exception as e:
            print(f"更新字体失败：{e}")
            messagebox.showwarning("警告", f"更新字体失败：{str(e)}")

    def on_box_select(self, event):
        """切换编辑的文本框"""
        try:
            selected = self.active_box_var.get()
            
            # 检查是否是动态文本框1
            if "动态文本框1" in selected:
                self.active_text_box = "dynamic_text_box_1"
                # 更新动态文本框1的调整控件值
                config = self.text_box_configs["dynamic_text_box_1"]
                self.dyn_x_var.set(str(config.get("x", 310)))
                self.dyn_y_var.set(str(config.get("y", 64)))
                self.dyn_font_size_var.set(str(config.get("font_size", 13)))
                self.dyn_spacing_var.set(str(config.get("spacing", 25)))
                self.background_loop_running = False
                return
            
            # 提取文本框编号
            parts = selected.split(" ")
            self.active_text_box = int(parts[1])
            
            # 确保文本框有配置
            box_key = f"text_box_{self.active_text_box}"
            if box_key not in self.text_box_configs:
                # 为文本框创建默认配置
                self.text_box_configs[box_key] = {
                    "font_name": "方正综艺简体",
                    "font_size": 20,
                    "font_color": "#000000",
                    "bg_color": "#FFFFFF",
                    "x": 500,
                    "y": 150,
                    "anchor": "center"
                }
            
            config = self.text_box_configs[box_key]
            self.font_var.set(config["font_name"])
            self.font_size_var.set(str(config["font_size"]))
            self.x_var.set(str(config["x"]))
            self.y_var.set(str(config["y"]))
            self.bg_color_var.set(config["bg_color"])
            self.font_color_var.set(config["font_color"])
            
            # 检查是否是文本框33、34、35
            box_num = self.active_text_box
            
            # 如果是文本框33或34，仅在出站时显示
            if box_num == 33 or box_num == 34:
                if self.current_loop != 'depart':
                    # 不在出站模式，隐藏并跳过显示
                    if box_key in self.text_boxes:
                        self.text_boxes[box_key].place_forget()
                    self.background_loop_running = False
                    return
            # 如果是文本框35，仅在进站时显示
            elif box_num == 35:
                if self.current_loop != 'arrive':
                    # 不在进站模式，隐藏并跳过显示
                    if box_key in self.text_boxes:
                        self.text_boxes[box_key].place_forget()
                    self.background_loop_running = False
                    return
            
            # 重新显示并置顶选中的文本框
            if box_key in self.text_boxes:
                self.text_boxes[box_key].place(
                    x=config["x"],
                    y=config["y"],
                    anchor=tk.CENTER
                )
                self.text_boxes[box_key].lift()
            
            # 暂停背景循环，避免自动切换覆盖选择
            self.background_loop_running = False
        except Exception as e:
            print(f"切换文本框失败：{e}")
            self.active_text_box = 1

    def on_text_box_click(self, event, box_num):
        """文本框点击事件，自动跳转到工具栏选择框"""
        # 更新当前活动文本框
        self.active_text_box = box_num
        
        # 更新工具栏中的文本框选择
        if hasattr(self, 'active_box_var'):
            # 根据box_num获取对应的文本框名称
            if box_num <= 35:
                if box_num == 1:
                    display_name = "文本框 1 (线路名称)"
                elif box_num == 2:
                    display_name = "文本框 2 (下一站)"
                elif box_num == 3:
                    display_name = "文本框 3 (公司信息)"
                elif box_num == 4:
                    display_name = "文本框 4 (英文站名)"
                elif box_num == 5:
                    display_name = "文本框 5 (线路终点)"
                elif box_num == 6:
                    display_name = "文本框 6 (初始化专用)"
                elif box_num == 7:
                    display_name = "文本框 7 (线路名称)"
                elif box_num == 8:
                    display_name = "文本框 8 (公司信息)"
                elif box_num == 9:
                    display_name = "文本框 9 (服务热线)"
                elif box_num == 10:
                    display_name = "文本框 10 (上行方向)"
                elif box_num == 11:
                    display_name = "文本框 11 (下行方向)"
                elif box_num == 12:
                    display_name = "文本框 12 (上行首班车)"
                elif box_num == 13:
                    display_name = "文本框 13 (上行末班车)"
                elif box_num == 14:
                    display_name = "文本框 14 (下行首班车)"
                elif box_num == 15:
                    display_name = "文本框 15 (下行末班车)"
                elif box_num == 21:
                    display_name = "文本框 21 (5.png中文站名1)"
                elif box_num == 22:
                    display_name = "文本框 22 (5.png英文站名1)"
                elif box_num == 23:
                    display_name = "文本框 23 (5.png中文站名2)"
                elif box_num == 24:
                    display_name = "文本框 24 (5.png英文站名2)"
                elif box_num == 25:
                    display_name = "文本框 25 (5.png中文站名3)"
                elif box_num == 26:
                    display_name = "文本框 26 (5.png英文站名3)"
                elif box_num == 27:
                    display_name = "文本框 27 (4.png中文站名1-上一站)"
                elif box_num == 28:
                    display_name = "文本框 28 (4.png英文站名1-上一站)"
                elif box_num == 29:
                    display_name = "文本框 29 (4.png中文站名2-本站)"
                elif box_num == 30:
                    display_name = "文本框 30 (4.png英文站名2-本站)"
                elif box_num == 31:
                    display_name = "文本框 31 (4.png中文站名3-下一站)"
                elif box_num == 32:
                    display_name = "文本框 32 (4.png英文站名3-下一站)"
                elif box_num == 33:
                    display_name = "文本框 33 (1.1出-下一站)"
                elif box_num == 34:
                    display_name = "文本框 34 (1.2英-Next stop is)"
                elif box_num == 35:
                    display_name = "文本框 35 (1.3进-到了)"
                else:
                    display_name = f"文本框 {box_num}"
                
                self.active_box_var.set(display_name)
                
                # 更新工具栏中的其他控件值
                if hasattr(self, 'font_var') and hasattr(self, 'font_size_var') and hasattr(self, 'x_var') and hasattr(self, 'y_var') and hasattr(self, 'bg_color_var') and hasattr(self, 'font_color_var'):
                    box_key = f"text_box_{box_num}"
                    if box_key in self.text_box_configs:
                        config = self.text_box_configs[box_key]
                        self.font_var.set(config["font_name"])
                        self.font_size_var.set(str(config["font_size"]))
                        self.x_var.set(str(config["x"]))
                        self.y_var.set(str(config["y"]))
                        self.bg_color_var.set(config["bg_color"])
                        self.font_color_var.set(config["font_color"])

    def start_drag(self, event, box_num):
        """开始拖拽"""
        if self.is_locked: return
        try:
            self.dragging = True
            self.drag_start_x = event.x
            self.drag_start_y = event.y
            self.dragging_box = box_num
        except Exception as e:
            print(f"开始拖拽失败：{e}")
            self.dragging = False

    def do_drag(self, event):
        """拖拽文本框（优化版本，减少卡顿和重影）"""
        if self.is_locked or not self.dragging or self.dragging_box is None: 
            return
        
        try:
            box_num = self.dragging_box
            box_key = f"text_box_{box_num}"
            
            if box_key not in self.text_boxes:
                return
                
            text_box = self.text_boxes[box_key]
            config = self.text_box_configs[box_key]
            
            # 计算偏移量
            dx = event.x - self.drag_start_x
            dy = event.y - self.drag_start_y
            
            # 只有当移动距离超过阈值时才更新（减少频繁更新导致的卡顿）
            if abs(dx) < 2 and abs(dy) < 2:
                return
            
            # 获取当前位置
            current_x = config.get("x", 0)
            current_y = config.get("y", 0)
            
            new_x = current_x + dx
            new_y = current_y + dy
            
            # 限制在LCD区域内
            new_x = max(0, min(1180, new_x))
            new_y = max(0, min(280, new_y))
            
            # 更新位置
            text_box.place(x=new_x, y=new_y, anchor=tk.CENTER)
            
            # 更新配置
            config["x"] = new_x
            config["y"] = new_y
            
            # 更新起始位置（避免累积误差）
            self.drag_start_x = event.x
            self.drag_start_y = event.y
        except Exception as e:
            print(f"拖拽文本框失败：{e}")

    def stop_drag(self, event):
        """停止拖拽"""
        self.dragging = False
        self.dragging_box = None
        self.auto_save_line_config()

    def adjust_position(self, dx, dy):
        """微调位置"""
        if self.is_locked: return
        
        try:
            current_x = int(self.x_var.get())
            current_y = int(self.y_var.get())
            new_x = max(0, min(1180, current_x + dx))
            new_y = max(0, min(280, current_y + dy))
            
            config = self.text_box_configs[f"text_box_{self.active_text_box}"]
            config["x"] = new_x
            config["y"] = new_y
            self.x_var.set(str(new_x))
            self.y_var.set(str(new_y))
            
            box_key = f"text_box_{self.active_text_box}"
            if box_key in self.text_boxes:
                self.text_boxes[box_key].place(x=new_x, y=new_y, anchor=tk.CENTER)
            self.auto_save_line_config()
        except ValueError:
            messagebox.showwarning("警告", "坐标必须为数字！")
        except Exception as e:
            print(f"微调位置失败：{e}")

    def update_font_size(self):
        """更新字号"""
        if self.is_locked: return
        
        try:
            new_size = int(self.font_size_var.get())
            if new_size > 0 and new_size <= 200:
                config = self.text_box_configs[f"text_box_{self.active_text_box}"]
                config["font_size"] = new_size
                self.create_text_box(self.active_text_box)
                self.auto_save_line_config()
            else:
                messagebox.showwarning("警告", "字号必须为1-200之间的数字！")
        except ValueError:
            messagebox.showwarning("警告", "字号必须为有效数字！")
        except Exception as e:
            print(f"更新字号失败：{e}")
            messagebox.showwarning("警告", f"更新字号失败：{str(e)}")

    def choose_font_color(self):
        """选择字体颜色"""
        if self.is_locked: return
        try:
            color_code = colorchooser.askcolor(
                initialcolor=self.text_box_configs[f"text_box_{self.active_text_box}"]["font_color"],
                title="选择文本框字体颜色"
            )[1]
            if color_code:
                self.font_color_var.set(color_code)
                config = self.text_box_configs[f"text_box_{self.active_text_box}"]
                config["font_color"] = color_code
                self.create_text_box(self.active_text_box)
                self.auto_save_line_config()
        except Exception as e:
            print(f"选择字体颜色失败：{e}")
            messagebox.showwarning("警告", f"选择字体颜色失败：{str(e)}")

    def update_font_color(self):
        """应用字体颜色"""
        if self.is_locked: return
        try:
            color_code = self.font_color_var.get().strip()
            if not color_code.startswith("#"):
                color_code = "#" + color_code
            valid_chars = "0123456789ABCDEFabcdef"
            if len(color_code) == 7 and all(c in valid_chars for c in color_code[1:]):
                config = self.text_box_configs[f"text_box_{self.active_text_box}"]
                config["font_color"] = color_code
                self.create_text_box(self.active_text_box)
                self.auto_save_line_config()
            else:
                messagebox.showwarning("警告", "无效的颜色代码！请输入 #RRGGBB 格式（如 #FF0000）")
                self.font_color_var.set(self.text_box_configs[f"text_box_{self.active_text_box}"]["font_color"])
        except Exception as e:
            print(f"应用字体颜色失败：{e}")
            messagebox.showwarning("警告", f"应用字体颜色失败：{str(e)}")

    def choose_bg_color(self):
        """选择背景色"""
        if self.is_locked: return
        
        try:
            color_code = colorchooser.askcolor(
                initialcolor=self.text_box_configs[f"text_box_{self.active_text_box}"]["bg_color"],
                title="选择文本框背景色"
            )[1]
            
            if color_code:
                self.bg_color_var.set(color_code)
                config = self.text_box_configs[f"text_box_{self.active_text_box}"]
                config["bg_color"] = color_code
                self.create_text_box(self.active_text_box)
        except Exception as e:
            print(f"选择背景色失败：{e}")
            messagebox.showwarning("警告", f"选择背景色失败：{str(e)}")

    def update_bg_color(self):
        """应用背景色"""
        if self.is_locked: return
        
        try:
            color_code = self.bg_color_var.get().strip()
            if not color_code.startswith("#"):
                color_code = "#" + color_code
            
            valid_chars = "0123456789ABCDEFabcdef"
            if len(color_code) == 7 and all(c in valid_chars for c in color_code[1:]):
                config = self.text_box_configs[f"text_box_{self.active_text_box}"]
                config["bg_color"] = color_code
                self.create_text_box(self.active_text_box)
            else:
                messagebox.showwarning("警告", "无效的颜色代码！请输入 #RRGGBB 格式（如 #FF0000）")
                self.bg_color_var.set(self.text_box_configs[f"text_box_{self.active_text_box}"]["bg_color"])
        except Exception as e:
            print(f"应用背景色失败：{e}")
            messagebox.showwarning("警告", f"应用背景色失败：{str(e)}")

    def toggle_lock(self):
        """切换锁定状态"""
        try:
            self.is_locked = not self.is_locked
            
            # 检查控件是否存在的辅助函数
            def widget_exists(widget_name):
                return hasattr(self, widget_name) and getattr(self, widget_name).winfo_exists()
            
            if self.is_locked:
                self.btn_lock.config(text="🔓 解锁", bg="#4CAF50")
                if widget_exists('box_combobox'):
                    self.box_combobox.config(state="disabled")
                if widget_exists('font_combobox'):
                    self.font_combobox.config(state="disabled")
                if widget_exists('font_size_entry'):
                    self.font_size_entry.config(state="disabled")
                if widget_exists('btn_apply_size'):
                    self.btn_apply_size.config(state="disabled")
                if widget_exists('x_entry'):
                    self.x_entry.config(state="disabled")
                if widget_exists('y_entry'):
                    self.y_entry.config(state="disabled")
                if widget_exists('btn_apply_pos'):
                    self.btn_apply_pos.config(state="disabled")
                if widget_exists('bg_color_entry'):
                    self.bg_color_entry.config(state="disabled")
                if widget_exists('btn_color_picker'):
                    self.btn_color_picker.config(state="disabled")
                if widget_exists('btn_apply_bg_color'):
                    self.btn_apply_bg_color.config(state="disabled")
                if widget_exists('font_color_entry'):
                    self.font_color_entry.config(state="disabled")
                if widget_exists('btn_font_color_picker'):
                    self.btn_font_color_picker.config(state="disabled")
                if widget_exists('btn_apply_font_color'):
                    self.btn_apply_font_color.config(state="disabled")
                if widget_exists('btn_up'):
                    self.btn_up.config(state="disabled")
                if widget_exists('btn_left'):
                    self.btn_left.config(state="disabled")
                if widget_exists('btn_right'):
                    self.btn_right.config(state="disabled")
                if widget_exists('btn_down'):
                    self.btn_down.config(state="disabled")
                if widget_exists('btn_reset'):
                    self.btn_reset.config(state="disabled")
                
                for i in range(1, 21):
                    box_key = f"text_box_{i}"
                    if box_key in self.text_boxes:
                        text_box = self.text_boxes[box_key]
                        text_box.unbind("<Button-1>")
                        text_box.unbind("<B1-Motion>")
                        text_box.unbind("<ButtonRelease-1>")
            else:
                self.btn_lock.config(text="🔒 锁定", bg="#ff9800")
                if widget_exists('box_combobox'):
                    self.box_combobox.config(state="readonly")
                if widget_exists('font_combobox'):
                    self.font_combobox.config(state="readonly")
                if widget_exists('font_size_entry'):
                    self.font_size_entry.config(state="normal")
                if widget_exists('btn_apply_size'):
                    self.btn_apply_size.config(state="normal")
                if widget_exists('x_entry'):
                    self.x_entry.config(state="normal")
                if widget_exists('y_entry'):
                    self.y_entry.config(state="normal")
                if widget_exists('btn_apply_pos'):
                    self.btn_apply_pos.config(state="normal")
                if widget_exists('bg_color_entry'):
                    self.bg_color_entry.config(state="normal")
                if widget_exists('btn_color_picker'):
                    self.btn_color_picker.config(state="normal")
                if widget_exists('btn_apply_bg_color'):
                    self.btn_apply_bg_color.config(state="normal")
                if widget_exists('font_color_entry'):
                    self.font_color_entry.config(state="normal")
                if widget_exists('btn_font_color_picker'):
                    self.btn_font_color_picker.config(state="normal")
                if widget_exists('btn_apply_font_color'):
                    self.btn_apply_font_color.config(state="normal")
                if widget_exists('btn_up'):
                    self.btn_up.config(state="normal")
                if widget_exists('btn_left'):
                    self.btn_left.config(state="normal")
                if widget_exists('btn_right'):
                    self.btn_right.config(state="normal")
                if widget_exists('btn_down'):
                    self.btn_down.config(state="normal")
                if widget_exists('btn_reset'):
                    self.btn_reset.config(state="normal")
                
                for i in range(1, 21):
                    box_key = f"text_box_{i}"
                    if box_key in self.text_boxes:
                        text_box = self.text_boxes[box_key]
                        text_box.bind("<Button-1>", lambda e, num=i: self.start_drag(e, num))
                        text_box.bind("<B1-Motion>", self.do_drag)
                        text_box.bind("<ButtonRelease-1>", self.stop_drag)
        except Exception as e:
            print(f"切换锁定状态失败：{e}")
            messagebox.showwarning("警告", f"切换锁定状态失败：{str(e)}")

    def reset_to_default(self):
        """恢复默认配置"""
        if self.is_locked: return
        
        try:
            default_config = DEFAULT_CONFIG[f"text_box_{self.active_text_box}"]
            self.text_box_configs[f"text_box_{self.active_text_box}"] = default_config.copy()
            
            self.font_var.set(default_config["font_name"])
            self.font_size_var.set(str(default_config["font_size"]))
            self.x_var.set(str(default_config["x"]))
            self.y_var.set(str(default_config["y"]))
            self.bg_color_var.set(default_config["bg_color"])
            self.font_color_var.set(default_config["font_color"])
            
            self.create_text_box(self.active_text_box)
            messagebox.showinfo("提示", f"文本框 {self.active_text_box} 已恢复默认配置！")
        except Exception as e:
            print(f"恢复默认配置失败：{e}")
            messagebox.showwarning("警告", f"恢复默认配置失败：{str(e)}")

    def on_line_change(self, event):
        """线路切换"""
        try:
            selected_line = self.current_line.get()
            
            # 跳过分隔符和请选择模板选项
            if selected_line in ["请选择模板", "---模板1线路---", "---模板2线路---"]:
                return
            
            # 检查线路与模板的关联，如果存在关联，自动切换到对应的模板
            if hasattr(self, 'line_template_map') and selected_line in self.line_template_map:
                selected_template = self.line_template_map[selected_line]
                current_template = self.main_template_var.get()
                
                if selected_template != current_template:
                    # 切换到对应的模板
                    self.main_template_var.set(selected_template)
                    # 触发模板选择事件
                    self.on_main_template_select(None)
                    print(f"已自动切换到模板：{selected_template}")
            
            # 验证线路是否与当前模板匹配
            current_template = self.main_template_var.get()
            
            # 先检查线路与模板的关联数据
            line_template = None
            if hasattr(self, 'line_template_map') and selected_line in self.line_template_map:
                line_template = self.line_template_map[selected_line]
            
            # 如果线路有关联的模板，检查当前模板是否与关联模板匹配
            if line_template:
                if current_template != line_template:
                    # 弹出错误窗口，提示请正确选择模板
                    messagebox.showwarning("警告", "请正确选择模板！</font>", parent=self.root)
                    # 重置为请选择模板
                    self.current_line.set("请选择模板")
                    return
            else:
                # 如果线路没有关联的模板，使用预设的模板线路列表进行验证
                if current_template == "凯伦模板1" and selected_line not in self.template1_lines:
                    # 弹出错误窗口，提示请正确选择模板
                    messagebox.showwarning("警告", "<font size='12' face='黑体'>请正确选择模板！</font>", parent=self.root)
                    # 重置为请选择模板
                    self.current_line.set("请选择模板")
                    return
                elif current_template != "凯伦模板1" and selected_line not in self.template2_lines:
                    # 弹出错误窗口，提示请正确选择模板
                    messagebox.showwarning("警告", "<font size='12' face='黑体'>请正确选择模板！</font>", parent=self.root)
                    # 重置为请选择模板
                    self.current_line.set("请选择模板")
                    return
            
            self.current_line_data = self.line_data_dict.get(selected_line, {})
            self.current_station_idx = 0
            
            # 确保current_line_data中包含stations字段
            if "stations" not in self.current_line_data or not self.current_line_data["stations"]:
                # 尝试使用upper_stations
                if "upper_stations" in self.current_line_data and self.current_line_data["upper_stations"]:
                    self.current_line_data["stations"] = self.current_line_data["upper_stations"]
                # 尝试使用lower_stations
                elif "lower_stations" in self.current_line_data and self.current_line_data["lower_stations"]:
                    self.current_line_data["stations"] = self.current_line_data["lower_stations"]
                # 如果都没有，设置为空列表
                else:
                    self.current_line_data["stations"] = []
            
            # 加载当前线路的文本框配置
            if selected_line:
                self.load_line_config(selected_line)
            
            self.update_text_box_1()
            self.update_text_box_2()  # 更新文本框2（下一站中文）
            self.update_text_box_3()
            self.update_text_box_4()  # 更新文本框4（下一站英文）
            self.update_text_box_5()
            self.update_new_text_boxes()  # 更新14个新文本框
            self.update_station_combos()
            
            # 选择线路后自动初始化
            self.init_lcd()
        except Exception as e:
            print(f"切换线路失败：{e}")
            messagebox.showwarning("警告", f"切换线路失败：{str(e)}")

    def get_current_station(self):
        """获取当前站点信息"""
        try:
            current_station_name = self.current_station_var.get()
            stations = self.current_line_data.get("stations", [])
            for station in stations:
                if station["cn_name"] == current_station_name:
                    return station
            if stations:
                return stations[0]
            return {"cn_name": "未知站点", "en_name": "UNKNOWN"}
        except Exception as e:
            print(f"获取当前站点失败：{e}")
            return {"cn_name": "未知站点", "en_name": "UNKNOWN"}

    def get_next_station(self):
        """获取下一站信息"""
        try:
            next_station_name = self.next_station_var.get()
            stations = self.current_line_data.get("stations", [])
            for station in stations:
                if station["cn_name"] == next_station_name:
                    return station
            return {"cn_name": "终点站", "en_name": "TERMINAL"}
        except Exception as e:
            print(f"获取下一站失败：{e}")
            return {"cn_name": "终点站", "en_name": "TERMINAL"}

    def on_station_change(self, event):
        """当前站点切换"""
        try:
            current_station = self.current_station_var.get()
            stations = self.current_line_data.get("stations", [])
            station_names = [s["cn_name"] for s in stations]
            
            if current_station in station_names:
                idx = station_names.index(current_station)
                if idx + 1 < len(station_names):
                    self.next_station_var.set(station_names[idx + 1])
                else:
                    # 当本站为终点站时，下一站也显示终点站的名称
                    self.next_station_var.set(current_station)
                self.current_station_idx = idx
                
            # 切换站点后同步更新文本框2（下一站中文）和文本框4（下一站英文）
            self.update_text_box_2()
            self.update_text_box_4()
        except Exception as e:
            print(f"切换站点失败：{e}")
            messagebox.showwarning("警告", f"切换站点失败：{str(e)}")

    def on_next_station_change(self, event):
        """下一站切换"""
        try:
            next_station = self.next_station_var.get()
            stations = self.current_line_data.get("stations", [])
            station_names = [s["cn_name"] for s in stations]
            
            if next_station in station_names:
                idx = station_names.index(next_station)
                if idx - 1 >= 0:
                    self.current_station_var.set(station_names[idx - 1])
                else:
                    # 当下一站为起点站时，本站也显示起点站的名称
                    self.current_station_var.set(next_station)
                self.current_station_idx = idx - 1 if idx - 1 >= 0 else 0
                
            # 切换站点后同步更新文本框2（下一站中文）和文本框4（下一站英文）
            self.update_text_box_2()
            self.update_text_box_4()
        except Exception as e:
            print(f"切换下一站失败：{e}")
            messagebox.showwarning("警告", f"切换下一站失败：{str(e)}")

    def add_new_line(self):
        """添加新线路"""
        try:
            new_line_name = simpledialog.askstring("添加线路", "请输入新线路名称：", parent=self.root)
            if not new_line_name:
                return
            if new_line_name in self.line_data_dict:
                messagebox.showwarning("警告", "该线路已存在！", parent=self.root)
                return
            
            # 检查是否存在线路模板文件
            template_file = os.path.join(LINE_DB_DIR, "[线路模板].txt")
            if os.path.exists(template_file):
                # 使用模板文件创建新线路
                with open(template_file, "r", encoding="utf-8") as f:
                    template_content = f.read()
                
                # 替换模板中的线路名称
                template_content = template_content.replace("[线路名称]", new_line_name)
                
                # 解析模板内容
                lines = [l.strip() for l in template_content.split("\n") if l.strip()]
                stations = []
                company_info = "默认公司信息"
                
                for line in lines:
                    if line == new_line_name:
                        continue
                    elif line.startswith("公司信息："):
                        company_info = line.replace("公司信息：", "").strip()
                    else:
                        stations.append({"cn_name": line, "en_name": line.upper()})
                
                self.line_data_dict[new_line_name] = {
                    "line_name": new_line_name,
                    "stations": stations if stations else [{"cn_name": "起点站", "en_name": "START"}, {"cn_name": "终点站", "en_name": "END"}],
                    "company_info": company_info
                }
                
                file_path = os.path.join(LINE_DB_DIR, f"{new_line_name}.txt")
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(template_content)
            else:
                # 使用默认模板
                self.line_data_dict[new_line_name] = {
                    "line_name": new_line_name,
                    "stations": [{"cn_name": "起点站", "en_name": "START"}, {"cn_name": "终点站", "en_name": "END"}],
                    "company_info": "默认公司信息"
                }
                
                file_path = os.path.join(LINE_DB_DIR, f"{new_line_name}.txt")
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(new_line_name + "\n")
                    f.write("起点站\n终点站\n公司信息：默认公司信息")
            
            self.line_name_list.append(new_line_name)
            self.line_combobox['values'] = self.line_name_list
            self.current_line.set(new_line_name)
            self.on_line_change(None)
            
            messagebox.showinfo("成功", f"新线路「{new_line_name}」已创建！", parent=self.root)
        except Exception as e:
            print(f"添加新线路失败：{e}")
            messagebox.showerror("错误", f"添加新线路失败：{str(e)}", parent=self.root)

    def play_audio(self, audio_type):
        """播放音频"""
        try:
            if PYGAME_AVAILABLE and self.current_audio and pygame.mixer.Sound.get_length(self.current_audio) > 0:
                pygame.mixer.Sound.stop(self.current_audio)
            
            line_name = self.current_line.get()
            current_station = self.get_current_station()["cn_name"]
            next_station = self.get_next_station()["cn_name"]
            # 获取当前是上行还是下行
            station_type = self.current_line_data.get("current_station_type", "upper")
            
            audio_file = None
            if audio_type == "depart":
                # 出站音频：统一格式为"下一站名.mp3"
                audio_file = os.path.join(AUDIO_DIR, f"{line_name}/{next_station}.mp3")
            elif audio_type == "arrive":
                # 进站音频：统一格式为"E本站名.mp3"
                audio_file = os.path.join(AUDIO_DIR, f"{line_name}/E{current_station}.mp3")
            elif audio_type.startswith("service"):
                service_num = audio_type.replace("service", "")
                audio_file = os.path.join(AUDIO_DIR, f"服务语{service_num}.mp3")
            
            if audio_file and os.path.exists(audio_file):
                if PYGAME_AVAILABLE:
                    self.current_audio = pygame.mixer.Sound(audio_file)
                    # 设置音量为当前音量滑动条的值
                    current_volume = self.volume_scale.get() / 100
                    self.current_audio.set_volume(current_volume)
                    self.current_audio.play()
                    self.is_playing = True
                else:
                    messagebox.showwarning("警告", "pygame未安装或初始化失败，音频播放功能不可用。\n请安装pygame：pip install pygame", parent=self.root)
                    self.is_playing = False
            else:
                messagebox.showwarning("警告", f"音频文件不存在：{audio_file}", parent=self.root)
                self.is_playing = False
        except Exception as e:
            print(f"播放音频失败：{e}")
            messagebox.showerror("错误", f"播放音频失败：{str(e)}", parent=self.root)
            self.is_playing = False

    def stop_play(self):
        """停止播放"""
        try:
            if PYGAME_AVAILABLE and self.current_audio:
                pygame.mixer.Sound.stop(self.current_audio)
            self.is_playing = False
            # 停止背景循环
            self.background_loop_running = False
            if hasattr(self, 'loop_after_id') and self.loop_after_id:
                try:
                    self.root.after_cancel(self.loop_after_id)
                    self.loop_after_id = None
                except:
                    pass
            # 确保界面状态一致
            self.root.update()
            if self.is_init_interface:
                self.show_only_box6()
            else:
                self.show_only_boxes_1_to_5()
        except Exception as e:
            print(f"停止播放失败：{e}")

    def repeat_play(self):
        """重复播放"""
        try:
            if PYGAME_AVAILABLE and self.current_audio and not self.is_playing:
                self.current_audio.play()
                self.is_playing = True
                # 重复播放时，根据当前界面显示对应文本框
                if self.is_init_interface:
                    self.show_only_box6()
                else:
                    self.show_only_boxes_1_to_5()
        except Exception as e:
            print(f"重复播放失败：{e}")
            messagebox.showwarning("警告", f"重复播放失败：{str(e)}", parent=self.root)

    def depart_station(self):
        """出站操作"""
        try:
            # 停止当前循环并取消定时器
            self.background_loop_running = False
            if hasattr(self, 'loop_after_id') and self.loop_after_id:
                try:
                    self.root.after_cancel(self.loop_after_id)
                    self.loop_after_id = None
                except:
                    pass
            self.root.update()
            
            # 设置出站循环
            self.current_loop = 'depart'
            self.loop_step = 0
            self.background_loop_running = True
            
            print(f"开始出站循环，步骤：{self.loop_step}")
            
            # 先获取当前站点和下一站
            current_station = self.current_station_var.get()
            stations = self.current_line_data.get("stations", [])
            station_names = [s["cn_name"] for s in stations]
            
            next_station = None
            is_first_station = False
            if current_station in station_names:
                idx = station_names.index(current_station)
                if idx == 0:
                    # 是起始站
                    is_first_station = True
                if idx + 1 < len(station_names):
                    # 不是最后一站，获取下一站
                    next_station = station_names[idx + 1]
            
            # 播放出站音频
            self.play_audio("depart")
            self.update_text_box_4()  # 出站时更新文本框4
            
            # 然后自动切换到下一站
            if next_station:
                self.current_station_var.set(next_station)
                # 触发站点切换事件
                self.on_station_change(None)
                # 更新4.png和5.png界面的文本框内容
                self.update_new_text_boxes()
            
            # 启动出站循环
            self.start_background_loop()
        except Exception as e:
            print(f"出站操作失败：{e}")
            messagebox.showwarning("警告", f"出站操作失败：{str(e)}", parent=self.root)

    def arrive_station(self):
        """进站操作"""
        try:
            # 停止当前循环并取消定时器
            self.background_loop_running = False
            if hasattr(self, 'loop_after_id') and self.loop_after_id:
                try:
                    self.root.after_cancel(self.loop_after_id)
                    self.loop_after_id = None
                except:
                    pass
            self.root.update()
            
            # 设置进站循环
            self.current_loop = 'arrive'
            self.loop_step = 0
            self.background_loop_running = True
            
            print(f"开始进站循环，步骤：{self.loop_step}")
            
            # 播放进站音频
            self.play_audio("arrive")
            self.update_text_box_4()  # 进站时更新文本框4
            
            # 启动进站循环
            self.start_background_loop()
        except Exception as e:
            print(f"进站操作失败：{e}")
            messagebox.showwarning("警告", f"进站操作失败：{str(e)}", parent=self.root)

    def play_service_audio(self, service_num):
        """播放服务语"""
        try:
            self.play_audio(f"service{service_num}")
        except Exception as e:
            print(f"播放服务语失败：{e}")
            messagebox.showwarning("警告", f"播放服务语{service_num}失败：{str(e)}", parent=self.root)

    def change_lcd_bg(self):
        """手动切换背景"""
        try:
            bg_path = filedialog.askopenfilename(
                title="选择背景图片",
                filetypes=[("PNG图片", "*.png"), ("JPG图片", "*.jpg"), ("所有文件", "*.*")],
                parent=self.root
            )
            if bg_path:
                custom_bg = tk.PhotoImage(file=bg_path)
                self.lcd_bg_container.config(image=custom_bg, text="")
                self.lcd_bg_container.image = custom_bg
                # 切换背景后，保持当前文本框显示状态
                if self.is_init_interface:
                    self.show_only_box6()
                elif not self.is_locked:
                    self.show_only_boxes_1_to_5()
                self.lift_all_text_boxes()
        except Exception as e:
            print(f"切换背景失败：{e}")
            messagebox.showwarning("警告", f"切换背景失败：{str(e)}", parent=self.root)

    def init_lcd(self):
        """初始化LCD屏"""
        try:
            self.stop_play()
            self.switch_to_init_bg()
            self.hide_all_text_boxes()  # 先隐藏所有
            self.show_only_box6()       # 只显示文本框6
            self.current_station_idx = 0
            self.update_station_combos()
        except Exception as e:
            print(f"初始化LCD失败：{e}")
            messagebox.showerror("错误", f"初始化LCD失败：{str(e)}", parent=self.root)

    def button_operate(self, func):
        """按钮操作封装"""
        try:
            if self.is_playing:
                self.stop_play()
            func()
            self.is_init_interface = False
            self.ensure_all_text_boxes_created()
            self.update_text_box_1()
            self.update_text_box_2()
            self.update_text_box_3()
            self.update_text_box_4()
            self.update_text_box_5()
            self.show_only_boxes_1_to_5()
        except Exception as e:
            print(f"按钮操作失败：{e}")
            messagebox.showerror("错误", f"操作失败：{str(e)}", parent=self.root)

    def on_volume_change(self, value):
        """音量滑动条值变化时触发"""
        try:
            # 将滑动条的数值（0-100）转换为pygame需要的0.0-1.0
            vol = float(value) / 100
            # 设置全局音量（同时作用于背景音乐和音效）
            if PYGAME_AVAILABLE:
                try:
                    pygame.mixer.music.set_volume(vol)
                except:
                    pass
            # 如果有正在播放的音频，同步设置其音量
            if PYGAME_AVAILABLE and self.current_audio:
                self.current_audio.set_volume(vol)
            # 更新音量显示标签
            self.volume_var.set(f"{int(float(value))}%")
        except Exception as e:
            print(f"调节音量失败：{e}")


    
    def exit_system(self):
        """退出系统"""
        try:
            self.stop_play()
            if PYGAME_AVAILABLE:
                pygame.mixer.quit()
            self.root.quit()
            sys.exit(0)
        except Exception as e:
            print(f"退出系统失败：{e}")
            sys.exit(1)

    def show_line_info(self):
        """显示线路简介窗口"""
        try:
            # 获取当前选中的线路
            line_name = self.current_line.get()
            if not line_name:
                messagebox.showwarning("警告", "请先选择线路", parent=self.root)
                return
            
            # 检查线路简介窗口是否已经打开
            if hasattr(self, 'line_info_window') and self.line_info_window:
                try:
                    # 检查窗口是否存在
                    self.line_info_window.winfo_exists()
                    # 如果窗口已经打开，将其置于最前面
                    self.line_info_window.lift()
                    return
                except:
                    # 如果窗口已损坏，清理引用
                    self.line_info_window = None
            
            # 读取线路信息文件
            file_path = os.path.join(LINE_DB_DIR, f"{line_name}.txt")
            # 打印文件路径以进行调试
            print(f"线路信息文件路径：{os.path.abspath(file_path)}")
            print(f"文件是否存在：{os.path.exists(file_path)}")
            
            line_info = {
                "线路": line_name,
                "报站器类型": "",
                "编写者": "",
                "发布日期": "",
                "采集日期": "",
                "采集车号": "",
                "所属公司": "",
                "线路版本号": ""
            }
            
            if os.path.exists(file_path):
                with open(file_path, "r", encoding="utf-8") as f:
                    lines = [l.strip() for l in f.readlines() if l.strip()]
                    print(f"文件内容：{lines}")
                    for line in lines:
                        # 解析不同格式的线路文件
                        if "=" in line:
                            # 新格式：使用=作为分隔符
                            key, value = line.split("=", 1)
                            key = key.strip()
                            value = value.strip()
                            if "报站器类型" in key:
                                line_info["报站器类型"] = value
                            elif "编写者" in key or "缂栧啘" in key:
                                line_info["编写者"] = value
                            elif "发布日期" in key or "鍙戝竷鏃ユ湡" in key:
                                line_info["发布日期"] = value
                            elif "采集日期" in key or "閲囬泦鏃ユ湡" in key:
                                line_info["采集日期"] = value
                            elif "采集车号" in key or "閲囬泦杞﹀彿" in key:
                                line_info["采集车号"] = value
                            elif "所属公司" in key or "鎵€灞炲叕鍙?" in key:
                                line_info["所属公司"] = value
                            elif "线路版本号" in key or "绾胯矾鐗堟湰鍙?" in key:
                                line_info["线路版本号"] = value
                        elif "：" in line:
                            # 旧格式：使用：作为分隔符
                            key, value = line.split("：", 1)
                            key = key.strip()
                            value = value.strip()
                            if key == "报站器类型":
                                line_info["报站器类型"] = value
                            elif key == "编写者":
                                line_info["编写者"] = value
                            elif key == "发布日期":
                                line_info["发布日期"] = value
                            elif key == "采集日期":
                                line_info["采集日期"] = value
                            elif key == "采集车号":
                                line_info["采集车号"] = value
                            elif key == "所属公司":
                                line_info["所属公司"] = value
                            elif key == "线路版本号":
                                line_info["线路版本号"] = value
            else:
                # 如果文件不存在，尝试从line_data_dict中获取公司信息
                if line_name in self.line_data_dict:
                    company_info = self.line_data_dict[line_name].get("company_info", "")
                    line_info["所属公司"] = company_info
                    print(f"从line_data_dict获取的公司信息：{company_info}")
            
            # 创建线路简介窗口
            self.line_info_window = tk.Toplevel(self.root)
            self.line_info_window.title(f"【线路】简介 {line_name}")
            self.line_info_window.geometry("300x400")
            self.line_info_window.resizable(False, False)
            
            # 创建内容框架
            content_frame = tk.Frame(self.line_info_window, bg="white", padx=20, pady=20)
            content_frame.pack(fill=tk.BOTH, expand=True)
            
            # 显示线路信息
            row = 0
            for key, value in line_info.items():
                if key != "线路":  # 线路名称已经在窗口标题中显示
                    tk.Label(content_frame, text=f"{key}：", font=("宋体", 10), bg="white").grid(row=row, column=0, padx=5, pady=3, sticky=tk.W)
                    tk.Label(content_frame, text=value, font=("宋体", 10), bg="white").grid(row=row, column=1, padx=5, pady=3, sticky=tk.W)
                    row += 1
            
            # 添加文本输入框
            tk.Label(content_frame, text="", font=("宋体", 10), bg="white").grid(row=row, column=0, padx=5, pady=10)
            row += 1
            
            self.line_info_text = tk.Text(content_frame, width=30, height=5, font=("宋体", 10))
            self.line_info_text.grid(row=row, column=0, columnspan=2, padx=5, pady=5)
            self.line_info_text.insert(tk.END, "")  # 默认为空
            
            # 添加确定按钮
            row += 1
            btn_confirm = tk.Button(content_frame, text="确定", width=10, command=lambda: self.close_line_info_window())
            btn_confirm.grid(row=row, column=0, columnspan=2, padx=5, pady=10)
            
        except Exception as e:
            print(f"显示线路简介失败：{e}")
            messagebox.showerror("错误", f"显示线路简介失败：{str(e)}", parent=self.root)
    
    def close_line_info_window(self):
        """关闭线路简介窗口"""
        if hasattr(self, 'line_info_window') and self.line_info_window:
            try:
                self.line_info_window.destroy()
                self.line_info_window = None
            except:
                pass
    
    def test_background(self, bg_filename):
        """测试背景图片"""
        try:
            # 保存当前背景文件名
            self._current_bg_filename = bg_filename
            
            # 使用模板目录加载图片
            template_bg_dir = self.get_template_bg_dir()
            bg_path = os.path.join(template_bg_dir, bg_filename)
            if not os.path.exists(bg_path):
                bg_path = os.path.join(BG_DIR, bg_filename)
            print(f"尝试加载背景图片：{bg_path}")
            if os.path.exists(bg_path):
                # 加载背景图片（支持多种格式）
                try:
                    # 尝试使用PIL加载图片
                    print(f"使用PIL加载图片：{bg_path}")
                    image = Image.open(bg_path)
                    print(f"图片原始尺寸：{image.size}")
                    # 凯伦模板2背景图片调整为与凯伦模板1一致（1024x272）
                    image = image.resize((1024, 272), Image.LANCZOS)
                    print(f"图片调整后尺寸：{image.size}")
                    test_bg_image = ImageTk.PhotoImage(image)
                    print("PIL加载成功")
                except Exception as e:
                    print(f"PIL加载失败：{e}")
                    # 回退到tk.PhotoImage
                    try:
                        print("尝试使用tk.PhotoImage加载")
                        test_bg_image = tk.PhotoImage(file=bg_path)
                        print("tk.PhotoImage加载成功")
                    except Exception as e2:
                        print(f"tk.PhotoImage加载失败：{e2}")
                        # 如果都失败，显示错误信息
                        self.lcd_bg_container.config(image="", text=f"加载图片失败：{str(e2)}", font=("黑体", 12), fg="red")
                        return
                
                print(f"成功加载测试背景图：{bg_path}")
                
                # 切换到测试背景
                self.is_init_interface = False
                self.lcd_bg_container.config(image=test_bg_image, text="")
                self.lcd_bg_container.image = test_bg_image  # 保持引用，防止被垃圾回收
                
                # 隐藏所有文本框
                self.hide_all_text_boxes()
                
                # 4.png和5.png显示文本框1、3、5，3.png显示动态竖版文本框和文本框7-19
                if bg_filename == "3.png":
                    # 更新文本框7-19的内容
                    self.update_new_text_boxes()
                    
                    # 动态创建竖版文本框
                    self.create_vertical_station_text_boxes()
                    
                    # 显示文本框7-19
                    for i in range(7, 20):  # 7-19，共13个文本框
                        box_key = f"text_box_{i}"
                        if box_key in self.text_boxes:
                            self.text_boxes[box_key].place(
                                x=self.text_box_configs[box_key]["x"],
                                y=self.text_box_configs[box_key]["y"],
                                anchor=tk.CENTER
                            )
                            self.text_boxes[box_key].lift()
                elif bg_filename == "4.png":
                    # 同步文本框1位置
                    self.sync_text_box_1_position()
                    
                    # 显示文本框1、3、5以及新添加的文本框27-32
                    boxes_to_show = [1, 3, 5, 27, 28, 29, 30, 31, 32]
                    for i in boxes_to_show:
                        box_key = f"text_box_{i}"
                        if box_key in self.text_boxes:
                            self.text_boxes[box_key].place(
                                x=self.text_box_configs[box_key]["x"],
                                y=self.text_box_configs[box_key]["y"],
                                anchor=tk.CENTER
                            )
                            self.text_boxes[box_key].lift()
                    
                    # 更新文本框内容
                    self.update_text_box_1()
                    self.update_text_box_3()
                    self.update_text_box_5()
                    self.update_new_text_boxes()
                    
                    # 确保文本框显示在背景之上
                    self.lift_all_text_boxes()
                elif bg_filename == "5.png":
                    # 同步文本框1位置
                    self.sync_text_box_1_position()
                    
                    # 显示文本框1、3、5以及新添加的文本框27-32（与4.png保持一致）
                    boxes_to_show = [1, 3, 5, 27, 28, 29, 30, 31, 32]
                    for i in boxes_to_show:
                        box_key = f"text_box_{i}"
                        if box_key in self.text_boxes:
                            self.text_boxes[box_key].place(
                                x=self.text_box_configs[box_key]["x"],
                                y=self.text_box_configs[box_key]["y"],
                                anchor=tk.CENTER
                            )
                            self.text_boxes[box_key].lift()
                    
                    # 更新文本框内容
                    self.update_text_box_1()
                    self.update_text_box_3()
                    self.update_text_box_5()
                    self.update_new_text_boxes()
                    
                    # 确保文本框显示在背景之上
                    self.lift_all_text_boxes()
                else:
                    # 同步文本框1位置
                    self.sync_text_box_1_position()
                    
                    # 显示文本框1、3、5
                    boxes_to_show = [1, 3, 5]
                    for i in boxes_to_show:
                        box_key = f"text_box_{i}"
                        if box_key in self.text_boxes:
                            self.text_boxes[box_key].place(
                                x=self.text_box_configs[box_key]["x"],
                                y=self.text_box_configs[box_key]["y"],
                                anchor=tk.CENTER
                            )
                            self.text_boxes[box_key].lift()
                    
                    # 更新文本框内容
                    self.update_text_box_1()
                    self.update_text_box_3()
                    self.update_text_box_5()
                    
                    # 确保文本框显示在背景之上
                    self.lift_all_text_boxes()
                
                print(f"测试背景图片：{bg_filename}")
            else:
                print(f"背景图片不存在：{bg_path}")
                messagebox.showwarning("警告", f"背景图片不存在：{bg_path}", parent=self.root)
        except Exception as e:
            print(f"测试背景图片失败：{e}")
            messagebox.showerror("错误", f"测试背景图片失败：{str(e)}", parent=self.root)

    def create_vertical_station_text_boxes(self):
        """创建竖版站点文本框 - 根据站点数量自动选择显示方式"""
        try:
            # 隐藏所有文本框
            self.hide_all_text_boxes()
            
            # 获取当前线路的站点信息
            stations = self.current_line_data.get("stations", [])
            if not stations:
                return
            
            # 获取动态文本框1的配置
            config = self.text_box_configs.get("dynamic_text_box_1", {})
            spacing = config.get("spacing", 40)  # 增加间距，避免站点名称重叠
            font_size = config.get("font_size", 13)
            base_x = config.get("x", 310)
            base_y = config.get("y", 64)
            
            total = len(stations)
            current_idx = self.current_station_idx
            
            # 检查 current_idx 是否为 None 或未定义
            if current_idx is None:
                current_idx = 0
            
            # 获取当前线路名称
            current_line_name = self.current_line.get()
            
            # 检查是否需要平均分显示（站点数>=30）
            # 读取平均分配置
            average_config = self.current_line_data.get('average_config', {})
            current_type = self.current_line_data.get("current_station_type", "upper")
            
            # 获取当前方向的分块配置
            direction_config = average_config.get(current_type, {})
            block1_size = direction_config.get('block1', total // 2 if total >= 30 else total)
            block2_size = direction_config.get('block2', total - block1_size if total >= 30 else 0)
            
            # 检查是否为虹桥枢纽4路或使用平均分配置的线路
            if total >= 30:
                # 使用平均分配置进行分块显示
                
                # 打印调试信息
                print(f"平均分显示 - 线路: {current_line_name}, 方向: {current_type}, 当前站点索引: {current_idx}")
                print(f"分块配置: 第一块={block1_size}, 第二块={block2_size}, 总数={total}")
                
                # 计算当前应该显示哪一块
                if current_idx < block1_size:
                    # 显示第一块
                    start_idx = 0
                    end_idx = block1_size
                else:
                    # 显示第二块
                    start_idx = block1_size
                    end_idx = total
                
                print(f"显示块: 第{start_idx+1}-{end_idx}站")
                
                # 显示当前块的站点
                for i in range(start_idx, end_idx):
                    # 确定要显示的站点索引
                    station_idx = i
                    
                    station = stations[station_idx]
                    # 创建竖版文本（每个字一行）
                    station_name = station["cn_name"].replace("丨", "").replace("|", "")
                    vertical_text = "\n".join(station_name)
                    
                    # 创建文本框
                    box_key = f"text_box_station_{station_idx+1}"
                    
                    # 如果文本框已存在，先销毁
                    if box_key in self.text_boxes:
                        try:
                            self.text_boxes[box_key].destroy()
                        except:
                            pass
                    
                    # 创建新的文本框
                    text_box = tk.Label(
                        self.lcd_frame,
                        text=vertical_text,
                        font=("方正综艺简体", font_size),
                        fg="black",
                        bg="#FFFFFF",
                        anchor=tk.N
                    )
                    
                    # 放置文本框，从base_x开始，重新计算位置
                    text_box.place(
                        x=base_x + (i - start_idx) * spacing,
                        y=base_y,
                        anchor=tk.N
                    )
                    
                    # 绑定鼠标事件
                    text_box.bind("<Button-1>", lambda e, num=station_idx+1: self.start_drag_station_box(e, num))
                    text_box.bind("<B1-Motion>", self.do_drag_station_boxes)
                    text_box.bind("<ButtonRelease-1>", self.stop_drag)
                    
                    # 提升到顶层
                    text_box.lift()
                    
                    # 保存文本框引用
                    self.text_boxes[box_key] = text_box
                
                print(f"成功创建站点文本框（虹桥枢纽4路分块显示，显示第{start_idx+1}-{end_idx}站）")
            else:
                # 其他线路使用正常显示方式（显示所有站点）
                for i, station in enumerate(stations):
                    # 创建竖版文本（每个字一行）
                    station_name = station["cn_name"].replace("丨", "").replace("|", "")
                    vertical_text = "\n".join(station_name)
                    
                    # 创建文本框
                    box_key = f"text_box_station_{i+1}"
                    
                    # 如果文本框已存在，先销毁
                    if box_key in self.text_boxes:
                        try:
                            self.text_boxes[box_key].destroy()
                        except:
                            pass
                    
                    # 创建新的文本框
                    text_box = tk.Label(
                        self.lcd_frame,
                        text=vertical_text,
                        font=("方正综艺简体", font_size),
                        fg="black",
                        bg="#FFFFFF",
                        anchor=tk.N
                    )
                    
                    # 放置文本框
                    text_box.place(
                        x=base_x + i * spacing,
                        y=base_y,
                        anchor=tk.N
                    )
                    
                    # 绑定鼠标事件
                    text_box.bind("<Button-1>", lambda e, num=i+1: self.start_drag_station_box(e, num))
                    text_box.bind("<B1-Motion>", self.do_drag_station_boxes)
                    text_box.bind("<ButtonRelease-1>", self.stop_drag)
                    
                    # 提升到顶层
                    text_box.lift()
                    
                    # 保存文本框引用
                    self.text_boxes[box_key] = text_box
                
                print(f"成功创建站点文本框（正常显示，共{total}站）")
            
            # 显示文本框7-19
            for i in range(7, 20):  # 7-19，共13个文本框
                box_key = f"text_box_{i}"
                if box_key in self.text_boxes and box_key in self.text_box_configs:
                    self.text_boxes[box_key].place(
                        x=self.text_box_configs[box_key]["x"],
                        y=self.text_box_configs[box_key]["y"],
                        anchor=tk.CENTER
                    )
                    self.text_boxes[box_key].lift()
        except Exception as e:
            print(f"创建竖版站点文本框失败：{e}")
            # 不显示错误消息，避免影响程序启动
            # messagebox.showwarning("警告", f"创建竖版站点文本框失败：{str(e)}", parent=self.root)

    def start_drag_station_box(self, event, box_num):
        """开始拖拽站点文本框"""
        if self.is_locked: return
        try:
            self.dragging = True
            self.drag_start_x = event.x
            self.drag_start_y = event.y
            self.dragging_box = f"text_box_station_{box_num}"
            # 计算所有站点文本框的当前位置
            self.station_boxes_offset = {}
            # 创建一个临时列表来存储需要删除的文本框键
            to_remove = []
            stations = self.current_line_data.get("stations", [])
            for i in range(len(stations)):
                box_key = f"text_box_station_{i+1}"
                if box_key in self.text_boxes:
                    text_box = self.text_boxes[box_key]
                    try:
                        # 尝试获取文本框位置，避免访问已销毁的文本框
                        # 先检查文本框是否存在
                        if text_box.winfo_exists():
                            # 使用winfo_rootx和winfo_rooty获取屏幕坐标，然后转换为相对坐标
                            root_x = self.lcd_frame.winfo_rootx()
                            root_y = self.lcd_frame.winfo_rooty()
                            x = text_box.winfo_rootx() - root_x
                            y = text_box.winfo_rooty() - root_y
                            self.station_boxes_offset[box_key] = (x, y)
                        else:
                            # 文本框已销毁，标记为需要删除
                            to_remove.append(box_key)
                    except Exception as e:
                        # 如果文本框已销毁，标记为需要删除
                        print(f"获取文本框位置失败：{e}")
                        to_remove.append(box_key)
                        pass
            
            # 删除已销毁的文本框
            for box_key in to_remove:
                if box_key in self.text_boxes:
                    del self.text_boxes[box_key]
        except Exception as e:
            print(f"开始拖拽站点文本框失败：{e}")
            self.dragging = False

    def do_drag_station_boxes(self, event):
        """拖拽所有站点文本框作为一个整体"""
        if self.is_locked or not self.dragging or not self.dragging_box:
            return
        
        try:
            # 计算拖拽偏移量
            dx = event.x - self.drag_start_x
            dy = event.y - self.drag_start_y
            
            # 移动所有站点文本框
            stations = self.current_line_data.get("stations", [])
            # 创建一个临时列表来存储需要删除的文本框键
            to_remove = []
            for i in range(len(stations)):
                box_key = f"text_box_station_{i+1}"
                if box_key in self.text_boxes:
                    try:
                        # 直接获取当前文本框位置，而不是使用station_boxes_offset
                        text_box = self.text_boxes[box_key]
                        # 尝试获取文本框的属性，检查是否已销毁
                        text_box.winfo_exists()
                        current_x = text_box.winfo_x()
                        current_y = text_box.winfo_y()
                        new_x = current_x + dx
                        new_y = current_y + dy
                        
                        # 限制在LCD区域内
                        new_x = max(0, min(1180, new_x))
                        new_y = max(0, min(280, new_y))
                        
                        # 尝试移动文本框，避免访问已销毁的文本框
                        self.text_boxes[box_key].place(
                            x=new_x,
                            y=new_y,
                            anchor=tk.N
                        )
                    except Exception as e:
                        # 如果文本框已销毁，标记为需要删除
                        print(f"移动文本框失败：{e}")
                        to_remove.append(box_key)
                        pass
            
            # 删除已销毁的文本框
            for box_key in to_remove:
                if box_key in self.text_boxes:
                    del self.text_boxes[box_key]
            
            # 更新动态文本框1的坐标配置
            # 获取第一个站点文本框的位置作为基准
            if stations:
                first_box_key = f"text_box_station_1"
                if first_box_key in self.text_boxes:
                    try:
                        first_box = self.text_boxes[first_box_key]
                        if first_box.winfo_exists():
                            # 更新动态文本框1的配置
                            self.text_box_configs["dynamic_text_box_1"]["x"] = first_box.winfo_x()
                            self.text_box_configs["dynamic_text_box_1"]["y"] = first_box.winfo_y()
                            # 更新UI显示
                            self.dyn_x_var.set(str(first_box.winfo_x()))
                            self.dyn_y_var.set(str(first_box.winfo_y()))
                    except Exception as e:
                        print(f"更新动态文本框坐标值失败：{e}")
                    
        except Exception as e:
            print(f"拖拽站点文本框失败：{e}")

    def adjust_station_boxes_position(self, dx, dy):
        """微调站点文本框位置"""
        if self.is_locked: return
        
        try:
            # 移动所有站点文本框
            stations = self.current_line_data.get("stations", [])
            for i in range(len(stations)):
                box_key = f"text_box_station_{i+1}"
                if box_key in self.text_boxes:
                    text_box = self.text_boxes[box_key]
                    current_x = text_box.winfo_x()
                    current_y = text_box.winfo_y()
                    
                    new_x = max(0, min(1180, current_x + dx))
                    new_y = max(0, min(280, current_y + dy))
                    
                    text_box.place(
                        x=new_x,
                        y=new_y,
                        anchor=tk.N
                    )
        except Exception as e:
            print(f"微调站点文本框位置失败：{e}")

    def create_circle_station_boxes(self):
        """创建圆形站点文本框 - 使用动态文本框1的配置"""
        try:
            # 隐藏所有文本框
            self.hide_all_text_boxes()
            
            # 获取当前线路的站点信息
            stations = self.current_line_data.get("stations", [])
            
            # 获取动态文本框1的配置
            config = self.text_box_configs.get("dynamic_text_box_1", {})
            spacing = config.get("spacing", 25)
            font_size = config.get("font_size", 13)
            base_x = config.get("x", 310)
            base_y = config.get("y", 64)
            
            # 动态创建圆形文本框
            for i, station in enumerate(stations):
                # 创建文本框
                box_key = f"text_box_circle_{i+1}"
                
                # 如果文本框已存在，先销毁
                if box_key in self.text_boxes:
                    try:
                        self.text_boxes[box_key].destroy()
                    except:
                        pass
                
                # 创建新的文本框（使用标签模拟圆形）
                text_box = tk.Label(
                    self.lcd_frame,
                    text="圆",
                    font=("方正综艺简体", font_size),
                    fg="black",
                    bg="#FFFFFF",
                    anchor=tk.CENTER,
                    width=10,
                    height=5
                )
                
                # 放置文本框
                text_box.place(
                    x=base_x + i * spacing,
                    y=base_y,
                    anchor=tk.CENTER
                )
                
                # 绑定鼠标事件
                text_box.bind("<Button-1>", lambda e, num=i+1: self.start_drag_circle_box(e, num))
                text_box.bind("<B1-Motion>", self.do_drag_circle_boxes)
                text_box.bind("<ButtonRelease-1>", self.stop_drag)
                
                # 提升到顶层
                text_box.lift()
                
                # 保存文本框引用
                self.text_boxes[box_key] = text_box
            
            print(f"成功创建 {len(stations)} 个圆形站点文本框")
        except Exception as e:
            print(f"创建圆形站点文本框失败：{e}")
            messagebox.showwarning("警告", f"创建圆形站点文本框失败：{str(e)}", parent=self.root)

    def start_drag(self, event, box_num):
        """开始拖拽 + 自动选中工具栏文本框"""
        if self.is_locked:
            return
        try:
            self.dragging = True
            self.drag_start_x = event.x
            self.drag_start_y = event.y
            self.dragging_box = box_num

            # ===================== 新增：自动同步选中工具栏 =====================
            self.active_text_box = box_num
            # 构造显示文本
            box_names = {
                1: "(线路名称)", 2: "(下一站)", 3: "(公司信息)", 4: "(英文站名)",
                5: "(线路终点)", 6: "(初始化专用)", 7: "(线路名称)", 8: "(公司信息)",
                9: "(服务热线)", 10: "(上行方向)", 11: "(下行方向)", 12: "(上行首班车)",
                13: "(上行末班车)", 14: "(下行首班车)", 15: "(下行末班车)",
                33: "(1.1出-下一站)", 34: "(1.2英-Next stop is)", 35: "(1.3进-到了)"
            }
            name = box_names.get(box_num, "")
            display_text = f"文本框 {box_num} {name}"
            # 更新工具栏选择框
            self.active_box_var.set(display_text)
            # 同步工具栏参数
            self.on_box_select(None)
            # ==================================================================

        except Exception as e:
            print(f"开始拖拽失败：{e}")
            self.dragging = False

    def do_drag(self, event):
        """拖拽文本框（优化版本，减少卡顿和重影）"""
        if self.is_locked or not self.dragging or self.dragging_box is None: 
            return
        
        try:
            box_num = self.dragging_box
            box_key = f"text_box_{box_num}"
            
            if box_key not in self.text_boxes:
                return
                
            text_box = self.text_boxes[box_key]
            config = self.text_box_configs[box_key]
            
            # 计算偏移量
            dx = event.x - self.drag_start_x
            dy = event.y - self.drag_start_y
            
            # 只有当移动距离超过阈值时才更新（减少频繁更新导致的卡顿）
            if abs(dx) < 2 and abs(dy) < 2:
                return
            
            # 获取当前位置
            current_x = config.get("x", 0)
            current_y = config.get("y", 0)
            
            new_x = current_x + dx
            new_y = current_y + dy
            
            # 限制在LCD区域内
            new_x = max(0, min(1180, new_x))
            new_y = max(0, min(280, new_y))
            
            # 更新位置
            text_box.place(x=new_x, y=new_y, anchor=tk.CENTER)
            
            # 更新配置
            config["x"] = new_x
            config["y"] = new_y
            
            # 更新起始位置（避免累积误差）
            self.drag_start_x = event.x
            self.drag_start_y = event.y
            
            # 只在拖拽结束时更新坐标显示
            # if box_num == self.active_text_box:
            #     self.x_var.set(str(new_x))
            #     self.y_var.set(str(new_y))
        except Exception as e:
            print(f"拖拽文本框失败：{e}")

    def do_drag_circle_boxes(self, event):
        """拖拽所有圆形文本框作为一个整体"""
        if self.is_locked or not self.dragging or not self.dragging_box:
            return
        
        try:
            # 计算拖拽偏移量
            dx = event.x - self.drag_start_x
            dy = event.y - self.drag_start_y
            
            # 移动所有圆形文本框
            stations = self.current_line_data.get("stations", [])
            for i in range(len(stations)):
                box_key = f"text_box_circle_{i+1}"
                if box_key in self.text_boxes and box_key in self.circle_boxes_offset:
                    old_x, old_y = self.circle_boxes_offset[box_key]
                    new_x = old_x + dx
                    new_y = old_y + dy
                    
                    # 限制在LCD区域内
                    new_x = max(0, min(1180, new_x))
                    new_y = max(0, min(280, new_y))
                    
                    self.text_boxes[box_key].place(
                        x=new_x,
                        y=new_y,
                        anchor=tk.CENTER
                    )
                    
        except Exception as e:
            print(f"拖拽圆形文本框失败：{e}")

    def update_text_box_spacing(self):
        """调整文本框左右间隔 - 使用动态文本框1的配置"""
        if self.is_locked: return
        try:
            # 获取动态文本框1的配置
            config = self.text_box_configs.get("dynamic_text_box_1", {})
            spacing = config.get("spacing", 25)
            font_size = config.get("font_size", 13)
            base_x = config.get("x", 310)
            base_y = config.get("y", 64)
            
            # 隐藏所有文本框
            self.hide_all_text_boxes()
            
            # 获取当前线路的站点信息
            stations = self.current_line_data.get("stations", [])
            
            # 先删除所有已存在的站点文本框
            to_remove = []
            for key in list(self.text_boxes.keys()):
                if key.startswith("text_box_station_"):
                    to_remove.append(key)
            for key in to_remove:
                if key in self.text_boxes:
                    try:
                        self.text_boxes[key].destroy()
                    except:
                        pass
                    del self.text_boxes[key]
            
            # 动态创建文本框
            for i, station in enumerate(stations):
                # 创建竖版文本（每个字一行）
                vertical_text = "\n".join(station["cn_name"])
                
                # 创建文本框
                box_key = f"text_box_station_{i+1}"
                
                # 创建新的文本框
                text_box = tk.Label(
                    self.lcd_frame,
                    text=vertical_text,
                    font=("方正综艺简体", font_size),
                    fg="black",
                    bg="#FFFFFF",
                    anchor=tk.N
                )
                
                # 放置文本框
                text_box.place(
                    x=base_x + i * spacing,
                    y=base_y,
                    anchor=tk.N
                )
                
                # 绑定鼠标事件
                text_box.bind("<Button-1>", lambda e, num=i+1: self.start_drag_station_box(e, num))
                text_box.bind("<B1-Motion>", self.do_drag_station_boxes)
                text_box.bind("<ButtonRelease-1>", self.stop_drag)
                
                # 提升到顶层
                text_box.lift()
                
                # 保存文本框引用
                self.text_boxes[box_key] = text_box
            
            # 显示文本框7-19
            for i in range(7, 20):  # 7-19，共13个文本框
                box_key = f"text_box_{i}"
                if box_key in self.text_boxes:
                    self.text_boxes[box_key].place(
                        x=self.text_box_configs[box_key]["x"],
                        y=self.text_box_configs[box_key]["y"],
                        anchor=tk.CENTER
                    )
                    self.text_boxes[box_key].lift()
            
            print(f"成功调整文本框间隔为 {spacing} 像素")
        except Exception as e:
            print(f"调整文本框间隔失败：{e}")
            messagebox.showwarning("警告", f"调整文本框间隔失败：{str(e)}")

    def update_temperature(self):
        """更新温度显示 - 使用真实天气API获取上海温度"""
        try:
            # 使用Open-Meteo免费API获取上海实时天气（无需API密钥）
            # 上海坐标：纬度31.2304，经度121.4737
            url = "https://api.open-meteo.com/v1/forecast?latitude=31.2304&longitude=121.4737&current=temperature_2m&timezone=Asia%2FShanghai"
            
            try:
                # 发送请求获取天气数据
                with urllib.request.urlopen(url, timeout=10) as response:
                    data = json.loads(response.read().decode('utf-8'))
                    
                    # 提取当前温度
                    if 'current' in data and 'temperature_2m' in data['current']:
                        self.current_temp = int(round(data['current']['temperature_2m']))
                        print(f"获取到上海实时温度：{self.current_temp}℃")
                    else:
                        print("天气API返回数据格式异常，使用上次温度")
                        
            except urllib.error.URLError as e:
                print(f"获取天气数据失败（网络错误）：{e}")
            except json.JSONDecodeError as e:
                print(f"解析天气数据失败：{e}")
            except Exception as e:
                print(f"获取天气数据时发生错误：{e}")
            
            # 更新温度文本框（如果在出站/进站界面）
            if self.temp_text_box and self.temp_text_box.winfo_exists():
                temp_text = f"{self.current_temp}℃"
                # 获取内部Label并更新文本
                for child in self.temp_text_box.winfo_children():
                    if isinstance(child, tk.Label):
                        child.config(text=temp_text)
            
            # 定时下一次更新（10分钟）
            self.root.after(self.temp_update_interval, self.update_temperature)
            
        except Exception as e:
            print(f"更新温度失败：{e}")
            # 即使失败也继续定时更新
            self.root.after(self.temp_update_interval, self.update_temperature)

    def open_plugin_adjust_window(self):
        """打开插件调整区窗口"""
        try:
            # 创建插件调整窗口
            self.plugin_window = tk.Toplevel(self.root)
            self.plugin_window.title("插件调整区")
            self.plugin_window.geometry("400x500")
            self.plugin_window.resizable(False, False)
            
            # 主框架
            main_frame = tk.Frame(self.plugin_window, bg="#f5f5f5")
            main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # 标题
            tk.Label(main_frame, text="插件调整区", font=("方正综艺简体", 16, "bold"), bg="#f5f5f5", fg="#2E7D32").pack(pady=10)
            
            # 插件选择下拉框
            tk.Label(main_frame, text="选择插件：", font=("宋体", 11), bg="#f5f5f5").pack(anchor=tk.W, pady=(10, 5))
            self.plugin_var = tk.StringVar(value="温度文本框")
            plugin_combo = ttk.Combobox(main_frame, textvariable=self.plugin_var, values=["温度文本框"], state="readonly", width=20)
            plugin_combo.pack(anchor=tk.W, pady=5)
            plugin_combo.bind("<<ComboboxSelected>>", self.on_plugin_select)
            
            # 调整区域框架
            adjust_frame = tk.LabelFrame(main_frame, text="温度文本框调整", font=("宋体", 10), bg="#f5f5f5", padx=10, pady=10)
            adjust_frame.pack(fill=tk.X, pady=10)
            
            # X坐标
            tk.Label(adjust_frame, text="X坐标：", bg="#f5f5f5", font=("宋体", 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
            self.temp_x_var = tk.StringVar(value=str(self.temp_config["x"]))
            tk.Entry(adjust_frame, textvariable=self.temp_x_var, width=12, font=("宋体", 10)).grid(row=0, column=1, pady=5, padx=5)
            
            # Y坐标
            tk.Label(adjust_frame, text="Y坐标：", bg="#f5f5f5", font=("宋体", 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
            self.temp_y_var = tk.StringVar(value=str(self.temp_config["y"]))
            tk.Entry(adjust_frame, textvariable=self.temp_y_var, width=12, font=("宋体", 10)).grid(row=1, column=1, pady=5, padx=5)
            
            # 字体大小
            tk.Label(adjust_frame, text="字体大小：", bg="#f5f5f5", font=("宋体", 10)).grid(row=2, column=0, sticky=tk.W, pady=5)
            self.temp_font_size_var = tk.StringVar(value=str(self.temp_config["font_size"]))
            tk.Entry(adjust_frame, textvariable=self.temp_font_size_var, width=12, font=("宋体", 10)).grid(row=2, column=1, pady=5, padx=5)
            
            # 字体颜色
            tk.Label(adjust_frame, text="字体颜色：", bg="#f5f5f5", font=("宋体", 10)).grid(row=3, column=0, sticky=tk.W, pady=5)
            self.temp_font_color_var = tk.StringVar(value=self.temp_config["font_color"])
            tk.Entry(adjust_frame, textvariable=self.temp_font_color_var, width=12, font=("宋体", 10)).grid(row=3, column=1, pady=5, padx=5)
            tk.Button(adjust_frame, text="调色盘", command=self.choose_temp_font_color, bg="white", font=("宋体", 9)).grid(row=3, column=2, padx=5)
            
            # 背景颜色
            tk.Label(adjust_frame, text="背景颜色：", bg="#f5f5f5", font=("宋体", 10)).grid(row=4, column=0, sticky=tk.W, pady=5)
            self.temp_bg_color_var = tk.StringVar(value=self.temp_config["bg_color"])
            tk.Entry(adjust_frame, textvariable=self.temp_bg_color_var, width=12, font=("宋体", 10)).grid(row=4, column=1, pady=5, padx=5)
            tk.Button(adjust_frame, text="调色盘", command=self.choose_temp_bg_color, bg="white", font=("宋体", 9)).grid(row=4, column=2, padx=5)
            
            # 边框颜色
            tk.Label(adjust_frame, text="边框颜色：", bg="#f5f5f5", font=("宋体", 10)).grid(row=5, column=0, sticky=tk.W, pady=5)
            self.temp_border_color_var = tk.StringVar(value=self.temp_config["border_color"])
            tk.Entry(adjust_frame, textvariable=self.temp_border_color_var, width=12, font=("宋体", 10)).grid(row=5, column=1, pady=5, padx=5)
            tk.Button(adjust_frame, text="调色盘", command=self.choose_temp_border_color, bg="white", font=("宋体", 9)).grid(row=5, column=2, padx=5)
            
            # 按钮区域
            btn_frame = tk.Frame(main_frame, bg="#f5f5f5")
            btn_frame.pack(pady=20)
            
            # 应用按钮
            tk.Button(btn_frame, text="应用", command=self.apply_temp_config, bg="#4CAF50", fg="white", font=("宋体", 11), width=10).pack(side=tk.LEFT, padx=5)
            
            # 保存按钮
            tk.Button(btn_frame, text="保存配置", command=self.save_temp_config, bg="#2196F3", fg="white", font=("宋体", 11), width=10).pack(side=tk.LEFT, padx=5)
            
            # 关闭按钮
            tk.Button(btn_frame, text="关闭", command=self.plugin_window.destroy, bg="#f44336", fg="white", font=("宋体", 11), width=10).pack(side=tk.LEFT, padx=5)
            
        except Exception as e:
            print(f"打开插件调整窗口失败：{e}")
            messagebox.showerror("错误", f"打开插件调整窗口失败：{str(e)}")

    def on_plugin_select(self, event):
        """插件选择事件"""
        pass  # 目前只有温度文本框一个插件

    def choose_temp_font_color(self):
        """选择温度文本框字体颜色"""
        color = colorchooser.askcolor(title="选择字体颜色", initialcolor=self.temp_font_color_var.get())
        if color[1]:
            self.temp_font_color_var.set(color[1])

    def choose_temp_bg_color(self):
        """选择温度文本框背景颜色"""
        color = colorchooser.askcolor(title="选择背景颜色", initialcolor=self.temp_bg_color_var.get())
        if color[1]:
            self.temp_bg_color_var.set(color[1])

    def choose_temp_border_color(self):
        """选择温度文本框边框颜色"""
        color = colorchooser.askcolor(title="选择边框颜色", initialcolor=self.temp_border_color_var.get())
        if color[1]:
            self.temp_border_color_var.set(color[1])

    def apply_temp_config(self):
        """应用温度文本框配置"""
        try:
            # 更新配置
            self.temp_config["x"] = int(self.temp_x_var.get())
            self.temp_config["y"] = int(self.temp_y_var.get())
            self.temp_config["font_size"] = int(self.temp_font_size_var.get())
            self.temp_config["font_color"] = self.temp_font_color_var.get()
            self.temp_config["bg_color"] = self.temp_bg_color_var.get()
            self.temp_config["border_color"] = self.temp_border_color_var.get()
            
            # 重新创建温度文本框以应用新配置
            self.create_temp_text_box()
            
            messagebox.showinfo("提示", "温度文本框配置已应用！")
        except ValueError:
            messagebox.showwarning("警告", "坐标和字体大小必须为数字！")
        except Exception as e:
            print(f"应用温度配置失败：{e}")
            messagebox.showerror("错误", f"应用配置失败：{str(e)}")

    def save_temp_config(self):
        """保存温度文本框配置到线路配置"""
        try:
            # 先应用配置
            self.apply_temp_config()
            
            # 获取当前线路名称
            line_name = self.current_line.get()
            if not line_name or line_name == "请选择模板":
                messagebox.showwarning("警告", "请先选择一条线路！")
                return
            
            # 保存到线路配置
            line_config_file = os.path.join(LINE_CONFIG_DIR, f"{line_name}.json")
            line_config = {}
            
            # 读取现有配置（如果存在）
            if os.path.exists(line_config_file):
                try:
                    with open(line_config_file, "r", encoding="utf-8") as f:
                        line_config = json.load(f)
                except:
                    pass
            
            # 添加温度文本框配置
            line_config["temp_config"] = self.temp_config.copy()
            
            # 保存到文件
            with open(line_config_file, "w", encoding="utf-8") as f:
                json.dump(line_config, f, ensure_ascii=False, indent=4)
            
            messagebox.showinfo("成功", f"温度文本框配置已保存到线路 [{line_name}]！")
            print(f"温度配置已保存到：{line_config_file}")
            
        except Exception as e:
            print(f"保存温度配置失败：{e}")
            messagebox.showerror("错误", f"保存配置失败：{str(e)}")

# ========== 程序入口 ==========
if __name__ == "__main__":
    # 自动创建必要文件夹
    for dir_path in [BG_DIR, AUDIO_DIR, LINE_DB_DIR]:
        if not os.path.exists(dir_path):
            try:
                os.makedirs(dir_path)
                print(f"创建文件夹：{dir_path}")
            except Exception as e:
                print(f"创建文件夹失败 {dir_path}：{e}")
    
    # 启动主程序
    root = tk.Tk()
    app = LCDAnnouncementSystem(root)
    root.mainloop()
