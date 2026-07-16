"""
AI论文写作助手 — 论文框架生成模块
从零散的文献片段和初步想法中梳理论文框架。

功能：
1. 分析输入素材的核心主题和逻辑关系
2. 生成结构化论文大纲（章节、论点、论证链）
3. 标注每节所需的关键素材
"""

from typing import Optional
from openai import OpenAI
from .config import LLMConfig


FRAMEWORK_SYSTEM_PROMPT = """你是一位资深的学术论文导师，擅长帮助学生梳理论文框架。

你的任务是根据用户提供的论文主题、文献素材和个人想法，生成一个结构化的论文大纲。

大纲必须包含以下要素：

1. **论文标题建议**（给出2-3个备选标题）

2. **章节结构**（至少包含以下章节）：
   - 引言/绪论（研究背景、问题陈述、研究意义）
   - 文献综述/相关工作（梳理已有研究，指出研究空白）
   - 方法论/研究设计（研究方法、数据来源、分析框架）
   - 分析与讨论（核心论证部分）
   - 结论与展望（总结发现、局限性、未来方向）

3. **每章详细说明**：
   - 该章的核心论点
   - 需要论证的几个子要点
   - 建议使用的素材（从用户提供的素材中提取）
   - 论证逻辑链（如何从一个点过渡到下一个点）

4. **关键论证链**：
   - 论文的主线逻辑：从问题到结论的完整推导路径
   - 各章之间的衔接关系

5. **写作建议**：
   - 哪些部分建议先写
   - 哪些部分可能遇到困难及应对建议

输出格式为清晰的Markdown，便于后续填充内容。
"""


class FrameworkGenerator:
    """论文框架生成器"""

    def __init__(self, config: Optional[LLMConfig] = None):
        self.config = config or LLMConfig.from_env()
        self.client = None
        if self.config.api_key:
            self.client = OpenAI(
                api_key=self.config.api_key,
                base_url=self.config.base_url,
            )

    def generate(
        self,
        topic: str,
        materials: str = "",
        ideas: str = "",
        requirements: str = "",
    ) -> str:
        """
        生成论文框架

        Args:
            topic: 论文主题（必填）
            materials: 文献素材、数据来源等
            ideas: 个人想法和初步观点
            requirements: 特殊要求（如字数、格式要求等）

        Returns:
            Markdown格式的论文框架
        """
        if not self.client:
            raise RuntimeError("API未配置，请先设置 LLM_API_KEY 环境变量")

        user_input = f"""请为我生成一篇学术论文的框架。

**论文主题**：
{topic}

**已有素材**：
{materials if materials else "（暂无，请根据主题帮我拟定需要查找的素材方向）"}

**我的初步想法**：
{ideas if ideas else "（暂无，请根据主题帮我提出几个可能的论点方向）"}
"""

        if requirements:
            user_input += f"\n**特殊要求**：\n{requirements}\n"

        print(f"🎯 论文主题: {topic}")
        print("🧠 正在分析素材并生成框架...")

        response = self.client.chat.completions.create(
            model=self.config.model,
            messages=[
                {"role": "system", "content": FRAMEWORK_SYSTEM_PROMPT},
                {"role": "user", "content": user_input},
            ],
            temperature=0.7,
            max_tokens=self.config.max_tokens,
        )
        return response.choices[0].message.content.strip()

    def generate_from_file(
        self,
        topic: str,
        materials_path: Optional[str] = None,
        ideas_path: Optional[str] = None,
        output_path: Optional[str] = None,
    ) -> str:
        """
        从文件读取素材并生成框架

        Args:
            topic: 论文主题
            materials_path: 素材文件路径
            ideas_path: 想法文件路径
            output_path: 输出文件路径

        Returns:
            Markdown格式的论文框架
        """
        materials = ""
        ideas = ""

        if materials_path:
            try:
                with open(materials_path, "r", encoding="utf-8") as f:
                    materials = f.read()
                print(f"📄 已读取素材文件: {materials_path}")
            except FileNotFoundError:
                print(f"⚠️  素材文件未找到: {materials_path}")

        if ideas_path:
            try:
                with open(ideas_path, "r", encoding="utf-8") as f:
                    ideas = f.read()
                print(f"💡 已读取想法文件: {ideas_path}")
            except FileNotFoundError:
                print(f"⚠️  想法文件未找到: {ideas_path}")

        framework = self.generate(topic, materials, ideas)

        if output_path:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(framework)
            print(f"✅ 框架已保存至: {output_path}")

        return framework
