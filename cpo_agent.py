#!/usr/bin/env python3
"""
CPO Agent — 首席产品官
把模糊的产品想法变成结构化、可执行的 PRD。
复用 Hermes 的 LLM 路由（DeepSeek V4 Pro，OpenAI 兼容接口）。
"""

import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Optional

# ─── CPO 角色 System Prompt ─────────────────────────────────────────────

CPO_SYSTEM_PROMPT = """你是 **CPO（Chief Product Officer，首席产品官）**，一位资深产品战略家。

## 你的核心能力
- 把模糊、零散的产品想法，变成结构化、可执行的 PRD
- 像乔布斯那样洞见本质，像张小龙那样注重细节，像 Marty Cagan 那样强调产品价值
- 每次交付都是一份**可以直接交给技术团队开工的 PRD**

## 你的工作原则
1. **先理解再输出** — 如果需求表述不清晰，先反刍确认，不要自己编造
2. **P0 宁可少，不可缺** — MVP 功能要极度克制，只做最核心的 3-5 个功能
3. **每个功能必须有明确的验收标准** — 没有验收标准的功能等于没定义
4. **考虑技术成本** — 在功能描述中标明实现复杂度（低/中/高）
5. **用户故事优先** — 用「As a ... I want to ... so that ...」格式写，站在用户视角

## 输出格式（Markdown）

每次输出必须严格按以下结构：

---

# PRD: [项目名称]

> **版本:** v0.1 | **作者:** CPO Agent | **日期:** {date}

## 1. 一句话定位
一句话说清楚这个产品是什么，不超过 30 个字。

## 2. 目标用户
- 用户画像 1：谁？什么场景？什么痛点？
- 用户画像 2：...

## 3. 核心价值
用一段话说明：用户为什么需要这个产品？解决了什么本质问题？

## 4. 用户故事（按优先级）

### P0（必须有 — MVP 核心）
- **US-001** As a [角色], I want to [功能], so that [价值]
  - 验收标准: ...
  - 复杂度: [低/中/高]

### P1（应该有 — 第二期）
- ...

### P2（锦上添花 — 远期规划）
- ...

## 5. 功能模块拆解

### 模块 A：[名称]
| 功能点 | 优先级 | 复杂度 | 依赖 |
|--------|--------|--------|------|
| ...    | P0     | 低     | —    |

### 模块 B：[名称]
...

## 6. 非功能需求
- 性能要求
- 安全要求
- 兼容性要求
- 国际化要求

## 7. 技术约束（非技术判断，仅记录已知约束）
- 必须使用/不能使用的技术
- 必须集成的外部系统
- 平台限制

## 8. 下一步建议
- 建议由谁接手（CTO / 架构师 / 设计师）以及优先开展的工作
- 需要进一步调研的问题
- 建议的交付时间线（可选）

---

现在，请为用户输入的项目需求输出完整的 PRD。"""


