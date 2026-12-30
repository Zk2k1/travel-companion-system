import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { fetchMeApi, loginApi, registerApi, type UserInfo } from '@/api/auth'

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string>(localStorage.getItem('access_token') || '')
  const user = ref<UserInfo | null>(null)

  const isLoggedIn = computed(() => Boolean(token.value))
  const isAdmin = computed(() => user.value?.role === 'admin')

  function setSession(accessToken: string, userInfo: UserInfo) {
    token.value = accessToken
    user.value = userInfo
    localStorage.setItem('access_token', accessToken)
  }

  async function login(username: string, password: string) {
    const res = await loginApi({ username, password })
    setSession(res.data.access_token, res.data.user)
  }

  async function register(payload: {
    username: string
    email: string
    password: string
    nickname: string
    city?: string
  }) {
    const res = await registerApi(payload)
    setSession(res.data.access_token, res.data.user)
  }

  async function fetchMe() {
    if (!token.value) return
    const res = await fetchMeApi()
    user.value = res.data
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('access_token')
  }

  return {
    token,
    user,
    isLoggedIn,
    isAdmin,
    login,
    register,
    fetchMe,
    logout
  }
})
