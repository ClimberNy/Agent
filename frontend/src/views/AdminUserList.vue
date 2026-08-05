<template>
  <div class="admin-user-list">
    <el-page-header content="用户管理" />
    <el-card shadow="never" class="search-card">
      <el-input v-model="searchNickname" placeholder="按昵称搜索" style="width:300px" @keyup.enter="fetchUserList">
        <template #append><el-button type="primary" @click="fetchUserList">搜索</el-button></template>
      </el-input>
    </el-card>
    <el-card shadow="never" class="list-card">
      <el-table v-loading="loading" :data="userList" border stripe style="width:100%">
        <el-table-column prop="user_id" label="用户ID" width="180" />
        <el-table-column prop="nickname" label="用户昵称" min-width="120" />
        <el-table-column prop="create_time" label="创建时间" width="200">
          <template #default="scope">{{ scope.row.create_time ? new Date(scope.row.create_time).toLocaleString() : '-' }}</template>
        </el-table-column>
        <el-table-column label="聊天记录数" width="100">
          <template #default="scope">{{ scope.row.chat_count ?? 0 }}</template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="scope">
            <el-button type="primary" size="small" @click="goToUserDetail(scope.row.user_id)">查看详情</el-button>
            <el-button type="danger" size="small" @click="confirmDeleteUser(scope.row.user_id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getAdminUsers, deleteAdminUser } from '@/api/auth'

const router = useRouter()
const loading = ref(false)
const userList = ref([])
const searchNickname = ref('')

const fetchUserList = async () => {
  loading.value = true
  try {
    const params = searchNickname.value.trim() ? { nickname: searchNickname.value.trim() } : {}
    const res = await getAdminUsers(params)
    userList.value = res.data || []
  } catch (e) {
    ElMessage.error('加载失败：' + (e?.response?.data?.detail || e?.message || ''))
  } finally {
    loading.value = false
  }
}

const goToUserDetail = (userId) => router.push(`/admin/users/${userId}`)

const confirmDeleteUser = async (userId) => {
  try {
    await ElMessageBox.confirm('确定删除该用户及所有相关数据？此操作不可恢复。')
    await deleteAdminUser(userId)
    ElMessage.success('删除成功')
    await fetchUserList()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('删除失败：' + (e?.response?.data?.detail || e?.message || ''))
  }
}

onMounted(() => fetchUserList())
</script>

<style scoped>
.admin-user-list { padding: 20px; }
.search-card { margin-bottom: 20px; }
.list-card { min-height: 400px; }
</style>
