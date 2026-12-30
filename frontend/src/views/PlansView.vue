<template>
  <div class="plans-shell">
    <!-- Left Sticky Filter Rail -->
    <aside class="filter-rail luxury-surface">
      <div class="rail-header">
        <span class="rail-kicker font-mono">DISCOVERY</span>
        <h2 class="rail-title font-serif">旅行计划广场</h2>
        <p class="rail-desc">浏览正在招募旅伴的行程，或发布你的专属出行计划。</p>
      </div>

      <el-button type="primary" size="large" class="publish-btn" @click="openCreateDialog">
        <el-icon><Plus /></el-icon>
        <span>发布新旅行计划</span>
      </el-button>

      <div class="rail-divider" />

      <div class="filter-group">
        <label class="filter-label font-mono">VIEW SCOPE</label>
        <el-radio-group v-model="viewMode" class="full-radio" @change="loadPlans">
          <el-radio-button value="all">广场全部</el-radio-button>
          <el-radio-button value="mine" :disabled="!auth.isLoggedIn">我的发布</el-radio-button>
        </el-radio-group>
      </div>

      <div v-if="viewMode === 'all'" class="filter-group">
        <label class="filter-label font-mono">SEARCH DESTINATION</label>
        <el-input
          v-model="keyword"
          prefix-icon="Search"
          placeholder="输入城市或关键词..."
          clearable
          @keyup.enter="loadPlans"
          @clear="loadPlans"
        />
        <el-button plain class="filter-apply-btn" @click="loadPlans">应用筛选</el-button>
      </div>

      <div class="rail-stat font-mono">
        <span>MATCHING POOL</span>
        <strong>{{ plans.length }} PLANS</strong>
      </div>
    </aside>

    <!-- Right Wide 2-Column Editorial Feed -->
    <section class="plans-feed" v-loading="loading">
      <article
        v-for="plan in plans"
        :key="plan.id"
        class="plan-card luxury-surface luxury-surface-interactive"
      >
        <div class="plan-head">
          <div class="dest-pill">
            <span class="dest-dot" />
            <span>{{ plan.destination_name }}</span>
          </div>
          <span class="status-tag" :class="`st-${plan.status}`">
            {{ statusLabel(plan.status) }}
          </span>
        </div>

        <h3 class="plan-title font-serif">{{ plan.title }}</h3>
        <p class="plan-notes">{{ plan.notes || '发起人暂未填写补充说明' }}</p>

        <div class="spec-strip">
          <div class="spec-cell">
            <span class="spec-k font-mono">DATE RANGE</span>
            <span class="spec-v font-mono">{{ plan.start_date }} → {{ plan.end_date }}</span>
          </div>
          <div class="spec-cell">
            <span class="spec-k font-mono">BUDGET / PERSON</span>
            <span class="spec-v is-gold font-mono">¥{{ plan.budget_min }} – {{ plan.budget_max }}</span>
          </div>
          <div class="spec-cell">
            <span class="spec-k font-mono">GROUP SIZE</span>
            <span class="spec-v font-mono">{{ plan.target_size }} 人</span>
          </div>
        </div>

        <div class="plan-foot">
          <div v-if="plan.author" class="author">
            <span class="a-avatar">{{ plan.author.nickname.slice(0, 1) }}</span>
            <div>
              <div class="a-name">{{ plan.author.nickname }}</div>
              <div class="a-credit font-mono">CREDIT {{ plan.author.credit_score }}</div>
            </div>
          </div>

          <div v-if="auth.user && (auth.user.id === plan.user_id || auth.isAdmin)" class="actions">
            <el-button v-if="plan.status === 'open'" size="small" link @click="handleCancelPlan(plan)">
              关闭招募
            </el-button>
            <el-button size="small" type="danger" link @click="handleDeletePlan(plan)">删除</el-button>
          </div>
        </div>
      </article>

      <div v-if="!loading && plans.length === 0" class="empty-box luxury-surface">
        <el-empty description="暂无符合条件的旅行计划">
          <el-button type="primary" @click="openCreateDialog">发布一条新计划</el-button>
        </el-empty>
      </div>
    </section>

    <el-dialog v-model="dialogVisible" title="发布新旅行计划" width="540px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="计划标题" required>
          <el-input v-model="form.title" placeholder="如：五一大理慢节奏环洱海小队" />
        </el-form-item>
        <el-form-item label="目的地" required>
          <el-select
            v-model="form.destination_name"
            filterable
            allow-create
            default-first-option
            placeholder="选择或输入目的地"
            style="width: 100%"
          >
            <el-option v-for="d in destinations" :key="d.id" :label="d.name" :value="d.name" />
          </el-select>
        </el-form-item>
        <el-form-item label="出行日期" required>
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            value-format="YYYY-MM-DD"
            range-separator="至"
            start-placeholder="出发日期"
            end-placeholder="返程日期"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="预算区间(元)" required>
          <div class="budget-row">
            <el-input-number v-model="form.budget_min" :min="0" :step="200" />
            <span>—</span>
            <el-input-number v-model="form.budget_max" :min="0" :step="200" />
          </div>
        </el-form-item>
        <el-form-item label="期望人数">
          <el-input-number v-model="form.target_size" :min="2" :max="20" />
        </el-form-item>
        <el-form-item label="补充说明">
          <el-input v-model="form.notes" type="textarea" :rows="3" placeholder="写下你的行程想法、对旅伴的期望等" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleCreatePlan">确认发布</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import {
  createPlanApi,
  deletePlanApi,
  fetchDestinationsApi,
  fetchMyPlansApi,
  fetchPlansApi,
  updatePlanApi,
  type DestinationItem,
  type TravelPlanItem
} from '@/api/phase1'

