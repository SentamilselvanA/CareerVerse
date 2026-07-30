import { api } from "./api";

export const authService = {
  async register(data) {
    const res = await api.post("/auth/register", data);
    return res.data;
  },
  async login(data) {
    const res = await api.post("/auth/login", data);
    return res.data;
  },
  async refresh(refreshToken) {
    const res = await api.post("/auth/refresh", { refresh_token: refreshToken });
    return res.data;
  },
  async me() {
    const res = await api.get("/auth/me");
    return res.data;
  },
  async updateProfile(data) {
    const res = await api.put("/auth/profile", data);
    return res.data;
  },
  saveTokens(tokens) {
    localStorage.setItem("access_token", tokens.access_token);
    localStorage.setItem("refresh_token", tokens.refresh_token);
  },
  clearTokens() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
  },
  isAuthenticated() {
    return !!localStorage.getItem("access_token");
  },
};
