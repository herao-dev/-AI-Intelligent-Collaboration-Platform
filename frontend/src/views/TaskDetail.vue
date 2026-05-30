<template>
  <div class="task-detail" v-loading="loading">
    <div class="back-bar">
      <el-button text @click="$router.push('/tasks')">
        <el-icon><ArrowLeft /></el-icon> 返回任务面板
      </el-button>
    </div>

    <template v-if="task">
      <!-- 任务头部 -->
      <el-card shadow="never" class="detail-header">
        <div class="header-main">
          <div class="header-left">
            <h2 class="task-main-title">{{ task.title }}</h2>
            <div class="header-tags">
              <el-tag :type="priorityType(task.priority)" effect="dark" size="small">{{ priorityLabel(task.priority) }}</el-tag>
              <el-tag :type="statusType(task.status)" size="small">{{ statusLabel(task.status) }}</el-tag>
              <el-tag v-for="tag in task.tags" :key="tag" size="small" type="info" effect="plain">{{ tag }}</el-tag>
            </div>
          </div>
          <div class="header-actions">
            <el-button @click="openEditDialog">编辑</el-button>
            <el-button type="primary" @click="aiAnalyze" :loading="aiLoading">
              <el-icon><MagicStick /></el-icon> AI 分析
            </el-button>
            <el-popconfirm title="确定删除此任务？" @confirm="handleDelete">
              <template #reference>
                <el-button type="danger" plain>删除</el-button>
              </template>
            </el-popconfirm>
          </div>
        </div>
        <el-descriptions :column="4" border size="small" class="task-info">
          <el-descriptions-item label="负责人">
            <el-tag v-if="task.assignee" size="small">{{ task.assignee.username }}</el-tag>
            <span v-else class="text-muted">未分配</span>
          </el-descriptions-item>
          <el-descriptions-item label="创建者">{{ task.creator?.username }}</el-descriptions-item>
          <el-descriptions-item label="截止时间">
            <span :class="{ 'overdue-text': isOverdue }">{{ formatDate(task.due_date) }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="更新时间">{{ formatDate(task.updated_at) }}</el-descriptions-item>
          <el-descriptions-item label="预估工时">{{ task.estimated_hours ? task.estimated_hours + '小时' : '-' }}</el-descriptions-item>
          <el-descriptions-item label="实际工时">{{ task.actual_hours ? task.actual_hours + '小时' : '-' }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatDate(task.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-select v-model="task.status" size="small" @change="onStatusChange" style="width: 110px">
              <el-option label="待办" value="todo" />
              <el-option label="进行中" value="in_progress" />
              <el-option label="已完成" value="done" />
            </el-select>
          </el-descriptions-item>
        </el-descriptions>
        <div class="task-desc" v-if="task.description">
          <div class="desc-label">任务描述</div>
          <div class="desc-content">{{ task.description }}</div>
        </div>
      </el-card>

      <!-- AI 分析结果 -->
      <el-card shadow="never" v-if="aiResult" class="ai-result-card">
        <template #header>
          <div class="card-header-flex">
            <el-icon color="#7c3aed"><MagicStick /></el-icon>
            <span>AI 分析建议</span>
          </div>
        </template>
        <div class="ai-content" v-html="aiResult"></div>
      </el-card>

      <!-- 附件区域 -->
      <el-card shadow="never" class="attachment-card">
        <template #header>
          <span><el-icon><Paperclip /></el-icon> 附件 ({{ attachments.length }})</span>
        </template>
        <div class="attachment-upload">
          <el-upload
            :action="uploadUrl"
            :headers="uploadHeaders"
            :on-success="onUploadSuccess"
            :on-error="onUploadError"
            :show-file-list="false"
            accept=".pdf,.png,.jpg,.jpeg,.gif,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.txt,.zip,.rar"
          >
            <el-button size="small" type="primary">
              <el-icon><Upload /></el-icon> 上传文件
            </el-button>
          </el-upload>
        </div>
        <div class="attachment-list" v-if="attachments.length > 0">
          <div v-for="att in attachments" :key="att.id" class="attachment-item">
            <div class="att-icon">
              <el-icon :size="20"><Document /></el-icon>
            </div>
            <div class="att-info">
              <div class="att-name">{{ att.original_name }}</div>
              <div class="att-meta">
                {{ att.uploader?.username }} · {{ formatFileSize(att.file_size) }} · {{ timeAgo(att.created_at) }}
              </div>
            </div>
            <div class="att-actions">
              <el-button size="small" text @click="downloadAttachment(att.id)">
                <el-icon><Download /></el-icon>
              </el-button>
              <el-popconfirm title="确定删除此文件？" @confirm="deleteAttachment(att.id)">
                <template #reference>
                  <el-button size="small" text type="danger">
                    <el-icon><Delete /></el-icon>
                  </el-button>
                </template>
              </el-popconfirm>
            </div>
          </div>
        </div>
        <div v-else class="empty-text">暂无附件</div>
      </el-card>

      <!-- 评论区域 -->
      <el-card shadow="never" class="comment-card">
        <template #header>
          <span><el-icon><ChatDotRound /></el-icon> 评论 ({{ comments.length }})</span>
        </template>
        <div class="comment-input">
          <el-input
            v-model="commentText"
            type="textarea"
            :rows="2"
            placeholder="添加评论..."
            maxlength="2000"
            show-word-limit
          />
          <el-button type="primary" size="small" style="margin-top: 10px" @click="addComment" :loading="commenting">
            发表评论
          </el-button>
        </div>
        <div class="comment-list" v-if="comments.length > 0">
          <div v-for="c in comments" :key="c.id" class="comment-item">
            <el-avatar :size="36" style="background: #409eff; font-size: 14px">
              {{ c.author?.username?.charAt(0)?.toUpperCase() }}
            </el-avatar>
            <div class="comment-body">
              <div class="comment-header">
                <span class="comment-author">{{ c.author?.username }}</span>
                <span class="comment-time">{{ timeAgo(c.created_at) }}</span>
              </div>
              <div class="comment-text">{{ c.content }}</div>
            </div>
          </div>
        </div>
        <div v-else class="empty-text">暂无评论</div>
      </el-card>

      <!-- 活动日志 -->
      <el-card shadow="never" class="log-card">
        <template #header>
          <span><el-icon><List /></el-icon> 活动日志</span>
        </template>
        <el-timeline v-if="logs.length > 0">
          <el-timeline-item
            v-for="log in logs"
            :key="log.id"
            :timestamp="formatDate(log.created_at)"
            placement="top"
            :type="logActionType(log.action)"
          >
            <span class="log-user">{{ log.user?.username }}</span>
            <span class="log-detail">{{ log.detail }}</span>
          </el-timeline-item>
        </el-timeline>
        <div v-else class="empty-text">暂无日志</div>
      </el-card>
    </template>

    <!-- 编辑对话框 -->
    <el-dialog v-model="showEditDialog" title="编辑任务" width="560px" destroy-on-close>
      <el-form ref="editFormRef" :model="editForm" label-width="80px">
        <el-form-item label="标题" prop="title">
          <el-input v-model="editForm.title" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="editForm.description" type="textarea" :rows="3" />
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="优先级">
              <el-select v-model="editForm.priority" style="width: 100%">
                <el-option label="低" value="low" />
                <el-option label="中" value="medium" />
                <el-option label="高" value="high" />
                <el-option label="紧急" value="urgent" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态">
              <el-select v-model="editForm.status" style="width: 100%">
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
              <el-select v-model="editForm.assignee_id" clearable style="width: 100%">
                <el-option v-for="u in users" :key="u.id" :label="u.username" :value="u.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="实际工时">
              <el-input-number v-model="editForm.actual_hours" :min="0" :precision="0.5" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="截止时间">
          <el-date-picker
            v-model="editForm.due_date"
            type="datetime"
            format="YYYY-MM-DD HH:mm"
            value-format="YYYY-MM-DDTHH:mm:ss"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="标签">
          <el-select v-model="editForm.tags" multiple filterable allow-create style="width: 100%">
            <el-option v-for="tag in commonTags" :key="tag" :label="tag" :value="tag" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="handleEditSave" :loading="saving">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useTaskStore } from "@/stores/task";
import { usersAPI, commentsAPI, logsAPI, aiAPI, tasksAPI, attachmentsAPI } from "@/api";
import { ElMessage } from "element-plus";
import { marked } from "marked";
import dayjs from "dayjs";

const route = useRoute();
const router = useRouter();
const taskStore = useTaskStore();

const task = ref(null);
const comments = ref([]);
const logs = ref([]);
const users = ref([]);
const loading = ref(false);
const commenting = ref(false);
const saving = ref(false);
const aiLoading = ref(false);
const aiResult = ref("");
const commentText = ref("");
const showEditDialog = ref(false);
const editFormRef = ref(null);
const attachments = ref([]);

const uploadUrl = computed(() => `/api/tasks/${task.value?.id}/attachments`);
const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${localStorage.getItem("token")}`,
}));

const commonTags = ["前端", "后端", "设计", "紧急", "Bug", "需求", "优化", "文档"];

const editForm = reactive({
  title: "", description: "", status: "", priority: "",
  assignee_id: null, actual_hours: null, due_date: null, tags: [],
});

const isOverdue = computed(() => {
  return task.value?.due_date && dayjs(task.value.due_date).isBefore(dayjs()) && task.value.status !== "done";
});

function priorityType(p) { return { urgent: "danger", high: "warning", medium: "info", low: "" }[p] || "info"; }
function priorityLabel(p) { return { urgent: "紧急", high: "高", medium: "中", low: "低" }[p] || p; }
function statusType(s) { return { todo: "warning", in_progress: "primary", done: "success" }[s] || "info"; }
function statusLabel(s) { return { todo: "待办", in_progress: "进行中", done: "已完成" }[s] || s; }
function logActionType(a) { return { created: "success", status_changed: "primary", updated: "warning", commented: "info", assigned: "primary" }[a] || ""; }
function formatDate(d) { return d ? dayjs(d).format("YYYY-MM-DD HH:mm") : "-"; }
function timeAgo(d) { return d ? dayjs(d).fromNow() : "-"; }

async function fetchTask() {
  loading.value = true;
  const id = route.params.id;
  try {
    const [taskRes, commentsRes, logsRes, usersRes, attRes] = await Promise.all([
      tasksAPI.getOne(id),
      commentsAPI.getAll(id),
      logsAPI.getAll(id),
      usersAPI.getAll(),
      attachmentsAPI.getAll(id),
    ]);
    task.value = taskRes.data;
    comments.value = commentsRes.data;
    logs.value = logsRes.data;
    users.value = usersRes.data;
    attachments.value = attRes.data;
  } catch {
    ElMessage.error("加载失败");
    router.push("/tasks");
  } finally {
    loading.value = false;
  }
}

async function onStatusChange(newStatus) {
  try {
    await taskStore.updateTaskStatus(task.value.id, newStatus);
    ElMessage.success("状态已更新");
    fetchTask();
  } catch {
    ElMessage.error("状态更新失败");
  }
}

async function addComment() {
  if (!commentText.value.trim()) return;
  commenting.value = true;
  try {
    await commentsAPI.create(task.value.id, { content: commentText.value });
    commentText.value = "";
    ElMessage.success("评论已发表");
    fetchTask();
  } catch (err) {
    ElMessage.error(err.response?.data?.error || "评论失败");
  } finally {
    commenting.value = false;
  }
}

async function aiAnalyze() {
  aiLoading.value = true;
  aiResult.value = "";
  try {
    const { data } = await aiAPI.analyzeTask(task.value.id);
    aiResult.value = marked.parse(data.reply);
  } catch (err) {
    ElMessage.error(err.response?.data?.error || "AI分析失败，请检查API Key配置");
  } finally {
    aiLoading.value = false;
  }
}

function openEditDialog() {
  editForm.title = task.value.title;
  editForm.description = task.value.description || "";
  editForm.status = task.value.status;
  editForm.priority = task.value.priority;
  editForm.assignee_id = task.value.assignee_id;
  editForm.actual_hours = task.value.actual_hours;
  editForm.due_date = task.value.due_date ? dayjs(task.value.due_date).format("YYYY-MM-DDTHH:mm:ss") : null;
  editForm.tags = [...(task.value.tags || [])];
  showEditDialog.value = true;
}

async function handleEditSave() {
  saving.value = true;
  try {
    await taskStore.updateTask(task.value.id, { ...editForm });
    ElMessage.success("保存成功");
    showEditDialog.value = false;
    fetchTask();
  } catch (err) {
    ElMessage.error(err.response?.data?.error || "保存失败");
  } finally {
    saving.value = false;
  }
}

async function handleDelete() {
  try {
    await taskStore.deleteTask(task.value.id);
    ElMessage.success("已删除");
    router.push("/tasks");
  } catch {
    ElMessage.error("删除失败");
  }
}

// Attachments
async function fetchAttachments() {
  if (!task.value) return;
  try {
    const { data } = await attachmentsAPI.getAll(task.value.id);
    attachments.value = data;
  } catch { /* ignore */ }
}

function onUploadSuccess() {
  ElMessage.success("文件上传成功");
  fetchAttachments();
  fetchTask();
}
function onUploadError(err) {
  ElMessage.error("上传失败: " + (err.response?.data?.error || err.message));
}

function downloadAttachment(id) {
  window.open(attachmentsAPI.getDownloadUrl(id), "_blank");
}

async function deleteAttachment(id) {
  try {
    await attachmentsAPI.delete(id);
    ElMessage.success("文件已删除");
    fetchAttachments();
  } catch {
    ElMessage.error("删除失败");
  }
}

function formatFileSize(bytes) {
  if (!bytes) return "0 B";
  const units = ["B", "KB", "MB", "GB"];
  let i = 0;
  let size = bytes;
  while (size >= 1024 && i < units.length - 1) { size /= 1024; i++; }
  return `${size.toFixed(1)} ${units[i]}`;
}

onMounted(() => { fetchTask(); });
</script>

<style scoped>
.back-bar { margin-bottom: 16px; }

.detail-header { margin-bottom: 20px; }
.header-main {
  display: flex; justify-content: space-between; align-items: flex-start;
  margin-bottom: 20px; flex-wrap: wrap; gap: 12px;
}
.header-left { flex: 1; }
.task-main-title { font-size: 22px; font-weight: 800; color: #1a1a2e; margin-bottom: 10px; letter-spacing: -0.3px; }
.header-tags { display: flex; gap: 6px; flex-wrap: wrap; }
.header-actions { display: flex; gap: 8px; flex-wrap: wrap; }
.task-info { margin-bottom: 20px; }

.task-desc {
  background: #f8f9ff; border-radius: 12px; padding: 18px 20px;
  border: 1px solid #eef0f7;
}
.desc-label { font-size: 12px; font-weight: 700; color: #6c5ce7; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 8px; }
.desc-content { font-size: 14px; color: #555; white-space: pre-wrap; line-height: 1.8; }

.overdue-text { color: #ff6b6b; font-weight: 700; }
.text-muted { color: #ccc; }

/* AI Result */
.ai-result-card { margin-bottom: 20px; }
.ai-result-card :deep(.el-card__header) { background: linear-gradient(135deg, #f8f7ff, #f0edff); }
.card-header-flex { display: flex; align-items: center; gap: 8px; font-weight: 700; color: #6c5ce7; }
.ai-content { font-size: 14px; line-height: 1.9; color: #444; }
.ai-content :deep(h1), .ai-content :deep(h2), .ai-content :deep(h3) { margin: 10px 0 6px; color: #1a1a2e; }
.ai-content :deep(ul), .ai-content :deep(ol) { padding-left: 20px; }
.ai-content :deep(li) { margin: 4px 0; }
.ai-content :deep(strong) { color: #6c5ce7; }

/* Attachments */
.attachment-card { margin-bottom: 20px; }
.attachment-upload { margin-bottom: 14px; }
.attachment-item {
  display: flex; align-items: center; gap: 12px; padding: 12px;
  border-radius: 10px; transition: background 0.2s;
}
.attachment-item:hover { background: #f8f9ff; }
.att-icon { color: #6c5ce7; background: #f0edff; padding: 8px; border-radius: 10px; }
.att-info { flex: 1; min-width: 0; }
.att-name { font-size: 13px; font-weight: 600; color: #2d3436; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.att-meta { font-size: 11px; color: #b2bec3; margin-top: 2px; }
.att-actions { display: flex; gap: 4px; }

/* Comments */
.comment-card { margin-bottom: 20px; }
.comment-input { margin-bottom: 20px; }
.comment-item { display: flex; gap: 14px; padding: 16px 0; border-bottom: 1px solid #f5f6fa; }
.comment-item:last-child { border-bottom: none; }
.comment-body { flex: 1; }
.comment-header { display: flex; align-items: center; gap: 10px; margin-bottom: 6px; }
.comment-author { font-size: 14px; font-weight: 700; color: #2d3436; }
.comment-time { font-size: 12px; color: #b2bec3; }
.comment-text { font-size: 14px; color: #555; line-height: 1.7; white-space: pre-wrap; }

/* Logs */
.log-card { margin-bottom: 20px; }
.log-user { font-weight: 700; color: #2d3436; margin-right: 8px; }
.log-detail { color: #636e72; font-size: 13px; }

.empty-text { text-align: center; color: #ccc; padding: 40px 0; font-size: 14px; }
</style>
