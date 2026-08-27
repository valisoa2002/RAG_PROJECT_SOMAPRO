import { IconActivity, IconHelpCircle, IconSun, IconMoon } from "@tabler/icons-react";

export default function Topbar({ isDark, onToggleTheme }) {
  return (
    <header className="h-14 flex items-center justify-between px-6 border-b border-base-300 bg-base-100">
      <div className="flex items-center gap-2 text-sm text-base-content/60">
        <IconActivity size={16} />
        <span>Espace opérations</span>
      </div>

      <div className="flex items-center gap-4">
        <button
          onClick={onToggleTheme}
          className="btn btn-ghost btn-sm btn-circle"
          aria-label="Changer le thème"
        >
          {isDark ? <IconSun size={16} /> : <IconMoon size={16} />}
        </button>
        <IconHelpCircle size={18} className="text-base-content/40" />
        <div className="flex items-center gap-1.5 text-xs text-base-content/60">
          <span className="w-1.5 h-1.5 rounded-full bg-success" />
          Système opérationnel
        </div>
      </div>
    </header>
  );
}
