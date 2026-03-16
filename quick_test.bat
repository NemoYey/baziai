@echo off
setlocal enabledelayedexpansion

echo ========================================
echo 🚀 息壤服务快速测试脚本
echo ========================================
echo.

:: 检查后端服务状态
echo 🔍 检查后端服务状态...
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://127.0.0.1:8001/health' -TimeoutSec 5; if ($response.StatusCode -eq 200) { Write-Host '✅ 后端服务运行正常' } } catch { Write-Host '❌ 后端服务未运行，请先启动 backend_python/main.py' }"

echo.
echo 🔧 测试核心功能...

:: 测试八字计算
echo 1. 测试八字计算...
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://127.0.0.1:8001/calculate?year=1995&month=10&day=24&hour=10&minute=30' -TimeoutSec 10; if ($response.StatusCode -eq 200) { Write-Host '✅ 八字计算正常' } } catch { Write-Host '❌ 八字计算异常' }"

:: 测试趋势预测
echo 2. 测试趋势预测...
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://127.0.0.1:8001/predict?range_type=week&day_master=癸水&useful_god=木火&y=1995&m=10&d=24&h=10' -TimeoutSec 65; if ($response.StatusCode -eq 200) { Write-Host '✅ 趋势预测正常 (60秒超时)' } } catch { Write-Host '❌ 趋势预测异常' }"

:: 测试AI分析
echo 3. 测试AI分析...
powershell -Command "& { $body = @{ bazi_result = @{ day_master = '癸水'; strength = '身弱'; useful_god = @('木', '火'); wuxing = @{ counts = @{金=2; 木=1; 水=3; 火=1; 土=1}; missing = @('木') }; solar_date = '1995-10-24' } } | ConvertTo-Json -Depth 10; try { $response = Invoke-WebRequest -Uri 'http://127.0.0.1:8001/analyze' -Method POST -Body $body -ContentType 'application/json' -TimeoutSec 65; if ($response.StatusCode -eq 200) { Write-Host '✅ AI分析正常 (60秒超时)' } } catch { Write-Host '❌ AI分析异常' } }"

echo.
echo 📱 前端Flutter测试准备:
echo    - 确保已在 frontend_flutter 目录下运行: flutter run
echo    - 应用将连接到 http://localhost:8001
echo.

echo ========================================
echo 🎉 快速测试完成
echo ========================================
pause