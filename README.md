# AI论文写作助手 (AI Paper Writing Assistant)

## 选题

**AI论文写作助手** — 从 `AI实践场景清单.xlsx` 中选题 #2

## 功能简介

面向学术写作全流程的AI辅助工具，解决三大核心痛点：

| 痛点 | 解决方案 |
|------|----------|
| 📄 素材堆砌，逻辑混乱 | **论文框架生成**：输入文献片段+观点 → AI自动梳理结构化大纲 |
| ✍️ 初稿口语化，不学术 | **学术表达润色**：输入草稿 → AI润色+标注修改原因 |
| 📚 参考文献格式费时 | **GB/T 7714格式化**：输入原始信息 → AI自动识别类型并格式化 |

## 核心价值（AI Only）

- **没有AI做不到**：从碎片化输入到连贯框架的逻辑推理、学术语言的规范转换、文献类型的自动识别——这些任务需要语义理解和领域知识，传统工具无法实现
- **AI做执行，人做判断**：AI负责梳理、润色、格式化；你负责判断论点是否正确、表达是否保留原意、格式是否符合要求

## 项目结构

```
ai-paper-assistant/
├── skill/
│   ├── SKILL.md                       # 技能定义文件
│   ├── scripts/
│   │   ├── paper_assistant.py         # 主入口
│   │   ├── framework_generator.py     # 框架生成模块
│   │   ├── academic_polish.py         # 学术润色模块
│   │   ├── reference_formatter.py     # 参考文献格式化模块
│   │   ├── config.py                  # 配置管理
│   │   └── requirements.txt           # Python依赖
│   └── references/
│       ├── gbt7714_examples.md        # GB/T 7714格式速查
│       └── academic_writing_guide.md  # 学术写作最佳实践
├── data/
│   ├── sample_materials.md            # 测试素材
│   └── sample_references.txt          # 测试参考文献
├── tests/
│   └── test_record.md                 # 测试记录
├── iteration/
│   └── iteration_log.md               # 迭代升级说明
└── README.md                          # 本文件
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r skill/scripts/requirements.txt
```

### 2. 配置API密钥

推荐使用以下任一免费API（学生可领取免费额度）：

```bash
# DeepSeek（推荐）
export LLM_API_KEY="sk-your-deepseek-key"
export LLM_BASE_URL="https://api.deepseek.com"
export LLM_MODEL="deepseek-chat"

# 或豆包
export LLM_API_KEY="your-doubao-key"
export LLM_BASE_URL="https://ark.cn-beijing.volces.com/api/v3"
export LLM_MODEL="doubao-lite-128k"

# 或通义千问
export LLM_API_KEY="your-qwen-key"
export LLM_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
export LLM_MODEL="qwen-turbo"
```

### 3. 运行

```bash
# 全流程（推荐入门）
python skill/scripts/paper_assistant.py full \
  --topic "你的论文主题" \
  --materials "data/sample_materials.md"

# 仅生成框架
python skill/scripts/paper_assistant.py framework \
  --topic "你的论文主题" \
  --ideas "你的初步想法"

# 仅润色草稿
python skill/scripts/paper_assistant.py polish \
  --input "草稿文件.md" \
  --output "润色后.md"

# 仅格式化参考文献
python skill/scripts/paper_assistant.py reference \
  --input "参考文献原始信息.txt" \
  --output "参考文献格式化.txt"
```

## 技术栈

- **语言**：Python 3.10+
- **核心依赖**：openai >= 1.0.0
- **AI能力**：通过OpenAI兼容API调用大语言模型
- **支持模型**：DeepSeek / 豆包 / 通义千问 / GPT系列 等兼容OpenAI API的模型

## 使用说明

详细使用指南请参见：
- `skill/references/academic_writing_guide.md` — 学术写作最佳实践
- `skill/references/gbt7714_examples.md` — GB/T 7714格式速查手册
- `tests/test_record.md` — 测试记录与使用示例
