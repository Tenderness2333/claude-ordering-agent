# 🍜 Claude Ordering Agent

> 一个基于 Claude API 构建的对话式智能点餐 Agent，支持自然语言点单、多轮对话、订单状态管理。

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![Claude API](https://img.shields.io/badge/Powered%20by-Claude-D97757.svg)](https://www.anthropic.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## 📖 项目简介

本项目使用 Anthropic Claude API 构建了一个命令行点餐 Agent。用户通过自然语言与 Agent 交互，Agent 负责理解意图、推荐菜品、管理订单状态，并最终完成下单流程。

**核心目标**：探索如何将 LLM 从"聊天机器人"升级为"具有业务能力的 Agent"。重点解决：

- 让 LLM 不仅能"说"，还能"做"——通过结构化操作协议驱动业务状态变化
- 在多轮对话中维护一致的订单上下文
- 通过 Prompt 工程让模型严格遵循业务规则（菜品 ID、价格、流程）

## ✨ 功能特性

- 🗣️ **自然语言点餐**：用日常语言描述需求即可下单
- 📋 **菜单查询**：支持按口味、价格、关键词查询
- 🛒 **订单管理**：添加、删除、修改菜品，自动计算总价
- 🔄 **多轮对话**：滚动窗口管理对话上下文，控制 token 消耗
- 🎯 **结构化操作**：Agent 通过 `<actions>` 协议触发业务操作，与对话内容解耦
- 🧱 **状态机驱动**：订单生命周期（空闲 → 收集中 → 待确认 → 已确认）由状态机管理

## 🏗️ 系统架构

```
┌──────────────┐
│  用户 (CLI)  │
└──────┬───────┘
       │
┌──────▼─────────────────────────────────────┐
│           OrderingAgent (调度中心)         │
│                                            │
│  ┌──────────────┐    ┌──────────────────┐  │
│  │ Conversation │    │  Action Parser   │  │
│  │   Manager    │    │ (解析<actions>)  │  │
│  └──────┬───────┘    └──────────┬───────┘  │
│         │                       │          │
└─────────┼───────────────────────┼──────────┘
          │                       │
   ┌──────▼──────┐         ┌──────▼──────┐
   │ Claude API  │         │    Order    │
   │ (大模型推理) │         │  (状态机)   │
   └──────┬──────┘         └─────────────┘
          │
          │ 系统提示词包含:
          │ - 菜单数据 (Menu)
          │ - 当前订单状态
          │ - 操作协议规范
```

### 关键设计：操作协议（Action Protocol）

Agent 在回复中通过特殊标签触发业务操作，与自然语言部分解耦：

```
🤖 好的，已为您添加麻婆豆腐和米饭，当前总计 31 元。

<actions>
[
  {"type": "add_item", "item_id": "h001", "quantity": 1},
  {"type": "add_item", "item_id": "s001", "quantity": 1}
]
</actions>
```

系统解析 `<actions>` 标签后执行业务操作，并把标签部分从用户可见的回复中移除。

> 💡 **设计选择**：本项目采用 Prompt 工程 + 自定义协议的方式实现工具调用，而非 Claude 的原生 Tool Use。这样做的好处是：(1) 更便于学习者理解 Agent 的工作原理；(2) 在不同 LLM 间迁移时无需改造；(3) 协议本身可作为对话历史的一部分让模型自我反思。

## 📂 项目结构

```
claude-ordering-agent/
├── README.md
├── LICENSE
├── requirements.txt
├── .env.example          # 环境变量模板
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── main.py           # CLI 入口
│   ├── agent.py          # Agent 调度层
│   ├── actions.py        # Action 协议解析器
│   ├── conversation.py   # 对话上下文管理
│   ├── menu.py           # 菜单数据加载与查询
│   ├── order.py          # 订单状态机
│   └── prompts.py        # 系统 Prompt 模板
├── tests/
│   ├── __init__.py
│   ├── test_actions.py
│   ├── test_menu.py
│   └── test_order.py
├── data/
│   └── menu.json         # 示例菜单数据
└── docs/
    ├── architecture.md   # 详细架构说明
    └── demo.md           # 完整对话演示
```

## 🚀 快速开始

### 1. 克隆并安装

```bash
git clone https://github.com/Tenderness2333/claude-ordering-agent.git
cd claude-ordering-agent
pip install -r requirements.txt
```

### 2. 配置 API Key

从 [Anthropic Console](https://console.anthropic.com) 获取 API Key，然后：

```bash
cp .env.example .env
# 编辑 .env，填入 ANTHROPIC_API_KEY
```

### 3. 运行

```bash
python -m src.main
```

### 4. 运行测试

```bash
pytest tests/ -v
```

## 💬 对话演示

```
==================================================
  🍜  Claude 智能点餐 Agent
==================================================

🤖 你好！欢迎光临，请问想吃点什么？

👤 我想吃辣的，但是不要太贵

🤖 好的，给您推荐几个性价比不错的辣味菜品：
   1. 麻婆豆腐 - 28 元 🌶️（经典川菜，麻辣鲜香）
   2. 宫保鸡丁 - 38 元 🌶️（酸甜微辣，下饭神器）
   3. 凉拌口水鸡 - 32 元 🌶️（凉菜，开胃下酒）
   想点哪个？

👤 来份麻婆豆腐，再加两碗米饭

🤖 好的！已为您添加：
   - 麻婆豆腐 x1 = 28 元
   - 米饭 x2 = 6 元
   小计 34 元，还需要点别的吗？

👤 加一杯酸梅汤吧，等下要解辣

🤖 ✅ 已加入酸梅汤 x1（8 元）
   订单：麻婆豆腐 x1 + 米饭 x2 + 酸梅汤 x1
   总计：42 元

👤 OK 就这些，下单

🤖 ✅ 订单已确认！
   订单号：#20260427143205
   总金额：42 元
   预计 15 分钟出餐，祝您用餐愉快！🎉
```

完整对话示例见 [docs/demo.md](docs/demo.md)。

## 🧪 已实现 / 待优化

**已实现**
- [x] 多轮对话上下文管理（滚动窗口）
- [x] 自定义 Action 协议
- [x] 订单状态机
- [x] 单元测试（actions / menu / order 模块）
- [x] Prompt 工程优化

**后续规划**
- [ ] 接入 Claude Tool Use API，对比与自定义协议的差异
- [ ] 升级为多 Agent 架构（接待 Agent + 推荐 Agent + 订单 Agent，使用 LangGraph 编排）
- [ ] 集成本地大模型（Ollama + Qwen）作为后备方案
- [ ] 添加 Web 前端界面

## 🤝 关于作者

[@Tenderness2333](https://github.com/Tenderness2333)，2026 届 CS 毕业生，正在寻找 AI Agent 方向的实习机会。

如有交流意愿欢迎通过 Issue 或邮件联系：fanr2@myumanitoba.ca

## 📄 License

MIT License - 详见 [LICENSE](LICENSE)
