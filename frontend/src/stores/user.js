import { defineStore } from 'pinia'
import { login as loginApi } from '../api/auth'
import { getChatHistory } from '../api/chat'

const STORAGE_KEYS = ['access_token', 'nickname', 'user_id']

export const useUserStore = defineStore('user', {
  state: () => ({
    token: sessionStorage.getItem('access_token') || '',
    nickname: sessionStorage.getItem('nickname') || '',
    userId: sessionStorage.getItem('user_id') || '',
    chatHistory: [],
  }),
  getters: {
    isLoggedIn: (state) => !!state.token,
  },
  actions: {
    async login(nickname, password) {
      const res = await loginApi(nickname, password)
      this.token = res.access_token
      this.nickname = res.nickname
      this.userId = res.user_id
      sessionStorage.setItem('access_token', res.access_token)
      sessionStorage.setItem('nickname', res.nickname)
      sessionStorage.setItem('user_id', res.user_id)
      await this.fetchHistory()
      return true
    },
    logout() {
      this.token = ''
      this.nickname = ''
      this.userId = ''
      this.chatHistory = []
      // Only clear user keys, not admin keys
      STORAGE_KEYS.forEach(k => sessionStorage.removeItem(k))
    },
    async fetchHistory() {
      try {
        const res = await getChatHistory()
        this.chatHistory = Array.isArray(res.data) ? [...res.data] : []
      } catch (e) {
        console.error('拉取聊天历史失败：', e)
        this.chatHistory = []
      }
    },
  },
})