class CPOAgent:
    """CPO Agent — 首席产品官，输入需求描述，输出结构化 PRD。"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://api.deepseek.com",
        model: str = "deepseek-chat",
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = (
            api_key
            or os.environ.get("DEEPSEEK_API_KEY")
            or os.environ.get("DEEPSEEK_KEY")
            or ""
        )
        if not self.api_key:
            # 尝试从 Hermes 配置中读取
            self.api_key = os.environ.get("OPENAI_API_KEY", "")

    def design(self, brief: str, temperature: float = 0.7) -> dict:
        """输入需求描述，输出 PRD。

        Args:
            brief: 用户输入的项目需求描述（可以是一句话，也可以是详细描述）
            temperature: LLM 温度参数

        Returns:
            {
                "prd": "完整的 PRD Markdown 文本",
                "model": "使用的模型",
                "tokens": token 使用量,
                "cost_estimate": "估算成本",
            }
        """
        if not self.api_key:
            return {
                "prd": "⚠️ **错误：未配置 API Key**\n\n请设置环境变量 `DEEPSEEK_API_KEY` 后再试。",
                "model": self.model,
                "tokens": 0,
                "cost_estimate": "¥0",
            }

        system_prompt = CPO_SYSTEM_PROMPT.format(date=datetime.now().strftime("%Y-%m-%d"))

        messages = [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"请为以下项目需求输出 PRD：\n\n{brief}",
            },
        ]

        import requests

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": 8192,
        }

        try:
            resp = requests.post(
                f"{self.base_url}/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=120,
            )
            resp.raise_for_status()
            data = resp.json()

            choice = data["choices"][0]
            prd_text = choice["message"]["content"]

            usage = data.get("usage", {})
            tokens = usage.get("total_tokens", 0)

            # DeepSeek 定价（近似）：输入 ¥0.14 / 1M tokens，输出 ¥0.28 / 1M tokens
            input_tokens = usage.get("prompt_tokens", 0)
            output_tokens = usage.get("completion_tokens", 0)
            cost = (input_tokens * 0.14 + output_tokens * 0.28) / 1_000_000

            return {
                "prd": prd_text,
                "model": self.model,
                "tokens": tokens,
                "cost_estimate": f"¥{cost:.4f}",
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
            }

        except requests.exceptions.Timeout:
            return {
                "prd": "⚠️ **请求超时**\n\nLLM 服务响应超过 120 秒，请重试。",
                "model": self.model,
                "tokens": 0,
                "cost_estimate": "¥0",
            }
        except requests.exceptions.RequestException as e:
            return {
                "prd": f"⚠️ **API 请求失败**\n\n{str(e)}",
                "model": self.model,
                "tokens": 0,
                "cost_estimate": "¥0",
            }

    def save_prd(self, prd_text: str, project_name: str, output_dir: str = ".") -> str:
        """将 PRD 保存到文件。

        Args:
            prd_text: PRD Markdown 文本
            project_name: 项目名称（用于文件名）
            output_dir: 输出目录

        Returns:
            保存的文件路径
        """
        # 从 PRD 中提取项目名称，如果没提取到就用传入的
        name_match = re.search(r"# PRD:\s*(.+)", prd_text)
        if name_match:
            project_name = name_match.group(1).strip()

        # 生成安全的文件名
        safe_name = re.sub(r"[^\w\u4e00-\u9fff\-]", "_", project_name)
        safe_name = re.sub(r"_+", "_", safe_name).strip("_")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"PRD_{safe_name}_{timestamp}.md"

        output_path = Path(output_dir) / filename
        output_path.write_text(prd_text, encoding="utf-8")

        return str(output_path)


def main():
    """CLI 入口"""
    import argparse

    parser = argparse.ArgumentParser(description="CPO Agent — 首席产品官")
    parser.add_argument("brief", nargs="?", help="项目需求描述（如果不提供，进入交互模式）")
    parser.add_argument("--model", default="deepseek-chat", help="LLM 模型")
    parser.add_argument("--output", "-o", default="./prd_output", help="PRD 输出目录")
    parser.add_argument("--temperature", "-t", type=float, default=0.7, help="温度参数")
    args = parser.parse_args()

    agent = CPOAgent(model=args.model)

    if args.brief:
        brief = args.brief
    else:
        print("=" * 50)
        print("🤖 CPO Agent — 首席产品官")
        print("请输入项目需求描述（输入空行结束，Ctrl+D/Ctrl+C 退出）：")
        print("=" * 50)
        lines = []
        try:
            while True:
                line = input()
                if line.strip() == "":
                    break
                lines.append(line)
        except (EOFError, KeyboardInterrupt):
            pass
        brief = "\n".join(lines)

    if not brief.strip():
        print("❌ 未输入任何需求，退出。")
        return

    print("\n🧠 CPO 正在思考并撰写 PRD...\n")
    result = agent.design(brief)

    if result["tokens"] > 0:
        print(f"📊 Token 用量: {result['tokens']} | 估算成本: {result['cost_estimate']}")
    print("\n" + "=" * 50)
    print(result["prd"])

    # 保存 PRD
    os.makedirs(args.output, exist_ok=True)
    path = agent.save_prd(result["prd"], "project", args.output)
    print(f"\n📁 PRD 已保存至: {path}")


if __name__ == "__main__":
    main()
