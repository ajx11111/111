import { useState, useEffect, useCallback } from "react";

interface Product {
  id: number;
  name: string;
  price: string;
  brand: string;
  scale: string;
  material: string;
  features: string;
  description: string;
  image_url: string;
  product_url: string;
  stock_status: string;
}

export default function ProductManager() {
  const [products, setProducts] = useState<Product[]>([]);
  const [search, setSearch] = useState("");
  const [brandFilter, setBrandFilter] = useState("");
  const [brands, setBrands] = useState<string[]>([]);
  const [scrapeUrl, setScrapeUrl] = useState("");
  const [scraping, setScraping] = useState(false);
  const [scrapeResult, setScrapeResult] = useState("");

  const fetchProducts = useCallback(async () => {
    const params = new URLSearchParams();
    if (search) params.set("search", search);
    if (brandFilter) params.set("brand", brandFilter);
    const res = await fetch(`/api/products?${params}`);
    const data = await res.json();
    setProducts(data);
  }, [search, brandFilter]);

  const fetchBrands = useCallback(async () => {
    const res = await fetch("/api/products/brands");
    const data = await res.json();
    setBrands(data);
  }, []);

  useEffect(() => {
    fetchProducts();
    fetchBrands();
  }, [fetchProducts, fetchBrands]);

  const runScraper = async () => {
    if (!scrapeUrl.trim()) return;
    setScraping(true);
    setScrapeResult("");
    const res = await fetch("/api/scrape", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: scrapeUrl.trim() }),
    });
    const data = await res.json();
    setScrapeResult(data.message || `抓取完成，新增 ${data.count} 个产品`);
    setScraping(false);
    fetchProducts();
    fetchBrands();
  };

  const deleteProduct = async (id: number) => {
    await fetch(`/api/products/${id}`, { method: "DELETE" });
    fetchProducts();
  };

  return (
    <div className="flex-1 flex flex-col bg-gray-900 overflow-hidden">
      {/* Toolbar */}
      <div className="p-4 border-b border-gray-700 space-y-3 shrink-0">
        <div className="flex gap-2 items-center">
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="搜索产品名称..."
            className="bg-gray-700 rounded-lg px-3 py-2 text-sm outline-none focus:ring-1 focus:ring-blue-500 w-64 placeholder-gray-400"
          />
          <select
            value={brandFilter}
            onChange={(e) => setBrandFilter(e.target.value)}
            className="bg-gray-700 rounded-lg px-3 py-2 text-sm outline-none focus:ring-1 focus:ring-blue-500"
          >
            <option value="">全部品牌</option>
            {brands.map((b) => (
              <option key={b} value={b}>{b}</option>
            ))}
          </select>
          <span className="text-sm text-gray-400 ml-auto">{products.length} 个产品</span>
        </div>

        {/* Scraper */}
        <div className="flex gap-2 items-center">
          <input
            value={scrapeUrl}
            onChange={(e) => setScrapeUrl(e.target.value)}
            placeholder="输入淘宝/天猫店铺URL抓取产品..."
            className="flex-1 bg-gray-700 rounded-lg px-3 py-2 text-sm outline-none focus:ring-1 focus:ring-blue-500 placeholder-gray-400"
          />
          <button
            onClick={runScraper}
            disabled={scraping || !scrapeUrl.trim()}
            className="bg-green-600 hover:bg-green-500 disabled:bg-gray-700 disabled:text-gray-500 text-white text-sm px-4 py-2 rounded-lg font-medium transition-colors shrink-0"
          >
            {scraping ? "抓取中..." : "抓取产品"}
          </button>
        </div>
        {scrapeResult && (
          <p className="text-sm text-green-400">{scrapeResult}</p>
        )}
      </div>

      {/* Product grid */}
      <div className="flex-1 overflow-y-auto p-4">
        {products.length === 0 ? (
          <div className="text-center text-gray-500 mt-16">
            <p className="text-lg mb-2">暂无产品数据</p>
            <p className="text-sm">使用上方抓取功能从店铺导入产品，或手动添加</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {products.map((p) => (
              <div
                key={p.id}
                className="bg-gray-800 rounded-lg border border-gray-700 p-4 hover:border-gray-600 transition-colors"
              >
                <div className="flex justify-between items-start mb-2">
                  <h3 className="font-medium text-sm flex-1 mr-2">{p.name}</h3>
                  <button
                    onClick={() => deleteProduct(p.id)}
                    className="text-gray-500 hover:text-red-400 text-xs shrink-0 transition-colors"
                  >
                    删除
                  </button>
                </div>
                <div className="flex flex-wrap gap-1.5 mb-2">
                  {p.price && (
                    <span className="text-xs px-2 py-0.5 rounded bg-blue-600/20 text-blue-400 font-medium">
                      {p.price}
                    </span>
                  )}
                  {p.brand && (
                    <span className="text-xs px-2 py-0.5 rounded bg-gray-700 text-gray-300">{p.brand}</span>
                  )}
                  {p.scale && (
                    <span className="text-xs px-2 py-0.5 rounded bg-gray-700 text-gray-300">{p.scale}</span>
                  )}
                  {p.material && (
                    <span className="text-xs px-2 py-0.5 rounded bg-gray-700 text-gray-300">{p.material}</span>
                  )}
                  <span
                    className={`text-xs px-2 py-0.5 rounded ${
                      p.stock_status === "in_stock"
                        ? "bg-green-600/20 text-green-400"
                        : "bg-red-600/20 text-red-400"
                    }`}
                  >
                    {p.stock_status === "in_stock" ? "有货" : "缺货"}
                  </span>
                </div>
                {p.features && (
                  <p className="text-xs text-gray-400 mb-1 line-clamp-2">{p.features}</p>
                )}
                {p.description && (
                  <p className="text-xs text-gray-500 line-clamp-3">{p.description}</p>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
