FROM python:3.10-slim

WORKDIR /app

COPY . .

RUN pip install -i https://pypi.tuna.tsinghua.edu.cn/simple \
    openai streamlit langchain langchain-community \
    faiss-cpu pypdf sentence-transformers python-dotenv

EXPOSE 8501

CMD ["streamlit", "run", "app.py"]
