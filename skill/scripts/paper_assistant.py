#!/usr/bin/env python3
"""
AI论文写作助手 — 主入口
编排论文框架生成、学术润色和参考文献格式化三大功能的完整工作流。

用法:
    # 全流程
    python paper_assistant.py full --topic "主题" --materials "素材.txt"

    # 仅生成框架
    python paper_assistant.py framework --topic "主题" --ideas "你的想法"

    # 仅润色
    python paper_assistant.py polish --input "草稿.md" --output "润色版.md"

    # 仅格式化参考文献
    python paper_assistant.py reference --input "refs.txt" --output "refs_formatted.txt"
"""

import argparse
import sys
import os
from pathlib import Path

# 添加父目录到路径，支持直接运行
sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import LLMConfig, PaperConfig
from framework_generator import FrameworkGenerator
from academic_polish import AcademicPolisher
from reference_formatter import ReferenceFormatter


BANNER = """
╔══════════════════════════════════════════╗
║       📝 AI论文写作助手 v1.0.0          ║
║  框架生成 | 学术润色 | 参考文献格式化     ║
╚══════════════════════════════════════════╝
"""


def cmd_framework(args):
    """生成论文框架"""
    config = LLMConfig.from_env()
    if not config.validate():
        return 1

    gen = FrameworkGenerator(config)
    result = gen.generate_from_file(
        topic=args.topic,
        materials_path=args.materials,
        ideas_path=args.ideas,
        output_path=args.output,
    )
    print("\n" + "=" * 60)
    print(result)
    return 0


def cmd_polish(args):
    """润色学术表达"""
    config = LLMConfig.from_env()
    if not config.validate():
        return 1

    polisher = AcademicPolisher(config)
    result = polisher.polish_file(
        input_path=args.input,
        output_path=args.output,
    )
    print("\n" + "=" * 60)
    print("润色结果预览（前500字）：")
    print(result[:500] + ("..." if len(result) > 500 else ""))
    return 0


def cmd_reference(args):
    """格式化参考文献"""
    config = LLMConfig.from_env()
    if not config.validate():
        return 1

    formatter = ReferenceFormatter(config)
    result = formatter.process_file(
        input_path=args.input,
        output_path=args.output,
    )
    print("\n" + "=" * 60)
    print(result)
    return 0


def cmd_full(args):
    """全流程：框架 → (人工填充) → 润色 → 参考文献"""
    config = LLMConfig.from_env()
    if not config.validate():
        return 1

    output_dir = Path(args.output_dir) if args.output_dir else Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)

    print(BANNER)
    print(f"\n📂 输出目录: {output_dir.resolve()}")
    print(f"🎯 论文主题: {args.topic}")
    print("\n" + "-" * 40)

    # Step 1: 生成框架
    print("\n📋 Step 1/3: 生成论文框架")
    print("-" * 40)
    gen = FrameworkGenerator(config)
    framework = gen.generate_from_file(
        topic=args.topic,
        materials_path=args.materials,
        ideas_path=args.ideas,
        output_path=str(output_dir / "01_framework.md"),
    )

    # Step 2: 框架已生成，提示用户手动填充
    print("\n" + "=" * 60)
    print("\n📝 Step 2/3: 请在以下文件中填充你的论文内容：")
    print(f"   {output_dir / '02_draft.md'}")
    print("\n   提示：")
    print("   1. 参考 01_framework.md 中的大纲结构")
    print("   2. 按章节逐个填充论证和案例")
    print("   3. 初稿完成后，运行润色命令：")
    print(f"      python paper_assistant.py polish --input {output_dir / '02_draft.md'} --output {output_dir / '03_polished.md'}")
    print("   4. 最后整理参考文献：")
    print(f"      python paper_assistant.py reference --input 你的参考文献文件 --output {output_dir / '04_references.txt'}")

    # 复制框架作为草稿模板
    draft_template = framework + "\n\n---\n\n> 💡 请在上方框架中填充你的论文内容。填充完成后运行润色命令。\n"
    with open(str(output_dir / "02_draft.md"), "w", encoding="utf-8") as f:
        f.write(draft_template)

    # Step 3: 提示润色
    print("\n" + "=" * 60)
    print("\n✨ Step 3/3: 草稿填充完成后，运行润色和参考文献格式化")
    print(f"   润色: python skill/scripts/paper_assistant.py polish --input {output_dir / '02_draft.md'} --output {output_dir / '03_polished.md'}")
    print(f"   参考文献: python skill/scripts/paper_assistant.py reference --input <你的参考文献文件> --output {output_dir / '04_references.txt'}")

    print(f"\n✅ 框架已生成，请到 {output_dir} 目录查看！")
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="AI论文写作助手 — 框架生成 | 学术润色 | 参考文献格式化",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # framework 子命令
    fw = subparsers.add_parser("framework", help="生成论文框架")
    fw.add_argument("--topic", "-t", required=True, help="论文主题")
    fw.add_argument("--materials", "-m", help="素材文件路径")
    fw.add_argument("--ideas", "-i", help="想法文件路径")
    fw.add_argument("--output", "-o", help="输出文件路径")

    # polish 子命令
    pl = subparsers.add_parser("polish", help="润色学术表达")
    pl.add_argument("--input", "-i", required=True, help="草稿文件路径")
    pl.add_argument("--output", "-o", help="输出文件路径")

    # reference 子命令
    rf = subparsers.add_parser("reference", help="格式化参考文献")
    rf.add_argument("--input", "-i", required=True, help="参考文献原始信息文件")
    rf.add_argument("--output", "-o", help="输出文件路径")

    # full 子命令
    fl = subparsers.add_parser("full", help="全流程执行")
    fl.add_argument("--topic", "-t", required=True, help="论文主题")
    fl.add_argument("--materials", "-m", help="素材文件路径")
    fl.add_argument("--ideas", "-i", help="想法文件路径")
    fl.add_argument("--output-dir", "-o", default="output", help="输出目录")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    print(BANNER)

    commands = {
        "framework": cmd_framework,
        "polish": cmd_polish,
        "reference": cmd_reference,
        "full": cmd_full,
    }

    handler = commands.get(args.command)
    if handler:
        return handler(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
