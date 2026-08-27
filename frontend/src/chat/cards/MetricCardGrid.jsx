import { IconArrowUpRight, IconArrowDownRight } from "@tabler/icons-react";

export default function MetricCardGrid({ metrics }) {
  return (
    <div className="grid grid-cols-3 gap-2 mb-3">
      {metrics.map((m) => (
        <div key={m.label} className="bg-base-200 rounded-lg px-3 py-2.5">
          <p className="text-[11px] text-base-content/50 mb-1">{m.label}</p>
          <p
            className={`text-lg font-medium flex items-center gap-1 ${
              m.trend === "up" ? "text-success" : m.trend === "down" ? "text-error" : "text-base-content"
            }`}
          >
            {m.trend === "up" && <IconArrowUpRight size={16} />}
            {m.trend === "down" && <IconArrowDownRight size={16} />}
            {m.value}
          </p>
        </div>
      ))}
    </div>
  );
}
