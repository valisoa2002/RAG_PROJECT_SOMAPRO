import { IconSparkles, IconArrowUpRight, IconDatabase, IconClock } from "@tabler/icons-react";
import { suggestedQuestions } from "../data/mockConversations";

export default function LandingScreen({ onAsk }) {
  return (
    <div className="flex-1 flex flex-col items-center justify-center px-6">
      <div className="max-w-xl w-full">
        <div className="w-12 h-12 rounded-xl bg-accent/10 flex items-center justify-center mb-6">
          <IconSparkles size={22} className="text-accent" />
        </div>

        <p className="text-xs uppercase tracking-wider text-base-content/40 font-medium mb-3">
          Intelligence opérationnelle, à la demande
        </p>

        <h1 className="text-4xl font-semibold leading-tight text-base-content mb-1">
          Posez de meilleures questions
        </h1>
        <h1 className="text-4xl font-semibold leading-tight text-base-content/35 mb-4">
          sur votre production.
        </h1>

        <p className="text-sm text-base-content/60 leading-relaxed mb-8">
          VALISOA relie les signaux de votre production et explique ce qui a changé,
          pourquoi c'est important, et ce qu'il faut faire ensuite.
        </p>

        <div className="grid grid-cols-2 gap-2.5 mb-8">
          {suggestedQuestions.map((q) => (
            <button
              key={q}
              onClick={() => onAsk(q)}
              className="flex items-center justify-between gap-2 text-left text-sm px-4 py-3 rounded-xl border border-base-300 hover:border-primary/40 hover:bg-base-200/50 transition-colors"
            >
              <span className="text-base-content/80">{q}</span>
              <IconArrowUpRight size={15} className="text-base-content/30 shrink-0" />
            </button>
          ))}
        </div>

        <div className="flex items-center gap-4 text-xs text-base-content/40">
          <span className="flex items-center gap-1.5">
            <IconDatabase size={13} />3 sources de données connectées
          </span>
          <span className="flex items-center gap-1.5">
            <IconClock size={13} />
            Données mises à jour il y a 8 min
          </span>
        </div>
      </div>
    </div>
  );
}
