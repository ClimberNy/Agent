<template>
  <div class="admin-container">
    <el-page-header @back="goBack" content="用户详情" />
    <el-card class="visit-card" style="margin-top: 20px">
      <template #header>
        <div class="card-header">
          <span>来访记录</span>
          <span class="record-count">共 {{ realVisitCount }} 次来访</span>
        </div>
      </template>
      <div v-loading="loading" class="visit-record-group">
        <div v-if="!loading && groupedVisitRecords.length === 0" class="empty-record">暂无来访记录</div>
        <div v-for="(group, index) in groupedVisitRecords" :key="index" class="date-group">
          <div class="date-title" @click="toggle(index)">
            {{ group.date }}
            <span class="date-count">({{ group.records.length }} 条对话)</span>
            <span style="margin-left:10px;font-size:12px;color:#666">{{ expanded[index] ? '[收起]' : '[展开]' }}</span>
          </div>
          <el-table v-if="expanded[index]" :data="group.records" border style="width:100%;margin-top:10px" size="small">
            <el-table-column label="时间" width="160">
              <template #default="{ row }">{{ formatTime(row.create_time, 'HH:mm:ss') }}</template>
            </el-table-column>
            <el-table-column label="对话内容" min-width="400">
              <template #default="{ row }">
                <div style="line-height:1.6">
                  <div><span style="color:#409eff;font-weight:500">来访者：</span>{{ row.user_input || '无内容' }}</div>
                  <div style="margin-top:4px"><span style="color:#67c23a;font-weight:500">回答：</span>{{ row.bot_response || '无内容' }}</div>
                </div>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getAdminUserChatHistory } from '@/api/auth'
import { useFormatTime } from '../composables/useFormatTime'

const { formatTime, formatDate } = useFormatTime()
const router = useRouter()
const route = useRoute()
const loading = ref(false)
const userId = computed(() => route.params.id)
const visitRecords = ref([])
const expanded = ref([])

const toggle = (index) => { expanded.value[index] = !expanded.value[index] }

const groupedVisitRecords = computed(() => {
  if (!visitRecords.value.length) return []
  const groupMap = {}
  visitRecords.value.forEach(record => {
    const date = formatDate(record.create_time)
    if (!groupMap[date]) groupMap[date] = []
    groupMap[date].push(record)
  })
  return Object.keys(groupMap)
    .sort((a, b) => new Date(b) - new Date(a))
    .map(date => ({ date, records: groupMap[date].sort((a, b) => new Date(b.create_time) - new Date(a.create_time)) }))
})

const realVisitCount = computed(() => groupedVisitRecords.value.length)

const goBack = () => router.back()

const fetchData = async () => {
  if (!userId.value) return
  loading.value = true
  try {
    const res = await getAdminUserChatHistory(userId.value)
    if (res.code === 200) {
      visitRecords.value = (res.chat_history || [])
      expanded.value = Array(visitRecords.value.length).fill(false)
    }
  } catch (e) {
    ElMessage.error('获取数据失败：' + (e?.response?.data?.detail || e?.message || ''))
  } finally {
    loading.value = false
  }
}

onMounted(() => fetchData())
</script>

<style scoped>
.admin-container { padding: 20px; background: #f5f7fa; min-height: 100vh; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.record-count { font-size: 14px; color: #666; }
.date-group { margin-bottom: 20px; }
.date-title { font-size: 16px; font-weight: 500; color: #333; padding: 8px 0; border-bottom: 1px solid #e6e6e6; cursor: pointer; }
.date-count { font-size: 14px; font-weight: normal; color: #999; margin-left: 8px; }
.empty-record { text-align: center; padding: 40px 0; color: #999; }
</style>
