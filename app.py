"""
MiMo Code Tutor - AI 编程教学助手
基于 Xiaomi MiMo-V2.5 全模态能力

主应用入口 - Gradio Web UI
"""

import os
import uuid
import tempfile
from pathlib import Path

import gradio as gr
from dotenv import load_dotenv

from core.mimo_client import MiMoClient
from core.image_analyzer import ImageAnalyzer
from core.video_analyzer import VideoAnalyzer
from core.code_tutor import CodeTutor
from core.code_reviewer import CodeReviewer
from core.session_manager import SessionManager

load_dotenv()

# 初始化核心模块
mimo_client = MiMoClient()
image_analyzer = ImageAnalyzer(mimo_client)
video_analyzer = VideoAnalyzer(mimo_client)
code_tutor = CodeTutor(mimo_client)
code_reviewer = CodeReviewer(mimo_client)
session_manager = SessionManager(mimo_client)

# 用户会话 ID 管理
user_sessions = {}


def get_user_id(request: gr.Request) -> str:
    """获取或创建用户 ID"""
    if request and request.headers.get("x-forwarded-for"):
        ip = request.headers["x-forwarded-for"].split(",")[0].strip()
    elif request and request.client:
        ip = request.client.host
    else:
        ip = "anonymous"

    if ip not in user_sessions:
        user_sessions[ip] = str(uuid.uuid4())[:8]
    return user_sessions[ip]


# ============================================================
# Tab 1: 📸 截图答疑
# ============================================================

def screenshot_qa(image, question, history, request: gr.Request):
    """截图答疑功能"""
    if image is None:
        return history, "请先上传一张截图 📸"

    user_id = get_user_id(request)

    # 分析截图
    if not question or question.strip() == "":
        question = "请分析这张截图中的代码内容"

    answer = image_analyzer.analyze_screenshot(
        image_path=image,
        user_question=question,
        history=history,
    )

    # 记录学习交互
    session_manager.record_interaction(
        user_id=user_id,
        interaction_type="screenshot",
        topic="截图答疑",
        question=question,
        answer=answer,
    )

    # 更新对话历史
    history = history or []
    history.append({"role": "user", "content": f"[📸 截图] {question}"})
    history.append({"role": "assistant", "content": answer})

    return history, ""


# ============================================================
# Tab 2: 🎬 视频学习
# ============================================================

def video_learn(video, question, language, request: gr.Request):
    """视频学习功能"""
    if video is None:
        return "请先上传一个视频 🎬"

    user_id = get_user_id(request)

    # 保存上传的视频到临时文件
    if isinstance(video, str):
        video_path = video
    else:
        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tmp:
            tmp.write(video.read())
            video_path = tmp.name

    # 分析视频
    result = video_analyzer.analyze_video(
        video_path=video_path,
        user_question=question or "请分析这个编程教学视频的内容",
        language=language,
    )

    # 记录学习交互
    session_manager.record_interaction(
        user_id=user_id,
        interaction_type="video",
        topic=f"视频学习-{language}",
        question=question or "视频分析",
        answer=result,
        language=language,
    )

    return result


# ============================================================
# Tab 3: 💬 交互式辅导
# ============================================================

def tutor_chat(message, history, topic, language, level, request: gr.Request):
    """交互式辅导"""
    user_id = get_user_id(request)

    if not history or len(history) == 0:
        # 第一次对话，开始新会话
        response = code_tutor.start_session(topic, language, level)
        history = [{"role": "assistant", "content": response}]
        return history, ""

    # 继续对话
    response = code_tutor.guide(
        student_message=message,
        history=history,
        topic=topic,
        language=language,
    )

    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": response})

    # 记录学习交互
    session_manager.record_interaction(
        user_id=user_id,
        interaction_type="chat",
        topic=topic,
        question=message,
        answer=response,
        language=language,
    )

    return history, ""


# ============================================================
# Tab 4: 🔍 代码审查
# ============================================================

