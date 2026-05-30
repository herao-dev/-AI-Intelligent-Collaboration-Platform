<template>
  <div class="dashboard">
    <!-- Stat Cards -->
    <div class="stat-grid">
      <div class="stat-card" v-for="card in statCards" :key="card.label">
        <div class="stat-icon-box" :style="{ background: card.bg }">
          <el-icon :size="22"><component :is="card.icon" /></el-icon>
        </div>
        <div class="stat-body">
          <span class="stat-num">{{ card.value }}</span>
          <span class="stat-lbl">{{ card.label }}</span>
        </div>
        <div class="stat-bg-pattern"></div>
      </div>
    </div>

    <!-- Charts Row 1 -->
    <div class="charts-row">
      <div class="chart-card">
        <div class="chart-card-header">
          <h4><span class="dot" style="background:#6c5ce7"></span> 任务状态分布</h4>
        </div>
        <div ref="statusChart" class="chart-box"></div>
      </div>
      <div class="chart-card">
        <div class="chart-card-header">
          <h4><span class="dot" style="background:#feca57"></span> 优先级分布</h4>
        </div>
        <div ref="priorityChart" class="chart-box"></div>
      </div>
      <div class="chart-card">
        <div class="chart-card-header">
          <h4><span class="dot" style="background:#55efc4"></span> 团队完成统计</h4>
        </div>
        <div ref="memberChart" class="chart-box"></div>
      </div>
    </div>

    <!-- Charts Row 2 -->
    <div class="charts-row">
      <div class="chart-card chart-card-lg">
        <div class="chart-card-header">
          <h4><span class="dot" style="background:#74b9ff"></span> 最近7天趋势</h4>
        </div>
        <div ref="trendChart" class="chart-box-lg"></div>
      </div>
      <div class="chart-card chart-card-sm">
        <div class="chart-card-header">
          <h4><el-icon class="header-icon"><Clock /></el-icon> 临近截止</h4>
        </div>
        <div v-if="upcoming.length === 0" class="empty-state">暂无即将截止的任务</div>
        <div v-else class="upcoming-list">
          <div v-for="t in upcoming" :key="t.id" class="upcoming-row" @click="$router.push(`/tasks/${t.id}`)">
            <div class="up-priority" :class="t.priority"></div>
            <div class="up-info">
              <span class="up-title">{{ t.title }}</span>
              <span class="up-due">{{ formatDate(t.due_date) }}</span>
            </div>
            <el-tag :type="priorityType(t.priority)" size="small" effect="dark">{{ priorityLabel(t.priority) }}</el-tag>
          </div>
        </div>
      </div>
    </div>

    <!-- Activity Feed -->
    <div class="chart-card">
      <div class="chart-card-header">
        <h4><el-icon class="header-icon"><List /></el-icon> 最近动态</h4>
      </div>
      <div v-if="recentActivity.length === 0" class="empty-state">暂无动态</div>
      <div v-else class="activity-feed">
        <div v-for="log in recentActivity" :key="log.id" class="feed-item">
          <div class="feed-avatar" :style="{ background: actionColor(log.action) }">
            {{ log.user?.username?.charAt(0)?.toUpperCase() }}
          </div>
          <div class="feed-body">
            <span class="feed-user">{{ log.user?.username }}</span>
            <span class="feed-action">{{ log.detail }}</span>
          </div>
          <span class="feed-time">{{ timeAgo(log.created_at) }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch, nextTick } from "vue";
import { useTaskStore } from "@/stores/task";
import * as echarts from "echarts";
import dayjs from "dayjs";

const taskStore = useTaskStore();

const statusChart = ref(null);
const priorityChart = ref(null);
const memberChart = ref(null);
const trendChart = ref(null);

const statCards = computed(() => {
  const d = taskStore.dashboard || {};
  return [
    { label: "全部任务", value: d.total_tasks || 0, icon: "Document", bg: "linear-gradient(135deg, #6c5ce7, #a29bfe)" },
    { label: "我的任务", value: d.my_tasks || 0, icon: "UserFilled", bg: "linear-gradient(135deg, #fd79a8, #e84393)" },
    { label: "进行中", value: d.status?.in_progress || 0, icon: "Loading", bg: "linear-gradient(135deg, #74b9ff, #0984e3)" },
    { label: "已逾期", value: d.overdue_tasks || 0, icon: "WarningFilled", bg: "linear-gradient(135deg, #fdcb6e, #f39c12)" },
  ];
});

const upcoming = computed(() => taskStore.dashboard?.upcoming || []);
const recentActivity = computed(() => (taskStore.dashboard?.recent_activity || []).slice(0, 12));

function priorityType(p) { return { urgent:"danger", high:"warning", medium:"info", low:"" }[p]||"info"; }
function priorityLabel(p) { return { urgent:"紧急", high:"高", medium:"中", low:"低" }[p]||p; }
function formatDate(d) { return d ? dayjs(d).format("MM-DD HH:mm") : "-"; }
function timeAgo(d) { return d ? dayjs(d).fromNow() : "-"; }
function actionColor(a) {
  return { created:"#55efc4", status_changed:"#74b9ff", updated:"#feca57", commented:"#a29bfe", deleted:"#ff6b6b", uploaded:"#6c5ce7" }[a] || "#b2bec3";
}

