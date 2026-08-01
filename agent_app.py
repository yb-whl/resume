"""
智能助手 Agent — 模型可以自主调用工具
技术栈：Streamlit + DeepSeek Function Calling
"""
import streamlit as st
from openai import OpenAI
import json
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

# ========== 定义工具 ==========
# 这就是面试说的 "Function Calling" — 告诉模型有哪些工具可用
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "获取当前日期和时间",
            "parameters": {
                "type": "object",
                "properties": {},
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "执行数学计算，支持加减乘除、幂运算等",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "数学表达式，如 '3*7+2'"
                    }
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_word_length",
            "description": "获取一个单词或句子的字符数",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "要计算长度的文本"
                    }
                },
                "required": ["text"]
            }
        }
    }
]

# ========== 工具执行函数 ==========
def execute_tool(name: str, args: dict) -> str:
    """根据工具名执行对应操作"""
    if name == "get_current_time":
        return datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")

    elif name == "calculate":
        try:
            # 安全计算：只允许数字和基本运算符
            expr = args["expression"]
            allowed = set("0123456789+-*/()%.^ ")
            if not all(c in allowed for c in expr):
                return "错误：表达式包含不允许的字符"
            result = eval(expr)
            return str(result)
        except Exception as e:
            return f"计算出错：{str(e)}"

    elif name == "get_word_length":
        text = args.get("text", "")
        return f"'{text}' 共 {len(text)} 个字符"

    return "未知工具"

# ========== 页面 ==========
st.set_page_config(page_title="智能 Agent 助手", page_icon="🤖")
st.title("🤖 智能 Agent 助手")
st.caption("模型可以自主调用工具：查时间 | 算数学 | 数字数")

# 侧边栏：解释 Agent 原理
with st.sidebar:
    st.header("🧠 Agent 工作原理")
    st.markdown("""
    **ReAct 模式：**
    1. 💭 **思考** — 模型判断要不要用工具
    2. 🔧 **行动** — 如果需要，调用对应工具
    3. 👁️ **观察** — 拿到工具返回的结果
    4. 💬 **回答** — 基于结果生成最终回复

    **可用工具：**
    - 🕐 `get_current_time` 查时间
    - 🧮 `calculate` 算数学
    - 📏 `get_word_length` 数字数
    """)

# 初始化消息
if "agent_messages" not in st.session_state:
    st.session_state.agent_messages = [
        {"role": "system", "content": "你是一个有用的助手。当用户问时间、算数学、数字数时，请使用工具来回答。"}
    ]

# 显示历史
for msg in st.session_state.agent_messages:
    if msg["role"] != "system":
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

# 用户输入
if prompt := st.chat_input("试试：现在几点了？ / 计算 123*456 / 'hello world' 有几个字？"):
    with st.chat_message("user"):
        st.write(prompt)
    st.session_state.agent_messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        # === Agent 循环：最多3轮工具调用 ===
        max_rounds = 3
        tool_rounds = []

        for round_num in range(max_rounds):
            with st.spinner(f"Agent 思考中..." if round_num == 0 else f"继续调用工具..."):
                response = client.chat.completions.create(
                    model="deepseek-chat",
                    messages=st.session_state.agent_messages,
                    tools=TOOLS,  # 关键：告诉模型有哪些工具
                )

            msg = response.choices[0].message

            # 如果模型想调用工具
            if msg.tool_calls:
                for tool_call in msg.tool_calls:
                    name = tool_call.function.name
                    args = json.loads(tool_call.function.arguments)

                    # 执行工具
                    result = execute_tool(name, args)

                    # 记录过程
                    tool_rounds.append({
                        "tool": name,
                        "args": args,
                        "result": result
                    })

                    # 把工具调用和结果告诉模型
                    st.session_state.agent_messages.append({
                        "role": "assistant",
                        "content": None,
                        "tool_calls": [tool_call]
                    })
                    st.session_state.agent_messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result
                    })

            # 如果模型直接回答（不再调用工具）
            else:
                reply = msg.content or ""
                st.write(reply)

                # 显示工具调用过程
                if tool_rounds:
                    with st.expander("🔧 工具调用过程"):
                        for i, tr in enumerate(tool_rounds, 1):
                            st.caption(f"第{i}步: 调用 `{tr['tool']}`")
                            st.caption(f"  参数: {json.dumps(tr['args'], ensure_ascii=False)}")
                            st.caption(f"  结果: {tr['result']}")
                elif round_num > 0:
                    st.caption("模型判断不需要工具，直接回答")

                st.session_state.agent_messages.append({
                    "role": "assistant",
                    "content": reply
                })
                break
        else:
            st.warning("⚠️ 达到最大工具调用次数")
