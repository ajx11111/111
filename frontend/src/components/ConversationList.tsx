import { useState, useEffect, useCallback } from "react";

interface Conversation {
  id: number;
  customer_name: string;
  customer_tag: string;
  intent: string | null;
  last_message: string | null;
  updated_at: string;
}

interface Props {
  selectedId: number | null;
  onSelect: (id: number) => void;
}

const TAG_COLORS: Record<string, string> = {
  new: "bg-green-600",
  regular: "bg-blue-600",
  vip: "bg-yellow-500",
};

const INTENT_LABELS: Record<string, string> = {
  product_inquiry: "产品咨询",
  price_inquiry: "价格询价",
  stock_shipping: "库存/发货",
  after_sales: "售后问题",
  usage_guide: "使用指导",
  logistics: "催单/物流",
  chitchat: "闲聊",
};

export default function ConversationList({ selectedId, onSelect }: Props) {
  const [convs, setConvs] = useState<Conversation[]>([]);
  const [newName, setNewName] = useState("");

  const fetchConvs = useCallback(async () => {
    const res = await fetch("/api/conversations");
    const data = await res.json();
    setConvs(data);
  }, []);

  useEffect(() => {
    fetchConvs();
  }, [fetchConvs]);

  const createConv = async () => {
    if (!newName.trim()) return;
    const res = await fetch("/api/conversations", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ customer_name: newName.trim(), customer_tag: "new" }),
    });
    const data = await res.json();
    setNewName("");
    onSelect(data.id);
    fetchConvs();
  };

  return (
    <aside className="w-72 bg-gray-800 border-r border-gray-700 flex flex-col shrink-0">
      <div className="p-3 border-b border-gray-700">
        <div className="flex gap-1">
          <input
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && createConv()}
            placeholder="新客户名称..."
            className="flex-1 bg-gray-700 text-sm rounded px-2 py-1.5 outline-none focus:ring-1 focus:ring-blue-500 placeholder-gray-400"
          />
          <button
            onClick={createConv}
            className="bg-blue-600 hover:bg-blue-500 text-white text-sm px-3 py-1.5 rounded font-medium transition-colors"
          >
            +
          </button>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto">
        {convs.length === 0 ? (
          <p className="text-gray-500 text-sm text-center mt-8">暂无对话</p>
        ) : (
          convs.map((c) => (
            <div
              key={c.id}
              onClick={() => onSelect(c.id)}
              className={`p-3 border-b border-gray-700/50 cursor-pointer hover:bg-gray-750 transition-colors ${
                selectedId === c.id ? "bg-gray-700 border-l-2 border-l-blue-500" : ""
              }`}
            >
              <div className="flex items-center justify-between mb-1">
                <span className="text-sm font-medium truncate">{c.customer_name}</span>
                <span
                  className={`text-[10px] px-1.5 py-0.5 rounded-full text-white ${
                    TAG_COLORS[c.customer_tag] || "bg-gray-500"
                  }`}
                >
                  {c.customer_tag === "new" ? "新" : c.customer_tag === "vip" ? "VIP" : "老"}
                </span>
              </div>
              {c.intent && (
                <span className="text-[10px] text-blue-400 bg-blue-400/10 px-1.5 py-0.5 rounded">
                  {INTENT_LABELS[c.intent] || c.intent}
                </span>
              )}
              {c.last_message && (
                <p className="text-xs text-gray-400 mt-1 truncate">{c.last_message}</p>
              )}
            </div>
          ))
        )}
      </div>
    </aside>
  );
}
