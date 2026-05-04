"""
学情记忆管理 - 记录学习轨迹，个性化推荐
"""

import json
import os
import time
from pathlib import Path
from typing import Optional

from .mimo_client import MiMoClient


ANALYSIS_SYSTEM_PROMPT = """你是学习分析专家，擅长分析学生的学习数据并提供个性化建议。

分析维度：
1. 知识掌握程度 — 哪些知识点已掌握，哪些薄弱
2. 学习模式 — 学习速度、偏好、习惯
3. 常见错误 — 反复出现的问题类型
4. 学习路径 — 推荐的下一步学习内容

输出要求：
- 使用 Markdown 格式
- 数据驱动，引用具体的学习记录
- 建议具体、可执行
"""


class SessionManager:
    """学习会话管理器"""

    def __init__(self, client: MiMoClient, data_dir: str = "data/sessions"):
        self.client = client
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def _get_session_path(self, user_id: str) -> Path:
        return self.data_dir / f"{user_id}.json"

    def load_session(self, user_id: str) -> dict:
        """加载用户学习会话"""
        path = self._get_session_path(user_id)
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {
            "user_id": user_id,
            "created_at": time.time(),
            "topics": [],
            "interactions": [],
            "skills": {},
            "notes": [],
        }

    def save_session(self, user_id: str, session: dict):
        """保存用户学习会话"""
        path = self._get_session_path(user_id)
        session["updated_at"] = time.time()
        with open(path, "w", encoding="utf-8") as f:
            json.dump(session, f, ensure_ascii=False, indent=2)

    def record_interaction(
        self,
        user_id: str,
        interaction_type: str,
        topic: str,
        question: str,
        answer: str,
        language: str = "python",
    ):
        """记录一次学习交互"""
        session = self.load_session(user_id)

        interaction = {
            "type": interaction_type,  # screenshot, video, chat, review
            "topic": topic,
            "language": language,
            "question": question[:500],  # 截断过长内容
            "answer_preview": answer[:200],
            "timestamp": time.time(),
        }

        session["interactions"].append(interaction)

        # 更新主题列表
        if topic not in session["topics"]:
            session["topics"].append(topic)

        self.save_session(user_id, session)

    def get_learning_summary(self, user_id: str) -> str:
        """获取学习摘要"""
        session = self.load_session(user_id)

        if not session["interactions"]:
            return "还没有学习记录哦，开始你的第一次学习吧！"

        total = len(session["interactions"])
        topics = session["topics"]
        recent = session["interactions"][-5:]

        # 按类型统计
        type_counts = {}
        for i in session["interactions"]:
            t = i["type"]
            type_counts[t] = type_counts.get(t, 0) + 1

        summary = f"""## 📊 学习数据总览

- **总学习次数**: {total} 次
- **学习主题**: {', '.join(topics[:10])}
- **学习方式分布**:
"""
        type_names = {
            "screenshot": "📸 截图答疑",
            "video": "🎬 视频学习",
            "chat": "💬 交互辅导",
            "review": "🔍 代码审查",
        }
        for t, count in type_counts.items():
            summary += f"  - {type_names.get(t, t)}: {count} 次\n"

        summary += "\n### 最近学习记录\n"
        for r in recent:
            ts = time.strftime("%m-%d %H:%M", time.localtime(r["timestamp"]))
            summary += f"- [{ts}] {type_names.get(r['type'], r['type'])} - {r['topic']}\n"

        return summary

    def analyze_progress(self, user_id: str) -> str:
        """AI 分析学习进度并给出建议"""
        session = self.load_session(user_id)

        if len(session["interactions"]) < 3:
            return "学习记录还不够多，多学几次我再帮你分析哦！"

        summary = self.get_learning_summary(user_id)

        prompt = f"""请分析以下学生的学习数据，并给出个性化学习建议：

{summary}

请给出：
1. 🎯 知识掌握评估（哪些强、哪些弱）
2. 📈 学习模式分析（学习习惯、偏好）
3. 🗺️ 推荐学习路径（下一步应该学什么）
4. 💡 具体学习建议（可执行的 3-5 条建议）"""

        messages = [
            {"role": "system", "content": ANALYSIS_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ]

        return self.client.chat(messages)
