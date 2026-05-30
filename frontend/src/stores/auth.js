import { defineStore } from "pinia";
import { ref, computed } from "vue";
import { authAPI } from "@/api";

export const useAuthStore = defineStore("auth", () => {
  const user = ref(null);
  const token = ref(localStorage.getItem("token") || "");

  const isLoggedIn = computed(() => !!token.value);
  const isAdmin = computed(() => user.value?.role === "admin");

  async function login(credentials) {
    const { data } = await authAPI.login(credentials);
    token.value = data.token;
    user.value = data.user;
    localStorage.setItem("token", data.token);
    return data;
  }

  async function register(info) {
    const { data } = await authAPI.register(info);
    token.value = data.token;
    user.value = data.user;
    localStorage.setItem("token", data.token);
    return data;
  }

  async function fetchUser() {
    if (!token.value) return;
    try {
      const { data } = await authAPI.getMe();
      user.value = data;
    } catch {
      logout();
    }
  }

  function logout() {
    token.value = "";
    user.value = null;
    localStorage.removeItem("token");
  }

  return { user, token, isLoggedIn, isAdmin, login, register, fetchUser, logout };
});
