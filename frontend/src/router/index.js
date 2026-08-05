import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'
import { useAdminStore } from "@/stores/admin.js";

// 定义路由规则
const routes = [
  // 根页面：选择身份
  {
    path: '/',
    name: 'LoginChoice',
    component: () => import('../views/LoginChoice.vue')
  },

  // 普通用户登录页
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue')
  },

  // 心理咨询准备页（需要普通用户登录）
  {
    path: '/chat',
    name: 'ChatPrepare',
    component: () => import('../views/ChatPrepare.vue'),
    meta: { requiresAuth: true }
  },

  // 实际聊天页面（需要普通用户登录）
  {
    path: '/chat/main',
    name: 'Chat',
    component: () => import('../views/Chat.vue'),
    meta: { requiresAuth: true }
  },
  {
  path: '/chat/history', // 路由路径
  name: 'VisitHistory', // 路由唯一名称
  component: () => import('../views/VisitHistory.vue'), // 懒加载组件
  meta: {
    requiresAuth: true, // 是否需要普通用户登录（可选）
  }
},

  // 调研/问卷页面（需要普通用户登录）
  {
    path: '/survey',
    name: 'Survey',
    component: () => import('../views/Survey.vue'),
    meta: { requiresAuth: true }
  },

  // 管理员登录页
  {
    path: '/admin/login',
    name: 'AdminLogin',
    component: () => import('../views/AdminLogin.vue')
  },

  // 管理员用户列表页（需要管理员登录）
  {
    path: '/admin/users',
    name: 'AdminUserList',
    component: () => import('../views/AdminUserList.vue'),
    meta: { requiresAdmin: true }
  },

  // 管理员用户详情页（需要管理员登录）
  {
    path: '/admin/users/:id',
    name: 'AdminUserDetail',
    component: () => import('../views/AdminUserDetail.vue'),
    meta: { requiresAdmin: true }
  },

  // 404 兜底：匹配所有未定义路由，重定向到根页面
  {
    path: '/:pathMatch(.*)*',
    redirect: '/'
  }
]

// 创建路由实例
const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL), // 适配Vite环境的BASE_URL
  routes // 注入路由规则
})

// 路由守卫：权限校验
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  const adminStore = useAdminStore()

  // 普通用户登录状态判断（优先取store，兜底取localStorage）
  const isLoggedIn = !!userStore.token || !!localStorage.getItem('access_token')
  // 管理员登录状态判断
  const isAdminLoggedIn = !!adminStore.token

  // 1. 校验管理员权限路由
  if (to.meta.requiresAdmin) {
    if (!isAdminLoggedIn) {
      // 未登录管理员，跳转到管理员登录页
      next('/admin/login')
    } else if (to.path === '/admin/login') {
      // 已登录管理员，访问登录页则跳转到用户列表
      next('/admin/users')
    } else {
      // 已登录且访问管理员页面，正常放行
      next()
    }
  }
  // 2. 校验普通用户权限路由
  else if (to.meta.requiresAuth) {
    if (!isLoggedIn) {
      // 未登录普通用户，跳转到普通登录页
      next('/login')
    } else if (to.path === '/login') {
      // 已登录普通用户，访问登录页则跳转到聊天准备页
      next('/chat')
    } else {
      // 已登录且访问普通用户页面，正常放行
      next()
    }
  }
  // 3. 无需权限的页面（根页面、404等），直接放行
  else {
    next()
  }
})

// 导出路由实例，供main.js引入
export default router