import { defineStore } from 'pinia'
import { adminLogin as adminLoginApi } from '@/api/auth'

const STORAGE_KEYS = ['admin_token', 'admin_username', 'admin_id']

export const useAdminStore = defineStore('admin', {
  state: () => ({
    token: sessionStorage.getItem('admin_token') || '',
    username: sessionStorage.getItem('admin_username') || '',
    adminId: sessionStorage.getItem('admin_id') || '',
  }),
  getters: {
    isLoggedIn: (state) => !!state.token,
  },
  actions: {
    async login(username, password) {
      const res = await adminLoginApi({ username, password })
      this.token = res.access_token
      this.username = res.username
      this.adminId = res.admin_id
      sessionStorage.setItem('admin_token', this.token)
      sessionStorage.setItem('admin_username', this.username)
      sessionStorage.setItem('admin_id', this.adminId)
      return true
    },
    logout() {
      this.token = ''
      this.username = ''
      this.adminId = ''
      STORAGE_KEYS.forEach(k => sessionStorage.removeItem(k))
    },
  },
})
