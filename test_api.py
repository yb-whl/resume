from openai import OpenAI

client = OpenAI(
    api_key="sk-ee4a70465bd64fd08c61b28646cc9ee8",
    base_url="https://api.deepseek.com"
)

messages = [{"role": "system", "content": "你是一个有用的助手"}]

print("AI助手已上线！（输入 quit 退出）\n")

while True:
    user_input = input("你: ")
    if user_input.lower() == "quit":
        break

    messages.append({"role": "user", "content": user_input})

    # 流式输出 - 加了 stream=True
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        stream=True  # 关键：开启流式
    )

    print("AI: ", end="", flush=True)
    full_reply = ""
    for chunk in response:
        if chunk.choices[0].delta.content:
            content = chunk.choices[0].delta.content
            print(content, end="", flush=True)  # 逐个字打印，像ChatGPT一样
            full_reply += content
    print("\n")

    messages.append({"role": "assistant", "content": full_reply})
