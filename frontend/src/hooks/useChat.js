import { useState } from "react";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function fetchAIResponse(question) {
  const res = await fetch(`${API_BASE_URL}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });

  if (!res.ok) {
    throw new Error(`Erreur API (${res.status})`);
  }

  const data = await res.json();
  return { role: "assistant", ...data };
}

export function useChat() {
  const [messages, setMessages] = useState([]);
  const [isThinking, setIsThinking] = useState(false);
  const [error, setError] = useState(null);

  async function sendMessage(text) {
    setMessages((prev) => [...prev, { role: "user", text }]);
    setIsThinking(true);
    setError(null);

    try {
      const response = await fetchAIResponse(text);
      setMessages((prev) => [...prev, response]);
    } catch (err) {
      setError(err.message);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: "Une erreur est survenue lors de la communication avec le serveur. Vérifiez que le backend est bien lancé.",
        },
      ]);
    } finally {
      setIsThinking(false);
    }
  }

  function reset() {
    setMessages([]);
    setError(null);
  }

  return { messages, isThinking, error, sendMessage, reset };
}
