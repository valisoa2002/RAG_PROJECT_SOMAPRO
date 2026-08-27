import { useState } from "react";
import { IconArrowUp } from "@tabler/icons-react";

export default function ChatInput({ onSend, disabled }) {
  const [value, setValue] = useState("");

  function handleSubmit(e) {
    e.preventDefault();
    if (!value.trim() || disabled) return;
    onSend(value.trim());
    setValue("");
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  }

  return (
    <div className="px-6 pb-4">
      <form
        onSubmit={handleSubmit}
        className="max-w-3xl mx-auto flex items-end gap-2 bg-base-100 border border-base-300 rounded-2xl px-4 py-3 shadow-sm focus-within:border-primary/50 transition-colors"
      >
        <textarea
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={handleKeyDown}
          rows={1}
          placeholder="Posez une question sur votre production..."
          className="flex-1 resize-none bg-transparent text-sm outline-none placeholder:text-base-content/35 max-h-32"
        />
        <button
          type="submit"
          disabled={!value.trim() || disabled}
          className="btn btn-primary btn-sm btn-circle disabled:opacity-30"
          aria-label="Envoyer"
        >
          <IconArrowUp size={16} />
        </button>
      </form>
      <p className="max-w-3xl mx-auto text-[11px] text-base-content/35 mt-2 px-1 flex justify-between">
        <span>Les analyses de l'IA peuvent être vérifiées sur les données source.</span>
        <span>Entrée pour envoyer · Maj + Entrée pour un saut de ligne</span>
      </p>
    </div>
  );
}
