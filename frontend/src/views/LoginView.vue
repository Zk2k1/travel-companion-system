<template>
  <div class="login-page">
    <div class="login-shell">
      <aside class="login-brand-panel">
        <div class="brand-top">
          <div class="brand-mark">
            <el-icon :size="18"><Compass /></el-icon>
          </div>
          <span class="font-mono brand-tag">TRAVELCOMPANION</span>
        </div>

        <div class="brand-center">
          <h1 class="font-serif">寻找同频旅伴，<br />优雅协同出行。</h1>
          <p class="brand-lead">
            基于大语言模型、多维偏好画像与多约束组合优化的结伴旅行智能协同管理平台。
          </p>
        </div>

        <div class="brand-pillars">
          <div class="pillar">
            <span class="pillar-no font-mono">01</span>
            <span>自然语言旅行需求结构化解析</span>
          </div>
          <div class="pillar">
            <span class="pillar-no font-mono">02</span>
            <span>时间 · 预算 · 兴趣 · 习惯四维匹配</span>
          </div>
          <div class="pillar">
            <span class="pillar-no font-mono">03</span>
            <span>AI 行程规划、投票协商与 AA 结算</span>
          </div>
        </div>
      </aside>

      <div class="login-form-panel">
        <div class="form-head">
          <h2 class="font-serif">欢迎进入</h2>
          <p>登录现有账号或注册成为新旅伴</p>
        </div>

        <el-tabs v-model="activeTab" stretch>
          <el-tab-pane label="账号登录" name="login">
            <el-form :model="loginForm" label-position="top" @submit.prevent="handleLogin">
              <el-form-item label="用户名或邮箱">
                <el-input
                  v-model="loginForm.username"
                  size="large"
                  prefix-icon="User"
                  placeholder="请输入用户名或邮箱"
                />
              </el-form-item>
              <el-form-item label="密码">
                <el-input
                  v-model="loginForm.password"
                  size="large"
                  type="password"
                  prefix-icon="Lock"
                  show-password
                  placeholder="请输入密码"
                />
              </el-form-item>
              <el-button
                type="primary"
                class="full-btn"
                size="large"
                :loading="submitting"
                @click="handleLogin"
              >
                登录工作台
              </el-button>
            </el-form>

            <div class="demo-bar">
              <span class="font-mono demo-title">QUICK DEMO ACCOUNTS</span>
              <div class="demo-btns">
                <el-button size="small" plain @click="fillDemo('alice', '123456')">
                  普通用户 · alice
                </el-button>
                <el-button size="small" plain @click="fillDemo('admin', 'admin123')">
                  管理员 · admin
                </el-button>
              </div>
            </div>
          </el-tab-pane>

          <el-tab-pane label="新用户注册" name="register">
            <el-form :model="registerForm" label-position="top" @submit.prevent="handleRegister">
              <el-form-item label="用户名">
                <el-input v-model="registerForm.username" placeholder="3-64位字母或数字" />
              </el-form-item>
              <el-row :gutter="12">
                <el-col :span="12">
                  <el-form-item label="昵称">
                    <el-input v-model="registerForm.nickname" placeholder="展示给旅伴" />
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="常驻城市">
                    <el-input v-model="registerForm.city" placeholder="如：杭州" />
                  </el-form-item>
                </el-col>
              </el-row>
              <el-form-item label="邮箱">
                <el-input v-model="registerForm.email" placeholder="example@mail.com" />
              </el-form-item>
              <el-form-item label="密码">
                <el-input v-model="registerForm.password" type="password" show-password placeholder="至少6位密码" />
              </el-form-item>
              <el-button
                type="primary"
                class="full-btn"
                size="large"
                :loading="submitting"
                @click="handleRegister"
              >
                创建账号并进入
              </el-button>
            </el-form>
          </el-tab-pane>
        </el-tabs>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const activeTab = ref<'login' | 'register'>('login')
const submitting = ref(false)

const loginForm = reactive({ username: '', password: '' })
const registerForm = reactive({
  username: '',
  nickname: '',
  email: '',
  city: '',
  password: ''
})

function fillDemo(username: string, password: string) {
  loginForm.username = username
  loginForm.password = password
}

async function handleLogin() {
  if (!loginForm.username || !loginForm.password) {
    ElMessage.warning('请填写用户名和密码')
    return
  }
  submitting.value = true
  try {
    await auth.login(loginForm.username, loginForm.password)
    ElMessage.success('登录成功')
    const redirect = (route.query.redirect as string) || '/plans'
    router.push(redirect)
  } finally {
    submitting.value = false
  }
}

async function handleRegister() {
  if (!registerForm.username || !registerForm.email || !registerForm.password || !registerForm.nickname) {
    ElMessage.warning('请完整填写注册信息')
    return
  }
  submitting.value = true
  try {
    await auth.register(registerForm)
    ElMessage.success('注册成功，已自动登录')
    router.push('/profile')
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background-color: var(--color-background);
}

.login-shell {
  width: 100%;
  max-width: 940px;
  background: var(--color-surface);
  border-radius: 20px;
  border: 1px solid var(--color-border);
  box-shadow: var(--shadow-lg);
  display: grid;
  grid-template-columns: 1fr 1.05fr;
  overflow: hidden;
}

.login-brand-panel {
  background: #141413;
  color: #f6f5f2;
  padding: 44px 40px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.brand-top {
  display: flex;
  align-items: center;
  gap: 10px;
}

.brand-mark {
  width: 34px;
  height: 34px;
  border-radius: 8px;
  border: 1px solid rgba(255, 255, 255, 0.16);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #d6b682;
}

.brand-tag {
  font-size: 11px;
  letter-spacing: 0.14em;
  color: #a3a39e;
}

.brand-center {
  margin: 36px 0;
}

.brand-center h1 {
  margin: 0 0 14px;
  font-size: 30px;
  line-height: 1.3;
  font-weight: 600;
  color: #ffffff;
}

.brand-lead {
  margin: 0;
  font-size: 13.5px;
  line-height: 1.75;
  color: #a3a39e;
}

.brand-pillars {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding-top: 22px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.pillar {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 13px;
  color: #d4d4ce;
}

.pillar-no {
  font-size: 11px;
  color: #d6b682;
}

.login-form-panel {
  padding: 44px 46px;
}

.form-head {
  margin-bottom: 24px;
}

.form-head h2 {
  margin: 0 0 6px;
  font-size: 24px;
  color: var(--color-heading);
}

.form-head p {
  margin: 0;
  font-size: 13px;
  color: var(--color-muted-foreground);
}

.full-btn {
  width: 100%;
  margin-top: 10px;
}

.demo-bar {
  margin-top: 24px;
  padding-top: 18px;
  border-top: 1px solid var(--color-border-subtle);
  text-align: center;
}

.demo-title {
  display: block;
  font-size: 10px;
  letter-spacing: 0.12em;
  color: var(--color-subtle-foreground);
  margin-bottom: 10px;
}

.demo-btns {
  display: flex;
  justify-content: center;
  gap: 10px;
}

@media (max-width: 768px) {
  .login-shell {
    grid-template-columns: 1fr;
  }
  .login-brand-panel {
    display: none;
  }
  .login-form-panel {
    padding: 32px 24px;
  }
}
</style>
