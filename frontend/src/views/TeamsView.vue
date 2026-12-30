<template>
  <div class="teams-page">
    <div class="top-bar luxury-surface">
      <el-radio-group v-model="tabMode" @change="loadData">
        <el-radio-button value="all">招募中团队</el-radio-button>
        <el-radio-button value="mine">我参与/创建的团队</el-radio-button>
        <el-radio-button value="apps">我的申请与邀请</el-radio-button>
      </el-radio-group>

      <el-button type="primary" @click="createDialog = true">
        <el-icon><Plus /></el-icon>
        <span>手动组建团队</span>
      </el-button>
    </div>

    <!-- Teams List -->
    <div v-if="tabMode !== 'apps'" class="team-grid" v-loading="loading">
      <el-card v-for="team in teams" :key="team.id" shadow="hover" class="team-card">
        <template #header>
          <div class="t-head">
            <div>
              <strong>{{ team.name }}</strong>
              <el-tag size="small" style="margin-left: 8px">{{ team.destination_name }}</el-tag>
            </div>
            <el-tag :type="team.status === 'recruiting' ? 'success' : 'info'" size="small">
              {{ team.status === 'recruiting' ? '招募中' : team.status === 'formed' ? '已成团' : team.status }}
            </el-tag>
          </div>
        </template>

        <div class="t-meta">
          <div>日期：{{ team.start_date }} 至 {{ team.end_date }}</div>
          <div>人均预算：¥{{ team.budget_per_person }} · 人数：{{ team.current_members }} / {{ team.max_members }}</div>
          <div v-if="team.compatibility_score">群体兼容性评分：<strong>{{ team.compatibility_score }}</strong> 分</div>
          <p class="t-desc">{{ team.description || '暂无团队简介' }}</p>
        </div>

        <div class="member-chips">
          <el-tag
            v-for="m in team.members"
            :key="m.id"
            size="small"
            :type="m.role === 'leader' ? 'warning' : 'info'"
          >
            {{ m.nickname }}{{ m.role === 'leader' ? '(队长)' : '' }}
          </el-tag>
        </div>

        <div class="t-actions">
          <el-button
            v-if="auth.user && team.leader_id === auth.user.id"
            size="small"
            type="primary"
            plain
            @click="openReviewDrawer(team)"
          >
            审核入队申请
          </el-button>
          <el-button
            v-else-if="team.status === 'recruiting' && !isMember(team)"
            size="small"
            type="primary"
            @click="handleApply(team)"
          >
            申请加入
          </el-button>
        </div>
      </el-card>
    </div>

    <!-- My Applications & Invitations -->
    <el-card v-else shadow="never" v-loading="loading">
      <el-table :data="myApps" border stripe>
        <el-table-column prop="team_name" label="团队名称" min-width="180" />
        <el-table-column prop="destination_name" label="目的地" width="100" />
        <el-table-column label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="row.type === 'invite' ? 'warning' : 'primary'" size="small">
              {{ row.type === 'invite' ? '定向邀请' : '主动申请' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="message" label="附言" min-width="200" />
        <el-table-column prop="status" label="状态" width="100" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <template v-if="row.status === 'pending' && row.type === 'invite'">
              <el-button size="small" type="success" link @click="handleReview(row.team_id, row.id, 'approved')">
                接受邀请
              </el-button>
              <el-button size="small" type="danger" link @click="handleReview(row.team_id, row.id, 'rejected')">
                拒绝
              </el-button>
            </template>
            <span v-else>-</span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- Leader Review Drawer -->
    <el-drawer v-model="reviewDrawer" :title="`${activeTeam?.name || ''} · 招募审核`" size="520px">
      <el-table :data="teamApps" border>
        <el-table-column prop="nickname" label="用户" width="100" />
        <el-table-column prop="credit_score" label="信用分" width="80" />
        <el-table-column prop="type" label="类型" width="75">
          <template #default="{ row }">{{ row.type === 'invite' ? '邀请' : '申请' }}</template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="85" />
        <el-table-column label="操作" min-width="120">
          <template #default="{ row }">
            <template v-if="row.status === 'pending' && row.type === 'apply'">
              <el-button size="small" type="success" link @click="handleReview(activeTeam!.id, row.id, 'approved')">
                通过
              </el-button>
              <el-button size="small" type="danger" link @click="handleReview(activeTeam!.id, row.id, 'rejected')">
                拒绝
              </el-button>
            </template>
            <span v-else>-</span>
          </template>
        </el-table-column>
      </el-table>
    </el-drawer>

    <!-- Create Team Dialog -->
    <el-dialog v-model="createDialog" title="创建旅行团队" width="500px">
      <el-form :model="newTeam" label-width="95px">
        <el-form-item label="团队名称" required><el-input v-model="newTeam.name" /></el-form-item>
        <el-form-item label="目的地" required><el-input v-model="newTeam.destination_name" /></el-form-item>
        <el-form-item label="出行日期" required>
          <el-date-picker
            v-model="newRange"
            type="daterange"
            value-format="YYYY-MM-DD"
            start-placeholder="出发日期"
            end-placeholder="返程日期"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="人均预算"><el-input-number v-model="newTeam.budget_per_person" :min="0" :step="200" /></el-form-item>
        <el-form-item label="人数上限"><el-input-number v-model="newTeam.max_members" :min="2" :max="12" /></el-form-item>
        <el-form-item label="团队简介"><el-input v-model="newTeam.description" type="textarea" :rows="3" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreateTeam">确认创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import {
  createTeamApi,
  fetchMyApplicationsApi,
  fetchTeamApplicationsApi,
  fetchTeamsApi,
  reviewApplicationApi,
  submitTeamApplicationApi,
  type TeamApplicationItem,
  type TeamItem
} from '@/api/phase2'

const auth = useAuthStore()
const tabMode = ref<'all' | 'mine' | 'apps'>('all')
const loading = ref(false)
const teams = ref<TeamItem[]>([])
const myApps = ref<TeamApplicationItem[]>([])
const reviewDrawer = ref(false)
const activeTeam = ref<TeamItem | null>(null)
const teamApps = ref<TeamApplicationItem[]>([])
const createDialog = ref(false)
const newRange = ref<[string, string] | null>(null)

const newTeam = reactive({
  name: '',
  destination_name: '',
  budget_per_person: 3000,
  max_members: 4,
  description: ''
})

function isMember(team: TeamItem) {
  return Boolean(auth.user && team.members.some((m) => m.user_id === auth.user!.id))
}

async function loadData() {
  loading.value = true
  try {
    if (tabMode.value === 'apps') {
      const res = await fetchMyApplicationsApi()
      myApps.value = res.data
    } else {
      const res = await fetchTeamsApi({ mine: tabMode.value === 'mine' })
      teams.value = res.data
    }
  } finally {
    loading.value = false
  }
}

async function handleApply(team: TeamItem) {
  const { value } = await ElMessageBox.prompt('请填写你的入队自我介绍或附言', `申请加入「${team.name}」`, {
    inputPlaceholder: '如：性格随和、会拍照、时间完全重合'
  })
  await submitTeamApplicationApi(team.id, { type: 'apply', message: value })
  ElMessage.success('入队申请已提交，等待队长审核')
}

async function openReviewDrawer(team: TeamItem) {
  activeTeam.value = team
  const res = await fetchTeamApplicationsApi(team.id)
  teamApps.value = res.data
  reviewDrawer.value = true
}

async function handleReview(teamId: number, appId: number, status: 'approved' | 'rejected') {
  await reviewApplicationApi(teamId, appId, status)
  ElMessage.success(status === 'approved' ? '已同意入队' : '已拒绝')
  if (reviewDrawer.value && activeTeam.value) {
    const res = await fetchTeamApplicationsApi(activeTeam.value.id)
    teamApps.value = res.data
  }
  await loadData()
}

async function handleCreateTeam() {
  if (!newTeam.name || !newTeam.destination_name || !newRange.value) {
    ElMessage.warning('请填写团队名称、目的地和出行日期')
    return
  }
  await createTeamApi({
    name: newTeam.name,
    destination_name: newTeam.destination_name,
    start_date: newRange.value[0],
    end_date: newRange.value[1],
    budget_per_person: newTeam.budget_per_person,
    max_members: newTeam.max_members,
    description: newTeam.description
  })
  ElMessage.success('团队创建成功')
  createDialog.value = false
  newTeam.name = ''
  await loadData()
}

onMounted(loadData)
</script>

<style scoped>
.teams-page {
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.top-bar {
  padding: 14px 18px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}
.team-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 18px;
}
.t-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.t-meta {
  font-size: 13px;
  color: var(--color-muted-foreground);
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.t-desc {
  margin: 6px 0 12px;
}
.member-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 14px;
}
.t-actions {
  display: flex;
  justify-content: flex-end;
}
@media (max-width: 820px) {
  .team-grid {
    grid-template-columns: 1fr;
  }
}
</style>
