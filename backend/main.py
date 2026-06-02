import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import get_db, init_db
from models import (
    ProductCreate, Product,
    ConversationCreate, Conversation,
    MessageCreate, Message,
    CustomerQuery, AIReply,
    TemplateCreate, Template,
)
from ai_engine import process_customer_query

app = FastAPI(title="直升机模型AI客服助手", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")


# ─── Startup ───────────────────────────────────────────────
@app.on_event("startup")
def startup():
    init_db()


# ─── Products ──────────────────────────────────────────────
@app.get("/api/products")
def list_products(search: str = "", brand: str = ""):
    conn = get_db()
    query = "SELECT * FROM products WHERE 1=1"
    params = []
    if search:
        query += " AND (name LIKE ? OR description LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    if brand:
        query += " AND brand = ?"
        params.append(brand)
    query += " ORDER BY updated_at DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.post("/api/products")
def create_product(p: ProductCreate):
    conn = get_db()
    cursor = conn.execute(
        """INSERT INTO products (name, price, brand, scale, material, features, description, image_url, product_url, stock_status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (p.name, p.price, p.brand, p.scale, p.material, p.features, p.description, p.image_url, p.product_url, p.stock_status),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM products WHERE id = ?", (cursor.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


@app.delete("/api/products/{product_id}")
def delete_product(product_id: int):
    conn = get_db()
    conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()
    return {"ok": True}


@app.get("/api/products/brands")
def list_brands():
    conn = get_db()
    rows = conn.execute("SELECT DISTINCT brand FROM products WHERE brand != '' ORDER BY brand").fetchall()
    conn.close()
    return [r["brand"] for r in rows]


# ─── Conversations ─────────────────────────────────────────
@app.get("/api/conversations")
def list_conversations():
    conn = get_db()
    rows = conn.execute(
        """SELECT c.*,
           (SELECT content FROM messages WHERE conversation_id = c.id ORDER BY created_at DESC LIMIT 1) as last_message
        FROM conversations c ORDER BY c.updated_at DESC"""
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.post("/api/conversations")
def create_conversation(c: ConversationCreate):
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO conversations (customer_name, customer_tag) VALUES (?, ?)",
        (c.customer_name, c.customer_tag),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM conversations WHERE id = ?", (cursor.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


@app.get("/api/conversations/{conv_id}/messages")
def get_messages(conv_id: int):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM messages WHERE conversation_id = ? ORDER BY created_at ASC",
        (conv_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.post("/api/conversations/{conv_id}/messages")
def add_message(conv_id: int, m: MessageCreate):
    conn = get_db()
    conv = conn.execute("SELECT * FROM conversations WHERE id = ?", (conv_id,)).fetchone()
    if not conv:
        conn.close()
        raise HTTPException(status_code=404, detail="Conversation not found")

    cursor = conn.execute(
        "INSERT INTO messages (conversation_id, role, content, reply_style) VALUES (?, ?, ?, ?)",
        (conv_id, m.role, m.content, m.reply_style),
    )
    conn.execute("UPDATE conversations SET updated_at = CURRENT_TIMESTAMP WHERE id = ?", (conv_id,))
    conn.commit()
    row = conn.execute("SELECT * FROM messages WHERE id = ?", (cursor.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


# ─── AI Engine ─────────────────────────────────────────────
@app.post("/api/ai/reply", response_model=AIReply)
def generate_ai_reply(query: CustomerQuery):
    conn = get_db()
    conv = conn.execute("SELECT * FROM conversations WHERE id = ?", (query.conversation_id,)).fetchone()
    if not conv:
        conn.close()
        raise HTTPException(status_code=404, detail="Conversation not found")

    products = [dict(r) for r in conn.execute("SELECT * FROM products").fetchall()]
    messages = [
        dict(r) for r in conn.execute(
            "SELECT * FROM messages WHERE conversation_id = ? ORDER BY created_at ASC",
            (query.conversation_id,),
        ).fetchall()
    ]

    # Save customer message first
    conn.execute(
        "INSERT INTO messages (conversation_id, role, content) VALUES (?, 'customer', ?)",
        (query.conversation_id, query.message),
    )
    conn.execute("UPDATE conversations SET updated_at = CURRENT_TIMESTAMP WHERE id = ?", (query.conversation_id,))
    conn.commit()
    conn.close()

    result = process_customer_query(query.message, products, messages)

    # Update conversation intent
    db2 = get_db()
    db2.execute("UPDATE conversations SET intent = ? WHERE id = ?", (result["intent"], query.conversation_id))
    db2.commit()
    db2.close()

    return result


# ─── Templates ─────────────────────────────────────────────
@app.get("/api/templates")
def list_templates(category: str = ""):
    conn = get_db()
    query = "SELECT * FROM templates"
    params = []
    if category:
        query += " WHERE category = ?"
        params.append(category)
    query += " ORDER BY created_at DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.post("/api/templates")
def create_template(t: TemplateCreate):
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO templates (title, category, content) VALUES (?, ?, ?)",
        (t.title, t.category, t.content),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM templates WHERE id = ?", (cursor.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


@app.delete("/api/templates/{template_id}")
def delete_template(template_id: int):
    conn = get_db()
    conn.execute("DELETE FROM templates WHERE id = ?", (template_id,))
    conn.commit()
    conn.close()
    return {"ok": True}


# ─── Scraper ───────────────────────────────────────────────
@app.post("/api/scrape")
def run_scraper(url: str = ""):
    from scraper import scrape_taobao_shop
    from config import STORE_URL

    target = url or STORE_URL
    if not target:
        raise HTTPException(status_code=400, detail="请提供店铺URL或设置STORE_URL环境变量")

    products = scrape_taobao_shop(target)
    if not products:
        return {"ok": True, "count": 0, "message": "未抓取到产品，请检查URL或店铺页面结构", "products": []}

    conn = get_db()
    saved = 0
    for p in products:
        existing = conn.execute(
            "SELECT id FROM products WHERE name = ? AND product_url = ?",
            (p["name"], p.get("product_url", "")),
        ).fetchone()
        if not existing:
            conn.execute(
                """INSERT INTO products (name, price, brand, scale, material, features, description, image_url, product_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (p["name"], p["price"], p["brand"], p["scale"], p["material"],
                 p["features"], p["description"], p["image_url"], p.get("product_url", "")),
            )
            saved += 1

    conn.commit()
    conn.close()
    return {"ok": True, "count": saved, "message": f"成功抓取并保存 {saved} 个新产品", "products": products}


# ─── Static files (production) ─────────────────────────────
if os.path.exists(STATIC_DIR):
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
