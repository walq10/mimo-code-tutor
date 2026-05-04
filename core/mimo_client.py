"""
MiMo API Client - 封装 MiMo-V2.5 的 OpenAI 兼容接口
"""

import base64
import os
from pathlib import Path
from typing import Optional

import httpx
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class MiMoClient:
    """MiMo API 客户端，兼容 OpenAI SDK"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv("MIMO_API_KEY", "")
        self.base_url = base_url or os.getenv(
            "MIMO_BASE_URL", "https://api.xiaomimimo.com/v1"
        )
        self.model = model or os.getenv("MIMO_MODEL", "xiaomi/mimo-v2.5-pro")

        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            http_client=httpx.Client(timeout=120.0),
        )

    def chat(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 4096,
        stream: bool = False,
    ) -> str:
        """发送聊天请求"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=stream,
        )

        if stream:
            return response  # 返回流式对象，由调用方处理

        return response.choices[0].message.content

    def chat_stream(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ):
        """流式聊天"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )
        for chunk in response:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    def encode_image(self, image_path: str) -> str:
        """将图片编码为 base64"""
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

    def encode_image_bytes(self, image_bytes: bytes) -> str:
        """将图片字节编码为 base64"""
        return base64.b64encode(image_bytes).decode("utf-8")

    def vision_chat(
        self,
        prompt: str,
        image_path: Optional[str] = None,
        image_base64: Optional[str] = None,
        history: Optional[list[dict]] = None,
        system_prompt: Optional[str] = None,
    ) -> str:
        """多模态对话（支持图片+文本）"""
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        if history:
            messages.extend(history)

        # 构建用户消息
        user_content = []

        if image_path or image_base64:
            if image_path:
                b64 = self.encode_image(image_path)
            else:
                b64 = image_base64

            user_content.append(
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{b64}"},
                }
            )

        user_content.append({"type": "text", "text": prompt})
        messages.append({"role": "user", "content": user_content})

        return self.chat(messages)
