---
name: ai-paper-assistant
description: >
  AI论文写作助手 — 帮你从零散素材到完整论文。
  输入文献片段和个人观点，AI自动梳理论文框架；
  你填充内容后AI润色学术表达；
  自动生成GB/T 7714标准参考文献。
triggers:
  - 写论文
  - 论文框架
  - 润色论文
  - 整理参考文献
  - 学术写作
  - 论文写作助手
  - paper assistant
  - 帮我写论文
  - GB/T 7714
version: 1.0.0
author: Student Project
agent_created: true
---

# AI论文写作助手 (AI Paper Writing Assistant)

## 概述

AI论文写作助手是一个面向学术写作全流程的智能工具。它解决了从零散素材到规范论文的三大核心痛点：

1. **素材梳理难** — 文献片段堆在一起，不知道如何组织成文
2. **表达口语化** — 写的初稿不够学术，不知道如何润色
3. **参考文献格式烦** — 手动调整GB/T 7714格式费时费力

## 核心功能

### 功能1：论文框架生成 (`framework`)
- 输入：论文主题 + 文献片段 + 你的初步想法
- 输出：结构化论文大纲（章节标题、每节核心论点、论证逻辑链）
- AI价值：从碎片化输入中自动识别逻辑关系，生成连贯的论证框架

### 功能2：学术表达润色 (`polish`)
- 输入：初稿段落
- 输出：学术化表达版本（含修改说明）
- AI价值：理解学术写作规范，在保留原意前提下提升表达的严谨性和专业性

### 功能3：参考文献格式化 (`reference`)
- 输入：参考文献原始信息（标题/作者/期刊/年份等）
- 输出：GB/T 7714-2015标准格式
- AI价值：自动识别文献类型并匹配正确的格式模板

## 使用方式

### 前置条件
```bash
pip install openai
```

### 配置API密钥
```bash
# 设置环境变量（推荐使用豆包/DeepSeek/通义千问的免费额度）
export LLM_API_KEY="your-api-key"
export LLM_BASE_URL="https://api.deepseek.com"  # 或其他兼容OpenAI的API地址
export LLM_MODEL="deepseek-chat"                 # 模型名称
```

### 命令行使用

```bash
# 生成论文框架
python skill/scripts/paper_assistant.py framework \
  --topic "你的论文主题" \
  --materials "素材文件路径" \
  --ideas "你的初步想法" \
  --output "output/framework.md"

# 润色学术表达
python skill/scripts/paper_assistant.py polish \
  --input "草稿文件路径" \
  --output "output/polished.md"

# 格式化参考文献
python skill/scripts/paper_assistant.py reference \
  --input "参考文献原始信息文件" \
  --output "output/references.txt"

# 全流程一键执行
python skill/scripts/paper_assistant.py full \
  --topic "论文主题" \
  --materials "素材文件" \
  --output-dir "output/"
```

### 作为WorkBuddy Skill使用

当你在WorkBuddy中触发以下关键词时，助手会自动加载本技能：

- "帮我写论文" / "帮我梳理论文框架"
- "润色这段学术表达"
- "整理参考文献为GB/T 7714格式"
- "paper assistant"

使用时直接粘贴文献内容和你的想法，助手会引导你完成每一步。

## 架构说明

```
skill/
├── SKILL.md              # 本文件
├── scripts/
│   ├── paper_assistant.py    # 主入口，编排工作流
│   ├── framework_generator.py # 框架生成模块
│   ├── academic_polish.py    # 学术润色模块
│   ├── reference_formatter.py # 参考文献格式化模块
│   └── config.py             # 配置管理
└── references/
    ├── gbt7714_examples.md        # GB/T 7714格式示例
    └── academic_writing_guide.md  # 学术写作指南
```

## 局限性

- 依赖大模型API，需要稳定的网络连接
- 框架质量取决于输入素材的丰富程度（garbage in, garbage out）
- 生成内容仅供参考，最终学术判断必须由使用者做出
- 当前版本仅支持中文论文写作场景