function initCharts() {
  const d = taskStore.dashboard;
  if (!d) return;

  if (statusChart.value) {
    const c = echarts.init(statusChart.value);
    c.setOption({
      tooltip: { trigger: "item", backgroundColor:"#fff", borderColor:"#eef0f7", textStyle:{color:"#2d3436"}, extraCssText:"border-radius:10px;box-shadow:0 4px 20px rgba(0,0,0,0.1)" },
      series: [{
        type: "pie", radius: ["60%","85%"], center: ["50%","52%"], avoidLabelOverlap: false,
        itemStyle: { borderRadius: 8, borderColor: "#fff", borderWidth: 4 },
        label: { show: false },
        emphasis: { label: { show: true, fontSize: 18, fontWeight: "bold" }, scaleSize: 8 },
        data: [
          { value: d.status?.todo||0, name:"待办", itemStyle:{color:"#feca57"} },
          { value: d.status?.in_progress||0, name:"进行中", itemStyle:{color:"#74b9ff"} },
          { value: d.status?.done||0, name:"已完成", itemStyle:{color:"#55efc4"} },
        ],
      }],
    });
    window.addEventListener("resize", () => c.resize());
  }

  if (priorityChart.value) {
    const c = echarts.init(priorityChart.value);
    c.setOption({
      tooltip: { trigger: "axis", backgroundColor:"#fff", borderColor:"#eef0f7", textStyle:{color:"#2d3436"}, extraCssText:"border-radius:10px;box-shadow:0 4px 20px rgba(0,0,0,0.1)" },
      xAxis: { type:"category", data:["紧急","高","中","低"], axisLine:{show:false}, axisTick:{show:false}, axisLabel:{color:"#636e72",fontWeight:500} },
      yAxis: { type:"value", splitLine:{lineStyle:{type:"dashed",color:"#eef0f7"}}, axisLabel:{color:"#b2bec3"} },
      series: [{
        type: "bar", barWidth: 24, itemStyle: { borderRadius: [8,8,0,0] },
        data: [
          { value: d.priority?.urgent||0, itemStyle:{color:"#ff6b6b"} },
          { value: d.priority?.high||0, itemStyle:{color:"#feca57"} },
          { value: d.priority?.medium||0, itemStyle:{color:"#74b9ff"} },
          { value: d.priority?.low||0, itemStyle:{color:"#b2bec3"} },
        ],
      }],
      grid: { top:10, right:10, bottom:20, left:40 },
    });
    window.addEventListener("resize", () => c.resize());
  }

  if (memberChart.value) {
    const c = echarts.init(memberChart.value);
    const members = d.assignee_stats || [];
    c.setOption({
      tooltip: { trigger:"axis", backgroundColor:"#fff", borderColor:"#eef0f7", textStyle:{color:"#2d3436"}, extraCssText:"border-radius:10px;box-shadow:0 4px 20px rgba(0,0,0,0.1)" },
      legend: { data:["已完成","总计"], bottom:0, textStyle:{fontSize:11,color:"#636e72"}, itemWidth:10, itemHeight:10, itemGap:20 },
      xAxis: { type:"category", data:members.map(m=>m.user.username), axisLabel:{fontSize:10,color:"#636e72",rotate:members.length>5?25:0}, axisTick:{show:false}, axisLine:{show:false} },
      yAxis: { type:"value", splitLine:{lineStyle:{type:"dashed",color:"#eef0f7"}}, axisLabel:{color:"#b2bec3"} },
      series: [
        { name:"已完成", type:"bar", barWidth:14, itemStyle:{borderRadius:[6,6,0,0],color:"#55efc4"}, barGap:"30%", data:members.map(m=>m.completed) },
        { name:"总计", type:"bar", barWidth:14, itemStyle:{borderRadius:[6,6,0,0],color:"#dfe6e9"}, data:members.map(m=>m.total) },
      ],
      grid: { top:10, right:10, bottom:40, left:40 },
    });
    window.addEventListener("resize", () => c.resize());
  }

  if (trendChart.value) {
    const c = echarts.init(trendChart.value);
    c.setOption({
      tooltip: { trigger:"axis", backgroundColor:"#fff", borderColor:"#eef0f7", textStyle:{color:"#2d3436"}, extraCssText:"border-radius:10px;box-shadow:0 4px 20px rgba(0,0,0,0.1)" },
      legend: { data:["新建","完成"], bottom:0, textStyle:{color:"#636e72"}, itemWidth:20, itemHeight:3 },
      xAxis: { type:"category", data:(d.weekly_created||[]).map(w=>w.date), boundaryGap:false, axisLine:{show:false}, axisTick:{show:false}, axisLabel:{color:"#636e72",fontSize:11} },
      yAxis: { type:"value", splitLine:{lineStyle:{type:"dashed",color:"#eef0f7"}}, axisLabel:{color:"#b2bec3"} },
      series: [
        {
          name:"新建", type:"line", smooth:true, symbol:"circle", symbolSize:6,
          data:(d.weekly_created||[]).map(w=>w.count),
          areaStyle:{opacity:0.08,color:"#6c5ce7"}, lineStyle:{color:"#6c5ce7",width:2.5}, itemStyle:{color:"#6c5ce7"},
        },
        {
          name:"完成", type:"line", smooth:true, symbol:"circle", symbolSize:6,
          data:(d.weekly_done||[]).map(w=>w.count),
          areaStyle:{opacity:0.08,color:"#55efc4"}, lineStyle:{color:"#55efc4",width:2.5}, itemStyle:{color:"#55efc4"},
        },
      ],
      grid: { top:10, right:20, bottom:30, left:40 },
    });
    window.addEventListener("resize", () => c.resize());
  }
}

