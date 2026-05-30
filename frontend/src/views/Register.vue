<template>
  <div class="auth-page">
    <div class="auth-bg">
      <div class="bg-shape shape-1"></div>
      <div class="bg-shape shape-2"></div>
      <div class="bg-grid"></div>
    </div>

    <div class="auth-container">
      <div class="brand-panel">
        <div class="brand-content">
          <div class="brand-logo">
            <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
              <path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/>
            </svg>
          </div>
          <h1>TaskFlow</h1>
          <p class="brand-desc">开启高效协作之旅</p>
          <div class="brand-features">
            <div class="feature-item">
              <el-icon><CircleCheck /></el-icon>
              <span>免费注册，即刻使用</span>
            </div>
            <div class="feature-item">
              <el-icon><CircleCheck /></el-icon>
              <span>团队协作无缝衔接</span>
            </div>
            <div class="feature-item">
              <el-icon><CircleCheck /></el-icon>
              <span>AI 智能提升效率</span>
            </div>
          </div>
        </div>
      </div>

      <div class="form-panel">
        <div class="form-wrapper">
          <div class="form-header">
            <h2>创建账号</h2>
            <p>加入智能任务协作平台</p>
          </div>

          <el-form ref="formRef" :model="form" :rules="rules" size="large" @submit.prevent="handleRegister">
            <el-form-item prop="username">
              <el-input v-model="form.username" placeholder="用户名" :prefix-icon="User" class="auth-input" />
            </el-form-item>
            <el-form-item prop="email">
              <el-input v-model="form.email" placeholder="邮箱" :prefix-icon="Message" class="auth-input" />
            </el-form-item>
            <el-form-item prop="password">
              <el-input v-model="form.password" type="password" placeholder="密码（至少6位）" :prefix-icon="Lock" show-password class="auth-input" />
            </el-form-item>

            <el-button type="primary" native-type="submit" :loading="loading" class="auth-submit" size="large">
              {{ loading ? "注册中..." : "注 册" }}
            </el-button>
          </el-form>

          <div class="form-footer">
            已有账号？<router-link to="/login">去登录</router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";
import { ElMessage } from "element-plus";
import { User, Message, Lock } from "@element-plus/icons-vue";

const router = useRouter();
const authStore = useAuthStore();
const formRef = ref(null);
const loading = ref(false);

const form = reactive({ username: "", email: "", password: "" });

const rules = {
  username: [{ required: true, message: "请输入用户名", trigger: "blur" }],
  email: [
    { required: true, message: "请输入邮箱", trigger: "blur" },
    { type: "email", message: "邮箱格式不正确", trigger: "blur" },
  ],
  password: [
    { required: true, message: "请输入密码", trigger: "blur" },
    { min: 6, message: "密码至少6位", trigger: "blur" },
  ],
};

async function handleRegister() {
  const valid = await formRef.value.validate().catch(() => false);
  if (!valid) return;
  loading.value = true;
  try {
    await authStore.register(form);
    ElMessage.success("注册成功");
    router.push("/dashboard");
  } catch (err) {
    ElMessage.error(err.response?.data?.error || "注册失败");
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
  background: #f8f9ff;
}

.auth-bg { position: fixed; inset: 0; pointer-events: none; z-index: 0; }
.bg-shape {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.5;
}
.shape-1 {
  width: 500px; height: 500px;
  background: rgba(0,206,201,0.12);
  top: -200px; right: -100px;
}
.shape-2 {
  width: 400px; height: 400px;
  background: rgba(108,92,231,0.12);
  bottom: -150px; left: -100px;
}
.bg-grid {
  position: absolute; inset: 0;
  background-image:
    linear-gradient(rgba(108,92,231,0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(108,92,231,0.03) 1px, transparent 1px);
  background-size: 60px 60px;
}

.auth-container {
  display: flex;
  width: 900px;
  min-height: 560px;
  background: #fff;
  border-radius: 24px;
  box-shadow: 0 25px 60px rgba(108,92,231,0.12);
  overflow: hidden;
  position: relative;
  z-index: 1;
}

.brand-panel {
  width: 45%;
  background: linear-gradient(160deg, #0f3460 0%, #16213e 40%, #00cec9 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  position: relative;
  overflow: hidden;
}
.brand-panel::before {
  content: "";
  position: absolute;
  inset: 0;
  background: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.03'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
  opacity: 0.3;
}
.brand-content { text-align: center; position: relative; z-index: 1; padding: 40px; }
.brand-logo {
  width: 72px; height: 72px;
  border-radius: 20px;
  background: rgba(255,255,255,0.15);
  backdrop-filter: blur(10px);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 20px;
  border: 1px solid rgba(255,255,255,0.2);
}
.brand-content h1 { font-size: 30px; font-weight: 800; letter-spacing: -1px; margin-bottom: 8px; }
.brand-desc { font-size: 14px; color: rgba(255,255,255,0.6); margin-bottom: 36px; }
.brand-features { text-align: left; display: flex; flex-direction: column; gap: 16px; }
.feature-item {
  display: flex; align-items: center; gap: 12px;
  font-size: 14px; color: rgba(255,255,255,0.7);
}
.feature-item .el-icon { color: #55efc4; font-size: 20px; }

.form-panel {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48px;
}
.form-wrapper { width: 100%; max-width: 340px; }
.form-header { margin-bottom: 32px; }
.form-header h2 { font-size: 26px; font-weight: 800; color: #1a1a2e; letter-spacing: -0.5px; }
.form-header p { color: #999; font-size: 14px; margin-top: 6px; }

.auth-input :deep(.el-input__wrapper) {
  box-shadow: 0 0 0 1px #eef0f7 !important;
  border-radius: 12px !important;
  padding: 0 16px;
  height: 48px;
  transition: all 0.25s;
}
.auth-input :deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1px #00cec9 !important;
}
.auth-input :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 2px rgba(0,206,201,0.3) !important;
}

.auth-submit {
  width: 100%;
  height: 48px;
  border-radius: 12px !important;
  font-size: 16px !important;
  font-weight: 600 !important;
  background: linear-gradient(135deg, #00cec9, #55efc4) !important;
  border: none !important;
  margin-top: 8px;
  transition: all 0.3s !important;
  color: #1a1a2e !important;
}
.auth-submit:hover {
  transform: translateY(-1px);
  box-shadow: 0 8px 25px rgba(0,206,201,0.35) !important;
}

.form-footer { text-align: center; color: #999; font-size: 14px; margin-top: 24px; }
.form-footer a { color: #00cec9; text-decoration: none; font-weight: 600; }

@media (max-width: 768px) {
  .auth-container { width: 90%; flex-direction: column; }
  .brand-panel { width: 100%; padding: 30px; }
  .form-panel { padding: 32px 24px; }
}
</style>
