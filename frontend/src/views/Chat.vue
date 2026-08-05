<template>
  <div class="chat-container">
    <div class="chat-content" ref="contentRef">
      <EmptyState
        v-if="chatHistory.length === 0 && !loading"
        description="暂无聊天记录，开始你的心理咨询吧～"
      />
      <div v-for="(record, idx) in chatHistory" :key="idx" class="chat-group">
        <div class="chat-time">{{ formatTime(record.create_time) }}</div>
        <ChatBubble role="user" :content="record.user_input" :user-name="userStore.nickname" />
        <ChatBubble v-if="record.bot_response" role="ai" :content="record.bot_response" />
      </div>
      <LoadingState v-if="loading" :rows="3" />
    </div>

    <div class="chat-input">
      <el-input
        v-model="userInput"
        type="textarea"
        :rows="4"
        placeholder="请输入你的咨询问题...（Enter 发送，Shift+Enter 换行）"
        @keydown.enter.exact.prevent="handleSend"
        :disabled="loading"
      />
      <div class="btn-group">
        <el-button type="danger" class="end-btn" @click="handleEndChat" :loading="loading">来访结束</el-button>
        <el-button type="primary" class="send-btn" @click="handleSend" :loading="loading">发送</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '../stores/user'
import { useRouter } from 'vue-router'
import { sendChat, endChat } from '../api/chat'
import ChatBubble from '../components/chat/ChatBubble.vue'
import EmptyState from '../components/common/EmptyState.vue'
import LoadingState from '../components/common/LoadingState.vue'
import { useFormatTime } from '../composables/useFormatTime'

const { formatTime } = useFormatTime()
const userStore = useUserStore()
const router = useRouter()
const userInput = ref('')
const loading = ref(false)
const contentRef = ref(null)

const chatHistory = computed(() => Array.isArray(userStore.chatHistory) ? userStore.chatHistory : [])

onMounted(async () => {
  try {
    await userStore.fetchHistory()
  } catch (e) {
    ElMessage.error('加载历史记录失败')
  } finally {
    await nextTick()
    scrollToBottom()
  }
})

const scrollToBottom = () => {
  if (contentRef.value) {
    contentRef.value.scrollTop = contentRef.value.scrollHeight
  }
}

const handleSend = async () => {
  const input = userInput.value.trim()
  if (!input) { ElMessage.warning('请输入咨询内容'); return }
  try {
    loading.value = true
    await sendChat(input)
    await userStore.fetchHistory()
    userInput.value = ''
    await nextTick()
    scrollToBottom()
  } catch (e) {
    ElMessage.error(`发送失败：${e?.response?.data?.detail || e?.message || '未知错误'}`)
  } finally {
    loading.value = false
  }
}

const handleEndChat = async () => {
  try {
    await ElMessageBox.confirm('确定要结束本次来访并退出登录吗？', '来访结束', {
      confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning',
    })
    loading.value = true
    await endChat()
    userStore.logout()
    ElMessage.success('本次来访已结束，您已安全退出登录')
    router.push('/login')
  } catch (e) {
    if (e !== 'cancel') { ElMessage.error('操作失败，请重试') }
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.chat-container { display: flex; flex-direction: column; height: 100%; padding: 10px; gap: 15px; box-sizing: border-box; background: #e8f4f8; }
.chat-content { flex: 1; overflow-y: auto; padding: 20px 15px; border-radius: 8px; min-height: 0; }
.chat-group { margin-bottom: 40px; }
.chat-time { text-align: center; font-size: 12px; color: #888; margin-bottom: 10px; }
.chat-input { display: flex; gap: 10px; padding: 10px; background: #fff; border-radius: 8px; }
.chat-input textarea { flex: 1; resize: none; border-radius: 8px; border: 1px solid #e5e5e5; padding: 10px; }
.btn-group { display: flex; flex-direction: column; gap: 10px; }
.send-btn { width: 100px; background: #007aff; border: none; }
.send-btn:hover { background: #0066cc; }
.end-btn { width: 100px; background: #ff3b30; border: none; }
.end-btn:hover { background: #e63946; }
</style>
