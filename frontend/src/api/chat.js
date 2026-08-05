import service from './client'

export const sendChat = (user_input) => service.post('/chat', { user_input })
export const getChatHistory = () => service.get('/chat/history')
export const endChat = () => service.post('/chat/end')
