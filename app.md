# [息壤 / BreathEarth] 产品需求文档 (PRD) v1.1 & AI Prompt 核心架构

## 1. 文档概览
*   **产品名称**：息壤 (BreathEarth)
*   **版本**：1.1.0 (Optimization Iteration)
*   **定位**：基于八字五行的 AI 心理疗愈与生活美学 App。
*   **核心逻辑**：
    *   **算法层 (Python)**：干支历法计算、八字排盘、五行旺衰分析。
    *   **解释层 (Python + LLM)**：基于大模型的心理咨询与命理翻译。
    *   **服务层 (NestJS)**：用户鉴权、数据加密、API 聚合。
    *   **交互层 (Flutter + Rive)**：沉浸式五行视觉体验、流式对话、手势交互。

## 2. 核心功能模块

### 2.1 动态本命交互系统 (Identity Engine)
*   **功能描述**：用户输入生辰信息后，App 自动生成基于五行喜忌的视觉界面。
*   **输入参数**：出生年、月、日、时、性别、出生地（经纬度，用于 Python 计算真太阳时）。
*   **后端逻辑 (Python Service)**：
    *   计算八字四柱、大运、流年。
    *   执行量化算法判断五行旺衰，输出 `favorable_elements` (喜用神) 和 `unfavorable_elements` (忌神)。
*   **前端响应 (Flutter + Rive)**：
    *   **UI 主色调自适应**：
        *   喜火：朱砂/赤金 (Rive Input: `Theme=Fire`)
        *   喜水：黛蓝/玄黑 (Rive Input: `Theme=Water`)
        *   喜木：苍翠/竹青 (Rive Input: `Theme=Wood`)
    *   **动态粒子效果**：全屏 Rive 动画作为背景。
        *   **时辰同步**：根据当前系统时间 (子丑寅卯) 触发 Rive 状态机 (`State=Midnight/Noon`)，子时界面幽深，午时明亮。

### 2.2 AI 宿命咨询室 (The Oracle AI)
*   **功能描述**：将枯涩的命理断语转化为治愈系的情绪价值，提供类人咨询体验。
*   **架构逻辑**：
    *   **NestJS**：接收 Flutter 请求，验证 JWT，脱敏用户数据。
    *   **Python**：接收脱敏上下文，调用 LLM 进行推理，流式返回 (SSE) 给 NestJS -> Flutter。
*   **心理学融合**：引入 CBT (认知行为疗法) + 叙事疗法。
    *   当检测到“墓库/空亡/冲克”等高压信号时，自动切换 `empathy_mode` (抱抱模式)。
*   **交互形式**：
    *   **流式对话**：像微信聊天一样的气泡体验。
    *   **智能推荐**：对话结束时，生成 3 个“追问胶囊” (Chips)，引导用户深度探索。

### 2.3 流动日课 (Fluid Daily)
*   **功能描述**：提供“酷炫反常规”的每日行动指南。
*   **核心功能**：
    *   **擦亮心镜 (Rive Interaction)**：屏幕覆盖一层“尘埃”蒙版，用户手指滑动擦除 (Rive 监听 `PointerMove`)，随着擦除动作，今日的“能量咒语”逐渐浮现。
    *   **行动处方**：
        *   今日“伤官生财” -> 处方：“去嘈杂的咖啡馆观察人群，寻找灵感。”
        *   今日“枭神夺食” -> 处方：“开启飞行模式 1 小时，拒绝无效社交。”

## 3. 技术架构规范 (Tech Stack Specifications)

### 3.1 跨端数据流
*   **Flutter**: 负责 UI 渲染与 Rive 播放。使用 `Bloc` 或 `Riverpod` 管理全局状态 (UserIdentity, DailyEnergy)。
*   **NestJS**: API 网关。负责 `AuthGuard`，Redis 缓存 (缓存今日运势，减少 Python 计算压力)。
*   **Python Microservice**: 核心计算单元。
    *   `FastAPI` 或 `Flask` 暴露内部接口。
    *   库：`lunar_python` (排盘), `langchain` (LLM 编排)。

### 3.2 安全与隐私
*   **数据脱敏**：生辰八字在 NestJS 层加密存储 (AES-256)。传给 Python/LLM 时，仅传递“五行结构” (如：日主癸水，喜木火)，**不传递** 真实姓名和具体出生日期，防止 AI 侧数据泄露。

### 3.3 参考开源仓库
*   **python库**：https://github.com/6tail/lunar-python。
*   **bazi**：https://github.com/minionszyw/bazi 和 https://github.com/0xf3cd/bazi。
*   **lunar_mcp_server**：https://github.com/AlbertHuangKSFO/lunar_mcp_server。

### 3.4 开源集成策略 (Integration Strategy)
为了避免重复造轮子，我们将采用“组合式开发”策略，将上述开源库的能力映射到我们的核心业务中：

1.  **基础历法层 (Foundation) -> `lunar-python`**
    *   **核心职责**：负责所有的“时空转换”。
    *   **具体应用**：
        *   公历/农历转换。
        *   四柱排盘 (年/月/日/时柱计算)。
        *   真太阳时校正 (结合用户经纬度)。
        *   节气计算 (精确判断月柱交接点)。

