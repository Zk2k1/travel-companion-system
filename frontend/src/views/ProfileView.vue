<template>
  <el-card shadow="never">
    <el-tabs v-model="activeTab">
      <el-tab-pane label="旅行偏好画像" name="preference">
        <el-form :model="prefForm" label-width="110px" style="max-width: 720px">
          <el-form-item label="兴趣标签">
            <el-checkbox-group v-model="prefForm.interest_tags">
              <el-checkbox v-for="tag in interestOptions" :key="tag" :value="tag">{{ tag }}</el-checkbox>
            </el-checkbox-group>
          </el-form-item>
          <el-form-item label="性格与技能">
            <el-checkbox-group v-model="prefForm.personality_tags">
              <el-checkbox v-for="tag in personalityOptions" :key="tag" :value="tag">{{ tag }}</el-checkbox>
            </el-checkbox-group>
          </el-form-item>
          <el-form-item label="常用预算(元)">
            <div class="inline-row">
              <el-input-number v-model="prefForm.budget_min" :min="0" :step="200" />
              <span>—</span>
              <el-input-number v-model="prefForm.budget_max" :min="0" :step="200" />
            </div>
          </el-form-item>
          <el-form-item label="旅行节奏">
            <el-radio-group v-model="prefForm.travel_pace">
              <el-radio value="relaxed">慢节奏休闲</el-radio>
              <el-radio value="moderate">适中均衡</el-radio>
              <el-radio value="intensive">高强度打卡</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="住宿偏好">
            <el-radio-group v-model="prefForm.accommodation_pref">
              <el-radio value="hostel">青旅</el-radio>
              <el-radio value="budget">经济型</el-radio>
              <el-radio value="comfort">舒适品质</el-radio>
              <el-radio value="luxury">高端度假</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="交通偏好">
            <el-radio-group v-model="prefForm.transport_pref">
              <el-radio value="public">公共交通</el-radio>
              <el-radio value="self_drive">自驾拼车</el-radio>
              <el-radio value="charter">包车出行</el-radio>
              <el-radio value="mixed">灵活混合</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="作息习惯">
            <el-radio-group v-model="prefForm.wake_up_habit">
              <el-radio value="early_bird">早起星人</el-radio>
              <el-radio value="normal">正常作息</el-radio>
              <el-radio value="night_owl">夜猫子</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="接受同行抽烟">
            <el-switch v-model="prefForm.smoking_ok" active-text="接受" inactive-text="不接受" />
          </el-form-item>
          <el-form-item label="饮食偏好/忌口">
            <el-input v-model="prefForm.diet_pref" placeholder="如：不吃辣 / 海鲜过敏 / 无特殊忌口" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="savingPref" @click="savePreference">保存偏好画像</el-button>
          </el-form-item>
        </el-form>
      </el-tab-pane>

      <el-tab-pane label="假期时间管理" name="vacation">
        <div class="vac-bar">
          <span class="vac-tip">维护你的可出行假期，系统将在智能匹配与多约束组队时自动计算时间重合度。</span>
          <el-button type="primary" size="small" @click="vacDialogVisible = true">添加假期</el-button>
        </div>

        <el-table :data="vacations" border stripe>
          <el-table-column prop="title" label="假期名称" min-width="150" />
          <el-table-column prop="start_date" label="开始日期" width="120" />
          <el-table-column prop="end_date" label="结束日期" width="120" />
          <el-table-column label="弹性天数" width="100">
            <template #default="{ row }">±{{ row.flexibility_days }} 天</template>
          </el-table-column>
          <el-table-column prop="constraint_note" label="时间约束说明" min-width="180" />
          <el-table-column label="操作" width="90">
            <template #default="{ row }">
              <el-button link type="danger" @click="handleDeleteVacation(row.id)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="基本资料" name="basic">
        <el-form :model="profileForm" label-width="96px" style="max-width: 520px">
          <el-form-item label="昵称"><el-input v-model="profileForm.nickname" /></el-form-item>
          <el-form-item label="性别">
            <el-radio-group v-model="profileForm.gender">
              <el-radio value="male">男</el-radio>
              <el-radio value="female">女</el-radio>
              <el-radio value="unknown">保密</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="年龄"><el-input-number v-model="profileForm.age" :min="16" :max="90" /></el-form-item>
          <el-form-item label="常驻城市"><el-input v-model="profileForm.city" /></el-form-item>
          <el-form-item label="个人简介"><el-input v-model="profileForm.bio" type="textarea" :rows="3" /></el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="savingProfile" @click="saveProfile">保存基本资料</el-button>
          </el-form-item>
        </el-form>
      </el-tab-pane>
    </el-tabs>

    <el-dialog v-model="vacDialogVisible" title="新增可出行假期" width="480px">
      <el-form :model="vacForm" label-width="92px">
        <el-form-item label="假期名称" required>
          <el-input v-model="vacForm.title" placeholder="如：2027国庆黄金周 / 年假" />
        </el-form-item>
        <el-form-item label="日期范围" required>
          <el-date-picker
            v-model="vacRange"
            type="daterange"
            value-format="YYYY-MM-DD"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="弹性天数">
          <el-input-number v-model="vacForm.flexibility_days" :min="0" :max="15" />
        </el-form-item>
        <el-form-item label="约束说明">
          <el-input v-model="vacForm.constraint_note" placeholder="如：可请1天年假拼假" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="vacDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreateVacation">保存</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { updateMeApi } from '@/api/auth'
