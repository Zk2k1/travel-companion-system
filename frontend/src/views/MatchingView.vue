<template>
  <div class="matching-page">
    <el-card shadow="never">
      <el-tabs v-model="activeTab">
        <!-- Tab 1: 模块 5 AI 需求解析 -->
        <el-tab-pane label="1. DeepSeek AI 需求解析" name="ai">
          <div class="section-intro">
            输入一句自然语言旅行想法，系统基于指令遵循 Prompt 自动抽取结构化出行约束，并支持一键发布为旅行计划。
          </div>

          <div class="sample-bar">
            <span>快捷示例：</span>
            <el-button
              size="small"
              plain
              @click="rawPrompt = '五一想去云南大理玩5天，预算3000-4500元，喜欢摄影、美食探店和慢节奏环洱海，想找3个不抽烟、AA爽快的小伙伴。'"
            >
              示例 1 · 五一大理慢旅拍
            </el-button>
            <el-button
              size="small"
              plain
              @click="rawPrompt = '清明假期去西安玩4天，预算2500以内，重点逛陕西历史博物馆和兵马俑，找2个喜欢历史人文的搭子。'"
            >
              示例 2 · 清明西安博物馆游
            </el-button>
          </div>

          <el-input
            v-model="rawPrompt"
            type="textarea"
            :rows="4"
            placeholder="例如：五一想去大理玩5天，预算4000以内，喜欢拍照和慢节奏，想找2-3个不抽烟的旅伴..."
          />

          <div class="action-row">
            <el-button type="primary" :loading="parsing" @click="handleParse">
              开始 AI 需求解析
            </el-button>
          </div>

          <div v-if="parseResult" class="result-panel">
            <div class="result-meta">
              <el-tag :type="parseResult.source === 'deepseek' ? 'success' : 'warning'">
                引擎：{{ parseResult.source === 'deepseek' ? `DeepSeek (${parseResult.model_name})` : '本地规则兜底引擎（未配置 DeepSeek Key）' }}
              </el-tag>
              <span class="font-mono">耗时：{{ parseResult.latency_ms }} ms</span>
            </div>

            <el-descriptions :column="2" border size="small" style="margin-top: 14px">
              <el-descriptions-item label="推荐标题" :span="2">{{ parseResult.parsed.title }}</el-descriptions-item>
              <el-descriptions-item label="目的地">{{ parseResult.parsed.destination_name }}</el-descriptions-item>
              <el-descriptions-item label="期望人数">{{ parseResult.parsed.target_size }} 人</el-descriptions-item>
              <el-descriptions-item label="出行日期">
                {{ parseResult.parsed.start_date }} 至 {{ parseResult.parsed.end_date }}
              </el-descriptions-item>
              <el-descriptions-item label="预算区间">
                ¥{{ parseResult.parsed.budget_min }} – ¥{{ parseResult.parsed.budget_max }}
              </el-descriptions-item>
              <el-descriptions-item label="兴趣标签" :span="2">
                <el-tag v-for="t in parseResult.parsed.interest_tags" :key="t" size="small" style="margin-right: 6px">
                  {{ t }}
                </el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="提取约束" :span="2">
                {{ (parseResult.parsed.special_constraints || []).join('；') || '无特殊硬约束' }}
              </el-descriptions-item>
            </el-descriptions>

            <div class="action-row">
              <el-button type="primary" :loading="publishing" @click="handlePublishFromAi">
                一键采纳并发布旅行计划
              </el-button>
            </div>
          </div>
        </el-tab-pane>

        <!-- Tab 2: 模块 7 智能伙伴推荐 -->
        <el-tab-pane label="2. 智能伙伴推荐 (四维雷达图)" name="partners">
          <div class="control-bar">
            <el-select v-model="selectedPlanId" placeholder="选择你的旅行计划" style="width: 340px">
              <el-option
                v-for="p in availablePlans"
                :key="p.id"
                :label="`[${p.destination_name}] ${p.title}`"
                :value="p.id"
              />
            </el-select>
            <el-checkbox v-model="sameDestOnly">仅匹配同目的地</el-checkbox>
            <el-button type="primary" :loading="matchingPartners" @click="handleMatchPartners">
              计算四维匹配度
            </el-button>
          </div>

          <el-row v-if="partnerList.length > 0" :gutter="20" style="margin-top: 18px">
            <el-col :xs="24" :lg="14">
              <el-table
                :data="partnerList"
                border
                highlight-current-row
                @current-change="(row: PartnerRecommendation) => (activePartner = row)"
              >
                <el-table-column prop="target_nickname" label="推荐旅伴" width="110" />
                <el-table-column prop="target_destination" label="目的地" width="85" />
                <el-table-column prop="target_dates" label="出行日期" min-width="175" />
                <el-table-column label="综合匹配" width="95">
                  <template #default="{ row }">
                    <el-tag :type="row.total_score >= 80 ? 'success' : row.total_score >= 65 ? 'warning' : 'info'">
                      {{ row.total_score }} 分
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column label="重合天数" width="90">
                  <template #default="{ row }">{{ row.overlap_days }} 天</template>
                </el-table-column>
              </el-table>
            </el-col>

            <el-col :xs="24" :lg="10">
              <el-card v-if="activePartner" shadow="never" class="explain-card">
                <template #header>
                  <div class="explain-head">
                    <strong>{{ activePartner.target_nickname }} · 可解释匹配分析</strong>
                    <span class="font-mono">{{ activePartner.total_score }} / 100</span>
                  </div>
                </template>
                <MatchRadarChart
                  :nickname="activePartner.target_nickname"
                  :time-score="activePartner.time_score"
                  :budget-score="activePartner.budget_score"
                  :interest-score="activePartner.interest_score"
                  :habit-score="activePartner.habit_score"
                />
                <div class="explain-summary">{{ activePartner.explanation.summary }}</div>
                <ul class="reason-list">
                  <li v-for="(r, idx) in activePartner.explanation.reasons" :key="idx">{{ r }}</li>
                </ul>
              </el-card>
            </el-col>
          </el-row>
          <el-empty v-else description="请选择一条旅行计划并点击「计算四维匹配度」" />
        </el-tab-pane>

        <!-- Tab 3: 模块 8 多约束智能组队 -->
        <el-tab-pane label="3. 多约束智能组队 (Hybrid-AGA)" name="teaming">
          <div class="control-bar">
            <el-select v-model="selectedPlanId" placeholder="选择发起计划" style="width: 300px">
              <el-option
                v-for="p in availablePlans"
                :key="p.id"
                :label="`[${p.destination_name}] ${p.title}`"
                :value="p.id"
              />
            </el-select>
            <span class="param-label">团队人数</span>
            <el-input-number v-model="teamForm.team_size" :min="2" :max="8" size="small" />
            <span class="param-label">最小重合天数</span>
            <el-input-number v-model="teamForm.min_overlap_days" :min="1" :max="10" size="small" />
            <span class="param-label">公平系数 α</span>
            <el-input-number v-model="teamForm.alpha_fairness" :min="0.1" :max="0.95" :step="0.05" size="small" />
            <el-button type="primary" :loading="optimizing" @click="handleOptimizeTeam">
              运行多约束智能组队
            </el-button>
          </div>

          <div v-if="teamResult" class="team-result">
            <el-row :gutter="14" style="margin: 18px 0">
              <el-col :span="6">
                <el-statistic title="综合目标得分" :value="teamResult.optimal_team.objective" :precision="2" />
              </el-col>
              <el-col :span="6">
                <el-statistic title="群体平均匹配度" :value="teamResult.optimal_team.avg_score" :precision="2" />
              </el-col>
              <el-col :span="6">
                <el-statistic title="短板下界 (Least Misery)" :value="teamResult.optimal_team.min_pair_score" :precision="2" />
              </el-col>
              <el-col :span="6">
                <el-statistic title="全队共同重合天数" :value="teamResult.optimal_team.common_overlap_days" suffix="天" />
              </el-col>
            </el-row>

            <div class="sub-head">
              <h4>最优推荐团队成员组合（{{ teamResult.optimal_team.feasible ? '满足全部硬约束' : '存在软约束松弛' }}）</h4>
              <el-button type="primary" :loading="creatingTeam" @click="handleAdoptTeam">
                一键采纳建队并发送定向邀请
              </el-button>
            </div>

            <el-table :data="teamResult.optimal_team.members" border style="margin-bottom: 20px">
              <el-table-column prop="nickname" label="成员昵称" width="120">
                <template #default="{ row }">
                  {{ row.nickname }}
                  <el-tag v-if="row.is_anchor" size="small" type="warning">发起人</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="destination_name" label="目的地" width="90" />
              <el-table-column prop="dates" label="出行日期" min-width="180" />
              <el-table-column prop="budget" label="预算范围" width="130" />
              <el-table-column prop="credit_score" label="信用分" width="90" />
              <el-table-column label="与发起人匹配" width="120">
                <template #default="{ row }">{{ row.match_with_anchor }} 分</template>
              </el-table-column>
            </el-table>

            <h4>三算法现场性能对比（参考 Masthoff 混合公平聚合与自适应遗传算法）</h4>
            <el-table :data="teamResult.algorithm_comparison" border stripe>
              <el-table-column prop="algorithm" label="组队算法" min-width="200" />
              <el-table-column prop="objective" label="综合目标分" width="110" />
              <el-table-column prop="compatibility_score" label="混合兼容性" width="110" />
              <el-table-column prop="avg_score" label="均值匹配度" width="110" />
              <el-table-column prop="min_pair_score" label="短板下界(LM)" width="120" />
              <el-table-column prop="common_overlap_days" label="共同重合天数" width="120" />
              <el-table-column prop="elapsed_ms" label="耗时(ms)" width="100" />
            </el-table>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import MatchRadarChart from '@/components/MatchRadarChart.vue'
