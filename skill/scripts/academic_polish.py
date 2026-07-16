"""
AI论文写作助手 — 学术表达润色模块
将口语化的初稿转换为规范的学术表达。

功能：
1. 提升语言的学术性和严谨性
2. 优化逻辑连接和段落过渡
3. 统一术语表达
4. 标注修改内容并给出理由
"""

from typing import Optional
from openai import OpenAI
from .config import LLMConfig


ACADEMIC_POLISH_SYSTEM_PROMPT = """你是一位经验丰富的学术写作导师，精通中文学术论文的语言规范。

你的任务是将用户提供的初稿润色为符合学术规范的表达。

润色原则：
1. **严谨性**：用精确的学术术语替代模糊的日常表达
2. **简洁性**：去除冗余，合并重复表述，但不能丢失核心信息
3. **逻辑性**：确保句子之间的因果、递进、转折关系清晰
4. **客观性**：使用第三人称，避免"我觉得""我认为"等主观表达
5. **连贯性**：优化段落内的过渡和衔接

输出格式：
---
【润色后版本】
（润色后的完整段落）

【修改说明】
1. 术语替换：将"XXX"改为"YYY"，因为...（逐条说明关键修改）
2. 结构调整：...（如有段落结构调整，说明原因）
3. 逻辑优化：...（如有逻辑连接优化，说明原因）
---

注意：
- 保留原文的核心论点和关键数据，不要添加新观点
- 不改变论文的章节结构和标题
- 对于已经很学术的表达，不要过度修改
"""


class AcademicPolisher:
    """学术表达润色器"""

    def __init__(self, config: Optional[LLMConfig] = None):
        self.config = config or LLMConfig.from_env()
        self.client = None
        if self.config.api_key:
            self.client = OpenAI(
                api_key=self.config.api_key,
                base_url=self.config.base_url,
            )

    def polish_paragraph(self, text: str) -> dict:
        """
        润色单个段落

        Args:
            text: 原始段落文本

        Returns:
            {"polished": 润色后文本, "notes": 修改说明}
        """
        if not self.client:
            raise RuntimeError("API未配置，请先设置 LLM_API_KEY 环境变量")

        response = self.client.chat.completions.create(
            model=self.config.model,
            messages=[
                {"role": "system", "content": ACADEMIC_POLISH_SYSTEM_PROMPT},
                {"role": "user", "content": f"请润色以下段落：\n\n{text}"},
            ],
            temperature=0.5,
            max_tokens=self.config.max_tokens,
        )
        result = response.choices[0].message.content.strip()

        # 解析结果
        polished = result
        notes = ""
        if "【修改说明】" in result:
            parts = result.split("【修改说明】", 1)
            polished = parts[0].replace("【润色后版本】", "").strip()
            notes = parts[1].strip()
        elif "【润色后版本】" in result:
            polished = result.replace("【润色后版本】", "").strip()

        return {"polished": polished, "notes": notes}

    def polish_file(self, input_path: str, output_path: Optional[str] = None) -> str:
        """
        润色整个文件

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径（可选）

        Returns:
            润色后的完整文本
        """
        print(f"📝 读取草稿: {input_path}")
        with open(input_path, "r", encoding="utf-8") as f:
            text = f.read()

        # 按段落分割（以空行或"##"标题为界）
        paragraphs = self._split_paragraphs(text)
        print(f"   共检测到 {len(paragraphs)} 个段落/章节")

        polished_parts = []
        all_notes = []

        for i, para in enumerate(paragraphs, 1):
            if not para.strip():
                polished_parts.append("")
                continue

            # 跳过已经是标题的行
            if para.strip().startswith("#"):
                polished_parts.append(para)
                continue

            print(f"   润色段落 {i}/{len(paragraphs)}...")
            result = self.polish_paragraph(para)
            polished_parts.append(result["polished"])
            if result["notes"]:
                all_notes.append(f"### 段落 {i}\n{result['notes']}\n")

        # 构建输出
        output_text = "\n\n".join(polished_parts)

        if output_path:
            # 保存润色结果
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(output_text)

            # 保存修改说明
            notes_path = output_path.replace(".md", "_notes.md")
            if all_notes:
                with open(notes_path, "w", encoding="utf-8") as f:
                    f.write("# 润色修改说明\n\n")
                    f.write("\n".join(all_notes))
                print(f"   修改说明已保存至: {notes_path}")

            print(f"✅ 润色结果已保存至: {output_path}")

        return output_text

    def _split_paragraphs(self, text: str) -> list[str]:
        """将文本分割为段落（保留标题结构）"""
        # 先按双换行分割
        raw_parts = text.split("\n\n")
        paragraphs = []
        for part in raw_parts:
            part = part.strip()
            if part:
                paragraphs.append(part)
        return paragraphs


def polish_file(input_path: str, output_path: str, api_key: Optional[str] = None):
    """便捷函数：直接润色文件"""
    config = LLMConfig.from_env()
    if api_key:
        config.api_key = api_key
    polisher = AcademicPolisher(config)
    return polisher.polish_file(input_path, output_path)
