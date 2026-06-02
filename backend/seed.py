"""Insert sample product data and reply templates for demo."""
from database import get_db, init_db


def seed():
    init_db()
    conn = get_db()

    # Check if already seeded
    count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count > 0:
        print(f"Database already has {count} products, skipping seed.")
        conn.close()
        return

    products = [
        ("Syma S107G 3通道遥控直升机", "129", "Syma", "微型",
         "合金+塑料", "陀螺仪稳定系统，室内飞行，USB充电",
         "入门级遥控直升机，适合初学者，飞行稳定，操作简单，续航约6-8分钟。经典黄黑配色。"),
        ("WLtoys V912 4通道大型遥控直升机", "359", "WLtoys", "1:12",
         "合金机身", "4通道遥控，单桨无副翼设计，强劲电机，大尺寸机身",
         "适合进阶玩家的大型直升机模型，飞行高度可达50米，遥控距离100米，2.4G遥控器。"),
        ("XK K110 6通道3D特技直升机", "299", "XK", "微型",
         "碳纤维+铝合金", "6通道3D飞行，无副翼设计，倒飞/翻滚特技",
         "迷你3D特技直升机，支持倒飞翻滚等花式动作。RTF套装含遥控器、电池、充电器。"),
        ("Eachine E120 4通道固定翼直升机", "199", "Eachine", "微型",
         "EPP泡沫+塑料", "4通道，6轴陀螺仪，一键返航，光流定位",
         "室内外两用迷你直升机，光流定位悬停稳定，适合新手入门。带摄像头版本可航拍。"),
        ("Blade 230 S V2 6通道3D直升机", "1499", "Blade", "230级",
         "碳纤维+铝合金", "SAFE稳定系统，3D/普通模式切换，无副翼设计",
         "美国品牌中端3D直升机，SAFE技术让新手也能尝试特技飞行。PNP版本需自备遥控器。"),
        ("Align T-REX 450LP 6通道直升机套机", "1299", "Align", "450级",
         "碳纤维+铝合金", "DFC旋翼头，皮带传动，高精度CNC金属件",
         "台湾品牌经典450级电直，配件丰富，改装空间大。适合有组装经验的玩家。"),
        ("SAB Goblin 380 6通道3D直升机空机", "3899", "SAB", "380级",
         "碳纤维机身", "意大利设计，碳纤维一体机身，竞技级3D性能",
         "顶级竞技直升机品牌，意大利设计。空机需自配电装。做工精美，飞行性能出色。"),
        ("华科尔 DEVO 7E 遥控器", "249", "华科尔", "通用",
         "塑料+电子元件", "7通道2.4G遥控，中文菜单，兼容多品牌接收机",
         "国产中端遥控器，可刷Deviation开源固件，兼容性强。支持直升机/固定翼/多轴。"),
        ("司马 X5C 4通道遥控直升机", "159", "司马", "微型",
         "塑料机身", "4通道，6轴陀螺仪，一键起飞/降落",
         "儿童入门首选，耐摔耐用，价格实惠。含遥控器、电池、备用桨叶。"),
        ("固朗 KDS 360 6通道3D直升机", "899", "固朗", "360级",
         "碳纤维+铝合金", "450级放大版，扭矩管传动，金属旋翼头",
         "国产高性价比3D练习机，配件便宜好买。适合从450级进阶的玩家。"),
    ]

    for p in products:
        conn.execute(
            """INSERT INTO products (name, price, brand, scale, material, features, description, stock_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'in_stock')""",
            p,
        )

    templates = [
        ("欢迎新客户", "开场话术",
         "您好！欢迎光临本店，我们主营各类直升机模型（静态展示、RC遥控、3D特技机型），品牌涵盖Syma、WLtoys、XK、Eachine、Blade、Align、SAB等。请问您有什么需求？新手入门、进阶练习还是专业竞技？我可以帮您推荐合适的机型。"),
        ("询问预算", "需求挖掘",
         "了解您的预算范围后我可以更精准地推荐。我们店里从100多的入门机到3000+的竞技机型都有。您大概的心理价位是多少呢？"),
        ("发货说明", "物流配送",
         "您好，订单会在当天17:00前付款的当天发出，之后顺延到次日。默认发中通/圆通，全国包邮（新疆/西藏/内蒙古需补运费）。发货后单号会在订单详情里更新，一般2-5天到货。"),
        ("售后保障", "售后服务",
         "本店所有产品支持7天无理由退换（不影响二次销售），质量问题30天内免费换新。收货时请当面验货，如有破损请拒收并联系我处理。使用过程中有任何问题随时找我。"),
        ("催单安抚", "客户安抚",
         "非常理解您着急的心情！我帮您查一下物流进度。最近快递高峰期可能会有延迟，我催一下快递那边优先派送您的件。给您带来不便非常抱歉！"),
    ]

    for t in templates:
        conn.execute(
            "INSERT INTO templates (title, category, content) VALUES (?, ?, ?)",
            t,
        )

    conn.commit()
    conn.close()
    print(f"Seeded {len(products)} products and {len(templates)} templates.")


if __name__ == "__main__":
    seed()
