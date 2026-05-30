<template>
  <el-container class="layout">
    <!-- Sidebar -->
    <el-aside :width="isCollapse ? '72px' : '240px'" class="sidebar">
      <div class="logo-area">
        <div class="logo-icon">
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/>
          </svg>
        </div>
        <transition name="fade">
          <div v-show="!isCollapse" class="logo-text">
            <span class="logo-name">TaskFlow</span>
            <span class="logo-sub">智能协作平台</span>
          </div>
        </transition>
      </div>

      <div class="nav-container">
        <div class="nav-section" v-show="!isCollapse">主菜单</div>
        <el-menu
          :default-active="activeMenu"
          :collapse="isCollapse"
          :collapse-transition="false"
          router
          class="side-menu"
        >
          <el-menu-item index="/dashboard">
            <template #title>
              <span class="nav-item">
                <el-icon><DataBoard /></el-icon>
                <span>仪表盘</span>
              </span>
            </template>
          </el-menu-item>
          <el-menu-item index="/tasks">
            <template #title>
              <span class="nav-item">
                <el-icon><Grid /></el-icon>
                <span>任务面板</span>
              </span>
            </template>
          </el-menu-item>
          <el-menu-item index="/calendar">
            <template #title>
              <span class="nav-item">
                <el-icon><Calendar /></el-icon>
                <span>日历视图</span>
              </span>
            </template>
          </el-menu-item>
          <el-menu-item index="/projects">
            <template #title>
              <span class="nav-item">
                <el-icon><Folder /></el-icon>
                <span>项目管理</span>
              </span>
            </template>
          </el-menu-item>
        </el-menu>

        <div class="nav-section" v-show="!isCollapse" style="margin-top: 16px;">工具</div>
        <el-menu
          :default-active="activeMenu"
          :collapse="isCollapse"
          :collapse-transition="false"
          router
          class="side-menu"
        >
          <el-menu-item index="/assistant">
            <template #title>
              <span class="nav-item">
                <el-icon><MagicStick /></el-icon>
                <span>AI 助手</span>
                <el-tag size="small" type="danger" effect="dark" class="ai-badge">AI</el-tag>
              </span>
            </template>
          </el-menu-item>
          <el-menu-item index="/settings">
            <template #title>
              <span class="nav-item">
                <el-icon><Setting /></el-icon>
                <span>个人设置</span>
              </span>
            </template>
          </el-menu-item>
        </el-menu>
      </div>

      <div class="sidebar-footer" v-show="!isCollapse">
        <div class="user-mini">
          <el-avatar :size="36" class="user-avatar">
            {{ authStore.user?.username?.charAt(0)?.toUpperCase() }}
          </el-avatar>
          <div class="user-detail">
            <div class="user-name">{{ authStore.user?.nickname || authStore.user?.username }}</div>
            <div class="user-role">{{ authStore.user?.role === 'admin' ? '管理员' : '成员' }}</div>
          </div>
        </div>
      </div>
    </el-aside>

    <!-- Main Container -->
    <el-container class="main-container">
      <!-- Topbar -->
      <el-header class="topbar">
        <div class="topbar-left">
          <button class="collapse-trigger" @click="isCollapse = !isCollapse">
            <el-icon :size="20"><Fold v-if="!isCollapse" /><Expand v-else /></el-icon>
          </button>
          <el-breadcrumb separator="">
            <el-breadcrumb-item :to="{ path: '/' }">
              <el-icon :size="16"><HomeFilled /></el-icon>
            </el-breadcrumb-item>
            <el-breadcrumb-item v-if="route.meta.title">
              <span class="breadcrumb-current">{{ route.meta.title }}</span>
            </el-breadcrumb-item>
          </el-breadcrumb>
        </div>

        <div class="topbar-right">
          <!-- Search -->
          <div class="global-search">
            <el-icon class="search-icon"><Search /></el-icon>
            <input
              v-model="globalSearch"
              placeholder="搜索任务..."
              class="search-input"
              @keyup.enter="onGlobalSearch"
            />
          </div>

          <!-- Notifications -->
          <el-popover placement="bottom-end" :width="380" trigger="click" @show="fetchNotifications" popper-class="notif-popper">
            <template #reference>
              <button class="topbar-btn notif-btn">
                <el-badge :value="unreadCount" :hidden="unreadCount === 0" :max="99">
                  <el-icon :size="20"><Bell /></el-icon>
                </el-badge>
              </button>
            </template>
            <div class="notif-popover">
              <div class="notif-pop-header">
                <h4>通知中心</h4>
                <el-button text size="small" type="primary" @click="markAllRead" :disabled="unreadCount === 0">
                  全部已读
                </el-button>
              </div>
              <div v-if="notifications.length === 0" class="notif-empty">
                <el-icon :size="40" color="#ddd"><Bell /></el-icon>
                <p>暂无通知</p>
              </div>
              <div v-else class="notif-list">
                <div
                  v-for="n in notifications"
                  :key="n.id"
                  class="notif-item"
                  :class="{ unread: !n.is_read }"
                  @click="handleNotifClick(n)"
                >
                  <div class="notif-icon-dot" :style="{ background: notifColor(n.type) }">
                    <el-icon :size="14" color="#fff">
                      <component :is="notifIcon(n.type)" />
                    </el-icon>
                  </div>
                  <div class="notif-body">
                    <div class="notif-title">{{ n.title }}</div>
                    <div class="notif-content">{{ n.content }}</div>
                    <div class="notif-time">{{ timeAgo(n.created_at) }}</div>
                  </div>
                  <div v-if="!n.is_read" class="notif-unread-dot"></div>
                </div>
              </div>
            </div>
          </el-popover>

          <el-divider direction="vertical" />

          <!-- User Menu -->
          <el-dropdown trigger="click" @command="handleCommand" popper-class="user-popper">
            <div class="user-trigger">
              <el-avatar :size="36" class="top-avatar">
                {{ authStore.user?.username?.charAt(0)?.toUpperCase() }}
              </el-avatar>
              <div class="user-text">
                <span class="user-display-name">{{ authStore.user?.nickname || authStore.user?.username }}</span>
                <span class="user-role-tag">{{ authStore.user?.role === 'admin' ? '管理员' : '成员' }}</span>
              </div>
              <el-icon :size="14" class="user-arrow"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item disabled>
                  <div class="dropdown-user-info">
                    <span>{{ authStore.user?.email }}</span>
                  </div>
                </el-dropdown-item>
                <el-dropdown-item command="settings">
                  <el-icon><Setting /></el-icon> 个人设置
                </el-dropdown-item>
                <el-dropdown-item command="logout" divided>
                  <el-icon><SwitchButton /></el-icon>
                  <span class="logout-text">退出登录</span>
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <!-- Page Content -->
      <el-main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="page-fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";
