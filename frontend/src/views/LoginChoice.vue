<template>
  <div class="login-choice-container">
    <div class="box">
      <h1>欢迎使用心理咨询系统</h1>
      <p>请选择您的登录身份</p>

      <div class="btn-group">
        <button @click="goUserLogin" class="btn user-btn">
          普通用户登录
        </button>

        <button @click="goAdminLogin" class="btn admin-btn">
          管理员登录
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
const router = useRouter()

// 去普通用户登录
const goUserLogin = () => {
  router.push('/login')
}

// 去管理员登录
const goAdminLogin = () => {
  router.push('/admin/login')
}
</script>

<style scoped>
.login-choice-container {
  width: 100vw;
  height: 100vh;
  background: #f5f7fa;
  display: flex;
  justify-content: center;
  align-items: center;
}

.box {
  background: white;
  padding: 60px 80px;
  border-radius: 20px;
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.1);
  text-align: center;
}

h1 {
  font-size: 24px;
  margin-bottom: 10px;
}

p {
  color: #666;
  margin-bottom: 40px;
}

.btn-group {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.btn {
  padding: 14px 40px;
  font-size: 16px;
  border: none;
  border-radius: 10px;
  cursor: pointer;
  transition: 0.3s;
}

.user-btn {
  background: #4e6af6;
  color: white;
}

.admin-btn {
  background: #36d399;
  color: white;
}

.btn:hover {
  opacity: 0.9;
  transform: translateY(-2px);
}
</style>