# BreathEarth Development Guide

This document tracks the development steps, environment setup, and deployment instructions for the BreathEarth project.

## 1. Project Initialization
- **Date**: 2026-02-25
- **Structure**:
  - `backend_python/`: Core Logic Service (FastAPI + Lunar-Python + LLM)
  - `backend_nestjs/`: API Gateway & User Service (NestJS)
  - `frontend_flutter/`: Mobile Application (Flutter + Rive)

## 2. Python Microservice Setup (✅ Completed)
- **Python Version**: 3.12 (Located at `D:\Python\Python312`)
- **Virtual Environment**: `.venv` inside `backend_python`
- **Dependencies**:
  - `fastapi`: Web Framework
  - `uvicorn`: ASGI Server
  - `lunar-python`: Bazi/Lunar Calendar Library
  - `siliconflow-client`: AI Service Integration

### Setup Verification
The service has been successfully initialized and verified.
- **Endpoint**: `http://127.0.0.1:8000/`
- **Response**: Returns JSON with current time and Bazi (Four Pillars).

### How to Run
#### 方法一：使用启动脚本（推荐）
```powershell
cd backend_python
start_service.bat
```

#### 方法二：手动运行
1.  Navigate to project root:
    ```powershell
    cd D:\ZZZItem\itemZZSHYT\ZZfirebase
    ```
2.  Activate Virtual Environment (Optional if using full path):
    ```powershell
    backend_python\.venv\Scripts\activate
    ```
3.  Run Service (Port 8001):
    ```powershell
    python backend_python\main.py
    ```
    *Note: The service runs on port 8001 to avoid conflicts.*

### Environment Configuration
Create `.env` file in `backend_python/` directory:
```bash
# SiliconFlow API Configuration (Optional)
SILICONFLOW_API_KEY=your_siliconflow_api_key_here
SILICONFLOW_BASE_URL=https://api.siliconflow.cn/v1

# Service Configuration
PYTHON_HOST=0.0.0.0
PYTHON_PORT=8001
LOG_LEVEL=INFO
DEBUG=false
```

## 3. AI Service Integration (✅ Completed)

### Dual Mode Support
The service automatically switches between two modes:
- **SiliconFlow Mode**: When API key is configured and service is available
- **Local Mock Mode**: Fallback when no API key or service unavailable

### Testing AI Integration
Run comprehensive tests:
```powershell
cd backend_python
python test_api.py
```

This will test:
- ✅ Health check endpoints
- ✅ Bazi calculation
- ✅ SiliconFlow integration (if configured)
- ✅ Trend prediction
- ✅ Free-form Q&A

### API Documentation
Available endpoints:
- `GET /health` - Service health status
- `GET /calculate` - Bazi calculation
- `POST /analyze` - AI-powered bazi analysis
- `GET /predict` - Energy trend prediction
- `POST /ask_anything` - Free-form consultation

## 4. NestJS Backend Setup (✅ Completed)
- **Node.js Version**: v20.15.0
- **Framework**: NestJS v11
- **Database**: SQLite (`bazi.db`)
- **Package Manager**: npm

### Setup Steps
1.  Initialized project using `@nestjs/cli`.
2.  Fixed dependency issues (`rxjs` compatibility).
3.  Verified server startup.
4.  Implemented `/bazi` endpoint that proxies to Python service (Port 8001).
5.  Integrated SQLite for data persistence.

### How to Run
1.  Navigate to directory:
    ```powershell
    cd backend_nestjs
    ```
2.  Start Development Server:
    ```powershell
    npm run start:dev
    ```
3.  **Verification**: Open `http://localhost:3000/bazi/calculate` in browser.

## 5. Flutter Frontend Setup (✅ Completed)
- **Project Name**: `frontend_flutter`
- **Status**: Ready for Development
- **Key Features**: 
  - Bazi Calculation Form
  - Five Elements Visualization (Rive Integration)
  - AI Healing Report Display

### Setup Steps (Completed)
1.  **Created Project Files**:
    - `pubspec.yaml`: Dependencies (`http`, `rive`).
    - `lib/main.dart`: Entry point.
    - `lib/bazi_model.dart`: Data model for Bazi response.
    - `lib/bazi_service.dart`: Service to fetch data from NestJS.
    - `lib/bazi_screen.dart`: UI to display Bazi data.
    - `lib/widgets/elemental_background.dart`: Rive animation wrapper.

### How to Run
1.  Navigate to directory:
    ```powershell
    cd frontend_flutter
    ```
2.  Get Dependencies:
    ```powershell
    flutter pub get
    ```
3.  Run App:
    ```powershell
    flutter run
    ```
    *Note: Ensure a simulator is running or a device is connected.*

## 6. Deployment Options

### Docker Deployment
Build and run with Docker:
```bash
# Build image
docker build -t breath-earth-python ./backend_python

# Run container
docker run -p 8001:8001 \
  -v $(pwd)/backend_python/.env:/app/.env \
  breath-earth-python
```

### Production Considerations
- Configure proper logging levels
- Set up monitoring and alerting
- Implement rate limiting
- Use reverse proxy (nginx) for production
- Configure SSL certificates

## 7. Troubleshooting

### Common Issues
1. **Port Conflicts**: Service runs on port 8001 by default
2. **Dependency Issues**: Run `pip install -r requirements.txt`
3. **Environment Variables**: Check `.env` file configuration
4. **AI Service Errors**: Service automatically falls back to local mode

### Logging
Check logs for detailed error information:
```bash
# View recent logs
tail -f /var/log/breath-earth.log

# Or in Windows PowerShell
Get-Content -Path "app.log" -Wait
```

### Performance Monitoring
- Monitor API response times
- Track service uptime
- Watch memory usage
- Check error rates

---
*Last Updated: 2026-02-27*