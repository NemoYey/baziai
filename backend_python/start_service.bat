@echo off
setlocal enabledelayedexpansion

echo ========================================
echo 🚀 息壤Python服务启动脚本
echo ========================================
echo.

:: 检查Python环境
echo 🔍 检查Python环境...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未找到Python环境，请先安装Python 3.8+
    pause
    exit /b 1
)

:: 显示Python版本
for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo ✅ %PYTHON_VERSION%

:: 检查虚拟环境
echo 🔍 检查虚拟环境...
if exist ".venv\Scripts\activate.bat" (
    echo ✅ 发现虚拟环境，正在激活...
    call .venv\Scripts\activate.bat
) else (
    echo ⚠️  未发现虚拟环境，使用系统Python环境
)

:: 检查依赖
echo 🔍 检查依赖包...
pip show fastapi >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  依赖包未安装，正在安装...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo ❌ 依赖安装失败
        pause
        exit /b 1
    )
    echo ✅ 依赖安装完成
) else (
    echo ✅ 依赖包已安装
)

:: 检查环境配置文件
echo 🔍 检查环境配置...
if not exist ".env" (
    if exist ".env.example" (
        echo ⚠️  未找到.env文件，正在创建...
        copy .env.example .env >nul
        echo ✅ 已创建.env文件，请根据需要修改配置
    ) else (
        echo ⚠️  未找到环境配置模板
    )
) else (
    echo ✅ 环境配置文件已存在
)

:: 检查API密钥配置
echo 🔍 检查AI服务配置...
findstr /C:"SILICONFLOW_API_KEY=" .env >nul 2>&1
if %errorlevel% equ 0 (
    for /f "tokens=2 delims==" %%a in ('findstr /C:"SILICONFLOW_API_KEY=" .env') do (
        if "%%a"=="your_siliconflow_api_key_here" (
            echo ⚠️  检测到默认API密钥配置，将运行本地模式
            echo 💡 如需AI增强功能，请在.env文件中配置真实API密钥
        ) else if "%%a"=="" (
            echo ⚠️  API密钥为空，将运行本地模式
        ) else (
            echo ✅ 检测到硅基流动API密钥配置
        )
    )
) else (
    echo ⚠️  未配置硅基流动API密钥，将运行本地模式
)

echo.
echo ========================================
echo 🚀 启动息壤Python服务
echo ========================================
echo 服务地址: http://127.0.0.1:8001
echo 健康检查: http://127.0.0.1:8001/health
echo 按 Ctrl+C 停止服务
echo.

:: 启动服务
python main.py

echo.
echo 服务已停止
pause