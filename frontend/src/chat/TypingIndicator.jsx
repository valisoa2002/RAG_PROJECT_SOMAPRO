import { IconSparkles } from "@tabler/icons-react";

// Bulle affichée pendant que le backend traite la question (classification
// d'intention -> génération SQL/RAG -> exécution -> mise en forme, cette
// chaîne peut prendre plusieurs secondes). Reprend le même style que les
// réponses du bot (icône ronde accent + IconSparkles) pour rester cohérent
// visuellement.
export default function TypingIndicator() {
  return (
    <div className="flex gap-3">
      <div className="w-7 h-7 rounded-full bg-accent shrink-0 flex items-center justify-center mt-0.5">
        <IconSparkles size={14} className="text-white" />
      </div>
      <div className="bg-base-200 rounded-2xl px-4 py-3 flex items-center gap-1.5" aria-live="polite" aria-label="En train d'écrire">
        <span className="w-1.5 h-1.5 rounded-full bg-base-content/40 animate-bounce [animation-delay:-0.3s]" />
        <span className="w-1.5 h-1.5 rounded-full bg-base-content/40 animate-bounce [animation-delay:-0.15s]" />
        <span className="w-1.5 h-1.5 rounded-full bg-base-content/40 animate-bounce" />
      </div>
    </div>
  );
}