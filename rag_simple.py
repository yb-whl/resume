"""
RAG 极简版 — 只保留核心逻辑，30行看懂RAG
"""
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

from langchain_community.embeddings import HuggingFaceEmbeddings
import numpy as np

client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com")

# ===== 准备阶段：3篇"文档" =====
docs = [
    "张三今年25岁，在北京大学读计算机专业，喜欢打篮球",
    "李四是清华大学的学生，今年22岁，爱好是弹钢琴",
    "王五在北京工作，是一名软件工程师，今年30岁",
]

embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-small-zh-v1.5")
doc_vectors = embeddings.embed_documents(docs)

print("知识库建好了（3篇文档 → 3个向量）\n")

# ===== 问答阶段 =====
question = input("提问（试试：张三喜欢什么？ / 谁在清华大学？ / 王五多大了？）: ")

# 1️⃣ 检索：把问题变向量 → 算和每篇文档的相似度 → 找最像的
q_vector = embeddings.embed_query(question)
scores = [np.dot(q_vector, doc_v) for doc_v in doc_vectors]  # 余弦相似度
best_idx = scores.index(max(scores))  # 分数最高的就是最相关的

print(f"\n🔍 最相关的文档是第{best_idx+1}篇:")
print(f"   \"{docs[best_idx]}\"")

# 2️⃣ + 3️⃣ 增强 + 生成：把文档拼进提示词，让模型回答
response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "system", "content": f"根据以下文档回答：{docs[best_idx]}。不知道就说不知道。"},
        {"role": "user", "content": question},
    ],
    stream=True,
)

print("\n💡 回答: ", end="")
for chunk in response:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
print()
