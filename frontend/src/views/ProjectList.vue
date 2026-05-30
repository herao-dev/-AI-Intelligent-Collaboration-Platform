<template>
  <div class="project-page">
    <div class="page-header">
      <h2>项目管理</h2>
      <el-button type="primary" @click="openCreateDialog">
        <el-icon><Plus /></el-icon> 新建项目
      </el-button>
    </div>

    <!-- Project Cards -->
    <div v-if="projects.length > 0" class="project-grid">
      <el-card
        v-for="project in projects"
        :key="project.id"
        shadow="hover"
        class="project-card"
        :style="{ borderTopColor: project.color }"
      >
        <div class="project-header">
          <div class="project-dot" :style="{ background: project.color }"></div>
          <h3 class="project-name">{{ project.name }}</h3>
          <el-tag v-if="project.status === 'archived'" size="small" type="info">已归档</el-tag>
        </div>
        <p class="project-desc">{{ project.description || '暂无描述' }}</p>
        <div class="project-meta">
          <span><el-icon><User /></el-icon> {{ project.owner?.username }}</span>
          <span><el-icon><List /></el-icon> {{ project.task_count }} 个任务</span>
        </div>
        <div class="project-actions">
          <el-button size="small" @click="openEditDialog(project)">编辑</el-button>
          <el-button size="small" type="primary" @click="$router.push(`/tasks?project_id=${project.id}`)">查看任务</el-button>
          <el-popconfirm title="确定删除此项目？任务不会被删除" @confirm="handleDelete(project.id)">
            <template #reference>
              <el-button size="small" type="danger" plain>删除</el-button>
            </template>
          </el-popconfirm>
        </div>
      </el-card>
    </div>
    <div v-else class="empty-state">
      <el-empty description="暂无项目，点击上方按钮创建第一个项目" />
    </div>

    <!-- Create/Edit Dialog -->
    <el-dialog v-model="showDialog" :title="isEditing ? '编辑项目' : '新建项目'" width="500px" destroy-on-close>
      <el-form ref="projectFormRef" :model="projectForm" :rules="projectRules" label-width="80px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="projectForm.name" placeholder="项目名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="projectForm.description" type="textarea" :rows="3" placeholder="项目描述（可选）" />
        </el-form-item>
        <el-form-item label="颜色">
          <el-color-picker v-model="projectForm.color" :predefine="predefineColors" />
        </el-form-item>
        <el-form-item v-if="isEditing" label="状态">
          <el-radio-group v-model="projectForm.status">
            <el-radio value="active">活跃</el-radio>
            <el-radio value="archived">归档</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSave" :loading="saving">
          {{ isEditing ? '保存' : '创建' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { projectsAPI } from "@/api";
import { ElMessage } from "element-plus";

const projects = ref([]);
const showDialog = ref(false);
const isEditing = ref(false);
const editingId = ref(null);
const saving = ref(false);
const projectFormRef = ref(null);

const predefineColors = ["#409eff", "#67c23a", "#e6a23c", "#f56c6c", "#7c3aed", "#f093fb", "#4facfe", "#00d2ff"];

const projectForm = reactive({
  name: "", description: "", color: "#409eff", status: "active",
});

const projectRules = {
  name: [{ required: true, message: "请输入项目名称", trigger: "blur" }],
};

async function fetchProjects() {
  try {
    const { data } = await projectsAPI.getAll();
    projects.value = data;
  } catch { /* ignore */ }
}

function openCreateDialog() {
  isEditing.value = false;
  editingId.value = null;
  projectForm.name = "";
  projectForm.description = "";
  projectForm.color = "#409eff";
  projectForm.status = "active";
  showDialog.value = true;
}

function openEditDialog(project) {
  isEditing.value = true;
  editingId.value = project.id;
  projectForm.name = project.name;
  projectForm.description = project.description || "";
  projectForm.color = project.color;
  projectForm.status = project.status;
  showDialog.value = true;
}

async function handleSave() {
  const valid = await projectFormRef.value?.validate().catch(() => false);
  if (!valid) return;
  saving.value = true;
  try {
    if (isEditing.value) {
      await projectsAPI.update(editingId.value, { ...projectForm });
      ElMessage.success("项目已更新");
    } else {
      await projectsAPI.create({ ...projectForm });
      ElMessage.success("项目已创建");
    }
    showDialog.value = false;
    fetchProjects();
  } catch (err) {
    ElMessage.error(err.response?.data?.error || "操作失败");
  } finally {
    saving.value = false;
  }
}

async function handleDelete(id) {
  try {
    await projectsAPI.delete(id);
    ElMessage.success("项目已删除");
    fetchProjects();
  } catch (err) {
    ElMessage.error(err.response?.data?.error || "删除失败");
  }
}

onMounted(() => fetchProjects());
</script>

<style scoped>
.project-page { max-width: 1200px; margin: 0 auto; }
.page-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 24px; }
.page-header h2 { font-size: 22px; font-weight: 800; color: #1a1a2e; margin: 0; letter-spacing: -0.5px; }

.project-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 24px; }
.project-card {
  border-top: 4px solid;
  border-radius: 16px !important;
  transition: all 0.3s !important;
}
.project-card:hover { transform: translateY(-3px); }
.project-header { display: flex; align-items: center; gap: 12px; margin-bottom: 14px; }
.project-dot { width: 12px; height: 12px; border-radius: 4px; flex-shrink: 0; }
.project-name { font-size: 17px; font-weight: 700; color: #2d3436; margin: 0; flex: 1; }
.project-desc {
  font-size: 13px; color: #888; margin-bottom: 16px; line-height: 1.7;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
}
.project-meta {
  display: flex; gap: 18px; font-size: 12px; color: #999;
  margin-bottom: 16px; align-items: center;
  padding-bottom: 14px; border-bottom: 1px solid #f5f6fa;
}
.project-meta span { display: flex; align-items: center; gap: 4px; }
.project-actions { display: flex; gap: 8px; flex-wrap: wrap; }
.empty-state { padding: 80px 0; }
</style>
