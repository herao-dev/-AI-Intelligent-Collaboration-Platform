<template>
  <div class="ai-assistant">
    <el-card shadow="never" class="chat-card">
      <template #header>
        <div class="chat-header">
          <div class="chat-title">
            <el-icon color="#7c3aed" :size="20"><MagicStick /></el-icon>
            <span>AI 智能助手</span>
            <el-tag size="small" type="info">DeepSeek</el-tag>
          </div>
          <div class="chat-actions">
            <el-switch v-model="includeContext" active-text="上下文" size="small" />
            <el-button text size="small" @click="clearChat">清空对话</el-button>
          </div>
        </div>
      </template>

      <!-- 快捷指令 -->
      <div class="quick-actions">
        <el-button
          v-for="qa in quickActions"
          :key="qa.label"
          size="small"
          plain
          @click="sendQuick(qa.prompt)"
        >{{ qa.label }}</el-button>
      </div>

      <!-- 消息区 -->
      <div class="chat-messages" ref="msgContainer">
        <div v-if="messages.length === 0" class="welcome">
          <div class="welcome-icon">
            <el-icon :size="48" color="#c4b5fd"><MagicStick /></el-icon>
          </div>
          <h3>TaskFlow AI 助手</h3>
          <p>我可以帮你分析任务、优化排期、拆分工作、提供建议</p>
          <div class="welcome-hints">
            <div class="hint-item" @click="sendQuick('帮我分析一下当前所有任务的优先级，哪些应该先处理？')">
              <el-icon><TrendCharts /></el-icon> 分析任务优先级
            </div>
            <div class="hint-item" @click="sendQuick('我的工作任务太重了，有什么优化建议？')">
              <el-icon><Lightning /></el-icon> 优化工作负载
            </div>
            <div class="hint-item" @click="sendQuick('根据逾期情况，给出团队协作建议')">
              <el-icon><Connection /></el-icon> 团队协作建议
            </div>
            <div class="hint-item" @click="sendQuick('帮我规划本周的工作重点')">
              <el-icon><Calendar /></el-icon> 周计划建议
            </div>
          </div>
        </div>

        <div
          v-for="(msg, idx) in messages"
          :key="idx"
          class="msg-item"
          :class="msg.role"
        >
          <div class="msg-avatar">
            <el-avatar v-if="msg.role === 'user'" :size="32" style="background: #409eff; font-size: 14px">
              {{ authStore.user?.username?.charAt(0)?.toUpperCase() }}
            </el-avatar>
            <el-avatar v-else :size="32" style="background: #7c3aed; font-size: 14px">AI</el-avatar>
          </div>
          <div class="msg-content">
            <div class="msg-text" v-html="msg.content"></div>
            <div class="msg-time">{{ msg.time }}</div>
          </div>
        </div>

        <div v-if="typing" class="msg-item assistant">
          <div class="msg-avatar">
            <el-avatar :size="32" style="background: #7c3aed">AI</el-avatar>
          </div>
          <div class="msg-content">
            <div class="typing-dots"><span></span><span></span><span></span></div>
          </div>
        </div>
      </div>

      <!-- 输入区 -->
      <div class="chat-input-area">
        <el-input
          v-model="inputText"
          type="textarea"
          :rows="2"
          placeholder="输入您的问题，AI助手将结合当前任务数据为您提供建议..."
          @keyup.enter.exact="sendMessage"
          resize="none"
        />
        <el-button
          type="primary"
          :loading="typing"
          :disabled="!inputText.trim()"
          @click="sendMessage"
          style="margin-top: 8px"
        >
          <el-icon><Promotion /></el-icon> 发送
        </el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from "vue";
import { useAuthStore } from "@/stores/auth";
import { aiAPI } from "@/api";
import { ElMessage } from "element-plus";
import { marked } from "marked";

const authStore = useAuthStore();
const msgContainer = ref(null);
const inputText = ref("");
const typing = ref(false);
const includeContext = ref(true);
const messages = ref([]);
const history = ref([]);

const quickActions = [
  { label: "📋 任务优先级分析", prompt: "帮我分析一下当前所有任务的优先级，哪些应该先处理？" },
  { label: "⚡ 工作负载建议", prompt: "我的工作任务太重了，有什么优化建议？" },
  { label: "🤝 团队协作建议", prompt: "根据逾期情况，给出团队协作建议" },
  { label: "📅 周计划建议", prompt: "帮我规划本周的工作重点" },
  { label: "🔍 风险识别", prompt: "帮我识别项目中的风险任务和潜在问题" },
  { label: "📊 效率提升", prompt: "分析当前团队效率，给出提升建议" },
];

onMounted(() => {
  if (!authStore.user) authStore.fetchUser();
});

function sendQuick(prompt) {
  inputText.value = prompt;
  sendMessage();
}

async function sendMessage() {
  const text = inputText.value.trim();
  if (!text || typing.value) return;

  messages.value.push({ role: "user", content: text, time: now() });
  history.value.push({ role: "user", content: text });
  inputText.value = "";
  typing.value = true;

  await nextTick();
  scrollBottom();

  try {
    const { data } = await aiAPI.chat({
      message: text,
      include_context: includeContext.value,
      history: history.value.slice(-10),
    });
    const reply = marked.parse(data.reply);
    messages.value.push({ role: "assistant", content: reply, time: now() });
    history.value.push({ role: "assistant", content: reply });
  } catch (err) {
    const errorMsg = err.response?.data?.error || "AI请求失败，请检查 API Key 配置";
    messages.value.push({ role: "assistant", content: `❌ ${errorMsg}`, time: now() });
  } finally {
    typing.value = false;
    await nextTick();
    scrollBottom();
  }
}

