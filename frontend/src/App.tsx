import { useState } from "react";
import ConversationList from "./components/ConversationList";
import ChatPanel from "./components/ChatPanel";
import ProductManager from "./components/ProductManager";

type Tab = "chat" | "products";

function App() {
  const [activeTab, setActiveTab] = useState<Tab>("chat");
  const [selectedConvId, setSelectedConvId] = useState<number | null>(null);

  return (
    <div className="h-screen flex flex-col bg-gray-900 text-gray-100">
      {/* Header */}
      <header className="h-14 bg-gray-800 border-b border-gray-700 flex items-center px-4 shrink-0">
        <h1 className="text-lg font-bold text-blue-400">直升机模型AI客服助手</h1>
        <nav className="ml-8 flex gap-1">
          <button
            onClick={() => setActiveTab("chat")}
            className={`px-4 py-1.5 rounded text-sm font-medium transition-colors ${
              activeTab === "chat"
                ? "bg-blue-600 text-white"
                : "text-gray-400 hover:text-white hover:bg-gray-700"
            }`}
          >
            对话面板
          </button>
          <button
            onClick={() => setActiveTab("products")}
            className={`px-4 py-1.5 rounded text-sm font-medium transition-colors ${
              activeTab === "products"
                ? "bg-blue-600 text-white"
                : "text-gray-400 hover:text-white hover:bg-gray-700"
            }`}
          >
            产品知识库
          </button>
        </nav>
      </header>

      {/* Body */}
      <main className="flex-1 flex overflow-hidden">
        {activeTab === "chat" ? (
          <>
            <ConversationList
              selectedId={selectedConvId}
              onSelect={setSelectedConvId}
            />
            <ChatPanel convId={selectedConvId} />
          </>
        ) : (
          <ProductManager />
        )}
      </main>
    </div>
  );
}

export default App;
