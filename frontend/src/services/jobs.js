import { api } from "./api";

export const jobsService = {
  async match(data) {
    const res = await api.post("/api/jobs/match", data);
    return res.data;
  },
  async getRecommended(userId) {
    try {
      const res = await api.get(`/api/jobs/recommended/${userId}`);
      return res.data;
    } catch {
      return null;
    }
  },
  async bookmark(userId, jobId) {
    await api.post("/api/jobs/bookmark", { user_id: userId, job_id: jobId });
  },
  async removeBookmark(id) {
    await api.delete(`/api/jobs/bookmark/${id}`);
  },
};