def review_code(code, language, context, teaching_mode, request: gr.Request):
    """代码审查功能"""
    if not code or code.strip() == "":
        return "请粘贴需要审查的代码 🔍"

    user_id = get_user_id(request)

    result = code_reviewer.review_code(
        code=code,
        language=language,
        context=context,
        teaching_mode=teaching_mode,
    )

    # 记录学习交互
    session_manager.record_interaction(
        user_id=user_id,
        interaction_type="review",
        topic=f"代码审查-{language}",
        question=code[:200],
        answer=result,
        language=language,
    )

    return result


# ============================================================
# Tab 5: 📊 学情分析
# ============================================================

def show_learning_summary(request: gr.Request):
    """显示学习摘要"""
    user_id = get_user_id(request)
    return session_manager.get_learning_summary(user_id)


def analyze_progress(request: gr.Request):
    """AI 分析学习进度"""
    user_id = get_user_id(request)
    return session_manager.analyze_progress(user_id)


# ============================================================
# 自定义 CSS
# ============================================================

CUSTOM_CSS = """
.main-title {
    text-align: center;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 2.5em;
    font-weight: bold;
    margin-bottom: 0.3em;
}
.subtitle {
    text-align: center;
    color: #666;
    font-size: 1.1em;
    margin-bottom: 2em;
}
.feature-card {
    border: 1px solid #e0e0e0;
    border-radius: 12px;
    padding: 16px;
    margin: 8px 0;
}
footer { display: none !important; }
"""


# ============================================================
# 构建 Gradio UI
# ============================================================

