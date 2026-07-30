import { createContext, useContext, useState, useEffect, useCallback } from "react";
import { authService } from "@/services/auth";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [state, setState] = useState({
    user: null,
    isAuthenticated: authService.isAuthenticated(),
    isLoading: authService.isAuthenticated(),
  });

  const refreshUser = useCallback(async () => {
    try {
      const user = await authService.me();
      setState({ user, isAuthenticated: true, isLoading: false });
    } catch {
      authService.clearTokens();
      setState({ user: null, isAuthenticated: false, isLoading: false });
    }
  }, []);

  useEffect(() => {
    if (authService.isAuthenticated()) refreshUser();
  }, [refreshUser]);

  const login = useCallback((user) => {
    setState({ user, isAuthenticated: true, isLoading: false });
  }, []);

  const logout = useCallback(() => {
    authService.clearTokens();
    setState({ user: null, isAuthenticated: false, isLoading: false });
  }, []);

  const updateUser = useCallback((updates) => {
    setState((prev) => ({ ...prev, user: { ...prev.user, ...updates } }));
  }, []);

  return (
    <AuthContext.Provider value={{ ...state, login, logout, updateUser, refreshUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
