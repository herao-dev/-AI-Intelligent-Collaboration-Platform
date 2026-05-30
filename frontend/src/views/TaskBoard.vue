<template>
  <div class="taskboard">
    <!-- 头部操作栏 -->
    <div class="board-header">
      <div class="header-left">
        <el-select v-model="filterPriority" placeholder="优先级" clearable size="default" style="width: 120px">
          <el-option label="紧急" value="urgent" />
          <el-option label="高" value="high" />
          <el-option label="中" value="medium" />
          <el-option label="低" value="low" />
        </el-select>
        <el-select v-model="filterAssignee" placeholder="负责人" clearable size="default" style="width: 140px">
          <el-option v-for="u in users" :key="u.id" :label="u.username" :value="u.id" />
        </el-select>
        <el-input
          v-model="searchQuery"
          placeholder="搜索任务..."
          clearable
          size="default"
          style="width: 220px"
          prefix-icon="Search"
          @input="onSearch"
        />
      </div>
      <div class="header-right">
        <el-button type="primary" @click="openCreateDialog">
          <el-icon><Plus /></el-icon> 新建任务
        </el-button>
      </div>
    </div>

    <!-- 看板列 -->
    <div class="kanban-columns">
      <div class="kanban-col" v-for="col in columns" :key="col.status">
        <div class="col-header" :style="{ borderTopColor: col.color }">
          <div class="col-title">
            <span class="col-dot" :style="{ background: col.color }"></span>
            {{ col.label }}
            <el-tag size="small" round>{{ col.tasks.length }}</el-tag>
          </div>
          <el-icon class="col-add" @click="openCreateDialog(col.status)"><CirclePlus /></el-icon>
        </div>
        <div class="col-body" @dragover.prevent @drop="onDrop($event, col.status)">
          <div
            v-for="task in col.tasks"
            :key="task.id"
            class="task-card"
            draggable="true"
            @dragstart="onDragStart($event, task)"
            @click="$router.push(`/tasks/${task.id}`)"
          >
            <div class="task-priority-bar" :class="task.priority"></div>
            <div class="task-body">
              <div class="task-title">{{ task.title }}</div>
              <div class="task-tags" v-if="task.tags?.length">
                <el-tag v-for="tag in task.tags" :key="tag" size="small" type="info" effect="plain">{{ tag }}</el-tag>
              </div>
              <div class="task-meta">
                <div class="meta-left">
                  <el-avatar :size="20" style="font-size: 10px; background: #409eff">
                    {{ task.assignee?.username?.charAt(0)?.toUpperCase() || "?" }}
                  </el-avatar>
                  <span class="meta-assignee">{{ task.assignee?.username || "未分配" }}</span>
                </div>
                <div class="meta-right">
                  <el-tag
                    :type="priorityType(task.priority)"
                    size="small"
                    effect="dark"
                  >{{ priorityLabel(task.priority) }}</el-tag>
                </div>
              </div>
              <div class="task-footer" v-if="task.due_date">
                <el-icon :size="12"><Clock /></el-icon>
                <span :class="{ 'overdue': isOverdue(task) }">{{ formatDate(task.due_date) }}</span>
              </div>
            </div>
          </div>
          <div v-if="col.tasks.length === 0" class="col-empty">拖拽任务到此处</div>
        </div>
      </div>
    </div>

    <!-- 创建任务对话框 -->
    <el-dialog v-model="showCreateDialog" title="新建任务" width="560px" destroy-on-close>
      <el-form ref="createFormRef" :model="createForm" :rules="createRules" label-width="80px">
        <el-form-item label="标题" prop="title">
          <el-input v-model="createForm.title" placeholder="请输入任务标题" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="createForm.description" type="textarea" :rows="3" placeholder="任务描述（可选）" />
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="优先级">
              <el-select v-model="createForm.priority" style="width: 100%">
                <el-option label="低" value="low" />
                <el-option label="中" value="medium" />
                <el-option label="高" value="high" />
                <el-option label="紧急" value="urgent" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态">
              <el-select v-model="createForm.status" style="width: 100%">
                <el-option label="待办" value="todo" />
                <el-option label="进行中" value="in_progress" />
                <el-option label="已完成" value="done" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="负责人">
              <el-select v-model="createForm.assignee_id" placeholder="选择负责人" clearable style="width: 100%">
                <el-option v-for="u in users" :key="u.id" :label="u.username" :value="u.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="所属项目">
              <el-select v-model="createForm.project_id" placeholder="选择项目" clearable style="width: 100%">
                <el-option v-for="p in projects" :key="p.id" :label="p.name" :value="p.id" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="预估工时">
              <el-input-number v-model="createForm.estimated_hours" :min="0" :precision="0.5" placeholder="小时" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="截止时间">
          <el-date-picker
            v-model="createForm.due_date"
            type="datetime"
            placeholder="选择截止时间"
            format="YYYY-MM-DD HH:mm"
            value-format="YYYY-MM-DDTHH:mm:ss"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="标签">
          <el-select v-model="createForm.tags" multiple filterable allow-create placeholder="输入标签后回车" style="width: 100%">
            <el-option v-for="tag in commonTags" :key="tag" :label="tag" :value="tag" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreate" :loading="creating">创建任务</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from "vue";
