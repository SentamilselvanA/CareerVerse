import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Sparkles, Home, LayoutDashboard } from "lucide-react";
import { Button } from "@/components/ui/Button";

export function NotFoundPage() {
  return (
    <div className="relative min-h-screen gradient-hero flex items-center justify-center px-4 overflow-hidden">
      <div className="ambient-glow ambient-primary w-[500px] h-[500px] top-[-20%] right-[-10%]" />
      <div className="ambient-glow ambient-secondary w-[400px] h-[400px] bottom-[-20%] left-[-10%]" />

      <motion.div
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, type: "spring", damping: 20 }}
        className="relative z-10 text-center"
      >
        <div className="flex justify-center mb-6">
          <motion.div
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ delay: 0.2, type: "spring", damping: 15 }}
            className="flex h-20 w-20 items-center justify-center rounded-2xl gradient-primary shadow-glow"
          >
            <Sparkles className="h-10 w-10 text-white" />
          </motion.div>
        </div>

        <motion.div
          initial={{ opacity: 0, scale: 0.5 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.3, duration: 0.4 }}
        >
          <h1 className="text-8xl md:text-9xl font-extrabold text-white mb-2 tracking-tight">404</h1>
        </motion.div>

        <p className="text-xl font-bold text-white mb-1">Page not found</p>
        <p className="text-slate-300 mb-8 max-w-xs mx-auto">
          The page you&apos;re looking for doesn&apos;t exist or has been moved.
        </p>

        <div className="flex flex-col sm:flex-row gap-3 justify-center">
          <Link to="/">
            <Button variant="gradient" size="lg" className="gap-2">
              <Home className="h-4 w-4" /> Go Home
            </Button>
          </Link>
          <Link to="/dashboard">
            <Button
              variant="outline"
              size="lg"
              className="border-white/20 text-white hover:bg-white/10 hover:text-white hover:border-white/30 gap-2"
            >
              <LayoutDashboard className="h-4 w-4" /> Dashboard
            </Button>
          </Link>
        </div>
      </motion.div>
    </div>
  );
}
