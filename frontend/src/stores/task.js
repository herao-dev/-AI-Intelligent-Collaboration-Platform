import { defineStore } from "pinia";
import { ref, computed } from "vue";
import { tasksAPI, dashboardAPI } from "@/api";

export const useTaskStore = defineStore("task", () => {
  const tasks = ref([]);
  const dashboard = ref(null);
  const loading = ref(false);

  const todoTasks = computed(() => tasks.value.filter((t) => t.status === "todo"));
  const inProgressTasks = computed(() => tasks.value.filter((t) => t.status === "in_progress"));
  const doneTasks = computed(() => tasks.value.filter((t) => t.status === "done"));

  async function fetchTasks(params = {}) {
    loading.value = true;
    try {
      const { data } = await tasksAPI.getAll(params);
      tasks.value = data;
    } finally {
      loading.value = false;
    }
  }

  async function fetchDashboard() {
    const { data } = await dashboardAPI.getStats();
    dashboard.value = data;
    return data;
  }

  async function createTask(taskData) {
    const { data } = await tasksAPI.create(taskData);
    tasks.value.push(data);
    return data;
  }

  async function updateTask(id, taskData) {
    const { data } = await tasksAPI.update(id, taskData);
    const idx = tasks.value.findIndex((t) => t.id === id);
    if (idx >= 0) tasks.value[idx] = data;
    return data;
  }

  async function updateTaskStatus(id, status, position) {
    const { data } = await tasksAPI.updateStatus(id, { status, position });
    const idx = tasks.value.findIndex((t) => t.id === id);
    if (idx >= 0) tasks.value[idx] = data;
    return data;
  }

  async function deleteTask(id) {
    await tasksAPI.delete(id);
    tasks.value = tasks.value.filter((t) => t.id !== id);
  }

  return {
    tasks, dashboard, loading,
    todoTasks, inProgressTasks, doneTasks,
    fetchTasks, fetchDashboard, createTask, updateTask, updateTaskStatus, deleteTask,
  };
});