import { useTaskStore } from "@/stores/task";
import { usersAPI, projectsAPI } from "@/api";
import { ElMessage } from "element-plus";
import dayjs from "dayjs";

const taskStore = useTaskStore();
const users = ref([]);
const projects = ref([]);

const filterPriority = ref("");
const filterAssignee = ref("");
const searchQuery = ref("");
const showCreateDialog = ref(false);
const creating = ref(false);
const createFormRef = ref(null);
const draggedTask = ref(null);

const commonTags = ["前端", "后端", "设计", "紧急", "Bug", "需求", "优化", "文档"];

const createForm = reactive({
  title: "", description: "", status: "todo", priority: "medium",
  assignee_id: null, project_id: null, estimated_hours: null, due_date: null, tags: [],
});

const createRules = {
  title: [{ required: true, message: "请输入任务标题", trigger: "blur" }],
};

const columns = computed(() => [
  { status: "todo", label: "待办", color: "#e6a23c", tasks: taskStore.todoTasks },
  { status: "in_progress", label: "进行中", color: "#409eff", tasks: taskStore.inProgressTasks },
  { status: "done", label: "已完成", color: "#67c23a", tasks: taskStore.doneTasks },
]);

function priorityType(p) {
  return { urgent: "danger", high: "warning", medium: "info", low: "" }[p] || "info";
}
function priorityLabel(p) {
  return { urgent: "紧急", high: "高", medium: "中", low: "低" }[p] || p;
}
function formatDate(d) {
  return d ? dayjs(d).format("MM-DD HH:mm") : "";
}
function isOverdue(task) {
  return task.due_date && dayjs(task.due_date).isBefore(dayjs()) && task.status !== "done";
}

function onDragStart(e, task) {
  draggedTask.value = task;
  e.dataTransfer.effectAllowed = "move";
}
async function onDrop(e, targetStatus) {
  const task = draggedTask.value;
  if (!task) return;

  // Calculate position: find index in target column based on drop Y coordinate
  const colBody = e.currentTarget;
  const cards = [...colBody.querySelectorAll(".task-card")];
  let position = 0;
  if (cards.length > 0) {
    const dropY = e.clientY;
    for (let i = 0; i < cards.length; i++) {
      const rect = cards[i].getBoundingClientRect();
      if (dropY < rect.top + rect.height / 2) {
        position = i;
        break;
      }
      position = i + 1;
    }
  }

  const sameColumn = task.status === targetStatus;
  await taskStore.updateTaskStatus(task.id, targetStatus, position);
  if (!sameColumn) {
    ElMessage.success(`任务已移至「${columns.value.find(c => c.status === targetStatus)?.label}」`);
  }
}

function openCreateDialog(defaultStatus = "todo") {
  createForm.title = "";
  createForm.description = "";
  createForm.status = defaultStatus;
  createForm.priority = "medium";
  createForm.assignee_id = null;
  createForm.project_id = null;
  createForm.estimated_hours = null;
  createForm.due_date = null;
  createForm.tags = [];
  showCreateDialog.value = true;
}

async function handleCreate() {
  const valid = await createFormRef.value?.validate().catch(() => false);
  if (!valid) return;
  creating.value = true;
  try {
    await taskStore.createTask({ ...createForm });
    ElMessage.success("任务创建成功");
    showCreateDialog.value = false;
  } catch (err) {
    ElMessage.error(err.response?.data?.error || "创建失败");
  } finally {
    creating.value = false;
  }
}

