import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Link, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Sparkles, Eye, EyeOff, Mail, Lock } from "lucide-react";
import { useState } from "react";
import { Button } from "@/components/ui/Button";
import { Input, Label } from "@/components/ui/FormElements";
import { authService } from "@/services/auth";
import { useAuth } from "@/store/authContext";
import { getErrorMessage } from "@/utils";

const schema = z.object({
  email: z.string().email("Enter a valid email"),
  password: z.string().min(1, "Password is required"),
});

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [showPw, setShowPw] = useState(false);
  const [serverError, setServerError] = useState("");

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm({ resolver: zodResolver(schema) });

  const onSubmit = async (data) => {
    setServerError("");
    try {
      const tokens = await authService.login(data);
      authService.saveTokens(tokens);
      const user = await authService.me();
      login(user);
      navigate("/dashboard");
    } catch (err) {
      setServerError(getErrorMessage(err));
    }
  };

  return (
    <div className="min-h-screen gradient-hero-alt flex items-center justify-center px-4 relative overflow-hidden">
      {/* Decorative orbs */}
      <div className="ambient-glow ambient-primary w-96 h-96 top-[-10%] right-[-10%]" />
      <div className="ambient-glow ambient-secondary w-80 h-80 bottom-[-15%] left-[-10%]" />
      <div className="ambient-glow ambient-accent w-64 h-64 bottom-[30%] right-[-5%]" />

      <motion.div
        initial={{ opacity: 0, y: 24 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, type: "spring", damping: 20 }}
        className="w-full max-w-md relative z-10"
      >
        <div className="bg-surface/90 backdrop-blur-xl rounded-2xl border border-white/10 p-8 md:p-10 shadow-2xl">
          {/* Header */}
          <div className="flex items-center justify-center mb-8">
            <Link to="/" className="flex items-center gap-2.5 group">
              <motion.div
                whileHover={{ rotate: 20, scale: 1.1 }}
                className="flex h-10 w-10 items-center justify-center rounded-xl gradient-primary shadow-glow"
              >
                <Sparkles className="h-5 w-5 text-white" />
              </motion.div>
              <span className="font-bold text-xl text-dark">CareerVerse</span>
            </Link>
          </div>

          <h1 className="text-2xl font-extrabold text-dark text-center mb-1">
            Welcome back
          </h1>
          <p className="text-sm text-muted text-center mb-8">
            Sign in to your career account
          </p>

          {serverError && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: "auto" }}
              className="rounded-xl bg-rose-50 border border-rose-200 px-4 py-3 text-sm text-danger font-medium mb-5"
            >
              {serverError}
            </motion.div>
          )}

          <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
            <div className="space-y-1.5">
              <Label htmlFor="email">Email</Label>
              <Input
                id="email"
                type="email"
                placeholder="you@example.com"
                icon={<Mail className="h-4 w-4" />}
                {...register("email")}
              />
              {errors.email && (
                <p className="text-xs text-danger font-medium mt-1">{errors.email.message}</p>
              )}
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="password">Password</Label>
              <div className="relative">
                <Input
                  id="password"
                  type={showPw ? "text" : "password"}
                  placeholder="Enter your password"
                  icon={<Lock className="h-4 w-4" />}
                  {...register("password")}
                  className="pr-10"
                />
                <button
                  type="button"
                  onClick={() => setShowPw((v) => !v)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-light hover:text-muted transition-colors"
                >
                  {showPw ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                </button>
              </div>
              {errors.password && (
                <p className="text-xs text-danger font-medium mt-1">{errors.password.message}</p>
              )}
            </div>

            <Button
              type="submit"
              variant="gradient"
              size="lg"
              loading={isSubmitting}
              className="w-full"
            >
              {isSubmitting ? "Signing in…" : "Sign In"}
            </Button>
          </form>

          <div className="mt-6 text-center">
            <p className="text-sm text-muted">
              Don't have an account?{" "}
              <Link
                to="/register"
                className="font-semibold text-primary hover:text-primary-hover transition-colors"
              >
                Create one
              </Link>
            </p>
          </div>
        </div>
      </motion.div>
    </div>
  );
}
