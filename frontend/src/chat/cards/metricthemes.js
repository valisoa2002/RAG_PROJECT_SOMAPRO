/**
 * metricThemes.js
 * ─────────────────────────────────────────────────────────────────────────────
 * Dictionnaire centralisé des couleurs par type de métrique industrielle.
 * Utilisé par SparklineCard, MetricCardGrid, et tout composant de visualisation.
 *
 * Chaque entrée définit :
 *   label        — nom affiché dans le badge
 *   stroke       — couleur principale de la courbe / valeur
 *   area         — couleur de la zone sous la courbe (même teinte, ~13% opacité)
 *   target_color — couleur de la ligne de seuil cible
 *   reverse      — true = "moins c'est mieux" (rebuts, coût, arrêts...)
 *
 * Pour détecter automatiquement le thème depuis le backend,
 * le champ `metric_type` renvoyé par l'API doit correspondre à une clé ici.
 */
export const METRIC_THEMES = {
  // ── Composantes OEE / TRS ──────────────────────────────────────────────────
  trs: {
    label: "TRS",
    stroke: "#22c55e",
    area: "rgba(34,197,94,0.13)",
    target_color: "#15803d",
    reverse: false,
  },
  disponibilite: {
    label: "Disponibilité",
    stroke: "#f97316",
    area: "rgba(249,115,22,0.13)",
    target_color: "#c2410c",
    reverse: false,
  },
  performance: {
    label: "Performance",
    stroke: "#3b82f6",
    area: "rgba(59,130,246,0.13)",
    target_color: "#1d4ed8",
    reverse: false,
  },
  qualite: {
    label: "Qualité",
    stroke: "#a855f7",
    area: "rgba(168,85,247,0.13)",
    target_color: "#7e22ce",
    reverse: false,
  },

  // ── Défauts & rebuts ───────────────────────────────────────────────────────
  rebuts: {
    label: "Rebuts",
    stroke: "#ef4444",
    area: "rgba(239,68,68,0.13)",
    target_color: "#b91c1c",
    reverse: true,   // moins c'est mieux
  },
  arrets: {
    label: "Arrêts",
    stroke: "#f43f5e",
    area: "rgba(244,63,94,0.13)",
    target_color: "#be123c",
    reverse: true,
  },

  // ── Énergie & coûts ───────────────────────────────────────────────────────
  energie: {
    label: "Énergie",
    stroke: "#eab308",
    area: "rgba(234,179,8,0.13)",
    target_color: "#a16207",
    reverse: true,   // moins on consomme, mieux c'est
  },
  cout: {
    label: "Coût",
    stroke: "#ec4899",
    area: "rgba(236,72,153,0.13)",
    target_color: "#9d174d",
    reverse: true,
  },
  revenu: {
    label: "Revenu",
    stroke: "#10b981",
    area: "rgba(16,185,129,0.13)",
    target_color: "#047857",
    reverse: false,
  },

  // ── Production & cadences ─────────────────────────────────────────────────
  cadence: {
    label: "Cadence",
    stroke: "#06b6d4",
    area: "rgba(6,182,212,0.13)",
    target_color: "#0e7490",
    reverse: false,
  },
  production: {
    label: "Production",
    stroke: "#6366f1",
    area: "rgba(99,102,241,0.13)",
    target_color: "#4338ca",
    reverse: false,
  },

  // ── Fallback ───────────────────────────────────────────────────────────────
  default: {
    label: "Métrique",
    stroke: "#888780",
    area: "rgba(136,135,128,0.13)",
    target_color: "#5f5e5a",
    reverse: false,
  },
};

/**
 * Résout automatiquement le thème depuis un nom de métrique quelconque.
 * Tolère les variantes (majuscules, accents partiels, mots-clés).
 *
 * Exemples :
 *   resolveTheme("TRS")              → METRIC_THEMES.trs
 *   resolveTheme("taux_rebuts")      → METRIC_THEMES.rebuts
 *   resolveTheme("disponibilite")    → METRIC_THEMES.disponibilite
 *   resolveTheme("cout_energie")     → METRIC_THEMES.energie
 *   resolveTheme("inconnu")          → METRIC_THEMES.default
 */
export function resolveTheme(metricName = "") {
  const key = metricName.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");

  if (METRIC_THEMES[key]) return METRIC_THEMES[key];

  // Matching par mots-clés
  if (key.includes("trs") || key.includes("oee")) return METRIC_THEMES.trs;
  if (key.includes("dispo")) return METRIC_THEMES.disponibilite;
  if (key.includes("perf")) return METRIC_THEMES.performance;
  if (key.includes("qual")) return METRIC_THEMES.qualite;
  if (key.includes("rebut") || key.includes("defaut") || key.includes("nc"))
    return METRIC_THEMES.rebuts;
  if (key.includes("arret") || key.includes("panne")) return METRIC_THEMES.arrets;
  if (key.includes("energ") || key.includes("kwh")) return METRIC_THEMES.energie;
  if (key.includes("cout") || key.includes("cost")) return METRIC_THEMES.cout;
  if (key.includes("revenu") || key.includes("chiffre") || key.includes("ca"))
    return METRIC_THEMES.revenu;
  if (key.includes("cadence") || key.includes("vitesse") || key.includes("pcs"))
    return METRIC_THEMES.cadence;
  if (key.includes("prod") || key.includes("qte") || key.includes("quantite"))
    return METRIC_THEMES.production;

  return METRIC_THEMES.default;
}