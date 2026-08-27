import { IconArrowUpRight } from "@tabler/icons-react";

export default function SuggestedActions({ actions, onSelect }) {
  return (
    <div className="flex flex-wrap gap-2">
      {actions.map((a) => (
        <button
          key={a}
          onClick={() => onSelect(a)}
          className="btn btn-xs btn-outline normal-case gap-1"
        >
          {a}
          <IconArrowUpRight size={12} />
        </button>
      ))}
    </div>
  );
}
