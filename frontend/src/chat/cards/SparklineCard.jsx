import { resolveTheme } from "./metricThemes";

/**
 * SparklineCard — Version avec couleurs dynamiques par type de métrique
 *
 * Props :
 *   label      {string}   Titre affiché
 *   points     {number[]} Valeurs à tracer
 *   labels     {string[]} (optionnel) Labels axe X
 *   unit       {string}   (optionnel) Unité — défaut "%"
 *   target     {number}   (optionnel) Seuil cible
 *   decimals   {number}   (optionnel) Décimales — défaut 1
 *   metric     {string}   (optionnel) Type de métrique pour la couleur
 *                         Ex: "trs", "disponibilite", "rebuts", "energie"...
 *                         Si absent, le thème est déduit automatiquement du label.
 */
export default function SparklineCard({
  label, points, labels, unit = "%", target, decimals = 1, metric,
}) {
  const theme = resolveTheme(metric || label);

  const W = 320, H = 110, PL = 42, PR = 10, PT = 10, PB = 22;
  const chartW = W - PL - PR, chartH = H - PT - PB;

  if (!points || points.length === 0) {
    return (
      <div className="bg-base-200 rounded-xl px-4 py-3 mb-3 border border-base-300">
        <p className="text-[11px] font-medium text-base-content/55 mb-1">{label}</p>
        <p className="text-xs text-base-content/35 italic">Pas assez de données.</p>
      </div>
    );
  }

  if (points.length === 1) {
    return (
      <div className="bg-base-200 rounded-xl px-4 py-3 mb-3 border border-base-300">
        <MetricBadge theme={theme} />
        <p className="text-[11px] font-medium text-base-content/55 mb-1">{label}</p>
        <p className="text-2xl font-bold" style={{ color: theme.stroke }}>
          {points[0].toFixed(decimals)}
          <span className="text-[11px] font-normal ml-1 text-base-content/50">{unit}</span>
        </p>
      </div>
    );
  }

  const min = Math.min(...points);
  const max = Math.max(...points);
  const avg = points.reduce((a, b) => a + b, 0) / points.length;
  const last = points[points.length - 1];
  const delta = last - avg;

  const margin = (max - min) * 0.08 || 2;
  const yMin = Math.max(0, min - margin), yMax = max + margin, yRange = yMax - yMin || 1;

  const px = (i) => PL + (i / (points.length - 1)) * chartW;
  const py = (v) => PT + chartH - ((v - yMin) / yRange) * chartH;

  const isGood = target == null
    ? true
    : theme.reverse ? last <= target : last >= target;

  const activeStroke = isGood ? theme.stroke : (theme.reverse ? "#ef4444" : "#f97316");
  const activeArea   = isGood ? theme.area   : (theme.reverse ? "rgba(239,68,68,0.13)" : "rgba(249,115,22,0.13)");
  const deltaGood = theme.reverse ? delta <= 0 : delta >= 0;
  const deltaColor = deltaGood ? "#22c55e" : "#f97316";

  const pathD = points.map((p, i) => `${i === 0 ? "M" : "L"}${px(i).toFixed(1)},${py(p).toFixed(1)}`).join(" ");
  const areaD = `${pathD} L${px(points.length-1).toFixed(1)},${(PT+chartH).toFixed(1)} L${PL},${(PT+chartH).toFixed(1)}Z`;

  const yTicks = [yMin, yMin + yRange * 0.5, yMax];
  const xCount = Math.min(5, points.length);
  const xIdxs = Array.from({ length: xCount }, (_, i) => Math.round((i / (xCount - 1)) * (points.length - 1)));

  const uid = (metric || label).replace(/\W/g, "").slice(0, 12) + Math.random().toString(36).slice(2, 6);
  const gradId = `grad-${uid}`, clipId = `clip-${uid}`;
  const fmt = (v) => decimals === 0 ? Math.round(v).toLocaleString("fr-FR") : v.toFixed(decimals);

  return (
    <div className="bg-base-200 rounded-xl px-4 pt-3 pb-2 mb-3 border border-base-300">
      <MetricBadge theme={theme} />
      <div className="flex items-start justify-between mb-1.5">
        <p className="text-[11px] font-medium text-base-content/55 leading-tight max-w-[55%]">{label}</p>
        <div className="flex flex-col items-end gap-0.5">
          <span className="text-lg font-bold leading-none" style={{ color: activeStroke }}>
            {fmt(last)}<span className="text-[11px] font-normal ml-0.5 text-base-content/50">{unit}</span>
          </span>
          <span className="text-[10px] font-medium" style={{ color: deltaColor }}>
            {delta >= 0 ? "▲" : "▼"} {fmt(Math.abs(delta))}{unit} vs moy.
          </span>
        </div>
      </div>

      <svg viewBox={`0 0 ${W} ${H}`} width="100%" height={H} style={{ overflow: "visible", display: "block" }}>
        <defs>
          <linearGradient id={gradId} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={activeArea} />
            <stop offset="100%" stopColor="transparent" />
          </linearGradient>
          <clipPath id={clipId}><rect x={PL} y={PT} width={chartW} height={chartH} /></clipPath>
        </defs>

        {yTicks.map((t) => (
          <g key={t}>
            <line x1={PL} y1={py(t)} x2={PL + chartW} y2={py(t)}
              style={{ stroke: "var(--bc,#888)", strokeOpacity: 0.12, strokeWidth: 1, strokeDasharray: "3 4" }} />
            <text x={PL - 4} y={py(t) + 3.5} textAnchor="end"
              style={{ fill: "var(--bc,#888)", fillOpacity: 0.5, fontSize: 8.5, fontFamily: "inherit", fontVariantNumeric: "tabular-nums" }}>
              {decimals === 0 ? Math.round(t).toLocaleString("fr-FR") : t.toFixed(0)}
            </text>
          </g>
        ))}

        {target != null && target >= yMin && target <= yMax && (
          <>
            <line x1={PL} y1={py(target)} x2={PL + chartW} y2={py(target)}
              style={{ stroke: theme.target_color, strokeWidth: 1.2, strokeDasharray: "5 4", opacity: 0.65 }} />
            <text x={PL + chartW + 3} y={py(target) + 4}
              style={{ fill: theme.target_color, fontSize: 8, fontFamily: "inherit", opacity: 0.8 }}>cible</text>
          </>
        )}

        <path d={areaD} clipPath={`url(#${clipId})`} style={{ fill: `url(#${gradId})` }} />
        <path d={pathD} clipPath={`url(#${clipId})`}
          style={{ fill: "none", stroke: activeStroke, strokeWidth: 2, strokeLinecap: "round", strokeLinejoin: "round" }} />
        <circle cx={px(points.length - 1)} cy={py(last)} r={4}
          style={{ fill: "hsl(var(--b2,var(--b1)))", stroke: activeStroke, strokeWidth: 2.5 }} />

        {xIdxs.map((idx) => (
          <text key={idx} x={px(idx)} y={PT + chartH + 14} textAnchor="middle"
            style={{ fill: "var(--bc,#888)", fillOpacity: 0.5, fontSize: 8, fontFamily: "inherit" }}>
            {labels ? labels[idx] : `J${idx + 1}`}
          </text>
        ))}
      </svg>

      <div className="flex justify-between mt-0.5 px-1">
        {[["Min", min], ["Moy.", avg], ["Max", max], ...(target != null ? [["Cible", target]] : [])].map(([lbl, val]) => (
          <div key={lbl} className="flex flex-col items-center">
            <span className="text-[9px] text-base-content/35 uppercase tracking-wide">{lbl}</span>
            <span className="text-[10px] font-semibold text-base-content/60"
              style={lbl === "Cible" ? { color: theme.target_color } : {}}>
              {fmt(val)}{unit}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}

function MetricBadge({ theme }) {
  return (
    <span className="inline-block text-[9px] font-medium px-2 py-0.5 rounded-full mb-1"
      style={{ background: theme.area, color: theme.stroke }}>
      {theme.label}
    </span>
  );
}