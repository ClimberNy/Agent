<template>
  <div class="login-container">
    <el-card class="login-card" shadow="hover">
      <h2 class="title">管理员登录</h2>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px" class="login-form">
        <el-form-item label="管理员用户名" prop="username">
          <el-input
            v-model="form.username"
            placeholder="请输入管理员用户名"
            prefix-icon="User"
            clearable
          />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码"
            prefix-icon="Lock"
            show-password
            @keyup.enter="handleLogin"
          />
        </el-form-item>
        <el-form-item>
          <el-button
            type="primary"
            class="login-btn"
            @click="handleLogin"
            :loading="loading"
          >
            管理员登录
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
// 关键：导入管理员Store，不是普通用户Store
import { useAdminStore } from '@/stores/admin'

const router = useRouter()
const adminStore = useAdminStore()
const loading = ref(false)
const formRef = ref(null)

// 表单字段是username（管理员），不是nickname（普通用户）
const form = reactive({
  username: '',
  password: ''
})

const rules = {
  username: [{ required: true, message: '请输入管理员用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const handleLogin = async () => {
  await formRef.value.validate()
  loading.value = true
  try {
    // 关键：调用管理员Store的login方法，传username/password
    await adminStore.login(form.username, form.password)
    // 登录成功跳管理员页面
    router.push('/admin/users')
  } catch (e) {
    console.error('管理员登录失败：', e)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
  background-color: #f5f7fa;
}

.login-card {
  width: 420px;
  padding: 30px;
}

.title {
  text-align: center;
  color: #1989fa;
  margin-bottom: 20px;
  font-size: 20px;
}

.login-form {
  margin-top: 10px;
}

.login-btn {
  width: 100%;
}
</style>