onMounted(async () => {
  await taskStore.fetchDashboard();
  await nextTick();
  initCharts();
});

watch(() => taskStore.dashboard, (d) => {
  if (d) nextTick(() => initCharts());
}, { deep: true });
</script>

<style scoped>
.dashboard { max-width: 1300px; margin: 0 auto; }

/* Stat Cards */
.stat-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}
.stat-card {
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 12px rgba(108,92,231,0.06);
  position: relative;
  overflow: hidden;
  cursor: default;
  transition: all 0.3s;
}
.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(108,92,231,0.12);
}
.stat-bg-pattern {
  position: absolute;
  right: -20px; top: -20px;
  width: 120px; height: 120px;
  border-radius: 50%;
  background: currentColor;
  opacity: 0.04;
}
.stat-icon-box {
  width: 52px; height: 52px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
  box-shadow: 0 6px 20px rgba(0,0,0,0.15);
}
.stat-body { line-height: 1.3; }
.stat-num { display: block; font-size: 28px; font-weight: 800; color: #1a1a2e; letter-spacing: -1px; }
.stat-lbl { font-size: 13px; color: #999; margin-top: 2px; }

/* Chart Cards */
.charts-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}
.chart-card {
  background: #fff;
  border-radius: 16px;
  padding: 20px 24px;
  box-shadow: 0 2px 12px rgba(108,92,231,0.06);
  transition: box-shadow 0.3s;
}
.chart-card:hover { box-shadow: 0 8px 30px rgba(108,92,231,0.1); }
.chart-card-header {
  margin-bottom: 12px;
  padding-bottom: 12px;
  border-bottom: 1px solid #f5f6fa;
}
.chart-card-header h4 {
  font-size: 15px; font-weight: 700; color: #1a1a2e;
  display: flex; align-items: center; gap: 8px;
}
.dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
.header-icon { color: #6c5ce7; }
.chart-box { height: 240px; }
.chart-box-lg { height: 300px; }
.chart-card-lg { grid-column: span 2; }
.chart-card-sm { grid-column: span 1; }

/* Upcoming */
.upcoming-list { display: flex; flex-direction: column; gap: 8px; }
.upcoming-row {
  display: flex; align-items: center; gap: 12px;
  padding: 10px 12px; border-radius: 10px; cursor: pointer;
  transition: background 0.2s;
}
.upcoming-row:hover { background: #f8f9ff; }
.up-priority { width: 4px; height: 32px; border-radius: 2px; flex-shrink: 0; }
.up-priority.urgent { background: #ff6b6b; }
.up-priority.high { background: #feca57; }
.up-priority.medium { background: #74b9ff; }
.up-priority.low { background: #dfe6e9; }
.up-info { flex: 1; min-width: 0; }
.up-title { font-size: 13px; font-weight: 600; color: #2d3436; display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.up-due { font-size: 11px; color: #b2bec3; }

/* Activity Feed */
.activity-feed { display: flex; flex-direction: column; }
.feed-item {
  display: flex; align-items: center; gap: 12px;
  padding: 12px 0; border-bottom: 1px solid #f5f6fa;
  transition: background 0.2s;
}
.feed-item:last-child { border-bottom: none; }
.feed-avatar {
  width: 34px; height: 34px; border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-size: 13px; font-weight: 700; flex-shrink: 0;
}
.feed-body { flex: 1; min-width: 0; }
.feed-user { font-size: 13px; font-weight: 600; color: #2d3436; margin-right: 6px; }
.feed-action { font-size: 12px; color: #636e72; }
.feed-time { font-size: 11px; color: #b2bec3; white-space: nowrap; flex-shrink: 0; }

.empty-state { text-align: center; padding: 40px 20px; color: #ccc; font-size: 13px; }

@media (max-width: 1024px) {
  .stat-grid { grid-template-columns: repeat(2, 1fr); }
  .charts-row { grid-template-columns: 1fr; }
  .chart-card-lg, .chart-card-sm { grid-column: span 1; }
}
@media (max-width: 640px) {
  .stat-grid { grid-template-columns: 1fr; }
}
</style>
