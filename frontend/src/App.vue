<template>
  <div id="app">
    <!-- 顶部导航栏 -->
    <el-header height="60px" class="header">
      <el-menu
        default-active="1"
        mode="horizontal"
        background-color="#1989fa"
        text-color="#fff"
        active-text-color="#ffd04b"
      >
        <el-menu-item index="1">
          <router-link to="/chat">心理咨询</router-link>
        </el-menu-item>
        <el-menu-item index="2" disabled>
          <router-link to="/survey">问卷调查</router-link>
        </el-menu-item>
        <!-- 登录/退出 -->
        <el-menu-item index="3" style="margin-left: auto">
          <template #title>
            <span v-if="userStore.nickname">欢迎：{{ userStore.nickname }}</span>
            <router-link to="/login" v-else>登录</router-link>
          </template>
        </el-menu-item>
        <el-menu-item index="4" v-if="userStore.nickname">
          <el-button type="text" text-color="#fff" @click="handleLogout">退出</el-button>
        </el-menu-item>
      </el-menu>
    </el-header>
    <!-- 页面内容 -->
    <el-main class="main">
      <router-view />
    </el-main>
  </div>
</template>

<script setup>
import { useUserStore } from './stores/user'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const userStore = useUserStore()
const router = useRouter()
// 退出登录
const handleLogout = () => {
  userStore.logout()
  ElMessage.success('退出成功')
  router.push('/login')
}
</script>

<style scoped>
.header {
  padding: 0;
}

.main {
  padding: 0;
  height: calc(100vh - 60px);
}

.el-menu {
  height: 100%;
}

.el-menu-item a {
  color: inherit;
  text-decoration: none;
}
</style>