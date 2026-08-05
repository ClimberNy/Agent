import service from './client'

export const login = (nickname, password) => service.post('/login', { nickname, password })
export const register = (nickname, password) => service.post('/register', { nickname, password })

// Admin
export const adminLogin = (data) => service.post('/admin/login', data)
export const getAdminUsers = (params) => service.get('/admin/users', { params })
export const getAdminUserChatHistory = (user_id) => service.post('/admin/user/chat', { user_id })
export const deleteAdminUser = (userId) => service.delete(`/admin/user/${userId}`)
