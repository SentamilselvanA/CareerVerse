import { api } from "./api";

export const learningService = {
  async generate(data) {
    const res = await api.post("/api/learning-path/generate", data);
    return res.data;
  },
  async getByUser(userId) {
    try {
      const res = await api.get(`/api/learning-path/${userId}`);
      return res.data;
    } catch {
      return null;
    }
  },
  async updateProgress(data) {
    await api.put("/api/learning-path/progress", data);
  },
  async deletePath(id) {
    await api.delete(`/api/learning-path/${id}`);
  },
};
