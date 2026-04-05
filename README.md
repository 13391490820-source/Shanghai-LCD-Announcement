# LCD报站系统

上海公交LCD模拟报站系统，支持线路配置、自动报站、背景图片显示等功能。

## 功能特性

- 🚌 **线路管理**：支持多线路配置，上行/下行站点管理
- 🖼️ **背景显示**：支持自定义背景图片，多种模板切换
- 🔊 **语音报站**：支持进站、出站语音播报
- 🔄 **自动更新**：内置自动更新功能，一键升级
- 📝 **文本配置**：20个文本框位置、字体、颜色可自定义

## 系统要求

- Windows 7/8/10/11
- Python 3.8+（运行源码）
- 无需Python（使用打包版本）

## 安装方法

### 方法一：使用安装包（推荐）

1. 下载最新版本的安装包 `LCD报站系统_vX.X.X_Setup.exe`
2. 运行安装程序，按提示完成安装
3. 从开始菜单或桌面快捷方式启动程序

### 方法二：运行源码

```bash
# 克隆仓库
git clone https://github.com/13391490820/Shanghai-LCD-Announcement.git
cd Shanghai-LCD-Announcement

# 安装依赖
pip install -r requirements.txt

# 运行程序
python lcd_announcement.py
```

## 文件结构

```
LCD报站系统/
├── lcd_announcement.py    # 主程序
├── updater.py             # 自动更新模块
├── version.json           # 版本信息
├── update_config.json     # 更新配置
├── lcd_backgrounds/       # 背景图片目录
├── line_database/         # 线路数据库
├── line_configs/          # 线路配置
├── audio/                 # 音频文件
└── templates/             # 模板配置
```

## 更新日志

### v2.5.0.0405
- 初始版本发布
- 支持LCD模拟报站
- 支持线路配置
- 支持自动更新

## 自动更新说明

程序内置自动更新功能：

1. **自动检查**：启动时自动检查更新（可配置）
2. **手动检查**：菜单栏 → 帮助 → 检查更新
3. **更新流程**：下载安装包 → 运行安装程序 → 自动重启

更新配置文件 `update_config.json`：
```json
{
  "enabled": true,           // 是否启用自动更新
  "auto_check": true,        // 启动时自动检查
  "check_interval_days": 1   // 检查间隔天数
}
```

## 打包说明

### 使用 PyInstaller 打包

```bash
# 安装 PyInstaller
pip install pyinstaller

# 打包为单文件
pyinstaller --onefile --windowed --name "LCD报站系统" lcd_announcement.py
```

### 使用 NSIS 创建安装包

1. 安装 [NSIS](https://nsis.sourceforge.io/)
2. 编译 `installer.nsi` 脚本
3. 生成 `LCD报站系统_vX.X.X_Setup.exe`

## 发布新版本

1. 更新 `version.json` 中的版本号和更新日志
2. 更新 `updater.py` 中的 `CURRENT_VERSION`
3. 打包程序并创建安装包
4. 在 GitHub 创建 Release，上传安装包
5. 更新 `version.json` 中的 `download_url`

## 许可证

MIT License

## 联系方式

- GitHub: [13391490820](https://github.com/13391490820)
- 项目地址: https://github.com/13391490820/Shanghai-LCD-Announcement
