"""
代码审查模块 - 逐行分析代码质量
"""

from typing import Optional

from .mimo_client import MiMoClient


REVIEW_SYSTEM_PROMPT = """你是一位资深代码审查专家，擅长分析代码质量、发现潜在问题、提供改进建议。

## 审查维度

1. **正确性** — 逻辑是否正确，边界情况是否处理
2. **可读性** — 命名、注释、代码结构是否清晰
3. **性能** — 是否有性能问题，算法复杂度是否合理
4. **安全性** — 是否有安全漏洞（SQL注入、XSS等）
5. **最佳实践** — 是否遵循语言/框架的最佳实践
6. **可维护性** — 代码是否易于理解和修改

## 输出格式

对每个问题：
- 📍 位置：行号
- 🔴/🟡/🟢 严重程度（红=必须修复，黄=建议修复，绿=可选优化）
- 📝 问题描述
- 💡 修复建议（给出修改后的代码片段）

## 教学导向

对于教学场景的代码审查，除了指出问题，还要：
- 解释为什么这是一个问题
- 给出学习建议
- 推荐相关知识点
"""


class CodeReviewer:
    """代码审查器"""

    def __init__(self, client: MiMoClient):
        self.client = client
        self.system_prompt = REVIEW_SYSTEM_PROMPT

    def review_code(
        self,
        code: str,
        language: str = "python",
        context: str = "",
        teaching_mode: bool = True,
    ) -> str:
        """审查代码"""
        mode_note = ""
        if teaching_mode:
            mode_note = """
这是教学场景的代码审查，除了指出问题，还要：
- 解释每个问题背后的原理
- 给出学习建议和推荐学习的知识点
- 用鼓励的语气，保护学生的学习热情"""

        prompt = f"""请审查以下 {language} 代码：

```{language}
{code}
```

{f"上下文说明: {context}" if context else ""}
{mode_note}

请按以下格式输出：

## 📊 代码质量评分
给出 1-10 分的评分和简短评价

## 🔍 问题清单
按严重程度排列

## ✅ 优点
指出代码中做得好的地方

## 📚 学习建议
推荐下一步学习的内容"""

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt},
        ]

        return self.client.chat(messages, max_tokens=4096)

    def compare_solutions(
        self,
        code_a: str,
        code_b: str,
        language: str = "python",
        problem: str = "",
    ) -> str:
        """对比两种解决方案"""
        prompt = f"""请对比以下两种 {language} 解决方案：
{f"问题描述: {problem}" if problem else ""}

### 方案 A
```{language}
{code_a}
```

### 方案 B
```{language}
{code_b}
```

请从以下维度对比：
1. 正确性
2. 时间/空间复杂度
3. 可读性
4. 健壮性
5. 最终推荐及理由"""

        messages = [
            {
                "role": "system",
                "content": "你是代码评审专家，擅长对比分析不同方案的优劣。",
            },
            {"role": "user", "content": prompt},
        ]

        return self.client.chat(messages, max_tokens=4096)

    def suggest_refactor(
        self, code: str, language: str = "python", goal: str = "可读性和性能"
    ) -> str:
        """建议重构方案"""
        prompt = f"""请对以下 {language} 代码进行重构建议，优化目标: {goal}

```{language}
{code}
```

请给出：
1. 重构后的完整代码
2. 每处修改的说明
3. 修改前后的对比"""

        messages = [
            {
                "role": "system",
                "content": "你是代码重构专家，擅长在保持功能不变的前提下优化代码质量。",
            },
            {"role": "user", "content": prompt},
        ]

        return self.client.chat(messages, max_tokens=4096)