const auth = useAuthStore()
const router = useRouter()

const viewMode = ref<'all' | 'mine'>('all')
const keyword = ref('')
const loading = ref(false)
const saving = ref(false)
const plans = ref<TravelPlanItem[]>([])
const destinations = ref<DestinationItem[]>([])
const dialogVisible = ref(false)
const dateRange = ref<[string, string] | null>(null)

const form = reactive({
  title: '',
  destination_name: '',
  budget_min: 2000,
  budget_max: 4500,
  target_size: 4,
  notes: ''
})

function statusLabel(status: string) {
  const map: Record<string, string> = {
    draft: '草稿',
    open: '招募中',
    matched: '已匹配',
    completed: '已完成',
    cancelled: '已关闭'
  }
  return map[status] || status
}

async function loadPlans() {
  loading.value = true
  try {
    const res =
      viewMode.value === 'mine'
        ? await fetchMyPlansApi()
        : await fetchPlansApi({ destination: keyword.value || undefined, status: 'all' })
    plans.value = res.data
  } finally {
    loading.value = false
  }
}

function openCreateDialog() {
  if (!auth.isLoggedIn) {
    ElMessage.warning('请先登录后再发布旅行计划')
    router.push('/login')
    return
  }
  dialogVisible.value = true
}

async function handleCreatePlan() {
  if (!form.title || !form.destination_name || !dateRange.value) {
    ElMessage.warning('请填写标题、目的地和出行日期')
    return
  }
  saving.value = true
  try {
    await createPlanApi({
      title: form.title,
      destination_name: form.destination_name,
      start_date: dateRange.value[0],
      end_date: dateRange.value[1],
      budget_min: form.budget_min,
      budget_max: form.budget_max,
      target_size: form.target_size,
      notes: form.notes
    })
    ElMessage.success('旅行计划发布成功')
    dialogVisible.value = false
    form.title = ''
    form.notes = ''
    dateRange.value = null
    await loadPlans()
  } finally {
    saving.value = false
  }
}

async function handleCancelPlan(plan: TravelPlanItem) {
  await updatePlanApi(plan.id, { status: 'cancelled' })
  ElMessage.success('已关闭招募')
  await loadPlans()
}

async function handleDeletePlan(plan: TravelPlanItem) {
  await ElMessageBox.confirm(`确定删除计划「${plan.title}」吗？`, '提示', { type: 'warning' })
  await deletePlanApi(plan.id)
  ElMessage.success('删除成功')
  await loadPlans()
}

