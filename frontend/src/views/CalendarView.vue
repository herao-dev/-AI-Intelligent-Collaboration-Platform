<template>
  <div class="calendar-view">
    <div class="calendar-header">
      <div class="header-left">
        <el-button-group>
          <el-button @click="prevMonth"><el-icon><ArrowLeft /></el-icon></el-button>
          <el-button @click="goToday">今天</el-button>
          <el-button @click="nextMonth"><el-icon><ArrowRight /></el-icon></el-button>
        </el-button-group>
        <h3 class="current-month">{{ currentMonthLabel }}</h3>
      </div>
      <div class="header-right">
        <el-radio-group v-model="viewMode" size="small">
          <el-radio-button value="month">月视图</el-radio-button>
          <el-radio-button value="week">周视图</el-radio-button>
        </el-radio-group>
      </div>
    </div>

    <!-- Month View -->
    <div v-if="viewMode === 'month'" class="month-grid">
      <div class="weekday-header">
        <div v-for="day in weekDays" :key="day" class="weekday-cell">{{ day }}</div>
      </div>
      <div class="month-days">
        <div
          v-for="(day, idx) in monthDays"
          :key="idx"
          class="day-cell"
          :class="{
            'is-today': day.isToday,
            'is-other-month': !day.isCurrentMonth,
            'is-weekend': day.isWeekend,
          }"
        >
          <div class="day-number">{{ day.date }}</div>
          <div class="day-tasks">
            <div
              v-for="task in day.tasks.slice(0, 3)"
              :key="task.id"
              class="day-task"
              :class="task.priority"
              @click="$router.push(`/tasks/${task.id}`)"
            >
              <span class="task-dot"></span>
              <span class="task-title">{{ task.title }}</span>
            </div>
            <div v-if="day.tasks.length > 3" class="more-link" @click="selectedDate = day.fullDate; showDateTasks = true">
              +{{ day.tasks.length - 3 }} 更多
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Week View -->
    <div v-else class="week-view">
      <div class="week-columns">
        <div v-for="day in weekDays_data" :key="day.dateStr" class="week-col" :class="{ 'is-today': day.isToday }">
          <div class="week-day-header">
            <div class="week-day-name">{{ day.dayName }}</div>
            <div class="week-day-date">{{ day.dateStr }}</div>
          </div>
          <div class="week-day-body">
            <div
              v-for="task in day.tasks"
              :key="task.id"
              class="day-task"
              :class="task.priority"
              @click="$router.push(`/tasks/${task.id}`)"
            >
              <span class="task-dot"></span>
              <div class="task-info">
                <span class="task-title">{{ task.title }}</span>
                <span class="task-time">{{ task.due_date ? formatTime(task.due_date) : '' }}</span>
              </div>
            </div>
            <div v-if="day.tasks.length === 0" class="empty-day">无任务</div>
          </div>
        </div>
      </div>
    </div>

    <!-- Date Tasks Dialog -->
    <el-dialog v-model="showDateTasks" :title="selectedDate" width="500px">
      <div v-if="dateDetailTasks.length === 0" class="empty-text">暂无任务</div>
      <div v-else class="date-task-list">
        <div v-for="task in dateDetailTasks" :key="task.id" class="date-task-item" @click="showDateTasks = false; $router.push(`/tasks/${task.id}`)">
          <div class="task-status-dot" :style="{ background: statusColor(task.status) }"></div>
          <div class="task-main">
            <div class="task-name">{{ task.title }}</div>
            <div class="task-meta">
              <el-tag :type="priorityType(task.priority)" size="small">{{ priorityLabel(task.priority) }}</el-tag>
              <span>{{ task.assignee?.username || '未分配' }}</span>
            </div>
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useTaskStore } from "@/stores/task";
import dayjs from "dayjs";
import isoWeek from "dayjs/plugin/isoWeek";
dayjs.extend(isoWeek);