import { createPlanApi, fetchPlansApi, type TravelPlanItem } from '@/api/phase1'
import {
  createTeamApi,
  matchPartnersApi,
  optimizeTeamApi,
  parseDemandApi,
  type ParsedDemandData,
  type PartnerRecommendation,
  type TeamOptimizeResult
} from '@/api/phase2'

const router = useRouter()
const activeTab = ref('ai')

// Tab 1: AI Demand Parsing
const rawPrompt = ref('')
const parsing = ref(false)
const publishing = ref(false)
const parseResult = ref<ParsedDemandData | null>(null)

// Tab 2 & 3 shared plan selection
const availablePlans = ref<TravelPlanItem[]>([])
const selectedPlanId = ref<number | undefined>(undefined)

// Tab 2: Partners
const sameDestOnly = ref(false)
const matchingPartners = ref(false)
const partnerList = ref<PartnerRecommendation[]>([])
const activePartner = ref<PartnerRecommendation | null>(null)

// Tab 3: Smart Teaming
const optimizing = ref(false)
const creatingTeam = ref(false)
const teamResult = ref<TeamOptimizeResult | null>(null)
const teamForm = reactive({
  team_size: 4,
  min_overlap_days: 2,
  min_credit_score: 70,
  alpha_fairness: 0.65
})

