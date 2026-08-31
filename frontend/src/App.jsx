import { useTheme } from "./hooks/useTheme";
import { useChat } from "./hooks/useChat";
import Sidebar from "./layout/Sidebar";
import Topbar from "./layout/Topbar";
import LandingScreen from "./chat/LandingScreen";
import ChatThread from "./chat/ChatThread";
import ChatInput from "./chat/ChatInput";

export default function App() {
  const { isDark, toggleTheme } = useTheme();
  const { messages, isThinking, sendMessage, reset } = useChat();

  const hasMessages = messages.length > 0;

  return (
    <div className="flex h-screen bg-base-100 text-base-content font-sans">
      <Sidebar onNewConversation={reset} />

      <div className="flex-1 flex flex-col min-w-0">
        <Topbar isDark={isDark} onToggleTheme={toggleTheme} />

        {hasMessages ? (
          <ChatThread messages={messages} isThinking={isThinking} onSelectAction={sendMessage} />
        ) : (
          <LandingScreen onAsk={sendMessage} />
        )}

        <ChatInput onSend={sendMessage} disabled={isThinking} />
      </div>
    </div>
  );
}