import { useAuthStore } from '@/stores/auth'
import {
  createVacationApi,
  deleteVacationApi,
  fetchMyPreferenceApi,
  fetchPreferenceOptionsApi,
  fetchVacationsApi,
  saveMyPreferenceApi,
  type PreferenceData,
  type VacationItem
} from '@/api/phase1'

const auth = useAuthStore()
const activeTab = ref('preference')
const savingPref = ref(false)
const savingProfile = ref(false)
const vacDialogVisible = ref(false)
const vacRange = ref<[string, string] | null>(null)

const interestOptions = ref<string[]>([])
const personalityOptions = ref<string[]>([])
const vacations = ref<VacationItem[]>([])

const prefForm = reactive<PreferenceData>({
  interest_tags: [],
  budget_min: 1500,
  budget_max: 5000,
  travel_pace: 'moderate',
  accommodation_pref: 'comfort',
  transport_pref: 'public',
  diet_pref: '',
  wake_up_habit: 'normal',
  smoking_ok: false,
  personality_tags: []
})

const profileForm = reactive({
  nickname: '',
  gender: 'unknown' as 'male' | 'female' | 'unknown',
  age: 22,
  city: '',
  bio: ''
})

const vacForm = reactive({
  title: '',
  flexibility_days: 0,
  constraint_note: ''
})

async function loadAll() {
  const [optRes, prefRes, vacRes] = await Promise.all([
    fetchPreferenceOptionsApi(),
    fetchMyPreferenceApi(),
    fetchVacationsApi()
  ])
  interestOptions.value = optRes.data.interest_tags
  personalityOptions.value = optRes.data.personality_tags
  Object.assign(prefForm, prefRes.data)
  vacations.value = vacRes.data

  if (auth.user) {
    profileForm.nickname = auth.user.nickname
    profileForm.gender = auth.user.gender
    profileForm.age = auth.user.age || 22
    profileForm.city = auth.user.city || ''
    profileForm.bio = auth.user.bio || ''
  }
}

async function savePreference() {
  savingPref.value = true
  try {
    await saveMyPreferenceApi({ ...prefForm })
    ElMessage.success('旅行偏好画像已保存')
  } finally {
    savingPref.value = false
  }
}

async function saveProfile() {
  savingProfile.value = true
  try {
    const res = await updateMeApi({ ...profileForm })
    auth.user = res.data
    ElMessage.success('基本资料已更新')
  } finally {
    savingProfile.value = false
  }
}

async function handleCreateVacation() {
  if (!vacForm.title || !vacRange.value) {
    ElMessage.warning('请填写假期名称和日期范围')
    return
  }
  await createVacationApi({
    title: vacForm.title,
    start_date: vacRange.value[0],
    end_date: vacRange.value[1],
    flexibility_days: vacForm.flexibility_days,
    constraint_note: vacForm.constraint_note
  })
  ElMessage.success('假期添加成功')
  vacDialogVisible.value = false
  vacForm.title = ''
  vacForm.constraint_note = ''
  vacRange.value = null
  const vacRes = await fetchVacationsApi()
  vacations.value = vacRes.data
}

async function handleDeleteVacation(id: number) {
  await deleteVacationApi(id)
  ElMessage.success('已删除')
  const vacRes = await fetchVacationsApi()
  vacations.value = vacRes.data
}

onMounted(loadAll)
</script>

<style scoped>
.inline-row {
  display: flex;
  align-items: center;
  gap: 8px;
}
.vac-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}
.vac-tip {
  font-size: 13px;
  color: #606266;
}
</style>