async function loadPlans() {
  const res = await fetchPlansApi({ status: 'open' })
  availablePlans.value = res.data
  if (availablePlans.value.length > 0 && !selectedPlanId.value) {
    selectedPlanId.value = availablePlans.value[0].id
  }
}

async function handleParse() {
  if (rawPrompt.value.trim().length < 4) {
    ElMessage.warning('请输入至少 4 个字的旅行需求描述')
    return
  }
  parsing.value = true
  try {
    const res = await parseDemandApi(rawPrompt.value)
    parseResult.value = res.data
    ElMessage.success('需求解析完成')
  } finally {
    parsing.value = false
  }
}

async function handlePublishFromAi() {
  if (!parseResult.value) return
  const p = parseResult.value.parsed
  publishing.value = true
  try {
    const res = await createPlanApi({
      title: p.title,
      destination_name: p.destination_name,
      start_date: p.start_date,
      end_date: p.end_date,
      budget_min: p.budget_min,
      budget_max: p.budget_max,
      target_size: p.target_size,
      notes: (p.special_constraints || []).join('；')
    })
    ElMessage.success('已一键发布为旅行计划，可直接进行智能匹配')
    await loadPlans()
    selectedPlanId.value = res.data.id
    activeTab.value = 'partners'
  } finally {
    publishing.value = false
  }
}