function clearChat() {
  messages.value = [];
  history.value = [];
}

function now() {
  const d = new Date();
  return `${d.getHours().toString().padStart(2, "0")}:${d.getMinutes().toString().padStart(2, "0")}`;
}

function scrollBottom() {
  if (msgContainer.value) {
    msgContainer.value.scrollTop = msgContainer.value.scrollHeight;
  }
}
</script>

<style scoped>
.ai-assistant { max-width: 900px; margin: 0 auto; }
.chat-card {
  height: calc(100vh - 140px);
  display: flex; flex-direction: column;
  border-radius: 20px !important;
  overflow: hidden;
}
.chat-card :deep(.el-card__header) { border-bottom: 1px solid var(--border); padding: 16px 24px; }
.chat-card :deep(.el-card__body) { flex: 1; display: flex; flex-direction: column; overflow: hidden; padding: 0; }

.chat-header { display: flex; align-items: center; justify-content: space-between; }
.chat-title { display: flex; align-items: center; gap: 10px; font-size: 16px; font-weight: 700; }
.chat-title :deep(.el-tag) { background: linear-gradient(135deg, #6c5ce7, #a29bfe); color: #fff; border: none; font-weight: 600; }
.chat-actions { display: flex; align-items: center; gap: 12px; }

.quick-actions {
  display: flex; gap: 8px; flex-wrap: wrap;
  padding: 16px 24px;
  border-bottom: 1px solid var(--border);
  background: #fafbff;
}
.quick-actions :deep(.el-button) { border-radius: 20px !important; font-size: 12px; }

.chat-messages { flex: 1; overflow-y: auto; padding: 20px 24px; }

.welcome { text-align: center; padding: 40px 20px; }
.welcome-icon { margin-bottom: 16px; }
.welcome h3 { font-size: 22px; font-weight: 800; color: #1a1a2e; margin-bottom: 8px; }
.welcome p { color: #999; font-size: 14px; margin-bottom: 28px; }
.welcome-hints { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; max-width: 480px; margin: 0 auto; }
.hint-item {
  padding: 14px 16px; border: 1px solid #eef0f7; border-radius: 12px;
  cursor: pointer; font-size: 13px; color: #555;
  display: flex; align-items: center; gap: 8px;
  transition: all 0.2s; background: #fff;
}
.hint-item:hover { border-color: #6c5ce7; color: #6c5ce7; background: #f8f7ff; box-shadow: 0 4px 12px rgba(108,92,231,0.1); }

.msg-item { display: flex; gap: 10px; margin-bottom: 22px; }
.msg-item.user { flex-direction: row-reverse; }
.msg-item.user .msg-content { align-items: flex-end; }
.msg-item.user .msg-text {
  background: linear-gradient(135deg, #6c5ce7, #a29bfe);
  color: #fff;
  border-radius: 16px 16px 4px 16px;
}
.msg-item.user .msg-time { text-align: right; }
.msg-item.assistant .msg-text {
  background: #f5f6fa;
  color: #2d3436;
  border-radius: 16px 16px 16px 4px;
}
.msg-content { display: flex; flex-direction: column; max-width: 75%; }
.msg-text {
  padding: 12px 18px; font-size: 14px; line-height: 1.7;
  word-break: break-word;
}
.msg-text :deep(h1), .msg-text :deep(h2), .msg-text :deep(h3) { margin: 8px 0; color: inherit; }
.msg-text :deep(p) { margin: 6px 0; }
.msg-text :deep(ul), .msg-text :deep(ol) { padding-left: 20px; }
.msg-text :deep(code) { background: rgba(0,0,0,0.06); padding: 2px 6px; border-radius: 4px; font-size: 13px; }
.msg-text :deep(pre) { background: #1a1a2e; color: #55efc4; padding: 12px 16px; border-radius: 10px; overflow-x: auto; margin: 8px 0; }
.msg-text :deep(blockquote) { border-left: 3px solid #6c5ce7; padding-left: 12px; color: #636e72; margin: 8px 0; }
.msg-time { font-size: 11px; color: #bbb; margin-top: 4px; padding: 0 4px; }

.typing-dots { display: flex; gap: 5px; padding: 14px 18px; background: #f5f6fa; border-radius: 16px 16px 16px 4px; }
.typing-dots span {
  width: 8px; height: 8px; border-radius: 50%;
  background: #b2bec3;
  animation: bounce 1.4s infinite both;
}
.typing-dots span:nth-child(2) { animation-delay: 0.2s; }
.typing-dots span:nth-child(3) { animation-delay: 0.4s; }
@keyframes bounce { 0%,80%,100%{transform:scale(0.6)} 40%{transform:scale(1)} }

.chat-input-area {
  padding: 16px 24px;
  border-top: 1px solid var(--border);
  background: #fff;
}
.chat-input-area :deep(.el-textarea__inner) {
  border-radius: 12px !important;
  border-color: #eef0f7;
  font-size: 14px;
  resize: none;
}
.chat-input-area :deep(.el-textarea__inner:focus) {
  border-color: #6c5ce7;
  box-shadow: 0 0 0 3px rgba(108,92,231,0.08);
}
</style>
