"""
AI论文写作助手 — 配置管理模块
管理API密钥、模型参数和应用级配置。
"""

import os
import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class LLMConfig:
    """大模型API配置"""
    api_key: str = ""
    base_url: str = "https://api.deepseek.com"
    model: str = "deepseek-chat"
    temperature: float = 0.7
    max_tokens: int = 4096

    @classmethod
    def from_env(cls) -> "LLMConfig":
        """从环境变量加载配置"""
        return cls(
            api_key=os.environ.get("LLM_API_KEY", ""),
            base_url=os.environ.get("LLM_BASE_URL", "https://api.deepseek.com"),
            model=os.environ.get("LLM_MODEL", "deepseek-chat"),
            temperature=float(os.environ.get("LLM_TEMPERATURE", "0.7")),
            max_tokens=int(os.environ.get("LLM_MAX_TOKENS", "4096")),
        )

    def validate(self) -> bool:
        """验证配置是否可用"""
        if not self.api_key or self.api_key == "your-api-key":
            print("⚠️  未设置 LLM_API_KEY 环境变量，请先配置API密钥。")
            print("   推荐使用: 豆包 / DeepSeek / 通义千问（均提供学生免费额度）")
            return False
        return True


@dataclass
class PaperConfig:
    """论文相关配置"""
    topic: str = ""
    output_dir: str = "output"
    style: str = "academic"  # academic / technical / mixed

    def ensure_output_dir(self) -> Path:
        """确保输出目录存在"""
        p = Path(self.output_dir)
        p.mkdir(parents=True, exist_ok=True)
        return p


def load_config(config_path: Optional[str] = None) -> dict:
    """从JSON配置文件加载（如果存在）"""
    if config_path and Path(config_path).exists():
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}
