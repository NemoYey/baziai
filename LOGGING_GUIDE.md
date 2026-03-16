# 息壤服务日志系统使用指南

## 📋 系统概述

本项目实现了完整的日志记录系统，用于监控和调试LLM服务调用、用户请求处理等关键功能。

## 🎯 主要特性

### 1. 多层级日志记录
- **API层**: 记录详细的LLM API调用信息
- **服务层**: 记录业务逻辑处理过程
- **应用层**: 记录HTTP请求和响应

### 2. 丰富的日志信息
- 请求URL和参数
- 响应时间和状态
- 用户输入数据摘要
- 错误详情和堆栈跟踪
- 服务状态和模式切换

### 3. 多输出渠道
- **文件日志**: 保存完整详细的日志信息
- **控制台日志**: 显示重要信息和错误

## 📁 文件结构

```
backend_python/
├── logging_config.py      # 日志配置模块
├── log_analyzer.py        # 日志分析工具
├── logs/                  # 日志文件目录
│   └── breath_earth_YYYYMMDD_HHMMSS.log
└── *.py                   # 各服务模块（已集成日志）
```

## 🚀 使用方法

### 启动服务（自动启用日志）

```bash
cd backend_python
python main.py
```

日志会自动记录到 `logs/` 目录下的时间戳文件中。

### 查看实时日志

```bash
# 查看最新20行日志
python log_analyzer.py --tail

# 查看最新50行日志
python log_analyzer.py --tail 50
```

### 分析历史日志

```bash
# 分析最近24小时日志
python log_analyzer.py --hours 24

# 分析最近1小时日志
python log_analyzer.py --hours 1
```

### 指定日志目录

```bash
python log_analyzer.py --dir /path/to/logs --hours 48
```

## 📊 日志内容示例

### LLM API调用日志
```
==================================================
🤖 LLM API REQUEST DETAILS
==================================================
📡 Request URL: https://api.siliconflow.cn/v1/chat/completions
📱 Model: Qwen/Qwen3-VL-32B-Thinking
⏰ Timeout: 60 seconds
🌡️  Temperature: 0.7
📝 Max Tokens: 800
💬 Message Count: 2
   [1] system: Role: 你是"息壤"App 的核心 AI 疗愈师...
   [2] user: 请根据以下命盘数据生成一份简短的疗愈报告...
==================================================
📤 Sending request to SiliconFlow API...
==================================================
📥 LLM API RESPONSE DETAILS
==================================================
📊 Status Code: 200
⏱️  Response Time: 2.34 seconds
📄 Response Content Length: 512 characters
📝 First 200 chars: 🌟 你好，癸水日主的朋友！你如雨露般润泽，情感丰富细腻...
✅ Successfully received response from SiliconFlow API
==================================================
```

### 业务逻辑日志
```
============================================================
🔮 开始八字AI分析
============================================================
👤 日主: 癸水
💪 强弱状态: 身弱
⭐ 喜用神: 木, 火
🌀 五行分布: {'金': 2, '木': 1, '水': 3, '火': 1, '土': 1}
🕳️  五行缺失: 木
🔧 当前服务模式: siliconflow
============================================================
🚀 使用硅基流动AI服务进行分析
✅ 八字AI分析完成
============================================================
```

## 🔍 日志分析功能

### 错误类型统计
日志分析器会自动分类和统计各种错误：
- 超时错误
- 连接错误
- 认证错误
- 频率限制
- 服务器错误
- 其他错误

### 性能监控
- API响应时间统计
- LLM调用成功率
- 错误发生频率

### 用户行为追踪
- 功能使用统计
- 用户请求模式
- 热门查询分析

## ⚙️ 配置选项

### 日志级别设置
在 `logging_config.py` 中可以调整：

```python
# 为不同模块设置不同的日志级别
logging.getLogger('siliconflow_client').setLevel(logging.DEBUG)  # 详细调试信息
logging.getLogger('llm_service').setLevel(logging.INFO)          # 一般信息
logging.getLogger('main').setLevel(logging.INFO)                 # 应用主日志
```

### 日志格式自定义
```python
log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
date_format = '%Y-%m-%d %H:%M:%S'
```

## 🛠️ 故障排除

### 常见问题

1. **日志文件过大**
   - 系统会为每次启动创建新的日志文件
   - 可定期清理旧日志文件

2. **中文显示乱码**
   - 确保使用UTF-8编码
   - 在Windows上可能需要调整控制台编码

3. **日志不显示**
   - 检查日志级别设置
   - 确认日志目录权限

### 调试技巧

1. **实时监控**: 使用 `--tail` 参数实时查看日志
2. **错误定位**: 根据时间戳快速定位问题发生时刻
3. **性能分析**: 关注响应时间和错误模式

## 📈 最佳实践

1. **生产环境**: 建议INFO级别，减少日志量
2. **开发调试**: 使用DEBUG级别获取详细信息
3. **定期分析**: 定期运行日志分析工具
4. **备份策略**: 重要的日志文件应定期备份

---
*最后更新: 2026-02-27*