const taskStore = useTaskStore();
const viewMode = ref("month");
const currentDate = ref(dayjs());
const showDateTasks = ref(false);
const selectedDate = ref("");

const weekDays = ["日", "一", "二", "三", "四", "五", "六"];

const currentMonthLabel = computed(() => currentDate.value.format("YYYY年 M月"));

const tasksWithDueDate = computed(() =>
  taskStore.tasks.filter((t) => t.due_date)
);

const monthDays = computed(() => {
  const start = currentDate.value.startOf("month").startOf("week");
  const end = currentDate.value.endOf("month").endOf("week");
  const today = dayjs().format("YYYY-MM-DD");
  const days = [];
  let d = start;
  while (d.isBefore(end) || d.isSame(end, "day")) {
    const dateStr = d.format("YYYY-MM-DD");
    const isCurrentMonth = d.month() === currentDate.value.month();
    days.push({
      date: d.date(),
      fullDate: dateStr,
      isToday: dateStr === today,
      isCurrentMonth,
      isWeekend: d.day() === 0 || d.day() === 6,
      tasks: tasksWithDueDate.value.filter((t) => dayjs(t.due_date).format("YYYY-MM-DD") === dateStr),
    });
    d = d.add(1, "day");
  }
  return days;
});

const weekDays_data = computed(() => {
  const start = currentDate.value.startOf("week");
  const today = dayjs().format("YYYY-MM-DD");
  const days = [];
  for (let i = 0; i < 7; i++) {
    const d = start.add(i, "day");
    const dateStr = d.format("YYYY-MM-DD");
    days.push({
      dateStr: d.format("MM-DD"),
      dayName: weekDays[i],
      isToday: dateStr === today,
      tasks: tasksWithDueDate.value.filter((t) => dayjs(t.due_date).format("YYYY-MM-DD") === dateStr),
    });
  }
  return days;
});

const dateDetailTasks = computed(() => {
  if (!selectedDate.value) return [];
  return tasksWithDueDate.value.filter((t) => dayjs(t.due_date).format("YYYY-MM-DD") === selectedDate.value);
});

function prevMonth() {
  currentDate.value = currentDate.value.subtract(1, viewMode.value === "week" ? "week" : "month");
}
function nextMonth() {
  currentDate.value = currentDate.value.add(1, viewMode.value === "week" ? "week" : "month");
}
function goToday() {
  currentDate.value = dayjs();
}

function formatTime(d) { return dayjs(d).format("HH:mm"); }
function priorityType(p) { return { urgent: "danger", high: "warning", medium: "info", low: "" }[p] || "info"; }
function priorityLabel(p) { return { urgent: "紧急", high: "高", medium: "中", low: "低" }[p] || p; }
function statusColor(s) { return { todo: "#e6a23c", in_progress: "#409eff", done: "#67c23a" }[s] || "#ccc"; }

onMounted(() => {
  if (taskStore.tasks.length === 0) taskStore.fetchTasks();
});
</script>

