# 息壤AI服务对接指南

## 📋 项目概述

息壤(BreathEarth)是一个基于八字五行的AI心理疗愈应用，支持本地模拟模式和云端AI服务双模式运行。

### 核心特性
- **双模式支持**: 自动降级机制，优先云端AI，无配置时使用本地模拟
- **硅基流动集成**: 支持主流大模型(Qwen系列)
- **健康检查**: 自动监控服务状态
- **错误降级**: 网络异常时无缝切换到本地模式

## 🚀 快速开始

### 1. 本地模式运行（无需API密钥）

```bash
# 1. 进入Python服务目录
cd backend_python

# 2. 安装依赖
pip install -r requirements.txt

# 3. 复制环境配置文件
copy .env.example .env

# 4. 启动服务
python main.py
```

此时服务将以本地模拟模式运行，所有AI功能都会返回预设的模拟响应。

### 2. AI增强模式（配置硅基流动API）

#### 获取API密钥
1. 访问 [硅基流动控制台](https://cloud.siliconflow.cn/account/ak)
2. 注册/登录账号
3. 创建API密钥
4. 复制密钥备用

#### 配置环境变量
编辑 `backend_python/.env` 文件：

```bash
# 硅基流动API配置
SILICONFLOW_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
SILICONFLOW_BASE_URL=https://api.siliconflow.cn/v1

# 服务配置
PYTHON_HOST=0.0.0.0
PYTHON_PORT=8001
LOG_LEVEL=INFO
DEBUG=false
```

#### 启动增强服务
```bash
# 启动服务（会自动检测API密钥并切换到AI模式）
python main.py
```

## 🛠️ 技术架构

### 服务组件

```
息壤AI服务架构
├── LLMService (核心调度器)
│   ├── SiliconFlow模式 (云端AI)
│   └── Local模式 (本地模拟)
├── SiliconFlowClient (API客户端)
└── FastAPI服务层
```

### 双模式工作机制

```mermaid
graph TD
    A[用户请求] --> B{检测API密钥}
    B -->|存在且有效| C[硅基流动模式]
    B -->|不存在或失效| D[本地模拟模式]
    C --> E[调用AI服务]
    D --> F[返回模拟响应]
    E --> G[处理AI响应]
    F --> H[返回结果]
    G --> H
```

## 🔧 API接口说明

### 健康检查
```
GET /health
```
返回服务状态和LLM模式信息

### 八字计算
```
GET /calculate?year=1995&month=10&day=24&hour=10&minute=30
```

### AI八字分析
```
POST /analyze
Content-Type: application/json

{
  "bazi_result": { /* 八字计算结果 */ }
}
```

### 趋势预测
```
GET /predict?range_type=day&day_master=癸水&useful_god=木火
```

### 自由问答
```
POST /ask_anything
Content-Type: application/json

{
  "question": "我的事业运势如何？",
  "user_bazi": { /* 用户八字信息 */ }
}
```

## 🧪 测试验证

### 运行完整测试套件
```bash
# 在backend_python目录下执行
python test_api.py
```

测试内容包括：
- ✅ 健康检查接口
- ✅ 八字计算功能  
- ✅ AI服务集成（如有配置）
- ✅ 趋势预测接口
- ✅ 自由问答功能

### 手动测试示例

```bash
# 测试健康检查
curl http://127.0.0.1:8001/health

# 测试八字计算
curl "http://127.0.0.1:8001/calculate?year=1995&month=10&day=24&hour=10"

# 测试AI分析（需要先POST八字计算结果）
curl -X POST http://127.0.0.1:8001/analyze \
  -H "Content-Type: application/json" \
  -d '{"bazi_result": {...}}'
```

## 🐳 Docker部署

### 构建镜像
```dockerfile
# backend_python/Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

EXPOSE 8001
CMD ["python", "main.py"]
```

### 运行容器
```bash
# 构建镜像
docker build -t breath-earth-python ./backend_python

# 运行容器（本地模式）
docker run -p 8001:8001 breath-earth-python

# 运行容器（AI模式，挂载环境文件）
docker run -p 8001:8001 \
  -v $(pwd)/backend_python/.env:/app/.env \
  breath-earth-python
```

## ⚙️ 配置详解

### 环境变量说明

| 变量名 | 必需 | 默认值 | 说明 |
|--------|------|--------|------|
| SILICONFLOW_API_KEY | 否 | 无 | 硅基流动API密钥 |
| SILICONFLOW_BASE_URL | 否 | https://api.siliconflow.cn/v1 | API基础URL |
| PYTHON_HOST | 否 | 0.0.0.0 | 服务监听地址 |
| PYTHON_PORT | 否 | 8001 | 服务端口 |
| LOG_LEVEL | 否 | INFO | 日志级别 |
| DEBUG | 否 | false | 调试模式 |

### 推荐模型配置

硅基流动支持的推荐模型：
- `Qwen/Qwen2.5-7B-Instruct` (默认，性价比高)
- `Qwen/Qwen2.5-14B-Instruct` (更高精度)
- `Qwen/Qwen2.5-32B-Instruct` (最高精度)

可在 `llm_service.py` 中修改模型配置：

```python
# 修改默认模型
response = self.client.chat_completions_create(
    model="Qwen/Qwen2.5-14B-Instruct",  # 更换模型
    # ... 其他参数
)
```

## 🔒 安全考虑

### 数据保护
- 生辰八字在传输过程中进行脱敏处理
- 敏感信息不直接发送给第三方AI服务
- 所有外部通信使用HTTPS加密

### 错误处理
- 网络异常时自动降级到本地模式
- API密钥失效时优雅降级
- 详细的错误日志记录

## 📊 监控与维护

### 日志查看
```bash
# 查看服务日志
tail -f /var/log/breath-earth.log

# Docker环境下查看日志
docker logs breath-earth-python-container
```

### 性能监控
- 服务启动时显示当前模式
- 每次API调用记录响应时间和状态
- 健康检查端点可用于外部监控

### 故障排除

常见问题及解决方案：

1. **API调用失败**
   - 检查网络连接
   - 验证API密钥有效性
   - 查看服务日志详情

2. **本地模式异常**
   - 确认依赖包安装完整
   - 检查Python环境版本
   - 验证代码文件完整性

3. **响应超时**
   - 调整timeout参数
   - 检查服务器性能
   - 考虑使用更快的模型

## 🔄 升级与维护

### 版本升级流程
```bash
# 1. 备份当前配置
cp backend_python/.env backup/

# 2. 拉取最新代码
git pull origin main

# 3. 更新依赖
pip install -r backend_python/requirements.txt --upgrade

# 4. 重启服务
# systemctl restart breath-earth-python  # systemd方式
# 或者 docker restart breath-earth-python  # docker方式
```

### 回滚方案
```bash
# 回退到指定版本
git checkout v1.0.0
# 重新部署...
```

## 📞 技术支持

如遇到问题，请提供以下信息：
- 服务运行模式（本地/AI）
- 错误日志内容
- 测试用例和预期结果
- 环境配置详情

---
*文档版本: v1.0 | 最后更新: 2026-02-27*