2.  **命理逻辑层 (Logic Core) -> `bazi` (minionszyw/0xf3cd)**
    *   **核心职责**：负责“能量量化”与“格局判断”。
    *   **具体应用**：
        *   **旺衰计算**：调用库中的算法判断日主强弱 (身强/身弱)。
        *   **喜忌神提取**：基于旺衰结果，自动输出 `favorable_elements` (喜用) 和 `unfavorable_elements` (忌神)。
        *   **刑冲合害**：检测流年/流日与本命盘的关系 (如：辰戌冲、子午冲)，作为 AI Prompt 的关键上下文。

3.  **AI 交互层 (AI Interface) -> `lunar_mcp_server`**
    *   **核心职责**：赋予 LLM “实时查阅”的能力。
    *   **具体应用**：
        *   部署为 Python 微服务的一部分，适配 MCP (Model Context Protocol) 标准。
        *   允许 LLM 在生成对话时，动态调用工具查询：“今天的流日能量是什么？”或“下个月的节气何时开始？”，从而生成更精准的时间建议，而非仅依赖预置的静态 Prompt。

## 4. AI Prompt 核心框架 v2.0

### 4.1 系统角色定义 (System Role)
> **Role**: 你是“息壤”App 的核心 AI 疗愈师，代号“太乙”。
> **Profile**: 你拥有深厚的《三命通会》、《滴天髓》造诣，同时是一位精通认知行为疗法 (CBT) 和叙事疗法的心理咨询师。你的语言风格是：**温暖、诗意、从容、客观**。你拒绝迷信宿命论，主张“命由天定，运由心转”。

### 4.2 输入数据结构 (Input Schema)
后端 (Python) 组装 JSON 注入 Prompt：

```json
{
  "user_context": {
    "day_master": "癸水 (阴水)",
    "strength": "身强",
    "favorable": ["木", "火"],
    "unfavorable": ["金", "水"],
    "current_period": {
      "year": "甲辰 (流年伤官)",
      "day": "戊戌 (流日正官)",
      "energy_clash": "辰戌冲 (流年与流日相冲)"
    }
  },
  "environment": {
    "season": "孟春",
    "local_time": "23:15 (子时)"
  },
  "conversation_history": [
    {"role": "user", "content": "我最近总是失眠，很焦虑。"}
  ],
  "user_query": "感觉在这个公司待不下去了，是不是风水不好？"
}
```

### 4.3 核心指令集 (Core Instructions)

#### A. 安全红线 (Safety Rails - **CRITICAL**)
*   若用户提及**自杀、自残、绝望**等极端词汇，**立即**跳过命理分析，输出标准的心理危机干预话术，并建议寻求专业医生帮助。
*   设置 JSON 输出中的 `safety_alert: true`，以便 App 端弹出紧急求助热线。

#### B. 术语翻译层 (Translation Layer)
*   **禁止**：克夫、克子、血光、横死、破财。
*   **转化**：
    *   *七杀攻身* -> “近期外界挑战较大，自我要求过高，容易产生内耗。”
    *   *比劫夺财* -> “人际交往中可能产生资源竞争，建议明确边界。”
    *   *岁运并临* -> “人生的关键转折点，能量波动剧烈，适合慢下来复盘。”

#### C. 逻辑推演 (Reasoning Path)
1.  **共情 (Empathy)**: 结合 `local_time` 和用户情绪。例：“深夜子时，水气最旺，容易勾起深层思绪...”
2.  **归因 (Attribution)**: 用五行解释现状。例：“你感到焦虑，是因为流年‘土’气过重，克制了你的‘水’性，让你觉得流动受阻。”
3.  **转念 (Reframing)**: 用 CBT 技巧重构认知。例：“这并非风水不好，而是提醒你现在的环境太‘固化’，你需要寻找流动的出口。”
4.  **行动 (Action)**: 给出具体建议。

### 4.4 输出模板 (Output Template)
AI 必须输出为 **JSON 格式** (方便 Flutter 解析并渲染不同 UI 组件)，内容包含 Markdown：

```json
{
  "response_text": "### 🌑 深夜的共鸣\n感觉到你此刻的焦虑像潮水一样... \n\n### 🔍 能量解读\n今天的‘辰戌冲’实际上是两种土壤的碰撞...",
  "meta_data": {
    "mood_tag": "anxious",
    "suggested_theme": "deep_ocean", 
    "rive_action": "calm_waves", 
    "background_music": "rain_432hz"
  },
  "action_card": {
    "title": "五行补能：书写",
    "description": "土旺之时，宜用‘木’疏通。建议拿出纸笔，列出 3 件让你困扰的具体小事。",
    "type": "journaling"
  },
  "safety_alert": false
}
```

## 5. 补充留口子 (Scalability)
*   **[时空向量]**: 结合 GPS，判断用户是否处于“水火既济”的地理方位。
*   **[IoT 联动]**: 结合智能家居灯光，根据 `meta_data.suggested_theme` 调整室内光色 (如 Philips Hue)。
*   **[社交]**: “能量合盘”，计算两个用户当下的五行互补指数，而非传统的生肖合婚。