async function handleMatchPartners() {
  if (!selectedPlanId.value) {
    ElMessage.warning('请先选择一条旅行计划')
    return
  }
  matchingPartners.value = true
  try {
    const res = await matchPartnersApi({
      plan_id: selectedPlanId.value,
      top_k: 10,
      same_destination_only: sameDestOnly.value
    })
    partnerList.value = res.data.recommendations
    activePartner.value = partnerList.value[0] || null
  } finally {
    matchingPartners.value = false
  }
}

async function handleOptimizeTeam() {
  if (!selectedPlanId.value) {
    ElMessage.warning('请先选择一条发起计划')
    return
  }
  optimizing.value = true
  try {
    const res = await optimizeTeamApi({
      plan_id: selectedPlanId.value,
      ...teamForm
    })
    teamResult.value = res.data
  } finally {
    optimizing.value = false
  }
}

async function handleAdoptTeam() {
  if (!teamResult.value) return
  creatingTeam.value = true
  try {
    const sp = teamResult.value.source_plan
    const ot = teamResult.value.optimal_team
    const inviteIds = ot.members.filter((m) => !m.is_anchor).map((m) => m.user_id)
    await createTeamApi({
      plan_id: sp.id,
      name: `${sp.destination_name}智能优选小队`,
      destination_name: sp.destination_name,
      start_date: sp.start_date,
      end_date: sp.end_date,
      budget_per_person: sp.budget_per_person,
      max_members: teamForm.team_size,
      compatibility_score: ot.compatibility_score,
      description: `由 Hybrid-AGA 多约束算法生成，群体兼容性 ${ot.compatibility_score} 分，共同重合 ${ot.common_overlap_days} 天。`,
      invite_user_ids: inviteIds
    })
    ElMessage.success('团队已创建，并向推荐成员发送了定向邀请！')
    router.push('/teams')
  } finally {
    creatingTeam.value = false
  }
}

onMounted(loadPlans)
</script>

<style scoped>
.section-intro {
  font-size: 13.5px;
  color: var(--color-muted-foreground);
  margin-bottom: 14px;
}
.sample-bar {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
  font-size: 13px;
}
.action-row {
  margin-top: 14px;
  display: flex;
  justify-content: flex-end;
}
.result-panel {
  margin-top: 20px;
  padding: 18px;
  border-radius: 12px;
  background: var(--color-surface-subtle);
  border: 1px solid var(--color-border-subtle);
}
.result-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 12.5px;
}
.control-bar {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}
.param-label {
  font-size: 12.5px;
  color: var(--color-muted-foreground);
}
.explain-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.explain-summary {
  font-size: 13.5px;
  font-weight: 600;
  margin-top: 8px;
}
.reason-list {
  margin: 8px 0 0;
  padding-left: 18px;
  font-size: 13px;
  color: var(--color-muted-foreground);
  line-height: 1.7;
}
.sub-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.sub-head h4 {
  margin: 0;
}
</style>
