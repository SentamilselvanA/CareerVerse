import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import { Bell, ChevronDown, LogOut, Settings, User, Menu, Sparkles } from "lucide-react";
import { useAuth } from "@/store/authContext";
import { getInitials } from "@/utils";

export function Navbar({ onMenuClick }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);

  const handleLogout = () => { logout(); navigate("/login"); };

  return (
    <header className="sticky top-0 z-30 h-16 border-b border-[#e2e8f0] bg-white/80 backdrop-blur-md">
      <div className="flex h-full items-center justify-between px-4 lg:px-6">
        <div className="flex items-center gap-3">
          <button onClick={onMenuClick} className="lg:hidden rounded-lg p-2 text-[#64748b] hover:bg-[#f1f5f9] transition-colors">
            <Menu className="h-5 w-5" />
          </button>
          <Link to="/dashboard" className="flex items-center gap-2 lg:hidden">
            <div className="flex h-7 w-7 items-center justify-center rounded-lg gradient-primary">
              <Sparkles className="h-4 w-4 text-white" />
            </div>
            <span className="font-bold text-[#0f172a]">CareerVerse</span>
          </Link>
        </div>

        <div className="flex items-center gap-2 ml-auto">
          <button className="relative rounded-lg p-2 text-[#64748b] hover:bg-[#f1f5f9] transition-colors">
            <Bell className="h-5 w-5" />
            <span className="absolute top-1.5 right-1.5 h-2 w-2 rounded-full bg-[#4f46e5]" />
          </button>

          <div className="relative">
            <button onClick={() => setOpen((v) => !v)} className="flex items-center gap-2 rounded-lg px-2 py-1.5 hover:bg-[#f1f5f9] transition-colors">
              <div className="flex h-8 w-8 items-center justify-center rounded-full gradient-primary text-white text-xs font-bold">
                {user ? getInitials(user.full_name) : "U"}
              </div>
              <div className="hidden sm:block text-left">
                <p className="text-sm font-medium text-[#0f172a] leading-none">{user?.full_name ?? "User"}</p>
                <p className="text-xs text-[#64748b] mt-0.5">{user?.email}</p>
              </div>
              <ChevronDown className="h-4 w-4 text-[#94a3b8]" />
            </button>

            <AnimatePresence>
              {open && (
                <>
                  <div className="fixed inset-0 z-10" onClick={() => setOpen(false)} />
                  <motion.div
                    initial={{ opacity: 0, y: -8, scale: 0.95 }}
                    animate={{ opacity: 1, y: 0, scale: 1 }}
                    exit={{ opacity: 0, y: -8, scale: 0.95 }}
                    transition={{ duration: 0.15 }}
                    className="absolute right-0 top-full mt-2 z-20 w-52 rounded-xl border border-[#e2e8f0] bg-white shadow-lg py-1"
                  >
                    <div className="px-3 py-2 border-b border-[#f1f5f9]">
                      <p className="text-sm font-medium text-[#0f172a]">{user?.full_name}</p>
                      <p className="text-xs text-[#64748b]">{user?.email}</p>
                    </div>
                    {[{ icon: User, label: "Profile", to: "/profile" }, { icon: Settings, label: "Settings", to: "/settings" }].map(({ icon: Icon, label, to }) => (
                      <Link key={to} to={to} onClick={() => setOpen(false)} className="flex items-center gap-2.5 px-3 py-2 text-sm text-[#374151] hover:bg-[#f8fafc] transition-colors">
                        <Icon className="h-4 w-4 text-[#64748b]" />{label}
                      </Link>
                    ))}
                    <div className="border-t border-[#f1f5f9] mt-1 pt-1">
                      <button onClick={handleLogout} className="flex w-full items-center gap-2.5 px-3 py-2 text-sm text-rose-600 hover:bg-rose-50 transition-colors">
                        <LogOut className="h-4 w-4" />Sign out
                      </button>
                    </div>
                  </motion.div>
                </>
              )}
            </AnimatePresence>
          </div>
        </div>
      </div>
    </header>
  );
}
