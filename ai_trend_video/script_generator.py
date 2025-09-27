from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from tenacity import retry, stop_after_attempt, wait_exponential

from .config import OPENAI_API_KEY
from .utils import split_sentences


@dataclass
class ScriptSections:
    background: str
    capabilities: str
    architecture: str
    deployment: str

    def as_list(self) -> List[str]:
        return [self.background, self.capabilities, self.architecture, self.deployment]


PROMPT_TEMPLATE_ZH = (
    "你是技术解说员。基于以下仓库信息与 README 文本，生成中文讲解词，分为四段：\n"
    "1) 项目背景与解决的痛点；2) 项目能力与适用场景；3) 技术架构与关键技术；4) 部署与快速上手。\n"
    "要求：简洁清晰、面向开发者、避免营销腔，每段 3-6 句。\n"
    "仓库：{full_name}，地址：{html_url}，Star：{stars}，语言：{language}\n"
    "描述：{description}\n"
    "README 文本（截断）：\n{readme_text}\n"
)


def generate_with_openai(prompt: str, language: str = "zh") -> Optional[str]:
    if not OPENAI_API_KEY:
        return None
    try:
        from openai import OpenAI
    except Exception:
        return None

    client = OpenAI(api_key=OPENAI_API_KEY)

    @retry(wait=wait_exponential(multiplier=1, max=8), stop=stop_after_attempt(3))
    def _call() -> str:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a concise technical narrator."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
        )
        return resp.choices[0].message.content or ""

    try:
        return _call()
    except Exception:
        return None


def fallback_generate(full_name: str, html_url: str, stars: int, language: str, description: str | None, readme_text: str) -> ScriptSections:
    desc = description or "该项目暂无描述。"
    background = (
        f"今天为你介绍 GitHub 上的项目 {full_name}。它聚焦于人工智能领域，"
        f"最近受到较多关注（Star 数约 {stars}）。该项目旨在解决开发者在实践中遇到的效率与可复用性问题。"
    )
    capabilities = (
        f"项目能力方面，{full_name} 提供了开箱即用的功能组件与示例，便于快速集成到现有工程。"
        f"它适用于原型验证、学习研究，以及将 AI 能力嵌入到应用之中。项目主页：{html_url}。"
    )
    architecture = (
        "从技术架构看，项目通常包含核心算法模块、数据处理与服务接口层。"
        "根据 README 文档，可以按模块逐步理解输入输出以及依赖关系，结合示例进行验证。"
    )
    deployment = (
        "部署与上手方面，建议按照 README 的环境准备、依赖安装与示例运行步骤执行。"
        "同时，建议使用虚拟环境与固定版本，确保结果可复现。"
    )
    return ScriptSections(background, capabilities, architecture, deployment)


def generate_script(repo: dict, readme_text: str, language: str = "zh") -> ScriptSections:
    prompt = PROMPT_TEMPLATE_ZH.format(
        full_name=repo["full_name"],
        html_url=repo["html_url"],
        stars=repo["stars"],
        language=repo.get("language") or "",
        description=repo.get("description") or "",
        readme_text=readme_text[:3000],
    )
    content = generate_with_openai(prompt, language=language)
    if content:
        parts = [p.strip() for p in content.split("\n\n") if p.strip()]
        while len(parts) < 4:
            parts.append("")
        return ScriptSections(parts[0], parts[1], parts[2], parts[3])
    # fallback
    return fallback_generate(
        full_name=repo["full_name"],
        html_url=repo["html_url"],
        stars=repo["stars"],
        language=repo.get("language") or "",
        description=repo.get("description"),
        readme_text=readme_text,
    )


def script_to_sentences(sections: ScriptSections) -> List[str]:
    sentences: List[str] = []
    for sec in sections.as_list():
        sentences.extend(split_sentences(sec))
    return [s for s in sentences if s]

