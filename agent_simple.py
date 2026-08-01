"""
Agent 极简版 — 让模型学会用工具
"""
import json, os
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com")

# ===== 定义一个工具 =====
# 告诉模型："你可以查时间，调用方式是这样的..."
TOOLS = [{
    "type": "function",
    "function": {
        "name": "get_current_time",
        "description": "获取当前日期和时间",     # ← 模型靠这段文字判断什么时候用
        "parameters": {"type": "object", "properties": {}}
    }
}]

# ===== 对话 =====
print("🤖 Agent: 你好！我可以帮你查时间。（输入 quit 退出）\n")

messages = [{"role": "system", "content": "你是一个助手。当用户问时间相关的问题时，请调用工具。"}]

while True:
    user_input = input("你: ")
    if user_input.lower() == "quit":
        break

    messages.append({"role": "user", "content": user_input})

    # 第一次调用：模型看到用户消息 → 决定要不要用工具
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        tools=TOOLS  # ← 关键：把工具列表传进去
    )

    msg = response.choices[0].message

    # 模型说"我需要用工具！"
    if msg.tool_calls:
        tool_name = msg.tool_calls[0].function.name
        print(f"   🔧 模型调用工具: {tool_name}")

        # 执行工具
        result = datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")
        print(f"   📋 工具返回: {result}")

        # 把结果告诉模型
        messages.append({"role": "assistant", "content": None, "tool_calls": [msg.tool_calls[0]]})
        messages.append({"role": "tool", "tool_call_id": msg.tool_calls[0].id, "content": result})

        # 第二次调用：模型拿到工具结果 → 生成最终回答
        response2 = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages,
        )
        reply = response2.choices[0].message.content
        print(f"   AI: {reply}")
        messages.append({"role": "assistant", "content": reply})

    # 模型说"不需要工具，我直接回答"
    else:
        print(f"   AI: {msg.content}")
        messages.append({"role": "assistant", "content": msg.content})
