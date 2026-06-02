import { useState, useEffect, useRef, useCallback } from "react";

interface Message {
  id: number;
  role: string;
  content: string;
  reply_style: string | null;
  created_at: string;
}

interface AIReply {
  intent: string;
  intent_label: string;
  confidence: string;
  professional: string;
  friendly: string;
  sales: string;
}

interface Props {
  convId: number | null;
}

type ReplyStyle = "professional" | "friendly" | "sales";

const STYLE_LABELS: Record<ReplyStyle, string> = {
  professional: "专业详细",
  friendly: "亲切简洁",
  sales: "促单引导",
};

const STYLE_COLORS: Record<ReplyStyle, string> = {
  professional: "bg-blue-600",
  friendly: "bg-green-600",
  sales: "bg-orange-600",
};

export default function ChatPanel({ convId }: Props) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [aiReply, setAiReply] = useState<AIReply | null>(null);
  const [loading, setLoading] = useState(false);
  const [input, setInput] = useState("");
  const [selectedStyle, setSelectedStyle] = useState<ReplyStyle>("professional");
  const [editingReply, setEditingReply] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  const fetchMessages = useCallback(async () => {
    if (!convId) return;
    const res = await fetch(`/api/conversations/${convId}/messages`);
    const data = await res.json();
    setMessages(data);
    setAiReply(null);
  }, [convId]);

  useEffect(() => {
    fetchMessages();
  }, [fetchMessages]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, aiReply]);

  const sendMessage = async () => {
    if (!input.trim() || !convId || loading) return;

    setLoading(true);
    const msg = input.trim();
    setInput("");

    // Add customer message locally
    const tempMsg: Message = {
      id: Date.now(),
      role: "customer",
      content: msg,
      reply_style: null,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempMsg]);

    // Get AI reply
    const res = await fetch("/api/ai/reply", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ conversation_id: convId, message: msg }),
    });
    const data: AIReply = await res.json();
    setAiReply(data);
    setEditingReply(data[selectedStyle] || "");
    setLoading(false);
  };

  const sendAsOwner = async (content: string, style?: string) => {
    if (!convId) return;
    await fetch(`/api/conversations/${convId}/messages`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ conversation_id: convId, role: "owner", content, reply_style: style || null }),
    });
    setAiReply(null);
    setEditingReply("");
    fetchMessages();
  };

  if (!convId) {
    return (
      <div className="flex-1 flex items-center justify-center bg-gray-900">
        <p className="text-gray-500 text-lg">选择一个对话或创建新对话开始</p>
      </div>
    );
  }

  return (
    <div className="flex-1 flex flex-col bg-gray-900 min-w-0">
      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {messages.map((m) => (
          <div
            key={m.id}
            className={`flex ${m.role === "customer" ? "justify-start" : "justify-end"}`}
          >
            <div
              className={`max-w-[70%] rounded-lg px-4 py-2.5 text-sm leading-relaxed ${
                m.role === "customer"
                  ? "bg-gray-700 text-gray-100"
                  : m.role === "owner"
                  ? "bg-blue-600 text-white"
                  : "bg-green-700 text-white"
              }`}
            >
              {m.reply_style && (
                <span className="text-[10px] opacity-70 block mb-0.5">
                  {STYLE_LABELS[m.reply_style as ReplyStyle] || m.reply_style}
                </span>
              )}
              <p className="whitespace-pre-wrap">{m.content}</p>
            </div>
          </div>
        ))}

        <div ref={bottomRef} />
      </div>

      {/* AI reply panel */}
      {aiReply && (
        <div className="border-t border-gray-700 bg-gray-800 p-4 max-h-[45%] overflow-y-auto shrink-0">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2">
              <span className="text-sm font-medium">AI 建议回复</span>
              <span className="text-[10px] px-1.5 py-0.5 rounded bg-gray-700 text-gray-300">
                {aiReply.intent_label}
              </span>
              <span className="text-[10px] text-gray-500">
                置信度: {aiReply.confidence}
              </span>
            </div>
            <div className="flex gap-1">
              {(Object.keys(STYLE_LABELS) as ReplyStyle[]).map((style) => (
                <button
                  key={style}
                  onClick={() => {
                    setSelectedStyle(style);
                    setEditingReply(aiReply[style]);
                  }}
                  className={`text-xs px-2.5 py-1 rounded font-medium transition-colors ${
                    selectedStyle === style
                      ? STYLE_COLORS[style] + " text-white"
                      : "bg-gray-700 text-gray-400 hover:text-white"
                  }`}
                >
                  {STYLE_LABELS[style]}
                </button>
              ))}
            </div>
          </div>

          <textarea
            value={editingReply}
            onChange={(e) => setEditingReply(e.target.value)}
            className="w-full bg-gray-700 text-sm rounded p-3 outline-none focus:ring-1 focus:ring-blue-500 resize-none text-gray-100 leading-relaxed"
            rows={5}
          />

          <div className="flex gap-2 mt-3">
            <button
              onClick={() => sendAsOwner(editingReply, selectedStyle)}
              className="bg-blue-600 hover:bg-blue-500 text-white text-sm px-4 py-2 rounded font-medium transition-colors"
            >
              以我身份发送 ({STYLE_LABELS[selectedStyle]})
            </button>
            <button
              onClick={() => navigator.clipboard.writeText(editingReply)}
              className="bg-gray-700 hover:bg-gray-600 text-gray-200 text-sm px-4 py-2 rounded font-medium transition-colors"
            >
              复制
            </button>
            <button
              onClick={() => {
                setAiReply(null);
                setEditingReply("");
              }}
              className="text-gray-400 hover:text-white text-sm px-4 py-2 transition-colors"
            >
              忽略
            </button>
          </div>
        </div>
      )}

      {/* Input */}
      <div className="border-t border-gray-700 p-3 flex gap-2 shrink-0">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && sendMessage()}
          placeholder="输入客户消息，模拟客户提问..."
          className="flex-1 bg-gray-700 rounded-lg px-4 py-2.5 text-sm outline-none focus:ring-1 focus:ring-blue-500 placeholder-gray-400"
          disabled={loading}
        />
        <button
          onClick={sendMessage}
          disabled={loading || !input.trim()}
          className="bg-blue-600 hover:bg-blue-500 disabled:bg-gray-700 disabled:text-gray-500 text-white text-sm px-5 py-2.5 rounded-lg font-medium transition-colors shrink-0"
        >
          {loading ? "思考中..." : "发送"}
        </button>
      </div>
    </div>
  );
}
