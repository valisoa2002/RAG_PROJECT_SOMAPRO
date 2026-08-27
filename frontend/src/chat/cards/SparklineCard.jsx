export default function SparklineCard({ label, points }) {
  const w = 260;
  const h = 50;
  const min = Math.min(...points);
  const max = Math.max(...points);
  const range = max - min || 1;

  const coords = points
    .map((p, i) => {
      const x = (i / (points.length - 1)) * w;
      const y = h - ((p - min) / range) * h;
      return `${x},${y}`;
    })
    .join(" ");

  const [lastX, lastY] = coords.split(" ").pop().split(",");

  return (
    <div className="bg-base-200 rounded-lg px-3 py-2.5 mb-3">
      <p className="text-[11px] text-base-content/50 mb-2">{label}</p>
      <svg viewBox={`0 0 ${w} ${h}`} width="100%" height={h} role="img" aria-label={label}>
        <polyline
          points={coords}
          fill="none"
          stroke="hsl(var(--in))"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <circle cx={lastX} cy={lastY} r="3.5" fill="hsl(var(--b1))" stroke="hsl(var(--in))" strokeWidth="2" />
      </svg>
    </div>
  );
}
