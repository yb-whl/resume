"""
RAG 学习脚本 —— 每一步都打印出来给你看
找一份 PDF 放在同目录下，比如 test.pdf，然后运行：
    python rag_learn.py
"""
import os
from openai import OpenAI
from dotenv import load_dotenv
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv()
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

print("=" * 60)
print("📚 RAG 逐步学习 —— 每一步的数据长什么样")
print("=" * 60)

# ========================================
# 第1步：加载 PDF
# ========================================
print("\n" + "━" * 60)
print("🔵 第1步：加载 PDF 文档")
print("━" * 60)

# 改这里：把 test.pdf 换成你的 PDF 文件名
PDF_FILE = "test.pdf"

loader = PyPDFLoader(PDF_FILE)
pages = loader.load()

print(f"文档页数: {len(pages)}")
print(f"\n📄 第1页内容预览（前200字）:")
print(pages[0].page_content[:200])
print(f"\n📄 第1页的元数据: {pages[0].metadata}")

# ========================================
# 第2步：切分文档
# ========================================
print("\n" + "━" * 60)
print("🔵 第2步：切分文档为小块")
print("━" * 60)

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,      # 每块最多500个字符
    chunk_overlap=50,    # 相邻两块重叠50个字符
    separators=["\n\n", "\n", "。", ".", " ", ""]  # 优先在段落/句子边界切
)
chunks = text_splitter.split_documents(pages)

print(f"原始 {len(pages)} 页 → 切成了 {len(chunks)} 个片段")
print(f"\n📦 第1个片段（共{len(chunks)}个）:")
print(f"   内容: {chunks[0].page_content[:150]}...")
print(f"\n📦 第2个片段:")
print(f"   内容: {chunks[1].page_content[:150]}...")

# 展示 overlap 的效果
if len(chunks) >= 2:
    # 找两块的结尾和开头是否重叠
    c1_end = chunks[0].page_content[-50:]
    c2_start = chunks[1].page_content[:50]
    print(f"\n🔍 overlap 演示：")
    print(f"   第1块结尾: ...{c1_end}")
    print(f"   第2块开头: {c2_start}...")

# ========================================
# 第3步：向量化 Embedding
# ========================================
print("\n" + "━" * 60)
print("🔵 第3步：向量化（Embedding）— 把文字变成数字")
print("━" * 60)

embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-small-zh-v1.5",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

# 演示：一句话变成向量
demo_text = "人工智能正在改变世界"
demo_vector = embeddings.embed_query(demo_text)
print(f'原文: "{demo_text}"')
print(f"向量维度: {len(demo_vector)}")
print(f"向量前10个数字: {demo_vector[:10]}")

# 演示：两句话的相似度
text_a = "我喜欢吃苹果"
text_b = "水果里面我最爱苹果"
text_c = "今天天气很不错"

vec_a = embeddings.embed_query(text_a)
vec_b = embeddings.embed_query(text_b)
vec_c = embeddings.embed_query(text_c)

# 余弦相似度：点积（因为 normalize_embeddings=True）
import numpy as np
sim_ab = np.dot(vec_a, vec_b)
sim_ac = np.dot(vec_a, vec_c)

print(f"\n🔍 语义相似度对比：")
print(f'  "{text_a}"')
print(f'  "{text_b}"  → 相似度: {sim_ab:.4f}  (高，都是说苹果)')
print(f'  "{text_c}"  → 相似度: {sim_ac:.4f}  (低，说的是天气)')

# ========================================
# 第4步：存储到向量库
# ========================================
print("\n" + "━" * 60)
print("🔵 第4步：存入向量库 FAISS")
print("━" * 60)

vectorstore = FAISS.from_documents(documents=chunks, embedding=embeddings)
print(f"向量库已建立，包含 {len(chunks)} 个向量")
print(f"每个向量维度: {len(demo_vector)}")

# ========================================
# 第5步：检索
# ========================================
print("\n" + "━" * 60)
print("🔵 第5步：检索 — 根据问题找最相关的片段")
print("━" * 60)

question = input("\n❓ 请输入你想问的问题（基于文档内容）: ")

# 检索
results = vectorstore.similarity_search_with_score(question, k=3)

print(f"\n检索到 {len(results)} 个最相关的片段：")
for i, (doc, score) in enumerate(results, 1):
    # FAISS 返回的是 L2 距离，分数越小越相关
    print(f"\n📎 第{i}名（相似度得分: {score:.4f}，越小越相关）:")
    print(f"   内容: {doc.page_content[:120]}...")

# ========================================
# 第6步：拼接 Prompt + 生成回答
# ========================================
print("\n" + "━" * 60)
print("🔵 第6步：增强 + 生成 — 把文档拼进 Prompt，模型回答")
print("━" * 60)

context = "\n\n".join([doc.page_content for doc, _ in results])

print("📝 最终发给模型的 System Prompt（前500字）:")
system_prompt = f"""你是一个知识库助手。根据参考文档回答问题。
参考文档：
{context}

规则：基于文档回答，不知道就说不知道。"""
print(system_prompt[:500] + "...")

print("\n💡 模型回答:")
response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": question},
    ],
    stream=True,
)
for chunk in response:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)

print("\n\n" + "=" * 60)
print("✅ RAG 全流程演示完成！")
print("=" * 60)
