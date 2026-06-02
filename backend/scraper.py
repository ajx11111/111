import httpx
from bs4 import BeautifulSoup
from typing import List, Dict
import re


def scrape_taobao_shop(shop_url: str) -> List[Dict]:
    """
    Scrape product listings from a Taobao/Tmall shop page.
    Note: Taobao has anti-scraping measures. This is a basic implementation.
    For production use, consider using Taobao Open API or a dedicated scraper service.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9",
    }

    products = []
    try:
        with httpx.Client(timeout=30, follow_redirects=True) as client:
            resp = client.get(shop_url, headers=headers)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")

            # Try to find product items - Taobao uses various selectors
            items = (
                soup.select(".item")
                or soup.select(".J_TItems .item")
                or soup.select("[data-sku]")
                or soup.select(".product")
            )

            for item in items:
                product = _parse_item(item)
                if product and product.get("name"):
                    products.append(product)

            # If no items found with selectors, try extracting from page data
            if not products:
                products = _extract_from_script(soup)

    except Exception as e:
        print(f"Scraping error: {e}")

    return products


def _parse_item(item) -> Dict:
    name_el = item.select_one(".title") or item.select_one(".name") or item.select_one("a")
    price_el = item.select_one(".price") or item.select_one(".cprice")
    img_el = item.select_one("img")
    link_el = item.select_one("a[href]")

    name = name_el.get_text(strip=True) if name_el else ""
    price = price_el.get_text(strip=True) if price_el else ""
    img = img_el.get("src") or img_el.get("data-src") or "" if img_el else ""
    link = link_el.get("href") if link_el else ""

    if name:
        brand, scale, material = _infer_product_info(name)
        return {
            "name": name,
            "price": _clean_price(price),
            "brand": brand,
            "scale": scale,
            "material": material,
            "features": "",
            "description": "",
            "image_url": _fix_url(img),
            "product_url": _fix_url(link),
        }
    return {}


def _extract_from_script(soup) -> List[Dict]:
    """Try to extract product data from embedded JSON in page scripts."""
    products = []
    for script in soup.find_all("script"):
        text = script.string or ""
        # Look for JSON-like structures containing item data
        if "auction" in text.lower() or "itemlist" in text.lower():
            # Basic extraction of price/name patterns
            names = re.findall(r'"title"\s*:\s*"([^"]+)"', text)
            prices = re.findall(r'"price"\s*:\s*"([^"]+)"', text)
            for i, name in enumerate(names[:20]):
                price = prices[i] if i < len(prices) else ""
                brand, scale, material = _infer_product_info(name)
                products.append(
                    {
                        "name": name,
                        "price": price,
                        "brand": brand,
                        "scale": scale,
                        "material": material,
                        "features": "",
                        "description": "",
                        "image_url": "",
                        "product_url": "",
                    }
                )
            if products:
                break
    return products


def _infer_product_info(name: str) -> tuple:
    """Infer brand, scale, material from product name."""
    brand = ""
    scale = ""
    material = ""

    # Common helicopter model brands
    brands = ["Syma", "WLtoys", "XK", "Eachine", "Blade", "Align", "SAB", "Mikado",
              "Gaui", "Hirobo", "JR", "Futaba", "Spektrum", "地平线", "伟力", "司马",
              "华科尔", "驰远", "银燕", "飞越", "嘉迪", "固朗"]

    # Scale patterns: 1:48, 1:72, 1:144, 450级, 500级, etc.
    scale_patterns = [
        r"(\d+:\d+)",  # 1:48
        r"(\d+级)",     # 450级
        r"(\d+cm)",     # 45cm
    ]

    # Material keywords
    materials = {
        "金属": "金属", "合金": "合金", "铝合金": "铝合金",
        "碳纤维": "碳纤维", "碳纤": "碳纤维",
        "塑料": "塑料", "ABS": "ABS", "树脂": "树脂",
        "玻纤": "玻璃纤维", "玻璃钢": "玻璃钢",
        "木质": "木质", "木头": "木质", "木制": "木质",
    }

    for b in brands:
        if b.lower() in name.lower():
            brand = b
            break

    for pattern in scale_patterns:
        m = re.search(pattern, name)
        if m:
            scale = m.group(1)
            break

    for k, v in materials.items():
        if k in name:
            material = v
            break

    return brand, scale, material


def _clean_price(price: str) -> str:
    price = re.sub(r"[^\d.\-]", "", price)
    return price if price else ""


def _fix_url(url: str) -> str:
    if not url:
        return url
    if url.startswith("//"):
        return "https:" + url
    return url