let searchTimer;
function onSearch() {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => fetchFiltered(), 300);
}

function fetchFiltered() {
  const params = {};
  if (filterPriority.value) params.priority = filterPriority.value;
  if (filterAssignee.value) params.assignee_id = filterAssignee.value;
  if (searchQuery.value) params.search = searchQuery.value;
  taskStore.fetchTasks(params);
}

onMounted(async () => {
  const [usersData, projectsData] = await Promise.all([
    usersAPI.getAll(),
    projectsAPI.getAll(),
    taskStore.fetchTasks(),
  ]);
  users.value = usersData.data;
  projects.value = projectsData.data || [];
});
</script>

<style scoped>
.board-header {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 24px; flex-wrap: wrap; gap: 12px;
}
.header-left { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
.header-left :deep(.el-input__wrapper),
.header-left :deep(.el-select__wrapper) {
  border-radius: 10px !important;
}
.header-right { display: flex; gap: 10px; }

.kanban-columns {
  display: flex; gap: 20px; overflow-x: auto;
  min-height: calc(100vh - 220px); padding-bottom: 20px;
}
.kanban-col {
  flex: 1; min-width: 310px; max-width: 420px;
  background: #f5f6fa; border-radius: 16px;
  display: flex; flex-direction: column;
  transition: background 0.3s;
}
.kanban-col:hover { background: #eef0f7; }
.col-header {
  padding: 16px 20px;
  display: flex; align-items: center; justify-content: space-between;
  background: transparent;
  border-radius: 16px 16px 0 0;
}
.col-title { display: flex; align-items: center; gap: 10px; font-size: 15px; font-weight: 700; color: #1a1a2e; }
.col-dot { width: 10px; height: 10px; border-radius: 4px; }
.col-title :deep(.el-tag) { font-weight: 600; }
.col-add { cursor: pointer; color: #b2bec3; font-size: 18px; transition: all 0.2s; }
.col-add:hover { color: #6c5ce7; transform: scale(1.15); }

.col-body {
  flex: 1; padding: 8px 12px 12px; overflow-y: auto;
  display: flex; flex-direction: column; gap: 10px;
}
.col-empty {
  flex: 1; display: flex; align-items: center; justify-content: center;
  color: #b2bec3; font-size: 13px; min-height: 100px;
  border: 2px dashed #dfe6e9; border-radius: 12px;
  margin: 8px 4px;
  transition: all 0.3s;
}
.col-empty:hover { border-color: #a29bfe; color: #6c5ce7; }

.task-card {
  background: #fff; border-radius: 12px; cursor: pointer; overflow: hidden;
  box-shadow: 0 1px 4px rgba(0,0,0,0.04);
  transition: all 0.25s;
  display: flex;
}
.task-card:active { cursor: grabbing; opacity: 0.8; }
.task-card:hover {
  box-shadow: 0 8px 24px rgba(108,92,231,0.12);
  transform: translateY(-2px);
}
.task-priority-bar { width: 4px; flex-shrink: 0; }
.task-priority-bar.urgent { background: linear-gradient(180deg, #ff6b6b, #ee5a24); }
.task-priority-bar.high { background: linear-gradient(180deg, #feca57, #f39c12); }
.task-priority-bar.medium { background: linear-gradient(180deg, #74b9ff, #6c5ce7); }
.task-priority-bar.low { background: #dfe6e9; }

.task-body { flex: 1; padding: 14px 16px; min-width: 0; }
.task-title {
  font-size: 14px; font-weight: 600; color: #2d3436; margin-bottom: 8px;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
  line-height: 1.4;
}
.task-tags { display: flex; gap: 4px; flex-wrap: wrap; margin-bottom: 10px; }
.task-meta { display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px; }
.meta-left { display: flex; align-items: center; gap: 6px; }
.meta-assignee { font-size: 12px; color: #636e72; }
.task-footer {
  display: flex; align-items: center; gap: 4px;
  font-size: 11px; color: #b2bec3; margin-top: 8px;
  padding-top: 8px; border-top: 1px solid #f5f6fa;
}
.task-footer .overdue { color: #ff6b6b; font-weight: 600; }
</style>