import { notificationsAPI } from "@/api";
import dayjs from "dayjs";
import relativeTime from "dayjs/plugin/relativeTime";
import "dayjs/locale/zh-cn";
dayjs.extend(relativeTime);
dayjs.locale("zh-cn");

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const isCollapse = ref(false);
const notifications = ref([]);
const unreadCount = ref(0);
const globalSearch = ref("");

const activeMenu = computed(() => {
  const path = route.path;
  if (path.startsWith("/tasks")) return "/tasks";
  if (path.startsWith("/calendar")) return "/calendar";
  if (path.startsWith("/projects")) return "/projects";
  if (path.startsWith("/settings")) return "/settings";
  return path;
});

function timeAgo(d) { return d ? dayjs(d).fromNow() : "-"; }
function notifColor(t) {
  return { task_assigned: "#6c5ce7", task_completed: "#55efc4", comment: "#feca57", warning: "#ff6b6b", info: "#74b9ff", success: "#55efc4" }[t] || "#b2bec3";
}
function notifIcon(t) {
  return { task_assigned: "User", task_completed: "CircleCheck", comment: "ChatDotRound", warning: "Warning", info: "InfoFilled", success: "CircleCheck" }[t] || "InfoFilled";
}

async function fetchNotifications() {
  try {
    const { data } = await notificationsAPI.getAll({});
    notifications.value = data.notifications || [];
    unreadCount.value = data.unread_count || 0;
  } catch {}
}

