<template>
  <el-card shadow="never">
    <template #header>
      <div class="head-bar">
        <span>用户与角色权限管理 (RBAC)</span>
        <div class="search-row">
          <el-input
            v-model="keyword"
            placeholder="搜索用户名/昵称/邮箱"
            clearable
            style="width: 220px"
            @keyup.enter="loadUsers"
            @clear="loadUsers"
          />
          <el-button @click="loadUsers">查询</el-button>
        </div>
      </div>
    </template>

    <el-table :data="users" v-loading="loading" border stripe>
      <el-table-column prop="id" label="ID" width="70" />
      <el-table-column prop="username" label="用户名" width="120" />
      <el-table-column prop="nickname" label="昵称" width="120" />
      <el-table-column prop="email" label="邮箱" min-width="180" />
      <el-table-column prop="credit_score" label="信用分" width="90" />
      <el-table-column label="角色" width="120">
        <template #default="{ row }">
          <el-tag :type="row.role === 'admin' ? 'danger' : 'info'">
            {{ row.role === 'admin' ? '管理员' : '普通用户' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === 'active' ? 'success' : 'danger'">
            {{ row.status === 'active' ? '正常' : '已封禁' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="210">
        <template #default="{ row }">
          <el-button
            size="small"
            link
            type="primary"
            @click="toggleRole(row)"
          >
            {{ row.role === 'admin' ? '设为普通用户' : '设为管理员' }}
          </el-button>
          <el-button
            size="small"
            link
            :type="row.status === 'active' ? 'danger' : 'success'"
            @click="toggleStatus(row)"
          >
            {{ row.status === 'active' ? '封禁' : '解封' }}
          </el-button>
        </template>
      </el-table-column>
    </el-table>
  </el-card>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { adminListUsersApi, adminUpdateUserApi, type UserInfo } from '@/api/auth'

const loading = ref(false)
const keyword = ref('')
const users = ref<UserInfo[]>([])

async function loadUsers() {
  loading.value = true
  try {
    const res = await adminListUsersApi({ keyword: keyword.value || undefined })
    users.value = res.data
  } finally {
    loading.value = false
  }
}

async function toggleRole(row: UserInfo) {
  const nextRole = row.role === 'admin' ? 'user' : 'admin'
  await adminUpdateUserApi(row.id, { role: nextRole })
  ElMessage.success('角色已更新')
  await loadUsers()
}

async function toggleStatus(row: UserInfo) {
  const nextStatus = row.status === 'active' ? 'banned' : 'active'
  await adminUpdateUserApi(row.id, { status: nextStatus })
  ElMessage.success('账号状态已更新')
  await loadUsers()
}

onMounted(loadUsers)
</script>

<style scoped>
.head-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.search-row {
  display: flex;
  gap: 8px;
}
</style>
