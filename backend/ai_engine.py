import json
from typing import List, Dict
import httpx
from config import ANTHROPIC_API_KEY

API_URL = "https://api.anthropic.com/v1/messages"

INTENT_LABELS = {
    "product_inquiry": "产品咨询",
    "price_inquiry": "价格询价",
    "stock_shipping": "库存/发货",
    "after_sales": "售后问题",
    "usage_guide": "使用指导",
    "logistics": "催单/物流",
    "chitchat": "闲聊/其他",
}


def _call_claude(model: str, max_tokens: int, system: str, user_message: str) -> str:
    headers = {
        "x-api-key": ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    body = {
        "model": model,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": user_message}],
    }
    if system:
        body["system"] = system

    resp = httpx.post(API_URL, json=body, headers=headers, timeout=60.0)
    resp.raise_for_status()
    data = resp.json()

    text = "".join(
        block.get("text", "")
        for block in data.get("content", [])
        if block.get("type") == "text"
    )
    return text.strip()


def _parse_json(text: str) -> Dict:
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("\n", 1)[0]
    return json.loads(text)


def build_product_context(products: List[Dict]) -> str:
    if not products:
        return "暂无产品数据"
    lines = []
    for p in products:
        lines.append(
            f"- [{p.get('brand','')}] {p['name']} | 价格:{p.get('price','N/A')} | "
            f"比例:{p.get('scale','N/A')} | 材质:{p.get('material','N/A')} | "
            f"库存:{p.get('stock_status','未知')}\n  特点:{p.get('features','')}\n  描述:{p.get('description','')}"
        )
    return "\n".join(lines)


def build_conversation_context(messages: List[Dict]) -> str:
    if not messages:
        return "（新客户，无历史对话）"
    lines = []
    for m in messages[-10:]:
        role_name = {"customer": "客户", "ai": "AI", "owner": "店主"}.get(m["role"], m["role"])
        lines.append(f"[{role_name}]: {m['content']}")
    return "\n".join(lines)


def recognize_intent(message: str) -> Dict[str, str]:
    system = "你是一个直升机模型网店的客服助手，只返回JSON，不要其他文字。"
    user = f"""分析以下客户消息的意图，从以下类别中选择一个最匹配的：

- product_inquiry: 询问产品规格、材质、比例、品牌等产品细节
- price_inquiry: 询问价格、折扣、运费、优惠活动
- stock_shipping: 询问是否有货、发货时间、配送方式
- after_sales: 退换货、破损、缺件、质量问题
- usage_guide: 怎么组装、怎么玩、保养维护、使用说明
- logistics: 催单、查物流、到哪了、怎么还没到
- chitchat: 打招呼、闲聊、非交易相关

客户消息: "{message}"

返回JSON：{{"intent": "类别代码", "label": "中文标签", "confidence": "high/medium/low"}}"""

    text = _call_claude("claude-haiku-4-5-20251001", 150, system, user)
    return _parse_json(text)


def generate_replies(
    message: str,
    products: List[Dict],
    messages: List[Dict],
    intent: Dict[str, str],
) -> Dict[str, str]:
    product_ctx = build_product_context(products)
    conv_ctx = build_conversation_context(messages)
    intent_label = INTENT_LABELS.get(intent["intent"], "其他")

    system = """你是一个直升机模型网店的专业客服AI助手，严格按JSON格式输出回复。"""
    user = f"""## 店铺信息
- 主营：各类直升机模型（静态展示模型、RC遥控模型）
- 品牌：涵盖国内外主流品牌
- 服务：专业咨询、售后保障、全国包邮（部分偏远地区除外）

## 产品库
{product_ctx}

## 历史对话
{conv_ctx}

## 客户意图
{intent_label}

## 客户消息
{message}

## 要求
生成三种风格回复，每种150-400字：
1. professional（专业详细）: 专业术语+详细参数+产品对比
2. friendly（亲切简洁）: 语气亲切自然，简洁明了
3. sales（促单引导）: 强调产品优势、优惠、库存，促进下单

严格输出JSON：{{"professional": "...", "friendly": "...", "sales": "..."}}"""

    text = _call_claude("claude-sonnet-4-6-20250514", 1500, system, user)
    return _parse_json(text)


def process_customer_query(
    message: str,
    products: List[Dict],
    messages: List[Dict],
) -> Dict:
    intent = recognize_intent(message)
    replies = generate_replies(message, products, messages, intent)
    return {
        "intent": intent["intent"],
        "intent_label": INTENT_LABELS.get(intent["intent"], "其他"),
        "confidence": intent.get("confidence", "medium"),
        "professional": replies["professional"],
        "friendly": replies["friendly"],
        "sales": replies["sales"],
    }
