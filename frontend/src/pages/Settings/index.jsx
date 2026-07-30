import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Settings, Bell, User, LogOut, Moon, Sun, Shield, Sparkles } from "lucide-react";
import { useAuth } from "@/store/authContext";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Input, Label } from "@/components/ui/FormElements";

const fadeUp = {
  initial: { opacity: 0, y: 16 },
  animate: { opacity: 1, y: 0 },
};

function Toggle({ checked, onChange }) {
  return (
    <button
      onClick={() => onChange(!checked)}
      className={`relative inline-flex h-6 w-11 items-center rounded-full transition-all duration-200 ${
        checked ? "bg-primary shadow-soft" : "bg-border"
      }`}
    >
      <span
        className={`inline-block h-4 w-4 rounded-full bg-white shadow-md transition-transform duration-200 ${
          checked ? "translate-x-6" : "translate-x-1"
        }`}
      />
    </button>
  );
}

export function SettingsPage() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [darkMode, setDarkMode] = useState(false);
  const [notifications, setNotifications] = useState({
    email: true,
    push: false,
    weekly: true,
  });

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="relative min-h-screen overflow-hidden">
      <div className="ambient-glow ambient-secondary w-80 h-80 top-[-15%] right-[-10%] opacity-[0.06]" />
      <div className="ambient-glow ambient-accent w-72 h-72 bottom-[-15%] left-[-10%] opacity-[0.06]" />

      <div className="relative z-10 p-6 max-w-2xl mx-auto space-y-6">
        <motion.div {...fadeUp} transition={{ duration: 0.4 }}>
          <h1 className="text-2xl font-extrabold text-dark flex items-center gap-2">
            <Settings className="h-6 w-6 text-primary" /> Settings
          </h1>
        </motion.div>

        {/* Profile */}
        <motion.div {...fadeUp} transition={{ delay: 0, duration: 0.4 }}>
          <Card variant="glass">
            <CardHeader className="pb-3">
              <CardTitle className="text-base flex items-center gap-2">
                <User className="h-4 w-4 text-primary" /> Profile
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid sm:grid-cols-2 gap-4">
                <div className="space-y-1.5">
                  <Label>Full Name</Label>
                  <Input defaultValue={user?.full_name} />
                </div>
                <div className="space-y-1.5">
                  <Label>Email</Label>
                  <Input defaultValue={user?.email} disabled className="opacity-60" />
                </div>
              </div>
              <Button variant="gradient" size="sm">
                <Sparkles className="h-3.5 w-3.5 mr-1" /> Save Changes
              </Button>
            </CardContent>
          </Card>
        </motion.div>

        {/* Appearance */}
        <motion.div {...fadeUp} transition={{ delay: 0.08, duration: 0.4 }}>
          <Card variant="glass">
            <CardHeader className="pb-3">
              <CardTitle className="text-base flex items-center gap-2">
                {darkMode ? (
                  <Moon className="h-4 w-4 text-primary" />
                ) : (
                  <Sun className="h-4 w-4 text-amber-500" />
                )}
                Appearance
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-semibold text-dark">Dark Mode</p>
                  <p className="text-xs text-muted">Switch to dark theme</p>
                </div>
                <Toggle checked={darkMode} onChange={setDarkMode} />
              </div>
            </CardContent>
          </Card>
        </motion.div>

        {/* Notifications */}
        <motion.div {...fadeUp} transition={{ delay: 0.12, duration: 0.4 }}>
          <Card variant="glass">
            <CardHeader className="pb-3">
              <CardTitle className="text-base flex items-center gap-2">
                <Bell className="h-4 w-4 text-secondary" /> Notifications
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {[
                { key: "email", label: "Email Notifications", desc: "Receive updates via email" },
                { key: "push", label: "Push Notifications", desc: "Browser push notifications" },
                { key: "weekly", label: "Weekly Digest", desc: "Weekly career progress summary" },
              ].map(({ key, label, desc }) => (
                <div key={key} className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-semibold text-dark">{label}</p>
                    <p className="text-xs text-muted">{desc}</p>
                  </div>
                  <Toggle
                    checked={notifications[key]}
                    onChange={(v) =>
                      setNotifications((p) => ({ ...p, [key]: v }))
                    }
                  />
                </div>
              ))}
            </CardContent>
          </Card>
        </motion.div>

        {/* Security */}
        <motion.div {...fadeUp} transition={{ delay: 0.16, duration: 0.4 }}>
          <Card variant="glass">
            <CardHeader className="pb-3">
              <CardTitle className="text-base flex items-center gap-2">
                <Shield className="h-4 w-4 text-secondary" /> Security
              </CardTitle>
            </CardHeader>
            <CardContent>
              <Button variant="outline" size="sm">
                <Shield className="h-3.5 w-3.5 mr-1" /> Change Password
              </Button>
            </CardContent>
          </Card>
        </motion.div>

        {/* Logout */}
        <motion.div {...fadeUp} transition={{ delay: 0.2, duration: 0.4 }}>
          <Card variant="outline" className="border-danger/30">
            <CardContent className="p-5">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-semibold text-dark">Sign Out</p>
                  <p className="text-xs text-muted">Sign out of your account on this device</p>
                </div>
                <Button variant="destructive" size="sm" onClick={handleLogout} className="gap-2">
                  <LogOut className="h-3.5 w-3.5" /> Sign Out
                </Button>
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </div>
    </div>
  );
}
