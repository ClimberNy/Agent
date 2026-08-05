export interface ChatRecord {
  user_input: string
  bot_response: string
  create_time: string
}

export interface UserInfo {
  user_id: string
  nickname: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  nickname: string
  user_id: string
}

export interface AdminLoginResponse {
  access_token: string
  token_type: string
  username: string
  admin_id: string
}
