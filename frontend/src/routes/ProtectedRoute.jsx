import { Navigate, Outlet } from "react-router-dom";
import { useAuth } from "@/store/authContext";
import { Sparkles } from "lucide-react";

export function ProtectedRoute() {
  const { isAuthenticated, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center bg-background">
        <div className="flex flex-col items-center gap-4">
          <div className="flex h-12 w-12 items-center justify-center rounded-xl gradient-primary animate-pulse-soft">
            <Sparkles className="h-6 w-6 text-white" />
          </div>
          <p className="text-sm text-muted">Loading&hellip;</p>
        </div>
      </div>
    );
  }

  return isAuthenticated ? <Outlet /> : <Navigate to="/login" replace />;
}
