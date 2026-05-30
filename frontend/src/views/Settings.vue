<template>
  <div class="settings-page">
    <el-row :gutter="20">
      <!-- Profile Settings -->
      <el-col :xs="24" :md="14">
        <el-card shadow="hover" class="settings-card">
          <template #header><span class="card-title">个人资料</span></template>
          <el-form ref="profileFormRef" :model="profileForm" :rules="profileRules" label-width="80px">
            <el-form-item label="用户名">
              <el-input v-model="authStore.user.username" disabled />
            </el-form-item>
            <el-form-item label="昵称" prop="nickname">
              <el-input v-model="profileForm.nickname" placeholder="输入昵称" />
            </el-form-item>
            <el-form-item label="邮箱" prop="email">
              <el-input v-model="profileForm.email" placeholder="输入邮箱" />
            </el-form-item>
            <el-form-item label="手机号">
              <el-input v-model="profileForm.phone" placeholder="输入手机号" />
            </el-form-item>
            <el-form-item label="头像URL">
              <el-input v-model="profileForm.avatar_url" placeholder="输入头像链接" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="saveProfile" :loading="savingProfile">保存修改</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>

      <!-- Password & Info -->
      <el-col :xs="24" :md="10">
        <el-card shadow="hover" class="settings-card">
          <template #header><span class="card-title">修改密码</span></template>
          <el-form ref="passwordFormRef" :model="passwordForm" :rules="passwordRules" label-width="90px">
            <el-form-item label="原密码" prop="old_password">
              <el-input v-model="passwordForm.old_password" type="password" show-password placeholder="输入原密码" />
            </el-form-item>
            <el-form-item label="新密码" prop="new_password">
              <el-input v-model="passwordForm.new_password" type="password" show-password placeholder="输入新密码（至少6位）" />
            </el-form-item>
            <el-form-item label="确认密码" prop="confirm_password">
              <el-input v-model="passwordForm.confirm_password" type="password" show-password placeholder="再次输入新密码" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="changePwd" :loading="changingPwd">修改密码</el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <el-card shadow="hover" class="settings-card" style="margin-top: 20px">
          <template #header><span class="card-title">账户信息</span></template>
          <el-descriptions :column="1" border size="small">
            <el-descriptions-item label="角色">
              <el-tag :type="authStore.user.role === 'admin' ? 'danger' : 'info'" size="small">
                {{ authStore.user.role === 'admin' ? '管理员' : '成员' }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="注册时间">{{ formatDate(authStore.user.created_at) }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive } from "vue";
import { useAuthStore } from "@/stores/auth";
import { profileAPI } from "@/api";
import { ElMessage } from "element-plus";
import dayjs from "dayjs";

const authStore = useAuthStore();
const savingProfile = ref(false);
const changingPwd = ref(false);
const profileFormRef = ref(null);
const passwordFormRef = ref(null);

const profileForm = reactive({
  nickname: authStore.user?.nickname || "",
  email: authStore.user?.email || "",
  phone: authStore.user?.phone || "",
  avatar_url: authStore.user?.avatar_url || "",
});

const profileRules = {
  email: [
    { type: "email", message: "请输入有效的邮箱地址", trigger: "blur" },
  ],
};

const passwordForm = reactive({
  old_password: "",
  new_password: "",
  confirm_password: "",
});

const validateConfirm = (rule, value, callback) => {
  if (value !== passwordForm.new_password) {
    callback(new Error("两次输入的密码不一致"));
  } else {
    callback();
  }
};

const passwordRules = {
  old_password: [{ required: true, message: "请输入原密码", trigger: "blur" }],
  new_password: [
    { required: true, message: "请输入新密码", trigger: "blur" },
    { min: 6, message: "密码至少6位", trigger: "blur" },
  ],
  confirm_password: [
    { required: true, message: "请确认新密码", trigger: "blur" },
    { validator: validateConfirm, trigger: "blur" },
  ],
};

function formatDate(d) { return d ? dayjs(d).format("YYYY-MM-DD") : "-"; }

async function saveProfile() {
  const valid = await profileFormRef.value?.validate().catch(() => false);
  if (!valid) return;
  savingProfile.value = true;
  try {
    await profileAPI.update({ ...profileForm });
    await authStore.fetchUser();
    ElMessage.success("个人资料已更新");
  } catch (err) {
    ElMessage.error(err.response?.data?.error || "保存失败");
  } finally {
    savingProfile.value = false;
  }
}

async function changePwd() {
  const valid = await passwordFormRef.value?.validate().catch(() => false);
  if (!valid) return;
  changingPwd.value = true;
  try {
    await profileAPI.changePassword({
      old_password: passwordForm.old_password,
      new_password: passwordForm.new_password,
    });
    ElMessage.success("密码修改成功，请重新登录");
    passwordForm.old_password = "";
    passwordForm.new_password = "";
    passwordForm.confirm_password = "";
    setTimeout(() => authStore.logout(), 1500);
  } catch (err) {
    ElMessage.error(err.response?.data?.error || "修改失败");
  } finally {
    changingPwd.value = false;
  }
}
</script>

<style scoped>
.settings-page { max-width: 1000px; margin: 0 auto; }
.settings-card { margin-bottom: 0; }
.settings-card :deep(.el-card__header) {
  background: #fafbff;
  border-bottom: 1px solid #eef0f7;
  padding: 16px 24px;
}
.card-title { font-size: 15px; font-weight: 700; color: #1a1a2e; }

.settings-page :deep(.el-form-item__label) { font-weight: 600; color: #2d3436; }
.settings-page :deep(.el-descriptions__label) { font-weight: 600; }
</style>
