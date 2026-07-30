import { useState, useEffect, useRef } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import { LayoutDashboard, BookOpen, Briefcase, User, Settings, Sparkles, Bell, Menu, X, LogOut, ChevronDown } from "lucide-react";
import { useAuth } from "@/store/authContext";
import { Button } from "@/components/ui/Button";
import { getInitials } from "@/utils";

const navItems = [
  { icon: LayoutDashboard, label: "Dashboard", to: "/dashboard" },
  { icon: BookOpen, label: "Learning Path", to: "/learning-path" },
  { icon: Briefcase, label: "Job Matching", to: "/jobs" },
  { icon: User, label: "Profile", to: "/profile" },
  { icon: Settings, label: "Settings", to: "/settings" },
];

export function TopNav() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const { pathname } = useLocation();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const dropdownRef = useRef(null);

  useEffect(() => {
    setMobileOpen(false);
    setDropdownOpen(false);
  }, [pathname]);

  useEffect(() => {
    function handleClickOutside(e) {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target)) {
        setDropdownOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const handleLogout = () => { logout(); navigate("/login"); };

  return (
    <header className="sticky top-0 z-50 border-b border-border bg-surface/90 backdrop-blur-md">
      <div className="max-w-7xl mx-auto flex h-16 items-center justify-between px-4 md:px-6">
        {/* Left: logo + nav links */}
        <div className="flex items-center gap-1 md:gap-6">
          <Link to="/dashboard" className="flex items-center gap-2.5 mr-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg gradient-primary">
              <Sparkles className="h-4 w-4 text-white" />
            </div>
            <span className="font-bold text-dark text-base hidden sm:block">CareerVerse</span>
          </Link>

          <nav className="hidden md:flex items-center gap-1">
            {navItems.map(({ icon: Icon, label, to }) => {
              const active = pathname === to || pathname.startsWith(to + "/");
              return (
                <Link
                  key={to}
                  to={to}
                  className={`flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition-all duration-150 ${
                    active
                      ? "bg-primary-light text-primary"
                      : "text-muted hover:text-dark hover:bg-border-light"
                  }`}
                >
                  <Icon className="h-4 w-4" />
                  <span>{label}</span>
                </Link>
              );
            })}
          </nav>
        </div>

        {/* Right: bell + user */}
        <div className="flex items-center gap-2">
          <button className="relative rounded-lg p-2 text-muted hover:bg-border-light transition-colors">
            <Bell className="h-5 w-5" />
            <span className="absolute top-1.5 right-1.5 h-2 w-2 rounded-full bg-primary" />
          </button>

          {/* Desktop user dropdown */}
          <div className="hidden md:block relative" ref={dropdownRef}>
            <button
              onClick={() => setDropdownOpen((v) => !v)}
              className="flex items-center gap-2 rounded-lg px-2 py-1.5 hover:bg-border-light transition-colors"
            >
              <div className="flex h-8 w-8 items-center justify-center rounded-full gradient-primary text-white text-xs font-bold">
                {user ? getInitials(user.full_name) : "U"}
              </div>
              <span className="text-sm font-medium text-dark max-w-[120px] truncate hidden lg:block">
                {user?.full_name ?? "User"}
              </span>
              <ChevronDown className="h-4 w-4 text-muted-light" />
            </button>

            <AnimatePresence>
              {dropdownOpen && (
                <motion.div
                  initial={{ opacity: 0, y: -8, scale: 0.95 }}
                  animate={{ opacity: 1, y: 0, scale: 1 }}
                  exit={{ opacity: 0, y: -8, scale: 0.95 }}
                  transition={{ duration: 0.15 }}
                  className="absolute right-0 top-full mt-2 z-50 w-52 rounded-xl border border-border bg-surface shadow-card py-1"
                >
                  <div className="px-4 py-2.5 border-b border-border-light">
                    <p className="text-sm font-semibold text-dark">{user?.full_name}</p>
                    <p className="text-xs text-muted mt-0.5 truncate">{user?.email}</p>
                  </div>
                  {[
                    { icon: User, label: "Profile", to: "/profile" },
                    { icon: Settings, label: "Settings", to: "/settings" },
                  ].map(({ icon: Icon, label, to }) => (
                    <Link
                      key={to}
                      to={to}
                      onClick={() => setDropdownOpen(false)}
                      className="flex items-center gap-2.5 px-4 py-2 text-sm text-dark hover:bg-primary-light transition-colors"
                    >
                      <Icon className="h-4 w-4 text-muted" /> {label}
                    </Link>
                  ))}
                  <div className="border-t border-border-light mt-1 pt-1">
                    <button
                      onClick={handleLogout}
                      className="flex w-full items-center gap-2.5 px-4 py-2 text-sm text-danger hover:bg-rose-50 transition-colors"
                    >
                      <LogOut className="h-4 w-4" /> Sign out
                    </button>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          {/* Mobile hamburger */}
          <button
            onClick={() => setMobileOpen(true)}
            className="md:hidden rounded-lg p-2 text-muted hover:bg-border-light transition-colors"
          >
            <Menu className="h-5 w-5" />
          </button>
        </div>
      </div>

      {/* Mobile drawer */}
      <AnimatePresence>
        {mobileOpen && (
          <>
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 z-40 bg-black/30"
              onClick={() => setMobileOpen(false)}
            />
            <motion.aside
              initial={{ x: -300 }}
              animate={{ x: 0 }}
              exit={{ x: -300 }}
              transition={{ type: "spring", damping: 25, stiffness: 200 }}
              className="fixed left-0 top-0 z-50 h-full w-72 bg-surface shadow-xl"
            >
              <div className="flex h-16 items-center justify-between px-4 border-b border-border-light">
                <Link to="/dashboard" className="flex items-center gap-2.5">
                  <div className="flex h-8 w-8 items-center justify-center rounded-lg gradient-primary">
                    <Sparkles className="h-4 w-4 text-white" />
                  </div>
                  <span className="font-bold text-dark">CareerVerse</span>
                </Link>
                <button
                  onClick={() => setMobileOpen(false)}
                  className="rounded-lg p-1.5 text-muted hover:bg-border-light"
                >
                  <X className="h-5 w-5" />
                </button>
              </div>

              <div className="p-3 space-y-1">
                {navItems.map(({ icon: Icon, label, to }) => {
                  const active = pathname === to || pathname.startsWith(to + "/");
                  return (
                    <Link
                      key={to}
                      to={to}
                      onClick={() => setMobileOpen(false)}
                      className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-all duration-150 ${
                        active
                          ? "bg-primary-light text-primary"
                          : "text-muted hover:text-dark hover:bg-border-light"
                      }`}
                    >
                      <Icon className="h-4 w-4" />
                      <span>{label}</span>
                    </Link>
                  );
                })}
              </div>

              <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-border-light">
                <div className="flex items-center gap-3 mb-3">
                  <div className="flex h-9 w-9 items-center justify-center rounded-full gradient-primary text-white text-xs font-bold">
                    {user ? getInitials(user.full_name) : "U"}
                  </div>
                  <div className="min-w-0 flex-1">
                    <p className="text-sm font-semibold text-dark truncate">{user?.full_name}</p>
                    <p className="text-xs text-muted truncate">{user?.email}</p>
                  </div>
                </div>
                <Button variant="destructive" size="sm" className="w-full" onClick={handleLogout}>
                  <LogOut className="h-4 w-4" /> Sign Out
                </Button>
              </div>
            </motion.aside>
          </>
        )}
      </AnimatePresence>
    </header>
  );
}
