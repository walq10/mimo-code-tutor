"""
图像理解模块 - 处理截图识别、代码 OCR、报错分析
"""

import re
from pathlib import Path
from typing import Optional

from .mimo_client import MiMoClient


SYSTEM_PROMPT = """你是一位专业的编程教学助手，擅长从截图中识别和理解代码、错误信息、IDE界面等。

你的职责：
1. 精确识别截图中的代码内容（支持各种编程语言）
2. 识别并解读错误信息、堆栈跟踪
3. 分析 IDE 界面元素（行号、文件名、终端输出等）
4. 用清晰、友好的语言解释问题，并引导学生思考

回复格式要求：
- 先说"我看到..."描述截图内容
- 然后分析问题所在
- 最后用引导式提问帮助学生理解（不要直接给答案）
"""


class ImageAnalyzer:
    """图像分析器"""

    def __init__(self, client: MiMoClient):
        self.client = client
        self.system_prompt = SYSTEM_PROMPT

    def analyze_screenshot(
        self,
        image_path: Optional[str] = None,
        image_base64: Optional[str] = None,
        user_question: str = "请分析这张截图中的内容",
        history: Optional[list[dict]] = None,
    ) -> str:
        """分析代码/报错截图"""
        return self.client.vision_chat(
            prompt=user_question,
            image_path=image_path,
            image_base64=image_base64,
            history=history,
            system_prompt=self.system_prompt,
        )

    def extract_code_from_screenshot(
        self,
        image_path: Optional[str] = None,
        image_base64: Optional[str] = None,
    ) -> str:
        """从截图中提取代码文本"""
        prompt = """请精确提取截图中的所有代码内容，保持原始格式和缩进。
只输出代码本身，不要添加任何解释。
如果截图中包含多个代码块，请用注释分隔。"""

        return self.client.vision_chat(
            prompt=prompt,
            image_path=image_path,
            image_base64=image_base64,
            system_prompt="你是一个精确的代码 OCR 工具，只输出识别到的代码文本。",
        )

    def analyze_error(
        self,
        image_path: Optional[str] = None,
        image_base64: Optional[str] = None,
        language: str = "python",
    ) -> str:
        """分析报错截图"""
        prompt = f"""请分析这张截图中的错误信息，针对 {language} 编程：

1. 错误类型和完整信息
2. 出错的代码位置
3. 错误原因分析
4. 修复建议（但不要直接给出完整代码，引导学生自己修复）"""

        return self.client.vision_chat(
            prompt=prompt,
            image_path=image_path,
            image_base64=image_base64,
            system_prompt=self.system_prompt,
        )
