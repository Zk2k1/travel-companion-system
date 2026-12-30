import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import MainLayout from '@/layouts/MainLayout.vue'
import DashboardView from '@/views/DashboardView.vue'
import LoginView from '@/views/LoginView.vue'
import PlansView from '@/views/PlansView.vue'
import DestinationsView from '@/views/DestinationsView.vue'
import ProfileView from '@/views/ProfileView.vue'
import AdminUsersView from '@/views/AdminUsersView.vue'
import MatchingView from '@/views/MatchingView.vue'
import TeamsView from '@/views/TeamsView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: LoginView,
      meta: { public: true, title: '登录 / 注册' }
    },
    {
      path: '/',
      component: MainLayout,
      children: [
        {
          path: '',
          name: 'dashboard',
          component: DashboardView,
          meta: { title: '系统概览' }
        },
        {
          path: 'plans',
          name: 'plans',
          component: PlansView,
          meta: { title: '旅行计划广场' }
        },
        {
          path: 'destinations',
          name: 'destinations',
          component: DestinationsView,
          meta: { title: '旅游目的地库' }
        },
        {
          path: 'matching',
          name: 'matching',
          component: MatchingView,
          meta: { title: '智能匹配与多约束组队', requiresAuth: true }
        },
        {
          path: 'teams',
          name: 'teams',
          component: TeamsView,
          meta: { title: '团队招募管理', requiresAuth: true }
        },
        {
          path: 'profile',
          name: 'profile',
          component: ProfileView,
          meta: { title: '个人画像与假期', requiresAuth: true }
        },
        {
          path: 'admin/users',
          name: 'admin-users',
          component: AdminUsersView,
          meta: { title: '用户与权限管理', requiresAuth: true, requiresAdmin: true }
        }
      ]
    }
  ]
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (auth.token && !auth.user) {
    try {
      await auth.fetchMe()
    } catch {
      auth.logout()
    }
  }
  if (to.meta.requiresAuth && !auth.isLoggedIn) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.meta.requiresAdmin && !auth.isAdmin) {
    return { name: 'dashboard' }
  }
  return true
})

export default router
