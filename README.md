# 个人网站 · 王晗鹭

> 🦊 AI 产品测试工程师个人展示网站 — 简历 · 作品集 · 荣誉

## 🌐 在线访问

部署到 GitHub Pages 后，访问地址：
```
https://<你的GitHub用户名>.github.io/<仓库名>/
```

## 🚀 部署指南（GitHub Pages）

### 方法一：通过 GitHub 网页

1. 在 GitHub 新建一个**公开仓库**（如 `resume`）
2. 上传 `index.html`、`style.css`、`script.js` 三个文件到仓库根目录
3. 进入仓库 → **Settings** → **Pages**
4. 在 "Source" 中选择 `main` 分支，根目录 `/ (root)`，点击 **Save**
5. 等待 1-2 分钟，页面顶部会显示你的网站地址

### 方法二：通过 Git 命令行

```bash
# 在本目录下执行
git init
git add index.html style.css script.js
git commit -m "个人简历网站"

# 关联你的 GitHub 仓库（替换为你的仓库地址）
git remote add origin https://github.com/<你的用户名>/<仓库名>.git
git branch -M main
git push -u origin main
```

然后在仓库 Settings → Pages 中启用 GitHub Pages。

## 📁 文件说明

| 文件 | 说明 |
|------|------|
| `index.html` | 网站主页，含简历、作品集、荣誉 |
| `style.css` | 暖色调样式，响应式设计 |
| `script.js` | 滚动动画、打字效果、移动端菜单 |

## 🎨 设计风格

- **配色：** 暖色调 — 奶油白 + 陶土橙 + 蜜桃色
- **字体：** Noto Sans SC（思源黑体）
- **特性：** 响应式 / 滚动动画 / 打字机效果 / 移动端适配

---

# AI 应用开发项目集

> 大模型应用开发学习项目，包含聊天助手、RAG知识库、Agent工具调用。

## 🔧 技术栈

Python | Streamlit | LangChain | FAISS | DeepSeek API | Function Calling

## 📁 项目列表

### 1. 🤖 智能聊天助手 (`app.py`)
- 基于 DeepSeek 大模型的网页聊天应用
- 支持流式输出，多轮对话
- 可切换 System Prompt 实现角色扮演、翻译等功能

**运行：**
```bash
streamlit run app.py
```

### 2. 📚 RAG 知识库问答 (`rag_app.py`)
- 上传 PDF，自动解析、切分、向量化存储
- 用户提问时检索相关文档片段，基于文档生成回答
- 引用来源，避免模型幻觉

**技术点：** PyPDFLoader → RecursiveCharacterTextSplitter → BGE Embedding → FAISS 向量检索 → DeepSeek 生成

**运行：**
```bash
streamlit run rag_app.py
```

### 3. 🤖 智能 Agent 助手 (`agent_app.py`)
- 模型自主判断是否需要调用工具
- 实现 ReAct（思考→行动→观察→回答）模式
- 内置工具：查时间、算数学、统计字数

**技术点：** Function Calling / Tool Use / Agent 循环

**运行：**
```bash
streamlit run agent_app.py
```

### 4. 🔮 手势塔罗牌占卜 (`tarot_app.py`)
- 摄像头手势交互（张手=洗牌、食指=抽牌、握拳=确认、滑动=浏览）
- 78张完整塔罗牌（22张大阿尔卡纳 + 56张小阿尔卡纳）
- 5种经典牌阵：单张、三张(过去现在未来)、凯尔特十字、关系牌阵、马蹄牌阵
- CSS纯几何图案卡面，无需外部图片
- DeepSeek AI 流式深度解读
- 支持无摄像头降级方案（鼠标点击操作）

**技术点：** MediaPipe Hands 手势识别 / streamlit-webrtc 实时视频 / 状态机架构

**运行：**
```bash
streamlit run tarot_app.py
```

**依赖：**
```bash
pip install streamlit-webrtc mediapipe opencv-python-headless
```

## 🚀 快速开始

```bash
pip install openai streamlit langchain langchain-community faiss-cpu pypdf sentence-transformers

# 塔罗牌占卜额外依赖（手势识别 + 摄像头）
pip install streamlit-webrtc mediapipe opencv-python-headless

# 设置 API Key（或直接修改代码中的 api_key）
# 推荐使用 DeepSeek：platform.deepseek.com 注册获取

streamlit run app.py        # 聊天助手
streamlit run rag_app.py    # RAG 知识库
streamlit run agent_app.py  # Agent 工具调用
streamlit run tarot_app.py  # 手势塔罗牌占卜
```

## 📝 学习笔记

- **RAG 三阶段：** 检索(Retrieve) → 增强(Augment) → 生成(Generate)
- **Agent 模式：** 思考 → 行动 → 观察 → 回答 (ReAct)
- **Prompt Engineering：** System Prompt 控制角色和输出格式
- **Embedding：** 将文本转为向量，用余弦相似度做语义搜索
