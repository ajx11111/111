@echo off
echo ======================================
echo 直升机模型AI客服助手 - 启动
echo ======================================
echo.

REM Set your Anthropic API key here
REM set ANTHROPIC_API_KEY=sk-ant-xxx

echo [1/2] 初始化数据库并导入演示数据...
cd /d "%~dp0backend"
python seed.py

echo.
echo [2/2] 启动后端服务 (端口 8000)...
start "AI客服后端" cmd /c "python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload"

echo.
echo ======================================
echo 后端已启动: http://localhost:8000
echo API文档: http://localhost:8000/docs
echo.
echo 启动前端开发服务器 (新终端):
echo   cd frontend ^&^& npm run dev
echo.
echo 或者直接访问 http://localhost:8000 (生产模式)
echo ======================================
pause
