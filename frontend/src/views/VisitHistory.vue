<template>
  <div class="history-container">
    <div class="history-header">
      <h2>我的来访记录</h2>
      <el-button type="primary" @click="router.push('/chat')" class="back-btn">
        <el-icon><ArrowLeft /></el-icon> 返回咨询准备页
      </el-button>
    </div>

    <div v-if="!loading && visitList.length === 0" class="empty-history">
      <el-empty image-size="120" description="暂无来访记录，快去开始第一次心理咨询吧～">
        <el-button type="primary" @click="router.push('/chat')">立即咨询</el-button>
      </el-empty>
    </div>

    <div v-loading="loading" v-else class="visit-list">
      <el-collapse accordion>
        <el-collapse-item v-for="(visit, index) in visitList" :key="index" class="visit-item">
          <template #title>{{ formatDate(visit[0]?.create_time) }}</template>
          <template #header>
            <div class="collapse-header">
              <span class="visit-num">第 {{ index + 1 }} 次来访</span>
              <span class="visit-date">{{ formatDate(visit[0]?.create_time) }}</span>
              <span class="msg-count">{{ visit.length }} 条消息</span>
            </div>
          </template>
          <div class="chat-record-list">
            <div v-for="(record, idx) in visit" :key="idx" class="chat-record-item">
              <div class="record-time"><el-icon><Clock /></el-icon> {{ formatTime(record.create_time) }}</div>
              <div class="chat-bubble user-bubble">
                <div class="avatar user-avatar"><el-icon><User /></el-icon></div>
                <div class="bubble-content">
                  <div class="role-name">我</div>
                  <div class="msg-content">{{ record.user_input }}</div>
                </div>
              </div>
              <div class="chat-bubble ai-bubble" v-if="record.bot_response">
                <div class="avatar ai-avatar"><el-icon><Robot /></el-icon></div>
                <div class="bubble-content">
                  <div class="role-name">心理助手</div>
                  <div class="msg-content">{{ record.bot_response }}</div>
                </div>
              </div>
            </div>
          </div>
        </el-collapse-item>
      </el-collapse>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'
import { useRouter } from 'vue-router'
import { ArrowLeft, Clock, User } from '@element-plus/icons-vue'
import { useFormatTime } from '../composables/useFormatTime'

const { formatTime, formatDate } = useFormatTime()
const userStore = useUserStore()
const router = useRouter()
const visitList = ref([])
const loading = ref(false)

const groupVisitHistory = (history) => {
  if (!Array.isArray(history) || history.length === 0) return []
  const groupMap = {}
  history.forEach(record => {
    const date = formatDate(record.create_time)
    if (!groupMap[date]) groupMap[date] = []
    groupMap[date].push(record)
  })
  return Object.values(groupMap).reverse()
}

onMounted(async () => {
  loading.value = true
  try {
    await userStore.fetchHistory()
    visitList.value = groupVisitHistory(userStore.chatHistory)
  } catch (e) {
    ElMessage.error('加载来访记录失败，请重试')
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.history-container { min-height: 100vh; padding: 30px 50px; background: linear-gradient(120deg, #e8f4f8 0%, #f0f8fb 100%); box-sizing: border-box; }
.history-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 40px; padding-bottom: 15px; border-bottom: 1px solid rgba(25,137,250,0.1); }
.history-header h2 { color: #1989fa; font-size: 28px; margin: 0; }
.back-btn { display: flex; align-items: center; gap: 8px; padding: 10px 20px; border-radius: 8px; }
.empty-history { display: flex; justify-content: center; align-items: center; height: 60vh; }
.visit-item { margin-bottom: 20px; border-radius: 12px; overflow: hidden; background: #fff; box-shadow: 0 4px 16px rgba(0,0,0,0.05); }
.collapse-header { display: flex; align-items: center; justify-content: space-between; width: 100%; padding: 0 28px; }
.visit-num { font-weight: 600; color: #2c3e50; font-size: 17px; }
.visit-date { color: #64748b; font-size: 14px; }
.msg-count { background: #e8f4f8; color: #1989fa; padding: 4px 12px; border-radius: 12px; font-size: 12px; }
.chat-record-list { padding: 25px; background: #f8fafc; }
.chat-record-item { margin-bottom: 30px; padding-bottom: 20px; border-bottom: 1px dashed #e2e8f0; }
.chat-record-item:last-child { margin-bottom: 0; padding-bottom: 0; border-bottom: none; }
.record-time { font-size: 13px; color: #94a3b8; margin-bottom: 15px; display: flex; align-items: center; gap: 6px; padding: 4px 10px; background: #f1f5f9; border-radius: 6px; width: fit-content; }
.chat-bubble { display: flex; gap: 12px; margin-bottom: 18px; align-items: flex-start; }
.avatar { width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.user-avatar { background: #e8f4f8; color: #1989fa; }
.ai-avatar { background: #fdf2f8; color: #8b5cf6; }
.bubble-content { flex: 1; }
.role-name { font-size: 14px; font-weight: 600; margin-bottom: 6px; }
.user-bubble .role-name { color: #1989fa; }
.ai-bubble .role-name { color: #8b5cf6; }
.msg-content { padding: 12px 16px; border-radius: 10px; line-height: 1.7; font-size: 15px; white-space: pre-wrap; word-break: break-word; }
.user-bubble .msg-content { background: #e8f4f8; color: #0f766e; border-top-left-radius: 0; }
.ai-bubble .msg-content { background: #fff; color: #334155; border: 1px solid #f0f0f0; border-top-right-radius: 0; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
@media (max-width: 768px) { .history-container { padding: 20px; } .history-header { flex-direction: column; align-items: flex-start; gap: 15px; } .collapse-header { flex-direction: column; align-items: flex-start; gap: 8px; } .chat-record-list { padding: 15px; } }
</style>
