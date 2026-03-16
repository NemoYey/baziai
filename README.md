项目的运行分为三个部分： Python 核心服务 、 NestJS 网关 和 Flutter 客户端 。

为了确保各服务通信正常，请 按顺序 开启三个终端窗口分别运行：

### 1. 启动 Python 核心服务 (Port: 8001)
负责八字排盘、五行分析及 AI 疗愈逻辑。

```
# 终端 1
cd backend_python
# 激活虚拟环境
.venv\Scripts\activate
# 启动服务 (注意端口已改为 8001)
python main.py
```

提示 : 如果需要真实的 AI 回复，请在启动前设置 API Key： $env:OPENAI_API_KEY="sk-..."

### 2. 启动 NestJS 网关 (Port: 3000)
负责 API 转发及数据存储 (SQLite)。

```
# 终端 2
cd backend_nestjs
# 启动开发服务器
npm run start:dev
```
### 3. 启动 Flutter 客户端
负责用户界面展示及 Rive 动画。

```
# 终端 3
cd frontend_flutter
# 运行 App (需连接真机或启动模拟器)
flutter run
```

💡 提示 : 如果在 Windows 桌面测试，可以直接运行，不需要模拟器。
### ⚠️ 常见问题说明
1. 端口变更 : Python 服务端口已调整为 8001 (避免与默认 8000 冲突)，NestJS 已同步更新配置。
2. Rive 资源 : 目前 assets/rive/five_elements.riv 文件缺失，App 会自动使用 动态渐变背景 作为优雅降级，不影响功能使用。
3. AI 模式 : 默认为 Mock 模式，会返回模拟的疗愈建议；配置 Key 后会自动切换为真实 LLM 调用。