import { IconSparkles, IconFileText } from "@tabler/icons-react";
import MetricCardGrid from "./cards/MetricCardGrid";
import SparklineCard from "./cards/SparklineCard";
import TableCard from "./cards/TableCard";
import SuggestedActions from "./cards/SuggestedActions";

export default function AIResponse({ response, onSelectAction }) {
  return (
    <div className="flex gap-3">
      <div className="w-7 h-7 rounded-full bg-accent shrink-0 flex items-center justify-center mt-0.5">
        <IconSparkles size={14} className="text-white" />
      </div>
      <div className="flex-1 min-w-0 max-w-[85%]">
        {response.text && (
          <p className="text-sm text-base-content mb-3 leading-relaxed">{response.text}</p>
        )}

        {response.metrics && <MetricCardGrid metrics={response.metrics} />}

        {response.sparkline && (
          <SparklineCard label={response.sparkline.label} points={response.sparkline.points} />
        )}

        {response.table && (
          <TableCard columns={response.table.columns} rows={response.table.rows} />
        )}

        {response.note && (
          <p className="text-xs text-base-content/55 mb-2.5 leading-relaxed">{response.note}</p>
        )}

        {response.sources && response.sources.length > 0 && (
          <div className="flex flex-wrap gap-1.5 mb-2.5">
            {response.sources.map((s) => (
              <span
                key={s.file}
                className="badge badge-ghost badge-sm gap-1 text-[10px] font-normal"
              >
                <IconFileText size={11} />
                {s.file.split("/").pop()}
              </span>
            ))}
          </div>
        )}

        {response.actions && (
          <SuggestedActions actions={response.actions} onSelect={onSelectAction} />
        )}
      </div>
    </div>
  );
}
