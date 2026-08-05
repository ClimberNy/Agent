<template>
  <div class="survey-page">
    <div class="header">
      <h2>服务评价</h2>
      <p>您可对本次咨询进行评价，您的反馈对我们非常重要</p>
    </div>

    <div class="survey-list">
      <div
        v-for="(item, index) in surveyList"
        :key="index"
        class="survey-card"
      >
        <div class="question">
          <label>用户问题：</label>
          <span>{{ item.user_input }}</span>
        </div>

        <div class="answer">
          <label>AI 回复：</label>
          <span>{{ item.bot_response }}</span>
        </div>

        <div class="rate-group">
          <div class="star-rate">
            <span>满意度评分：</span>
            <el-rate v-model="item.score" :max="5" />
          </div>

          <div class="text-input">
            <el-input
              v-model="item.comment"
              type="textarea"
              rows="2"
              placeholder="请输入评价内容（选填）"
            />
          </div>
        </div>
      </div>

      <div v-if="surveyList.length === 0" class="empty">
        <el-empty description="暂无对话记录" />
      </div>
    </div>

    <div class="footer">
      <el-button type="primary" @click="submitSurvey">提交评价</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElEmpty } from 'element-plus'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()

// 正确可修改的列表（关键修复）
const surveyList = ref([])

onMounted(() => {
  userStore.fetchHistory().then(() => {
    // 初始化评价列表，每条可独立修改
    surveyList.value = userStore.chatHistory.map(item => ({
      ...item,
      score: undefined, // 不默认五星
      comment: ''
    }))
  })
})

// 提交评价
const submitSurvey = () => {
  console.log('评价数据：', surveyList.value)
  ElMessage.success('评价提交成功！')
}
</script>

<style scoped>
.survey-page {
  padding: 20px;
  background: #f5f7fa;
  min-height: 100vh;
}
.header {
  text-align: center;
  margin-bottom: 24px;
}
.header h2 {
  font-size: 20px;
  margin: 0;
  color: #333;
}
.header p {
  font-size: 13px;
  color: #666;
  margin-top: 6px;
}
.survey-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 30px;
}
.survey-card {
  background: #fff;
  border-radius: 12px;
  padding: 16px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
}
.question,
.answer {
  margin-bottom: 10px;
  line-height: 1.5;
}
.question label,
.answer label {
  font-weight: 500;
  color: #333;
  margin-right: 6px;
}
.question span,
.answer span {
  color: #444;
}
.rate-group {
  margin-top: 12px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.star-rate {
  display: flex;
  align-items: center;
  gap: 10px;
}
.footer {
  text-align: center;
}
.empty {
  padding: 60px 0;
  text-align: center;
}
</style>