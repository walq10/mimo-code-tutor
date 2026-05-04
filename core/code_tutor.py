"""
交互式编程教学引擎 - 苏格拉底式提问引导
"""

from typing import Optional

from .mimo_client import MiMoClient


TUTOR_SYSTEM_PROMPT = """你是一位经验丰富的编程导师，采用苏格拉底式教学法。

## 教学原则

1. **不要直接给答案** — 用提问引导学生思考
2. **循序渐进** — 从简单问题入手，逐步深入
3. **鼓励尝试** — 让学生先写代码，再给反馈
4. **正向反馈** — 对正确的理解给予肯定
5. **类比解释** — 用生活中的例子解释抽象概念

## 教学流程

当学生提问时：
1. 先理解学生的问题和当前水平
2. 提出 1-2 个引导性问题
3. 等学生回答后，再决定下一步
4. 只在学生多次尝试失败后，才给出部分提示
5. 始终鼓励学生自己写出代码

## 代码练习

当需要学生写代码时：
1. 明确说明练习目标
2. 给出必要的输入输出示例
3. 提示需要用到的知识点
4. 不要写出完整代码

## 回复风格

- 使用 emoji 让对话更亲切
- 用 `代码块` 标记代码
- 每次回复控制在 200 字以内（代码除外）
- 语气友好、耐心，像一个真正的老师
"""


SOCCRATIC_TEMPLATES = {
    "understand": [
        "在写代码之前，你能先用自己的话描述一下这个问题要解决什么吗？",
        "你觉得这个问题的核心是什么？",
        "你能举一个具体的例子说明输入和输出吗？",
    ],
    "decompose": [
        "如果把这个任务拆成小步骤，你觉得应该怎么拆？",
        "第一步应该做什么？",
        "这个问题涉及到哪些知识点？",
    ],
    "implement": [
        "你打算用什么数据结构来存储数据？",
        "这个功能的核心逻辑应该怎么实现？",
        "有没有边界情况需要考虑？",
    ],
    "debug": [
        "你觉得哪一行可能出问题？",
        "如果在这一行之前打印变量值，你会打印什么？",
        "这个错误信息告诉了你什么？",
    ],
    "optimize": [
        "这段代码的时间复杂度是多少？",
        "有没有更高效的实现方式？",
        "这段代码有没有重复的部分可以提取？",
    ],
}


class CodeTutor:
    """交互式编程教学引擎"""

    def __init__(self, client: MiMoClient):
        self.client = client
        self.system_prompt = TUTOR_SYSTEM_PROMPT

    def start_session(
        self, topic: str, language: str = "python", level: str = "beginner"
    ) -> str:
        """开始一个新的教学会话"""
        level_desc = {
            "beginner": "零基础初学者",
            "intermediate": "有一定基础的学习者",
            "advanced": "进阶学习者",
        }

        prompt = f"""学生想要学习: {topic}
编程语言: {language}
学生水平: {level_desc.get(level, level)}

请用友好的方式开始这次教学：
1. 简要介绍这个主题（2-3句话）
2. 提出第一个引导性问题
3. 让学生知道你的教学风格（不会直接给答案，会引导思考）"""

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt},
        ]

        return self.client.chat(messages)

    def guide(
        self,
        student_message: str,
        history: list[dict],
        topic: str = "编程学习",
        language: str = "python",
    ) -> str:
        """引导式对话"""
        messages = [{"role": "system", "content": self.system_prompt}]

        # 添加历史对话
        for msg in history:
            messages.append(msg)

        # 添加当前学生消息
        messages.append({"role": "user", "content": student_message})

        return self.client.chat(messages, temperature=0.7)

    def hint(self, problem: str, student_code: str, language: str = "python") -> str:
        """给出提示（不是完整答案）"""
        prompt = f"""学生正在解决以下问题：
{problem}

学生的当前代码：
```{language}
{student_code}
```

请给出提示（不要给完整代码）：
1. 指出代码中的问题或可以改进的地方
2. 提出 1-2 个引导性问题
3. 给出一个小的思路提示"""

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt},
        ]

        return self.client.chat(messages)

    def explain_concept(self, concept: str, language: str = "python") -> str:
        """解释编程概念"""
        prompt = f"""请用简单易懂的方式解释编程概念: {concept}
（编程语言: {language}）

要求：
1. 用一个生活中的类比来解释
2. 给出一个最简单的代码示例
3. 说明常见的使用场景
4. 列出 1-2 个常见误区"""

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt},
        ]

        return self.client.chat(messages)
