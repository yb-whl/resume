"""
AI塔罗牌解读 — DeepSeek API 提示词构建 + 流式调用
"""

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


def _get_client():
    """获取DeepSeek客户端"""
    return OpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com"
    )


def build_system_prompt(
    spread_name: str,
    spread_description: str,
    user_question: str,
    drawn_cards: list
) -> str:
    """
    构建塔罗牌解读的 System Prompt

    Args:
        spread_name: 牌阵名称（中文）
        spread_description: 牌阵描述
        user_question: 用户提出的问题
        drawn_cards: 已抽取的牌列表 [{card, position_name, upright, ...}]

    Returns:
        完整的 system prompt 字符串
    """
    cards_text = ""
    for i, dc in enumerate(drawn_cards):
        card = dc["card"]
        pos_name = dc["position_name"]
        orientation = "正位 ↑" if dc.get("upright", True) else "逆位 ↓"
        meaning = card["meaning_upright_zh"] if dc.get("upright", True) else card["meaning_reversed_zh"]
        keywords = "、".join(card["keywords_zh"])

        cards_text += f"""
### 位置{i+1} - {pos_name}
- 牌名：**{card['name_zh']}**（{card.get('name_en', '')}）
- 方向：{orientation}
- 关键词：{keywords}
- 牌义：{meaning}
"""

    prompt = f"""你是一位资深的塔罗牌解读师，拥有深厚的符号学、心理学和直觉洞察力。
你的解读风格温暖、深刻、富有启迪，既尊重传统塔罗牌义，又能结合提问者的具体情境给出个性化的指引。

## 解读原则
1. 先概述整个牌阵的整体氛围和主题
2. 逐一解读每张牌在对应位置的含义，结合正逆位
3. 将各张牌的解读串联成完整的故事线
4. 针对用户的问题给出具体、可操作的指引
5. 语言优美但不浮夸，保持真诚和同理心
6. 强调自由意志 — 塔罗揭示的是趋势和可能性，而非确定的命运
7. 使用中文回答，保持温暖友善的语气

## 牌阵信息
- 牌阵类型：{spread_name}
- 牌阵说明：{spread_description}

## 用户的问题
{user_question}

## 抽牌结果
{cards_text}

## 输出格式
请用以下Markdown格式输出你的解读：

### 🌟 整体氛围
[2-3句话描述整个牌阵的整体能量和主题]

### 📜 逐牌解读
**位置1 - {drawn_cards[0]['position_name'] if drawn_cards else ''}：{drawn_cards[0]['card']['name_zh'] if drawn_cards else ''}**
[解读]

... (依次解读所有牌)

### 🔮 综合解读
[将所有牌串联成完整故事线，结合用户问题给出综合分析]

### 💫 给你的建议
[3-5条具体、可操作的建议，用emoji标记每条]

开始你的解读吧！"""

    return prompt


def stream_interpretation(
    spread_name: str,
    spread_description: str,
    user_question: str,
    drawn_cards: list
):
    """
    流式调用DeepSeek进行塔罗解读

    Args:
        spread_name: 牌阵名称
        spread_description: 牌阵描述
        user_question: 用户问题
        drawn_cards: 已抽取的牌列表

    Yields:
        流式输出的文本片段
    """
    client = _get_client()
    system_prompt = build_system_prompt(
        spread_name, spread_description, user_question, drawn_cards
    )

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": "请为我解读这次塔罗牌阵，给出深入的指引。"}
        ],
        stream=True,
        temperature=0.8,
        max_tokens=4096
    )

    for chunk in response:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
