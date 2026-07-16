"""
AI论文写作助手 — 参考文献格式化模块
将原始文献信息自动转换为 GB/T 7714-2015 标准格式。

支持的文献类型：
- [J] 期刊论文
- [M] 专著/书籍
- [C] 会议论文
- [D] 学位论文
- [EB/OL] 电子资源
- [N] 报纸文章
- [P] 专利
"""

import re
from typing import Optional
from openai import OpenAI
from .config import LLMConfig


# GB/T 7714-2015 格式模板（用于提示LLM）
GBT7714_TEMPLATES = """
GB/T 7714-2015 参考文献格式规范：

1. 期刊论文 [J]:
   作者1, 作者2, 作者3, 等. 题名[J]. 刊名, 出版年, 卷号(期号): 起页-止页.
   例: 张三, 李四. 深度学习在自然语言处理中的应用[J]. 计算机学报, 2023, 46(3): 512-530.

2. 专著 [M]:
   作者. 书名[M]. 版本(第1版不标注). 出版地: 出版社, 出版年.
   例: 王五. 机器学习导论[M]. 北京: 清华大学出版社, 2022.

3. 会议论文 [C]:
   作者. 题名[C]//会议名称. 会议地点, 会议日期: 起页-止页.
   例: 赵六. 基于Transformer的文本生成研究[C]//第15届全国人工智能大会. 广州, 2023-05-10: 89-95.

4. 学位论文 [D]:
   作者. 题名[D]. 保存地: 保存单位, 年份.
   例: 孙七. 基于图神经网络的推荐系统研究[D]. 北京: 清华大学, 2023.

5. 电子资源 [EB/OL]:
   作者. 题名[EB/OL]. (发布日期)[引用日期]. 获取和访问路径.
   例: 周八. GPT-4技术报告解读[EB/OL]. (2023-03-15)[2023-06-01]. https://example.com/gpt4.

6. 报纸文章 [N]:
   作者. 题名[N]. 报纸名, 出版日期(版次).
   例: 吴九. 人工智能助力教育变革[N]. 光明日报, 2023-01-15(5).

7. 专利文献 [P]:
   专利申请者或所有者. 专利题名: 专利号[P]. 公告日期.
   例: 郑十. 一种基于深度学习的文本生成方法: CN202310012345.6[P]. 2023-06-01.

规则要点:
- 作者之间用逗号分隔，3人以上只列前3人后加", 等"(中文)或", et al"(英文)
- 标点符号使用英文半角标点
- 中文文献用中文标点风格(中文作者用逗号分隔)，英文文献用英文标点
- 出版地、出版社等信息需完整准确
"""


class ReferenceFormatter:
    """GB/T 7714参考文献格式化器"""

    def __init__(self, config: Optional[LLMConfig] = None):
        self.config = config or LLMConfig.from_env()
        self.client = None
        if self.config.api_key:
            self.client = OpenAI(
                api_key=self.config.api_key,
                base_url=self.config.base_url,
            )

    def _call_llm(self, system_prompt: str, user_input: str) -> str:
        """调用大模型进行格式化"""
        if not self.client:
            raise RuntimeError("API未配置，请先设置 LLM_API_KEY 环境变量")

        response = self.client.chat.completions.create(
            model=self.config.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input},
            ],
            temperature=0.3,  # 格式化任务降低随机性
            max_tokens=self.config.max_tokens,
        )
        return response.choices[0].message.content.strip()

    def format_single(self, raw_info: str, ref_type: Optional[str] = None) -> str:
        """
        格式化单条参考文献

        Args:
            raw_info: 原始文献信息（任意格式描述）
            ref_type: 文献类型（J/M/C/D/EB/N/P），为None时自动识别

        Returns:
            GB/T 7714格式的参考文献
        """
        type_hint = f"\n该文献类型应为: [{ref_type}]" if ref_type else ""
        system_prompt = f"""你是一位精通 GB/T 7714-2015 参考文献格式的学术编辑。
请将用户提供的原始文献信息转换为标准的 GB/T 7714-2015 格式。
{GBT7714_TEMPLATES}
注意：
- 如果信息不全，标注为"[信息缺失]"
- 仅输出格式化后的参考文献，不要加任何解释
- 自动判断中英文并采用相应标点风格{type_hint}"""

        return self._call_llm(system_prompt, raw_info)

    def format_batch(self, raw_items: list[str]) -> list[str]:
        """批量格式化多条参考文献"""
        results = []
        for i, item in enumerate(raw_items, 1):
            if item.strip():
                formatted = self.format_single(item)
                results.append(f"[{i}] {formatted}")
                print(f"  已格式化 {i}/{len(raw_items)}: {formatted[:60]}...")
        return results

    def parse_text_file(self, file_path: str) -> list[str]:
        """从文本文件解析参考文献条目（按空行分隔）"""
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        # 按空行分隔条目
        items = re.split(r"\n\s*\n", content.strip())
        return [item.strip() for item in items if item.strip()]

    def process_file(
        self, input_path: str, output_path: Optional[str] = None
    ) -> str:
        """
        处理整个参考文献文件：读取 → 格式化 → 输出

        Args:
            input_path: 输入文件路径（每段一条参考文献原始信息，空行分隔）
            output_path: 输出文件路径（可选，默认自动生成）

        Returns:
            格式化后的参考文献文本
        """
        print(f"📚 读取参考文献: {input_path}")
        items = self.parse_text_file(input_path)
        print(f"   共检测到 {len(items)} 条参考文献")

        print("🔄 正在格式化...")
        formatted = self.format_batch(items)

        result = "\n\n".join(formatted)

        if output_path:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(result)
            print(f"✅ 参考文献已保存至: {output_path}")

        return result
