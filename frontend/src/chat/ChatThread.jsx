import { useEffect, useRef } from "react";
import MessageBubble from "./MessageBubble";
import AIResponse from "./AIResponse";
import TypingIndicator from "./TypingIndicator";

export default function ChatThread({ messages, isThinking, onSelectAction }) {
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isThinking]);

  return (
    <div className="flex-1 overflow-y-auto px-6 py-6">
      <div className="max-w-3xl mx-auto space-y-5">
        {messages.map((m, i) =>
          m.role === "user" ? (
            <MessageBubble key={i} text={m.text} />
          ) : (
            <AIResponse key={i} response={m} onSelectAction={onSelectAction} />
          )
        )}
        {isThinking && <TypingIndicator />}
        <div ref={endRef} />
      </div>
    </div>
  );
}