async function markAllRead() {
  try {
    await notificationsAPI.markAllRead();
    unreadCount.value = 0;
    notifications.value.forEach(n => n.is_read = true);
  } catch {}
}

async function handleNotifClick(n) {
  if (!n.is_read) {
    try { await notificationsAPI.markRead(n.id); } catch {}
    n.is_read = true;
    unreadCount.value = Math.max(0, unreadCount.value - 1);
  }
  if (n.link) router.push(n.link);
}

function onGlobalSearch() {
  if (globalSearch.value.trim()) {
    router.push(`/tasks?search=${encodeURIComponent(globalSearch.value)}`);
  }
}

function handleCommand(cmd) {
  if (cmd === "logout") { authStore.logout(); router.push("/login"); }
  else if (cmd === "settings") router.push("/settings");
}

onMounted(() => {
  if (!authStore.user) authStore.fetchUser();
  fetchNotifications();
});
</script>

<style scoped>
.layout { height: 100vh; }

/* ═══ Sidebar ═══ */
.sidebar {
  background: linear-gradient(180deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
  overflow: hidden;
  transition: width 0.3s cubic-bezier(0.4,0,0.2,1);
  display: flex;
  flex-direction: column;
  position: relative;
}
.sidebar::after {
  content: "";
  position: absolute;
  top: 0; right: 0;
  width: 1px; height: 100%;
  background: linear-gradient(180deg, rgba(255,255,255,0.08), transparent);
}

.logo-area {
  padding: 20px 16px;
  display: flex;
  align-items: center;
  gap: 12px;
  border-bottom: 1px solid rgba(255,255,255,0.06);
}
.logo-icon {
  width: 40px; height: 40px;
  border-radius: 12px;
  background: linear-gradient(135deg, #6c5ce7, #a29bfe);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
}
.logo-text { line-height: 1.3; }
.logo-name { display: block; font-size: 18px; font-weight: 800; color: #fff; letter-spacing: -0.5px; }
.logo-sub { font-size: 11px; color: rgba(255,255,255,0.45); }

.nav-container { flex: 1; overflow-y: auto; padding: 12px 8px; }
.nav-section {
  font-size: 11px;
  font-weight: 700;
  color: rgba(255,255,255,0.25);
  text-transform: uppercase;
  letter-spacing: 1.5px;
  padding: 8px 12px 6px;
}

.side-menu {
  border-right: none !important;
  background: transparent !important;
}
.side-menu .el-menu-item {
  height: 44px;
  line-height: 44px;
  margin: 2px 4px;
  border-radius: 10px;
  color: rgba(255,255,255,0.55) !important;
  font-weight: 500;
  transition: all 0.2s;
}
.side-menu .el-menu-item:hover {
  background: rgba(108,92,231,0.2) !important;
  color: #fff !important;
}
.side-menu .el-menu-item.is-active {
  background: linear-gradient(135deg, rgba(108,92,231,0.5), rgba(108,92,231,0.25)) !important;
  color: #fff !important;
  box-shadow: 0 4px 15px rgba(108,92,231,0.2);
}
.side-menu .el-menu-item .el-icon { font-size: 18px; }

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  white-space: nowrap;
}
.ai-badge {
  margin-left: auto;
  font-size: 10px !important;
  height: 18px !important;
  line-height: 18px !important;
  padding: 0 6px !important;
}

.sidebar-footer {
  padding: 16px;
  border-top: 1px solid rgba(255,255,255,0.06);
}
.user-mini { display: flex; align-items: center; gap: 10px; }
.user-avatar { background: linear-gradient(135deg, #6c5ce7, #a29bfe) !important; font-weight: 700; }
.user-detail { line-height: 1.3; }
.user-name { font-size: 13px; font-weight: 600; color: #fff; }
.user-role { font-size: 11px; color: rgba(255,255,255,0.4); }

/* ═══ Topbar ═══ */
.main-container { background: var(--bg); }
.topbar {
  height: 64px;
  background: rgba(255,255,255,0.8);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  border-bottom: 1px solid var(--border);
  z-index: 10;
  position: sticky;
  top: 0;
}

.topbar-left { display: flex; align-items: center; gap: 14px; }
.collapse-trigger {
  width: 36px; height: 36px;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: #fff;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  transition: all var(--transition);
}
.collapse-trigger:hover { background: var(--bg); color: var(--primary); border-color: var(--primary-light); }
.breadcrumb-current { color: var(--text); font-weight: 600; font-size: 14px; }

.topbar-right { display: flex; align-items: center; gap: 6px; }

.global-search {
  display: flex;
  align-items: center;
  gap: 8px;
  background: var(--bg);
  border: 1px solid transparent;
  border-radius: 10px;
  padding: 6px 14px;
  transition: all var(--transition);
  width: 220px;
}
.global-search:focus-within {
  background: #fff;
  border-color: var(--primary-light);
  box-shadow: 0 0 0 3px rgba(108,92,231,0.1);
  width: 280px;
}
.search-icon { color: var(--text-muted); font-size: 16px; flex-shrink: 0; }
.search-input {
  border: none; outline: none;
  background: transparent;
  font-size: 13px; color: var(--text);
  width: 100%;
  font-family: inherit;
}
.search-input::placeholder { color: var(--text-muted); }

.topbar-btn {
  width: 38px; height: 38px;
  border-radius: 10px;
  border: none;
  background: transparent;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  transition: all var(--transition);
}
.topbar-btn:hover { background: var(--bg); color: var(--primary); }

.user-trigger {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  padding: 4px 12px 4px 4px;
  border-radius: 12px;
  transition: all var(--transition);
}
.user-trigger:hover { background: var(--bg); }
.top-avatar { background: linear-gradient(135deg, #6c5ce7, #a29bfe) !important; font-weight: 700; }
.user-text { line-height: 1.3; }
.user-display-name { display: block; font-size: 13px; font-weight: 600; color: var(--text); }
.user-role-tag { font-size: 11px; color: var(--text-muted); }
.user-arrow { color: var(--text-muted); }

.logout-text { color: #ff6b6b !important; }
.dropdown-user-info { font-size: 12px; color: var(--text-muted); }

/* Notification popover */
.notif-pop-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 14px;
  margin-bottom: 8px;
  border-bottom: 1px solid var(--border);
}
.notif-pop-header h4 { font-size: 15px; color: var(--text); font-weight: 700; }
.notif-empty { text-align: center; padding: 40px 20px; color: #ccc; }
.notif-empty p { margin-top: 8px; font-size: 13px; }
.notif-list { max-height: 360px; overflow-y: auto; }
.notif-item {
  display: flex; gap: 12px;
  padding: 12px; border-radius: 10px;
  cursor: pointer; transition: all 0.2s;
}
.notif-item:hover { background: var(--bg); }
.notif-item.unread { background: linear-gradient(135deg, rgba(108,92,231,0.04), rgba(162,155,254,0.04)); }
.notif-icon-dot {
  width: 32px; height: 32px; border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
.notif-body { flex: 1; min-width: 0; }
.notif-title { font-size: 13px; font-weight: 600; color: var(--text); }
.notif-content { font-size: 12px; color: var(--text-secondary); margin-top: 2px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.notif-time { font-size: 11px; color: var(--text-muted); margin-top: 4px; }
.notif-unread-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--primary); flex-shrink: 0; margin-top: 6px; }

/* ═══ Main Content ═══ */
.main-content {
  padding: 24px;
  overflow-y: auto;
  min-height: calc(100vh - 64px);
}

/* Transitions */
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

.page-fade-enter-active, .page-fade-leave-active { transition: all 0.2s ease; }
.page-fade-enter-from { opacity: 0; transform: translateY(8px); }
.page-fade-leave-to { opacity: 0; transform: translateY(-8px); }
</style>