<style scoped>
.calendar-view { max-width: 1200px; margin: 0 auto; }
.calendar-header {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 24px; flex-wrap: wrap; gap: 12px;
}
.calendar-header :deep(.el-button-group .el-button) {
  border-radius: 10px !important;
}
.header-left { display: flex; align-items: center; gap: 14px; }
.current-month { font-size: 22px; font-weight: 800; color: #1a1a2e; margin: 0; letter-spacing: -0.5px; }

.weekday-header { display: grid; grid-template-columns: repeat(7, 1fr); background: #f5f6fa; border-radius: 14px 14px 0 0; }
.weekday-cell { text-align: center; padding: 12px; font-weight: 700; color: #636e72; font-size: 13px; }

.month-grid {
  background: #fff; border-radius: 16px; overflow: hidden;
  box-shadow: 0 2px 12px rgba(108,92,231,0.06);
}
.month-days { display: grid; grid-template-columns: repeat(7, 1fr); }
.day-cell {
  min-height: 105px; padding: 8px; border-right: 1px solid #f5f6fa;
  border-bottom: 1px solid #f5f6fa; cursor: default;
  transition: background 0.2s;
}
.day-cell:hover { background: #fafbff; }
.day-cell:nth-child(7n) { border-right: none; }
.day-cell.is-other-month { background: #fafbfc; }
.day-cell.is-other-month .day-number { color: #ddd; }
.day-cell.is-today {
  background: linear-gradient(135deg, rgba(108,92,231,0.06), rgba(162,155,254,0.04));
}
.day-cell.is-today .day-number {
  background: linear-gradient(135deg, #6c5ce7, #a29bfe);
  color: #fff; width: 26px; height: 26px;
  border-radius: 50%; display: flex; align-items: center; justify-content: center;
  font-size: 12px;
}
.day-number { font-size: 13px; font-weight: 700; color: #2d3436; margin-bottom: 6px; height: 26px; display: flex; align-items: center; padding: 0 2px; }
.day-tasks { display: flex; flex-direction: column; gap: 3px; }
.day-task {
  display: flex; align-items: center; gap: 5px; padding: 2px 6px;
  border-radius: 5px; cursor: pointer; font-size: 11px;
  transition: background 0.15s; overflow: hidden;
}
.day-task:hover { background: #eef0f7; }
.day-task.urgent { border-left: 2px solid #ff6b6b; }
.day-task.high { border-left: 2px solid #feca57; }
.day-task.medium { border-left: 2px solid #74b9ff; }
.day-task.low { border-left: 2px solid #dfe6e9; }
.task-dot { width: 5px; height: 5px; border-radius: 50%; flex-shrink: 0; }
.day-task.urgent .task-dot { background: #ff6b6b; }
.day-task.high .task-dot { background: #feca57; }
.day-task.medium .task-dot { background: #74b9ff; }
.day-task.low .task-dot { background: #dfe6e9; }
.task-title { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; color: #555; }
.more-link { font-size: 11px; color: #6c5ce7; cursor: pointer; padding: 2px 6px; font-weight: 600; }
.more-link:hover { text-decoration: underline; }

/* Week View */
.week-view {
  background: #fff; border-radius: 16px; overflow: hidden;
  box-shadow: 0 2px 12px rgba(108,92,231,0.06);
}
.week-columns { display: grid; grid-template-columns: repeat(7, 1fr); }
.week-col { border-right: 1px solid #f5f6fa; min-height: 420px; }
.week-col:last-child { border-right: none; }
.week-col.is-today { background: linear-gradient(135deg, rgba(108,92,231,0.04), rgba(162,155,254,0.02)); }
.week-day-header { text-align: center; padding: 14px 8px; border-bottom: 1px solid #f5f6fa; }
.week-day-name { font-size: 12px; font-weight: 600; color: #999; }
.week-day-date { font-size: 20px; font-weight: 800; color: #2d3436; margin-top: 4px; }
.week-col.is-today .week-day-date { color: #6c5ce7; }
.week-day-body { padding: 10px; display: flex; flex-direction: column; gap: 8px; }
.week-day-body .day-task {
  padding: 8px 10px; border-radius: 8px; font-size: 12px; background: #fff;
  box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}
.week-day-body .task-info { display: flex; flex-direction: column; }
.week-day-body .task-time { font-size: 10px; color: #bbb; }
.empty-day { text-align: center; color: #ddd; padding: 20px 0; font-size: 12px; }

.date-task-item {
  display: flex; align-items: center; gap: 14px; padding: 14px; border-radius: 10px;
  cursor: pointer; transition: background 0.2s;
}
.date-task-item:hover { background: #f8f9ff; }
.task-status-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.task-main { flex: 1; }
.task-name { font-size: 14px; font-weight: 700; color: #2d3436; margin-bottom: 4px; }
.task-meta { display: flex; align-items: center; gap: 8px; font-size: 12px; color: #999; }

.empty-text { text-align: center; color: #ccc; padding: 30px 0; }
</style>
