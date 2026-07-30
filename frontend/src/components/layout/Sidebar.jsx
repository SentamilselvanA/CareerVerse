import { Link, useLocation } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import { LayoutDashboard, BookOpen, Briefcase, User, Settings, Sparkles, X, ChevronRight } from "lucide-react";
import { cn } from "@/utils";

const navItems = [
  { icon: LayoutDashboard, label: "Dashboard",    to: "/dashboard" },
  { icon: BookOpen,        label: "Learning Path", to: "/learning-path" },
  { icon: Briefcase,       label: "Job Matching",  to: "/jobs" },
  { icon: User,            label: "Profile",       to: "/profile" },
  { icon: Settings,        label: "Settings",      to: "/settings" },
];

function SidebarContent({ onClose }) {
  const { pathname } = useLocation();
  return (
    <div className="flex h-full flex-col">
      <div className="flex h-16 items-center justify-between px-4 border-b border-[#f1f5f9]">
        <Link to="/dashboard" className="flex items-center gap-2.5">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg gradient-primary shadow-sm">
            <Sparkles className="h-4 w-4 text-white" />
          </div>
          <div>
            <span className="font-bold text-[#0f172a] text-sm">CareerVerse</span>
            <p className="text-[10px] text-[#94a3b8] leading-none">AI Career Guide</p>
          </div>
        </Link>
        {onClose && (
          <button onClick={onClose} className="lg:hidden rounded-lg p-1.5 text-[#64748b] hover:bg-[#f1f5f9]">
            <X className="h-4 w-4" />
          </button>
        )}
      </div>

      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
        <p className="px-3 mb-2 text-[10px] font-semibold uppercase tracking-wider text-[#94a3b8]">Navigation</p>
        {navItems.map(({ icon: Icon, label, to }) => {
          const active = pathname === to || pathname.startsWith(to + "/");
          return (
            <Link key={to} to={to} onClick={onClose}
              className={cn("group flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-all duration-150",
                active ? "bg-[#eef2ff] text-[#4f46e5]" : "text-[#64748b] hover:bg-[#f8fafc] hover:text-[#0f172a]"
              )}
            >
              <Icon className={cn("h-4 w-4 shrink-0", active ? "text-[#4f46e5]" : "text-[#94a3b8] group-hover:text-[#64748b]")} />
              <span className="flex-1">{label}</span>
              {active && <ChevronRight className="h-3.5 w-3.5 text-[#4f46e5]" />}
            </Link>
          );
        })}
      </nav>

      <div className="p-4 border-t border-[#f1f5f9]">
        <div className="rounded-xl bg-gradient-to-br from-[#4f46e5]/10 to-[#7c3aed]/10 border border-[#c7d2fe] p-3">
          <div className="flex items-center gap-2 mb-1.5">
            <Sparkles className="h-3.5 w-3.5 text-[#4f46e5]" />
            <span className="text-xs font-semibold text-[#4f46e5]">AI Powered</span>
          </div>
          <p className="text-[11px] text-[#64748b] leading-relaxed">Gemini AI + LangGraph multi-agent system</p>
        </div>
      </div>
    </div>
  );
}

export function Sidebar({ open, onClose }) {
  return (
    <>
      <aside className="hidden lg:flex w-60 shrink-0 flex-col border-r border-[#e2e8f0] bg-white h-screen sticky top-0">
        <SidebarContent />
      </aside>

      <AnimatePresence>
        {open && (
          <>
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
              className="fixed inset-0 z-40 bg-black/40 lg:hidden" onClick={onClose} />
            <motion.aside
              initial={{ x: -280 }} animate={{ x: 0 }} exit={{ x: -280 }}
              transition={{ type: "spring", damping: 25, stiffness: 200 }}
              className="fixed left-0 top-0 z-50 h-full w-64 bg-white shadow-xl lg:hidden"
            >
              <SidebarContent onClose={onClose} />
            </motion.aside>
          </>
        )}
      </AnimatePresence>
    </>
  );
}
