import {
  IconPlus,
  IconMessageCircle,
  IconHistory,
  IconDatabase,
  IconSearch,
  IconDots,
} from "@tabler/icons-react";
import { recentConversations } from "../data/mockConversations";

export default function Sidebar({ onNewConversation, activeConversationId, onSelectConversation }) {
  return (
    <aside className="w-64 shrink-0 bg-neutral text-neutral-content flex flex-col h-screen">
      <div className="flex items-center gap-2 px-4 h-14 border-b border-neutral-content/10">
        <div className="w-7 h-7 rounded bg-primary flex items-center justify-center text-primary-content font-semibold text-sm">
          V
        </div>
        <div>
          <p className="text-sm font-semibold leading-tight">VALISOA</p>
          <p className="text-[10px] uppercase tracking-wide text-neutral-content/50 leading-tight">
            Intelligence industrielle
          </p>
        </div>
      </div>

      <div className="px-3 pt-3">
        <button
          onClick={onNewConversation}
          className="btn btn-primary btn-sm w-full justify-start gap-2 normal-case"
        >
          <IconPlus size={16} />
          Nouvelle conversation
        </button>
      </div>

      <nav className="px-3 pt-4 space-y-0.5">
        <p className="px-2 text-[10px] uppercase tracking-wide text-neutral-content/40 mb-1">
          Espace de travail
        </p>
        <NavItem icon={<IconMessageCircle size={16} />} label="Conversations" badge={recentConversations.length} active />
        <NavItem icon={<IconHistory size={16} />} label="Activité" />
        <NavItem icon={<IconDatabase size={16} />} label="Sources de données" />
      </nav>

      <div className="px-3 pt-5 flex items-center justify-between">
        <p className="text-[10px] uppercase tracking-wide text-neutral-content/40">
          Conversations récentes
        </p>
        <IconSearch size={14} className="text-neutral-content/40" />
      </div>

      <div className="flex-1 overflow-y-auto px-2 pt-1 space-y-0.5">
        {recentConversations.map((c) => (
          <button
            key={c.id}
            onClick={() => onSelectConversation?.(c.id)}
            className={`w-full text-left px-2.5 py-2 rounded-lg transition-colors ${
              activeConversationId === c.id
                ? "bg-neutral-content/10"
                : "hover:bg-neutral-content/5"
            }`}
          >
            <div className="flex items-baseline justify-between gap-2">
              <p className="text-xs font-medium truncate">{c.title}</p>
              <span className="text-[10px] text-neutral-content/40 shrink-0">{c.time}</span>
            </div>
            <p className="text-[11px] text-neutral-content/50 truncate mt-0.5">{c.preview}</p>
          </button>
        ))}
      </div>

      <div className="p-3 border-t border-neutral-content/10">
        <button className="w-full flex items-center gap-2.5 px-2 py-1.5 rounded-lg hover:bg-neutral-content/5">
          <div className="avatar placeholder">
            <div className="bg-secondary text-secondary-content rounded-full w-7">
              <span className="text-xs">RS</span>
            </div>
          </div>
          <div className="flex-1 text-left">
            <p className="text-xs font-medium leading-tight">Riley Stone</p>
            <p className="text-[10px] text-neutral-content/40 leading-tight">
              Responsable des opérations
            </p>
          </div>
          <IconDots size={14} className="text-neutral-content/40" />
        </button>
      </div>
    </aside>
  );
}

function NavItem({ icon, label, badge, active }) {
  return (
    <button
      className={`w-full flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-sm transition-colors ${
        active ? "bg-neutral-content/10 text-neutral-content" : "text-neutral-content/60 hover:bg-neutral-content/5"
      }`}
    >
      {icon}
      <span className="flex-1 text-left">{label}</span>
      {badge != null && (
        <span className="badge badge-sm bg-neutral-content/15 border-none text-neutral-content/70">
          {badge}
        </span>
      )}
    </button>
  );
}
