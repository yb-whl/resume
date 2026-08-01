"""
个人知识库问答系统 — 基于 RAG（检索增强生成）
技术栈：Streamlit + LangChain + FAISS + DeepSeek
"""
import streamlit as st
import os
import tempfile
from openai import OpenAI
from dotenv import load_dotenv
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

load_dotenv()

# ========== 国内用户：使用 HuggingFace 镜像 ==========
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

# ========== 初始化 ==========
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

# 缓存 Embedding 模型（第一次下载 ~80MB，之后秒加载）
@st.cache_resource
def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name="BAAI/bge-small-zh-v1.5",  # 中文优化模型
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )

# ========== 页面 ==========
st.set_page_config(page_title="个人知识库问答", page_icon="📚")
st.title("📚 个人知识库问答系统")
st.caption("上传 PDF → 自动学习 → 基于文档回答")

# ========== 侧边栏 ==========
with st.sidebar:
    st.header("📄 文档管理")

    if "vectorstore" not in st.session_state:
        st.session_state.vectorstore = None
    if "uploaded_files" not in st.session_state:
        st.session_state.uploaded_files = []

    uploaded_files = st.file_uploader(
        "上传 PDF 文档",
        type="pdf",
        accept_multiple_files=True
    )

    if st.button("🔨 处理文档", type="primary"):
        if not uploaded_files:
            st.warning("请先上传PDF文件")
        else:
            all_docs = []

            with st.status("处理文档中...") as status:
                for uploaded_file in uploaded_files:
                    st.write(f"📖 读取: {uploaded_file.name}")
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                        tmp.write(uploaded_file.getvalue())
                        tmp_path = tmp.name

                    loader = PyPDFLoader(tmp_path)
                    docs = loader.load()
                    st.write(f"   → 提取了 {len(docs)} 页")
                    os.unlink(tmp_path)
                    all_docs.extend(docs)

                st.write("✂️ 切分文档...")
                text_splitter = RecursiveCharacterTextSplitter(
                    chunk_size=500,
                    chunk_overlap=50,
                )
                chunks = text_splitter.split_documents(all_docs)
                st.write(f"   → 切分为 {len(chunks)} 个片段")

                st.write("🧮 向量化存储（首次需下载模型，约400MB，仅一次）...")
                embeddings = get_embeddings()
                st.session_state.vectorstore = FAISS.from_documents(
                    documents=chunks,
                    embedding=embeddings,
                )
                st.session_state.uploaded_files = [f.name for f in uploaded_files]

            st.success(f"✅ 处理完成！共 {len(chunks)} 个知识片段")

    if st.session_state.uploaded_files:
        st.divider()
        st.write("**已加载文档：**")
        for fname in st.session_state.uploaded_files:
            st.write(f"  📎 {fname}")

# ========== 主区域 ==========
if "rag_messages" not in st.session_state:
    st.session_state.rag_messages = []

for msg in st.session_state.rag_messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if "sources" in msg:
            with st.expander("📎 参考来源"):
                for s in msg["sources"]:
                    st.caption(f"• {s}")

if prompt := st.chat_input("基于文档提问..."):
    with st.chat_message("user"):
        st.write(prompt)
    st.session_state.rag_messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        if st.session_state.vectorstore is None:
            st.warning("请先在左侧上传文档")
            reply = "请先上传PDF文档，我才能基于文档回答哦"
            sources = []
        else:
            # 1️⃣ 检索
            with st.spinner("🔍 检索相关文档..."):
                relevant_docs = st.session_state.vectorstore.similarity_search(prompt, k=3)

            context = "\n\n".join([d.page_content for d in relevant_docs])
            sources = [d.page_content[:80] + "..." for d in relevant_docs]

            # 2️⃣ + 3️⃣ 增强 + 生成
            system_prompt = f"""你是一个知识库助手。请根据以下参考文档回答用户问题。

参考文档：
{context}

规则：
- 根据参考文档回答，不要编造
- 如果文档中没有相关信息，诚实说"文档中未找到相关内容"
- 回答要具体，尽可能引用文档中的细节"""

            with st.spinner("💡 生成回答..."):
                response = client.chat.completions.create(
                    model="deepseek-chat",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt},
                    ],
                    stream=True,
                )

            reply = st.write_stream(response)

            with st.expander("📎 参考来源"):
                for i, s in enumerate(sources, 1):
                    st.caption(f"[{i}] {s}")

        st.session_state.rag_messages.append({
            "role": "assistant",
            "content": reply,
            "sources": sources
        })
