import { createRouter, createWebHistory } from "vue-router";

const routes = [
  {
    path: "/",
    component: () => import("@/views/Layout.vue"),
    redirect: "/dashboard",
    children: [
      { path: "dashboard", name: "Dashboard", component: () => import("@/views/Dashboard.vue"), meta: { title: "仪表盘" } },
      { path: "tasks", name: "Tasks", component: () => import("@/views/TaskBoard.vue"), meta: { title: "任务面板" } },
      { path: "tasks/:id", name: "TaskDetail", component: () => import("@/views/TaskDetail.vue"), meta: { title: "任务详情" } },
      { path: "calendar", name: "Calendar", component: () => import("@/views/CalendarView.vue"), meta: { title: "日历视图" } },
      { path: "projects", name: "Projects", component: () => import("@/views/ProjectList.vue"), meta: { title: "项目管理" } },
      { path: "assistant", name: "AIAssistant", component: () => import("@/views/AIAssistant.vue"), meta: { title: "AI助手" } },
      { path: "settings", name: "Settings", component: () => import("@/views/Settings.vue"), meta: { title: "个人设置" } },
    ],
  },
  { path: "/login", name: "Login", component: () => import("@/views/Login.vue"), meta: { guest: true } },
  { path: "/register", name: "Register", component: () => import("@/views/Register.vue"), meta: { guest: true } },
  { path: "/:pathMatch(.*)*", redirect: "/" },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem("token");
  if (to.meta.guest) {
    if (token) return next("/dashboard");
    return next();
  }
  if (!token) return next("/login");
  next();
});

export default router;
