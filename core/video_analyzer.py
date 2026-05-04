"""
视频理解模块 - 处理编程教学视频分析、笔记生成
"""

import base64
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

import cv2
import numpy as np

from .mimo_client import MiMoClient


SYSTEM_PROMPT = """你是一位专业的编程教学内容分析专家。你的任务是观看编程教学视频的关键帧，然后：

1. 提取视频中的核心知识点
2. 识别代码示例并保留完整代码
3. 总结讲解者的要点和思路
4. 生成结构化的学习笔记
5. 根据视频内容生成配套练习题

输出格式使用 Markdown，结构清晰，适合学生复习使用。
"""


class VideoAnalyzer:
    """视频分析器"""

    def __init__(self, client: MiMoClient, max_frames: int = 10):
        self.client = client
        self.max_frames = max_frames
        self.system_prompt = SYSTEM_PROMPT

    def extract_key_frames(
        self, video_path: str, max_frames: Optional[int] = None
    ) -> list[bytes]:
        """从视频中提取关键帧"""
        max_frames = max_frames or self.max_frames

        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"无法打开视频文件: {video_path}")

        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        duration = total_frames / fps if fps > 0 else 0

        # 均匀采样关键帧
        frame_indices = np.linspace(0, total_frames - 1, max_frames, dtype=int)

        frames = []
        for idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ret, frame = cap.read()
            if ret:
                # 编码为 JPEG 字节
                _, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
                frames.append(buffer.tobytes())

        cap.release()
        return frames

    def analyze_video(
        self,
        video_path: str,
        user_question: str = "请分析这个编程教学视频的内容",
        language: str = "python",
    ) -> str:
        """分析整个视频，生成笔记"""
        frames = self.extract_key_frames(video_path)

        if not frames:
            return "无法从视频中提取帧，请检查视频文件。"

        # 构建包含多帧图片的消息
        user_content = []

        for i, frame_bytes in enumerate(frames):
            b64 = base64.b64encode(frame_bytes).decode("utf-8")
            timestamp = i * (100 // len(frames))  # 估算时间点
            user_content.append(
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{b64}"},
                }
            )

        user_content.append(
            {
                "type": "text",
                "text": f"""这是一个编程教学视频（语言: {language}）的 {len(frames)} 个关键帧。
{user_question}

请生成：
1. 📝 结构化学习笔记（含核心知识点）
2. 💻 视频中出现的代码示例（完整保留）
3. ❓ 3-5 道配套练习题（由易到难）
4. 🎯 学习建议和下一步学习方向""",
            }
        )

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_content},
        ]

        return self.client.chat(messages, max_tokens=8192)

    def generate_quiz_from_video(
        self, video_path: str, num_questions: int = 5, difficulty: str = "mixed"
    ) -> str:
        """基于视频内容生成练习题"""
        frames = self.extract_key_frames(video_path, max_frames=5)

        user_content = []
        for frame_bytes in frames:
            b64 = base64.b64encode(frame_bytes).decode("utf-8")
            user_content.append(
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{b64}"},
                }
            )

        user_content.append(
            {
                "type": "text",
                "text": f"""基于视频内容，生成 {num_questions} 道练习题。
难度要求：{difficulty}

每道题包含：
- 题目描述
- 难度标签（⭐/⭐⭐/⭐⭐⭐）
- 参考答案（隐藏在折叠区域）
- 解题思路提示""",
            }
        )

        messages = [
            {
                "role": "system",
                "content": "你是编程教育专家，擅长设计高质量的编程练习题。",
            },
            {"role": "user", "content": user_content},
        ]

        return self.client.chat(messages, max_tokens=4096)
