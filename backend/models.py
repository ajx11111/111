from typing import Optional, List
from pydantic import BaseModel


class ProductCreate(BaseModel):
    name: str
    price: str = ""
    brand: str = ""
    scale: str = ""
    material: str = ""
    features: str = ""
    description: str = ""
    image_url: str = ""
    product_url: str = ""
    stock_status: str = "in_stock"


class Product(ProductCreate):
    id: int
    created_at: str = ""
    updated_at: str = ""


class ConversationCreate(BaseModel):
    customer_name: str
    customer_tag: str = "new"


class Conversation(ConversationCreate):
    id: int
    intent: Optional[str] = None
    created_at: str = ""
    updated_at: str = ""


class MessageCreate(BaseModel):
    conversation_id: int
    role: str  # customer, ai, owner
    content: str
    reply_style: Optional[str] = None


class Message(MessageCreate):
    id: int
    created_at: str = ""


class CustomerQuery(BaseModel):
    conversation_id: int
    message: str


class AIReply(BaseModel):
    intent: str
    intent_label: str
    professional: str
    friendly: str
    sales: str


class TemplateCreate(BaseModel):
    title: str
    category: str = ""
    content: str


class Template(TemplateCreate):
    id: int
    created_at: str = ""
