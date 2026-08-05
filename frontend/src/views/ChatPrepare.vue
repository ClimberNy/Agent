<template>
  <div class="chat-prepare-container">
    <el-card class="prepare-card" shadow="hover">
      <h2 class="prepare-title">心理咨询准备</h2>
      <div class="prepare-content">
        <p>欢迎来到心理咨询服务中心！</p>
        <p>在开始咨询前，请您确认已准备好分享自身的情绪、问题或困惑。</p>
        <p>我们的智能心理助手将为您提供专业、保密的心理支持与解答。</p>
      </div>
      <!-- 新增按钮组 -->
      <div class="btn-group">
        <el-button
          type="primary"
          class="start-btn"
          @click="handleStartChat"
          size="large"
        >
          开始心理咨询
        </el-button>
        <el-button
          type="default"
          class="history-btn"
          @click="handleGoHistory"
          size="large"
        >
          查看来访记录
        </el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const router = useRouter()

// 点击「开始」跳转到实际聊天页面
const handleStartChat = () => {
  ElMessage.success('即将进入心理咨询室，祝您咨询愉快～')
  router.push('/chat/main')
}

// 新增：跳转到来访记录页面
const handleGoHistory = () => {
  router.push('/chat/history')
}
</script>

<style scoped>
.chat-prepare-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
  background-color: #e8f4f8;
}

.prepare-card {
  width: 600px;
  padding: 40px;
  text-align: center;
}

.prepare-title {
  color: #1989fa;
  margin-bottom: 30px;
  font-size: 24px;
}

.prepare-content {
  margin-bottom: 40px;
  font-size: 16px;
  line-height: 1.8;
  color: #333;
}

/* 调整按钮组样式 */
.btn-group {
  display: flex;
  gap: 20px;
  justify-content: center;
}

.start-btn {
  width: 200px;
  height: 50px;
  font-size: 18px;
  background-color: #007aff;
  border: none;
}

.start-btn:hover {
  background-color: #0066cc;
}

/* 新增历史按钮样式 */
.history-btn {
  width: 200px;
  height: 50px;
  font-size: 18px;
  background-color: #f5f5f5;
  color: #007aff;
  border: 1px solid #007aff;
}

.history-btn:hover {
  background-color: #e8f4f8;
}
</style>