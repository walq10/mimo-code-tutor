# MiMo Code Tutor 🎓💻

基于 **Xiaomi MiMo-V2.5** 全模态能力的 AI 编程教学助手。

> 让 AI 看懂你的代码、截图、视频，手把手教你编程。

## ✨ 核心功能

| 功能 | MiMo 能力 | 说明 |
|------|-----------|------|
| 📸 截图答疑 | 多模态理解 | 上传代码截图/报错截图，AI 精准识别并讲解 |
| 🎬 视频笔记 | 视频理解 | 上传编程教学视频，自动生成知识点笔记 + 练习题 |
| 💬 交互式辅导 | Agent + 长上下文 | 苏格拉底式提问引导思考，不是直接给答案 |
| 📊 学情分析 | 长上下文记忆 | 记录学习轨迹，个性化推荐学习路径 |
| 🔍 代码审查 | Coding 能力 | 逐行分析代码，指出 bug、优化建议、最佳实践 |

## 🏗️ 技术架构

```
┌─────────────────────────────────────────────┐
│              Frontend (Gradio)               │
│   截图上传 │ 视频上传 │ 对话界面 │ 学情面板   │
└──────────────────┬──────────────────────────┘
                   │
┌──────────────────▼──────────────────────────┐
│            Core Engine (Python)              │
│  ┌──────────┐ ┌──────────┐ ┌──────────────┐ │
│  │ 图像理解  │ │ 视频理解  │ │ 代码分析引擎 │ │
│  └────┬─────┘ └────┬─────┘ └──────┬───────┘ │
│       └────────────┼──────────────┘         │
│              ┌─────▼─────┐                  │
│              │ MiMo API  │                  │
│              │  Client    │                  │
│              └───────────┘                  │
└─────────────────────────────────────────────┘
```

## 🚀 快速开始

### 环境要求

- Python 3.10+
- MiMo API Key（[获取地址](https://platform.xiaomimimo.com)）

### 安装

```bash
git clone https://github.com/yourname/mimo-code-tutor.git
cd mimo-code-tutor
pip install -r requirements.txt
```

### 配置

```bash
cp .env.example .env
# 编辑 .env，填入你的 MiMo API Key
```

### 运行

```bash
python app.py
```

访问 `http://localhost:7860` 即可使用。

## 📖 使用场景

### 场景 1：截图答疑

学生在学习 Python 时遇到报错，直接截图上传：

```
👤 上传截图：[TypeError: cannot unpack non-iterable int object]
👤 "这个错误是什么意思？"

🤖 我看到你的代码在第 15 行尝试对一个整数进行解包操作。
   问题出在 `a, b = get_data()` 这里——`get_data()` 返回的是
   一个 int，而不是 tuple 或 list。
   
   让我问你几个问题帮你理解：
   1. 你知道 Python 中哪些类型可以被解包吗？
   2. 你能看一下 `get_data()` 函数的返回值是什么吗？
```

### 场景 2：视频学习笔记

上传一段 10 分钟的 Python 教学视频：

```
👤 上传：Python装饰器教程.mp4

🤖 📝 视频笔记已生成：

   ## 核心知识点
   1. 装饰器本质是高阶函数（接收函数作为参数）
   2. @语法糖是 `func = decorator(func)` 的简写
   3. 常见应用：日志、权限校验、缓存
   
   ## 关键代码示例
   [视频中出现的代码片段已提取]
   
   ## 配套练习题
   1. 编写一个计时装饰器...
   2. 编写一个重试装饰器...
```

### 场景 3：交互式辅导

```
👤 "帮我写一个快速排序"

🤖 在我直接写代码之前，我想先引导你思考几个问题：
   1. 快速排序的核心思想是什么？
   2. 什么是 pivot（基准值）？怎么选？
   3. partition 过程是怎么工作的？
   
   你先试着回答看看？这样你才能真正理解它。
```

## 📁 项目结构

```
mimo-code-tutor/
├── app.py                 # Gradio 主应用
├── core/
│   ├── __init__.py
│   ├── mimo_client.py     # MiMo API 封装
│   ├── image_analyzer.py  # 图像理解模块
│   ├── video_analyzer.py  # 视频理解模块
│   ├── code_tutor.py      # 交互式教学引擎
│   ├── code_reviewer.py   # 代码审查模块
│   └── session_manager.py # 学情记忆管理
├── prompts/
│   ├── tutor_system.txt   # 教学系统提示词
│   ├── socratic.txt       # 苏格拉底式提问模板
│   └── review.txt         # 代码审查提示词
├── static/
│   └── style.css          # 自定义样式
├── examples/
│   ├── screenshots/       # 示例截图
│   └── videos/            # 示例视频
├── requirements.txt
├── .env.example
├── LICENSE
└── README.md
```

## 🔧 API 用量估算

| 场景 | 单次 Token 消耗 | 日均调用 | 日均消耗 |
|------|-----------------|----------|----------|
| 截图答疑 | ~5,000 Token | 200 次 | ~100 万 |
| 视频笔记（10min） | ~50,000 Token | 50 次 | ~250 万 |
| 交互式辅导 | ~8,000 Token | 300 次 | ~240 万 |
| 代码审查 | ~15,000 Token | 100 次 | ~150 万 |
| **日均总计** | | | **~740 万 Token** |

> 预计 100 名日活用户可稳定消耗 **7 亿+ Token/月**，充分利用激励额度。

## 📄 License

MIT License - 自由使用、修改和分发。

## 🙏 致谢

- [Xiaomi MiMo](https://mimo.xiaomi.com/) - 提供强大的全模态大模型能力
- [MiMo Orbit 计划](https://100t.xiaomimimo.com) - 百万亿 Token 创造者激励
