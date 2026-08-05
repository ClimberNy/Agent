<template>
  <div class="login-container">
    <el-card class="login-card" shadow="hover">
      <h2 class="title">心理咨询系统</h2>
      <!-- 登录表单 -->
      <el-form
        ref="loginFormRef"
        :model="loginForm"
        :rules="loginRules"
        label-width="80px"
        class="login-form"
      >
        <el-form-item label="昵称" prop="nickname">
          <el-input
            v-model="loginForm.nickname"
            placeholder="请输入昵称"
            prefix-icon="User"
            clearable
          />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input
            v-model="loginForm.password"
            type="password"
            placeholder="请输入密码"
            prefix-icon="Lock"
            show-password
          />
        </el-form-item>
        <el-form-item>
          <el-button
            type="primary"
            class="login-btn"
            @click="handleLogin"
            :loading="loginLoading"
          >
            登录
          </el-button>
          <el-button
            type="text"
            class="register-btn"
            @click="showRegisterDialog = true"
          >
            没有账号？立即注册
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 注册弹窗 -->
    <el-dialog
      v-model="showRegisterDialog"
      title="用户注册"
      width="400px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="registerFormRef"
        :model="registerForm"
        :rules="registerRules"
        label-width="80px"
      >
        <el-form-item label="昵称" prop="nickname">
          <el-input
            v-model="registerForm.nickname"
            placeholder="请设置昵称（唯一）"
            prefix-icon="User"
            clearable
          />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input
            v-model="registerForm.password"
            type="password"
            placeholder="请设置密码（不少于6位）"
            prefix-icon="Lock"
            show-password
          />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input
            v-model="registerForm.confirmPassword"
            type="password"
            placeholder="请再次输入密码"
            prefix-icon="Lock"
            show-password
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showRegisterDialog = false">取消</el-button>
        <el-button
          type="primary"
          @click="handleRegister"
          :loading="registerLoading"
        >
          注册
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'
import { useRouter } from 'vue-router' // 新增
import { login, register } from '../api/auth'

const userStore = useUserStore()
const router = useRouter()

// 页面挂载时：如果已登录，直接跳聊天页
onMounted(() => {
  if (userStore.token) {
    router.push('/chat')
    ElMessage.info('你已登录，无需重复登录')
  }
})

// 登录相关状态
const loginLoading = ref(false)
const loginFormRef = ref(null)
const loginForm = reactive({
  nickname: '',
  password: ''
})
const loginRules = reactive({
  nickname: [{ required: true, message: '请输入昵称', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
})

// 注册相关状态
const showRegisterDialog = ref(false) // 注册弹窗显示/隐藏
const registerLoading = ref(false)
const registerFormRef = ref(null)
const registerForm = reactive({
  nickname: '',
  password: '',
  confirmPassword: ''
})
// 注册表单校验规则（含密码一致性校验）
const registerRules = reactive({
  nickname: [{ required: true, message: '请输入昵称', trigger: 'blur' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不少于6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== registerForm.password) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
})

// 登录逻辑（原有）
const handleLogin = async () => {
  try {
    await loginFormRef.value.validate()
    loginLoading.value = true
    const success = await userStore.login(loginForm.nickname, loginForm.password)
    if (success) {
      ElMessage.success('登录成功')
      await router.push('/chat')
    } else {
      ElMessage.error('昵称或密码错误')
    }
  } catch (e) {
    ElMessage.error('登录失败，请重试')
  } finally {
    loginLoading.value = false
  }
}

// 新增：注册逻辑
const handleRegister = async () => {
  try {
    // 先校验表单
    await registerFormRef.value.validate()
    registerLoading.value = true
    // 调用注册接口
    const res = await register(registerForm.nickname, registerForm.password)
    if (res.code === 200) {
      ElMessage.success('注册成功！请登录')
      showRegisterDialog.value = false // 关闭注册弹窗
      // 自动填充昵称到登录表单（优化体验）
      loginForm.nickname = registerForm.nickname
      // 清空注册表单
      registerForm.nickname = ''
      registerForm.password = ''
      registerForm.confirmPassword = ''
    } else {
      ElMessage.error(res.message || '注册失败')
    }
  } catch (e) {
    if (e.response?.data?.detail === '昵称已存在') {
      ElMessage.error('该昵称已被注册，请更换')
    } else {
      ElMessage.error('注册失败，请重试')
    }
  } finally {
    registerLoading.value = false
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
  width: 70%;
  margin-right: 5%;
}

.register-btn {
  width: 25%;
  color: #1989fa;
}
</style>