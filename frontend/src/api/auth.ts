import http from './http'
import type { ApiResponse } from './health'

export interface UserInfo {
  id: number
  username: string
  email: string
  nickname: string
  avatar_url?: string | null
  gender: 'male' | 'female' | 'unknown'
  age?: number | null
  city?: string | null
  bio?: string | null
  role: 'user' | 'admin'
  status: 'active' | 'banned'
  credit_score: number
  created_at: string
}

export interface AuthTokenData {
  access_token: string
  token_type: string
  user: UserInfo
}

export function loginApi(data: { username: string; password: string }): Promise<ApiResponse<AuthTokenData>> {
  return http.post('/auth/login', data)
}

export function registerApi(data: {
  username: string
  email: string
  password: string
  nickname: string
  city?: string
}): Promise<ApiResponse<AuthTokenData>> {
  return http.post('/auth/register', data)
}

export function fetchMeApi(): Promise<ApiResponse<UserInfo>> {
  return http.get('/users/me')
}

export function updateMeApi(data: Partial<UserInfo>): Promise<ApiResponse<UserInfo>> {
  return http.put('/users/me', data)
}

export function adminListUsersApi(params?: { keyword?: string; role?: string }): Promise<ApiResponse<UserInfo[]>> {
  return http.get('/admin/users', { params })
}

export function adminUpdateUserApi(
  userId: number,
  data: { role?: 'user' | 'admin'; status?: 'active' | 'banned' }
): Promise<ApiResponse<UserInfo>> {
  return http.put(`/admin/users/${userId}`, data)
}