onMounted(async () => {
  await loadPlans()
  const destRes = await fetchDestinationsApi()
  destinations.value = destRes.data
})
</script>

<style scoped>
.plans-shell {
  display: grid;
  grid-template-columns: 290px 1fr;
  gap: 24px;
  align-items: start;
}

.filter-rail {
  position: sticky;
  top: 94px;
  padding: 26px 22px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.rail-kicker {
  font-size: 10.5px;
  letter-spacing: 0.12em;
  color: var(--color-accent);
}

.rail-title {
  margin: 6px 0 6px;
  font-size: 22px;
  color: #111111;
}

.rail-desc {
  margin: 0;
  font-size: 13px;
  color: var(--color-muted-foreground);
  line-height: 1.6;
}

.publish-btn {
  width: 100%;
}

.rail-divider {
  height: 1px;
  background: rgba(23, 23, 23, 0.07);
}

.filter-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.filter-label {
  font-size: 10.5px;
  letter-spacing: 0.1em;
  color: var(--color-subtle-foreground);
}

.full-radio {
  display: grid;
  grid-template-columns: 1fr 1fr;
}

.full-radio :deep(.el-radio-button__inner) {
  width: 100%;
}

.filter-apply-btn {
  width: 100%;
  margin-top: 2px;
}

.rail-stat {
  margin-top: 4px;
  padding-top: 14px;
  border-top: 1px solid rgba(23, 23, 23, 0.06);
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  color: var(--color-subtle-foreground);
}

.rail-stat strong {
  color: #171717;
}

.plans-feed {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 18px;
}

.plan-card {
  padding: 24px 26px;
  display: flex;
  flex-direction: column;
}

.plan-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

.dest-pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 4px 11px;
  border-radius: 999px;
  background: var(--color-surface-muted);
  font-size: 12px;
  font-weight: 600;
  color: #171717;
}

.dest-dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--color-accent);
}

.status-tag {
  font-size: 12px;
  font-weight: 500;
  color: var(--color-muted-foreground);
}

.st-open {
  color: var(--color-success);
}

.st-cancelled {
  color: var(--color-destructive);
}

.plan-title {
  margin: 0 0 8px;
  font-size: 19px;
  line-height: 1.38;
  color: #111111;
}

.plan-notes {
  margin: 0 0 18px;
  font-size: 13px;
  color: var(--color-muted-foreground);
  line-height: 1.65;
  flex: 1;
}

.spec-strip {
  display: grid;
  grid-template-columns: 1.4fr 1.2fr 0.7fr;
  gap: 10px;
  padding: 13px 14px;
  border-radius: 12px;
  background: rgba(246, 245, 242, 0.75);
  border: 1px solid rgba(23, 23, 23, 0.055);
  margin-bottom: 16px;
}

.spec-cell {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.spec-k {
  font-size: 9.5px;
  letter-spacing: 0.07em;
  color: var(--color-subtle-foreground);
}

.spec-v {
  font-size: 12px;
  font-weight: 500;
  color: #171717;
}

.spec-v.is-gold {
  color: var(--color-accent);
  font-weight: 600;
}

.plan-foot {
  padding-top: 14px;
  border-top: 1px solid rgba(23, 23, 23, 0.06);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.author {
  display: flex;
  align-items: center;
  gap: 10px;
}

.a-avatar {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: #171717;
  color: #ffffff;
  font-size: 12px;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.a-name {
  font-size: 13px;
  font-weight: 600;
  color: #171717;
}

.a-credit {
  font-size: 10.5px;
  color: var(--color-subtle-foreground);
}

.actions {
  display: flex;
  gap: 6px;
}

.empty-box {
  grid-column: span 2;
  padding: 40px;
}

.budget-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

@media (max-width: 1040px) {
  .plans-shell {
    grid-template-columns: 1fr;
  }
  .filter-rail {
    position: static;
  }
}

@media (max-width: 720px) {
  .plans-feed {
    grid-template-columns: 1fr;
  }
  .spec-strip {
    grid-template-columns: 1fr;
  }
}
</style>
