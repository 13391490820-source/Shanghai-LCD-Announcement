@echo off
chcp 65001 >nul
echo ==========================================
echo    LCD报站系统 - 自动打包脚本
echo ==========================================
echo.

:: 设置版本号
set VERSION=2.5.0.0405
set APP_NAME=LCD报站系统

echo [1/5] 清理旧文件...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "*.spec" del /q "*.spec"
echo 清理完成。
echo.

echo [2/5] 安装/检查依赖...
pip install pyinstaller pillow pygame -q
echo 依赖检查完成。
echo.

echo [3/5] 使用 PyInstaller 打包 EXE...
pyinstaller --onefile --windowed ^
    --name "%APP_NAME%" ^
    --add-data "updater.py;." ^
    --add-data "version.json;." ^
    --add-data "update_config.json;." ^
    --hidden-import=pygame ^
    --hidden-import=PIL ^
    --icon=NONE ^
    lcd_announcement.py

if errorlevel 1 (
    echo 打包失败！请检查错误信息。
    pause
    exit /b 1
)
echo EXE 打包完成。
echo.

echo [4/5] 复制数据文件到 dist 目录...
if not exist "dist\lcd_backgrounds" mkdir "dist\lcd_backgrounds"
if not exist "dist\line_database" mkdir "dist\line_database"
if not exist "dist\line_configs" mkdir "dist\line_configs"
if not exist "dist\audio" mkdir "dist\audio"
if not exist "dist\templates" mkdir "dist\templates"

xcopy "lcd_backgrounds\*.*" "dist\lcd_backgrounds\" /s /e /y /q 2>nul
xcopy "line_database\*.*" "dist\line_database\" /s /e /y /q 2>nul
xcopy "line_configs\*.*" "dist\line_configs\" /s /e /y /q 2>nul
xcopy "audio\*.*" "dist\audio\" /s /e /y /q 2>nul
xcopy "templates\*.*" "dist\templates\" /s /e /y /q 2>nul

copy "updater.py" "dist\" /y >nul
copy "version.json" "dist\" /y >nul
copy "update_config.json" "dist\" /y >nul

echo 数据文件复制完成。
echo.

echo [5/5] 创建 NSIS 安装包...
:: 检查 NSIS 是否安装（支持多个路径）
set NSIS_PATH="C:\Program Files (x86)\NSIS\makensis.exe"
if not exist %NSIS_PATH% (
    set NSIS_PATH="C:\Program Files\NSIS\makensis.exe"
)
if not exist %NSIS_PATH% (
    set NSIS_PATH="D:\NSIS\makensis.exe"
)

if exist %NSIS_PATH% (
    echo 正在编译 NSIS 安装脚本...
    %NSIS_PATH% /V3 "installer.nsi"
    if errorlevel 1 (
        echo NSIS 编译失败！
        pause
        exit /b 1
    )
    echo.
    echo ==========================================
    echo    打包完成！
    echo ==========================================
    echo.
    echo 输出文件：
    echo   - dist\%APP_NAME%.exe （单文件版）
    echo   - %APP_NAME%_v%VERSION%_Setup.exe （安装包）
    echo.
) else (
    echo 警告：未找到 NSIS，跳过安装包创建。
    echo 请安装 NSIS 后手动编译 installer.nsi
    echo.
    echo ==========================================
    echo    部分打包完成！
    echo ==========================================
    echo.
    echo 输出文件：
    echo   - dist\%APP_NAME%.exe （单文件版）
    echo.
)

echo 按任意键退出...
pause >nul