def build_app():
    with gr.Blocks(
        title="MiMo Code Tutor 🎓",
    ) as app:


        gr.HTML('<div class="main-title">MiMo Code Tutor 🎓</div>')
        gr.HTML(
            '<div class="subtitle">基于 Xiaomi MiMo-V2.5 全模态能力的 AI 编程教学助手</div>'
        )

        with gr.Tabs():
            # ---- Tab 1: 截图答疑 ----
            with gr.Tab("📸 截图答疑"):
                gr.Markdown("上传代码截图或报错截图，AI 会识别内容并引导你理解问题。")

                with gr.Row():
                    with gr.Column(scale=1):
                        screenshot_img = gr.Image(
                            label="上传截图",
                            type="filepath",
                            height=300,
                        )
                        screenshot_question = gr.Textbox(
                            label="你的问题（可选）",
                            placeholder="例如：这个报错是什么意思？",
                            lines=2,
                        )
                        screenshot_btn = gr.Button("🔍 分析截图", variant="primary")

                    with gr.Column(scale=2):
                        screenshot_chatbot = gr.Chatbot(
                            label="对话",
                            height=500,
                                                    )

                screenshot_btn.click(
                    fn=screenshot_qa,
                    inputs=[screenshot_img, screenshot_question, screenshot_chatbot],
                    outputs=[screenshot_chatbot, screenshot_question],
                )

            # ---- Tab 2: 视频学习 ----
            with gr.Tab("🎬 视频学习"):
                gr.Markdown("上传编程教学视频，自动生成学习笔记和练习题。")

                with gr.Row():
                    with gr.Column(scale=1):
                        video_input = gr.Video(label="上传视频", height=300)
                        video_question = gr.Textbox(
                            label="想了解什么（可选）",
                            placeholder="例如：帮我总结这个视频的核心知识点",
                            lines=2,
                        )
                        video_language = gr.Dropdown(
                            label="编程语言",
                            choices=["python", "javascript", "java", "c++", "go", "rust"],
                            value="python",
                        )
                        video_btn = gr.Button("📝 生成笔记", variant="primary")

                    with gr.Column(scale=2):
                        video_output = gr.Markdown(label="学习笔记", height=500)

                video_btn.click(
                    fn=video_learn,
                    inputs=[video_input, video_question, video_language],
                    outputs=[video_output],
                )

            # ---- Tab 3: 交互式辅导 ----
            with gr.Tab("💬 交互式辅导"):
                gr.Markdown("和 AI 导师对话，用苏格拉底式提问法学习编程。")

                with gr.Row():
                    with gr.Column(scale=3):
                        tutor_chatbot = gr.Chatbot(
                            label="对话",
                            height=500,
                        )
                        tutor_msg = gr.Textbox(
                            label="输入消息",
                            placeholder="输入你的问题或回答...",
                            lines=2,
                        )
                        tutor_btn = gr.Button("📤 发送", variant="primary")

                    with gr.Column(scale=1):
                        tutor_topic = gr.Textbox(
                            label="学习主题",
                            value="Python 基础",
                            lines=1,
                        )
                        tutor_lang = gr.Dropdown(
                            label="编程语言",
                            choices=["python", "javascript", "java", "c++", "go", "rust"],
                            value="python",
                        )
                        tutor_level = gr.Dropdown(
                            label="学习水平",
                            choices=[
                                ("零基础", "beginner"),
                                ("有基础", "intermediate"),
                                ("进阶", "advanced"),
                            ],
                            value="beginner",
                        )

                tutor_btn.click(
                    fn=tutor_chat,
                    inputs=[
                        tutor_msg,
                        tutor_chatbot,
                        tutor_topic,
                        tutor_lang,
                        tutor_level,
                    ],
                    outputs=[tutor_chatbot, tutor_msg],
                )

            # ---- Tab 4: 代码审查 ----
            with gr.Tab("🔍 代码审查"):
                gr.Markdown("粘贴你的代码，AI 会逐行分析并给出改进建议。")

                with gr.Row():
                    with gr.Column(scale=1):
                        review_code_input = gr.Code(
                            label="粘贴代码",
                            language="python",
                            lines=20,
                        )
                        review_lang = gr.Dropdown(
                            label="编程语言",
                            choices=["python", "javascript", "java", "c++", "go", "rust"],
                            value="python",
                        )
                        review_context = gr.Textbox(
                            label="代码说明（可选）",
                            placeholder="这段代码的用途是什么？",
                            lines=2,
                        )
                        review_teaching = gr.Checkbox(
                            label="教学模式（更详细的解释）",
                            value=True,
                        )
                        review_btn = gr.Button("🔍 开始审查", variant="primary")

                    with gr.Column(scale=1):
                        review_output = gr.Markdown(label="审查结果", height=600)

                review_btn.click(
                    fn=review_code,
                    inputs=[
                        review_code_input,
                        review_lang,
                        review_context,
                        review_teaching,
                    ],
                    outputs=[review_output],
                )

            # ---- Tab 5: 学情分析 ----
            with gr.Tab("📊 学情分析"):
                gr.Markdown("查看你的学习数据和 AI 个性化建议。")

                with gr.Row():
                    summary_btn = gr.Button("📊 查看学习数据", variant="secondary")
                    analyze_btn = gr.Button("🤖 AI 分析建议", variant="primary")

                learning_output = gr.Markdown(label="学情分析", height=600)

                summary_btn.click(fn=show_learning_summary, outputs=[learning_output])
                analyze_btn.click(fn=analyze_progress, outputs=[learning_output])

        # 页脚
        gr.HTML("""
        <div style="text-align: center; margin-top: 2em; padding: 1em; color: #999; font-size: 0.85em;">
            Powered by <a href="https://mimo.xiaomi.com" target="_blank">Xiaomi MiMo-V2.5</a>
            &nbsp;|&nbsp;
            <a href="https://100t.xiaomimimo.com" target="_blank">MiMo Orbit 百万亿 Token 激励计划</a>
            &nbsp;|&nbsp;
            MIT License
        </div>
        """)

    return app


# ============================================================
# 启动入口
# ============================================================

if __name__ == "__main__":
    app = build_app()
    app.launch(
        server_name=os.getenv("APP_HOST", "0.0.0.0"),
        server_port=int(os.getenv("APP_PORT", "7860")),
        share=False,
        show_error=True,
        css=CUSTOM_CSS,
        theme=gr.themes.Soft(),
    )
