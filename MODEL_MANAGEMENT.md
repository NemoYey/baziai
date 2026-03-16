# AI模型管理指南

## 📋 概述

本文档介绍了如何在息壤项目中管理和切换不同的AI模型。

## 🎯 当前配置

默认模型：`Qwen/Qwen2.5-7B-Instruct`
备用模型：
- `THUDM/glm-4-9b-chat`
- `meta-llama/Meta-Llama-3-8B-Instruct`

## 🚀 使用方法

### 1. 通过环境变量配置

在 `.env` 文件中配置模型：

```env
# 主模型
DEFAULT_MODEL=Qwen/Qwen2.5-7B-Instruct

# 备用模型
BACKUP_MODEL_1=THUDM/glm-4-9b-chat
BACKUP_MODEL_2=meta-llama/Meta-Llama-3-8B-Instruct
```

### 2. 使用模型管理工具

#### 命令行工具

```bash
# 列出所有可用模型
python model_manager.py --list

# 按提供商筛选模型
python model_manager.py --filter Qwen

# 测试特定模型
python model_manager.py --test Qwen/Qwen2-7B-Instruct

# 基准测试多个模型
python model_manager.py --benchmark Qwen/Qwen2-7B-Instruct THUDM/glm-4-9b-chat

# 设置默认模型
python model_manager.py --set-default Qwen/Qwen3-7B-Instruct

# 交互式模式
python model_manager.py --interactive
```

#### API接口

```bash
# 获取可用模型列表
curl http://127.0.0.1:8001/api/models/list

# 获取当前模型信息
curl http://127.0.0.1:8001/api/models/current

# 测试模型
curl -X POST http://127.0.0.1:8001/api/models/test \
  -H "Content-Type: application/json" \
  -d '{"model_name": "Qwen/Qwen2-7B-Instruct"}'

# 切换模型
curl -X POST http://127.0.0.1:8001/api/models/switch \
  -H "Content-Type: application/json" \
  -d '{"model_name": "THUDM/glm-4-9b-chat"}'
```

### 3. 常用模型推荐

#### Qwen系列（通义千问）
- `Qwen/Qwen2.5-7B-Instruct` - 平衡性能和质量
- `Qwen/Qwen3-7B-Instruct` - 最新版，更强理解能力
- `Qwen/Qwen2-72B-Instruct` - 高性能大模型

#### GLM系列（智谱清言）
- `THUDM/glm-4-9b-chat` - 中等规模，性价比高
- `THUDM/glm-4-9b-chat-1m` - 支持长文本处理

#### Llama系列
- `meta-llama/Meta-Llama-3-8B-Instruct` - Meta开源模型
- `meta-llama/Llama-3.1-8B-Instruct` - 更新版本

## 📊 模型性能对比

| 模型 | 参数量 | 推理速度 | 中文能力 | 英文能力 | 特点 |
|------|--------|----------|----------|----------|------|
| Qwen/Qwen2.5-7B | 7B | 快 | 优秀 | 良好 | 阿里巴巴出品，中文优化 |
| THUDM/glm-4-9b | 9B | 中等 | 良好 | 优秀 | 清华大学研发 |
| meta-llama/Llama3-8B | 8B | 快 | 良好 | 优秀 | Meta开源 |

## 🔧 故障排除

### 1. 模型不可用
```bash
# 检查模型列表
python model_manager.py --list

# 测试备用模型
python model_manager.py --test THUDM/glm-4-9b-chat
```

### 2. 性能问题
```bash
# 基准测试找出最佳模型
python model_manager.py --benchmark Qwen/Qwen2-7B-Instruct THUDM/glm-4-9b-chat
```

### 3. 配置不生效
- 确认 `.env` 文件格式正确
- 重启Python服务使配置生效
- 检查环境变量是否正确加载

## 💡 最佳实践

1. **开发阶段**：使用较小模型提高迭代速度
2. **生产环境**：根据需求选择合适模型
3. **成本控制**：监控API调用次数和费用
4. **备份策略**：配置多个备用模型防止单点故障

## 🔄 模型切换流程

1. 通过API或工具测试新模型
2. 在 `.env` 文件中更新 `DEFAULT_MODEL`
3. 重启后端服务
4. 验证新模型工作正常
5. 监控性能指标

---
*最后更新: 2026-02-27*