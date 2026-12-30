<template>
  <div class="app-shell">
    <!-- Floating Glass Top Navigation -->
    <header class="floating-nav-wrap">
      <div class="floating-nav">
        <div class="nav-brand" @click="router.push('/')">
          <span class="brand-dot" />
          <span class="brand-title font-serif">TravelCompanion</span>
        </div>

        <nav class="nav-pills" aria-label="主导航">
          <router-link
            v-for="item in navItems"
            :key="item.path"
            :to="item.path"
            class="nav-pill"
            :class="{ 'is-active': route.path === item.path }"
          >
            {{ item.label }}
          </router-link>
        </nav>

        <div class="nav-right">
          <template v-if="auth.isLoggedIn && auth.user">
            <span class="credit-chip font-mono">
              <span class="credit-dot" />
              {{ auth.user.credit_score }}
            </span>
            <div class="user-trigger" @click="router.push('/profile')">
              <span class="u-avatar">{{ auth.user.nickname.slice(0, 1) }}</span>
              <span class="u-name">{{ auth.user.nickname }}</span>
            </div>
            <button type="button" class="logout-icon-btn" title="退出登录" @click="handleLogout">
              <el-icon :size="15"><SwitchButton /></el-icon>
            </button>
          </template>
          <template v-else>
            <el-button type="primary" size="small" round @click="router.push('/login')">
              登录 / 注册
            </el-button>
          </template>
        </div>
      </div>
    </header>

    <!-- Editorial Centered Canvas -->
    <main class="page-canvas">
      <div class="canvas-inner fade-rise">
        <router-view />
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const navItems = computed(() => {
  const base = [
    { path: '/', label: '概览' },
    { path: '/plans', label: '计划广场' },
    { path: '/destinations', label: '目的地库' },
    { path: '/matching', label: '智能匹配' },
    { path: '/teams', label: '团队招募' },
    { path: '/profile', label: '个人画像' }
  ]
  if (auth.isAdmin) {
    base.push({ path: '/admin/users', label: '权限管理' })
  }
  return base
})

function handleLogout() {
  auth.logout()
  ElMessage.success('已安全退出登录')
  router.push('/login')
}
</script>

<style scoped>
.app-shell {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.floating-nav-wrap {
  position: sticky;
  top: 0;
  z-index: 40;
  padding: 16px 28px 8px;
}

.floating-nav {
  max-width: 1240px;
  margin: 0 auto;
  height: 58px;
  padding: 0 12px 0 20px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.78);
  backdrop-filter: blur(18px) saturate(160%);
  border: 1px solid rgba(23, 23, 23, 0.08);
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.95),
    0 10px 30px -14px rgba(17, 17, 17, 0.14);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.nav-brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}

.brand-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #171717;
  box-shadow: 0 0 0 3px rgba(154, 107, 38, 0.22);
}

.brand-title {
  font-size: 17px;
  font-weight: 700;
  color: #111111;
  letter-spacing: -0.02em;
}

.nav-pills {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px;
  border-radius: 999px;
  background: rgba(23, 23, 23, 0.04);
}

.nav-pill {
  padding: 6px 15px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 500;
  color: var(--color-muted-foreground);
  text-decoration: none;
  transition: all 200ms ease;
}

.nav-pill:hover:not(.is-soon) {
  color: #111111;
}

.nav-pill.is-active {
  background: #ffffff;
  color: #111111;
  font-weight: 600;
  box-shadow:
    0 1px 3px rgba(17, 17, 17, 0.08),
    0 0 0 1px rgba(23, 23, 23, 0.05);
}

.nav-pill.is-soon {
  opacity: 0.42;
  cursor: not-allowed;
}

.nav-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.credit-chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--color-accent-soft);
  border: 1px solid var(--color-accent-border);
  color: var(--color-accent);
  font-size: 11px;
  font-weight: 600;
}

.credit-dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--color-accent);
}

.user-trigger {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 3px 12px 3px 4px;
  border-radius: 999px;
  background: rgba(23, 23, 23, 0.04);
  cursor: pointer;
  transition: background-color 180ms ease;
}

.user-trigger:hover {
  background: rgba(23, 23, 23, 0.08);
}

.u-avatar {
  width: 26px;
  height: 26px;
  border-radius: 50%;
  background: #171717;
  color: #ffffff;
  font-size: 11.5px;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.u-name {
  font-size: 13px;
  font-weight: 500;
  color: #171717;
}

.logout-icon-btn {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: 1px solid rgba(23, 23, 23, 0.09);
  background: #ffffff;
  color: var(--color-muted-foreground);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 180ms ease;
}

.logout-icon-btn:hover {
  color: var(--color-destructive);
  border-color: rgba(180, 60, 50, 0.3);
}

.page-canvas {
  flex: 1;
  padding: 20px 28px 56px;
}

.canvas-inner {
  max-width: 1240px;
  margin: 0 auto;
}

@media (max-width: 900px) {
  .floating-nav-wrap {
    padding: 12px 14px 4px;
  }
  .nav-pills {
    overflow-x: auto;
  }
  .credit-chip,
  .u-name {
    display: none;
  }
  .page-canvas {
    padding: 14px 14px 40px;
  }
}
</style>
