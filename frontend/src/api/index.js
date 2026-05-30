import axios from "axios";
import { useAuthStore } from "@/stores/auth";
import router from "@/router";

const api = axios.create({
  baseURL: "/api",
  timeout: 15000,
});

api.interceptors.request.use((config) => {
  const authStore = useAuthStore();
  if (authStore.token) {
    config.headers.Authorization = `Bearer ${authStore.token}`;
  }
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      const authStore = useAuthStore();
      authStore.logout();
      router.push("/login");
    }
    return Promise.reject(err);
  }
);

export default api;

// Auth
export const authAPI = {
  login: (data) => api.post("/auth/login", data),
  register: (data) => api.post("/auth/register", data),
  getMe: () => api.get("/auth/me"),
};

// Users
export const usersAPI = {
  getAll: () => api.get("/users"),
};

// Tasks
export const tasksAPI = {
  getAll: (params) => api.get("/tasks", { params }),
  getOne: (id) => api.get(`/tasks/${id}`),
  create: (data) => api.post("/tasks", data),
  update: (id, data) => api.put(`/tasks/${id}`, data),
  updateStatus: (id, data) => api.patch(`/tasks/${id}/status`, data),
  delete: (id) => api.delete(`/tasks/${id}`),
};

// Comments
export const commentsAPI = {
  getAll: (taskId) => api.get(`/tasks/${taskId}/comments`),
  create: (taskId, data) => api.post(`/tasks/${taskId}/comments`, data),
};

// Logs
export const logsAPI = {
  getAll: (taskId) => api.get(`/tasks/${taskId}/logs`),
};

// Dashboard
export const dashboardAPI = {
  getStats: () => api.get("/dashboard/stats"),
  getMyTasks: () => api.get("/dashboard/my-tasks"),
};

// AI
export const aiAPI = {
  chat: (data) => api.post("/ai/chat", data),
  analyzeTask: (taskId) => api.post(`/ai/analyze-task/${taskId}`),
};

// Projects
export const projectsAPI = {
  getAll: () => api.get("/projects"),
  create: (data) => api.post("/projects", data),
  update: (id, data) => api.put(`/projects/${id}`, data),
  delete: (id) => api.delete(`/projects/${id}`),
};

// Notifications
export const notificationsAPI = {
  getAll: (params) => api.get("/notifications", { params }),
  markRead: (id) => api.patch(`/notifications/${id}/read`),
  markAllRead: () => api.patch("/notifications/read-all"),
};

// Attachments
export const attachmentsAPI = {
  getAll: (taskId) => api.get(`/tasks/${taskId}/attachments`),
  upload: (taskId, formData) => api.post(`/tasks/${taskId}/attachments`, formData, {
    headers: { "Content-Type": "multipart/form-data" },
  }),
  getDownloadUrl: (id) => `/api/attachments/${id}/download`,
  delete: (id) => api.delete(`/attachments/${id}`),
};

// User Profile
export const profileAPI = {
  update: (data) => api.put("/user/profile", data),
  changePassword: (data) => api.put("/user/change-password", data),
};
