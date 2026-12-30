<template>
  <div class="gallery-page">
    <!-- Editorial Header & Inline Filters -->
    <section class="gallery-header">
      <div>
        <span class="g-kicker font-mono">CURATED DESTINATIONS</span>
        <h1 class="g-title font-serif">精选目的地与景点知识库</h1>
      </div>

      <div class="g-controls">
        <el-input
          v-model="keyword"
          prefix-icon="Search"
          placeholder="搜索城市或省份..."
          clearable
          style="width: 210px"
          @keyup.enter="loadDestinations"
          @clear="loadDestinations"
        />
        <el-select v-model="category" placeholder="全部分类" clearable style="width: 130px" @change="loadDestinations">
          <el-option label="自然风光" value="nature" />
          <el-option label="历史人文" value="culture" />
          <el-option label="都市漫游" value="city" />
          <el-option label="海岛度假" value="island" />
          <el-option label="休闲度假" value="leisure" />
        </el-select>
        <el-checkbox v-model="hotOnly" @change="loadDestinations">仅看精选</el-checkbox>
        <el-button v-if="auth.isAdmin" type="primary" @click="destDialogVisible = true">
          <el-icon><Plus /></el-icon>
          <span>新增目的地</span>
        </el-button>
      </div>
    </section>

    <!-- Asymmetric Magazine Gallery (First card spans 2 columns) -->
    <section class="gallery-grid" v-loading="loading">
      <article
        v-for="(dest, idx) in destinations"
        :key="dest.id"
        class="gallery-card luxury-surface luxury-surface-interactive"
        :class="{ 'is-featured-span': idx === 0 && destinations.length > 2 }"
        @click="openDetail(dest.id)"
      >
        <div class="art-cover" :class="`tone-${dest.category}`">
          <svg class="contour-svg" viewBox="0 0 400 160" preserveAspectRatio="none" aria-hidden="true">
            <path d="M-20 120 Q 90 40 200 95 T 420 65" fill="none" stroke="currentColor" stroke-width="1" opacity="0.22" />
            <path d="M-20 145 Q 110 75 230 120 T 420 95" fill="none" stroke="currentColor" stroke-width="1" opacity="0.14" />
            <path d="M-20 95 Q 80 15 190 70 T 420 35" fill="none" stroke="currentColor" stroke-width="1" opacity="0.1" />
          </svg>
          <div class="cover-top font-mono">
            <span>NO.{{ String(idx + 1).padStart(2, '0') }} · {{ categoryLabel(dest.category) }}</span>
            <span v-if="dest.is_hot" class="cover-badge">EDITOR'S PICK</span>
          </div>
          <div class="cover-bottom">
            <h2 class="cover-city font-serif">{{ dest.name }}</h2>
            <span class="cover-prov">{{ dest.province }}</span>
          </div>
        </div>

        <div class="card-body">
          <p class="dest-desc">{{ dest.description }}</p>

          <div class="tag-row">
            <span v-for="t in dest.tags" :key="t" class="micro-tag">{{ t }}</span>
          </div>

          <div class="card-foot">
            <div class="foot-col">
              <span class="foot-k font-mono">AVG DAILY</span>
              <span class="foot-price font-mono">¥{{ dest.avg_daily_budget }}</span>
            </div>
            <div class="foot-col align-right">
              <span class="foot-k font-mono">BEST SEASONS</span>
              <span class="foot-season">{{ (dest.best_seasons || []).join(' · ') || '四季皆宜' }}</span>
            </div>
          </div>
        </div>
      </article>
    </section>

    <el-empty v-if="!loading && destinations.length === 0" description="暂无匹配的目的地" />

    <el-drawer v-model="drawerVisible" :title="(activeDest?.name || '') + ' · 景点与交通指南'" size="520px">
      <template v-if="activeDest">
        <p class="drawer-desc">{{ activeDest.description }}</p>
        <div class="drawer-meta luxury-surface">
          <div>
            <span class="dm-lbl font-mono">PROVINCE</span>
            <span class="dm-val">{{ activeDest.province || '-' }}</span>
          </div>
          <div>
            <span class="dm-lbl font-mono">DAILY BUDGET</span>
            <span class="dm-val font-mono">¥{{ activeDest.avg_daily_budget }}</span>
          </div>
          <div>
            <span class="dm-lbl font-mono">SEASONS</span>
            <span class="dm-val">{{ (activeDest.best_seasons || []).join('、') || '-' }}</span>
          </div>
        </div>

        <div class="drawer-subhead">
          <h4 class="font-serif">精选景点与交通路线</h4>
          <el-button v-if="auth.isAdmin" type="primary" size="small" @click="attrDialogVisible = true">
            添加景点
          </el-button>
        </div>

        <div v-for="attr in activeDest.attractions || []" :key="attr.id" class="attr-card luxury-surface">
          <div class="attr-head">
            <strong>{{ attr.name }}</strong>
            <span class="attr-price font-mono">
              {{ Number(attr.ticket_price) > 0 ? `¥${attr.ticket_price}` : 'FREE' }}
            </span>
          </div>
          <div class="attr-meta">
            <div>建议游玩 {{ attr.suggested_hours }}h · 开放时间 {{ attr.open_time || '全天' }}</div>
            <div>地址：{{ attr.address || '-' }}</div>
            <div>交通：{{ attr.transport_info || '-' }}</div>
          </div>
        </div>
      </template>
    </el-drawer>

    <el-dialog v-model="destDialogVisible" title="新增旅游目的地" width="500px">
      <el-form :model="destForm" label-width="92px">
        <el-form-item label="城市名称" required><el-input v-model="destForm.name" /></el-form-item>
        <el-form-item label="所属省份"><el-input v-model="destForm.province" /></el-form-item>
        <el-form-item label="分类">
          <el-select v-model="destForm.category" style="width: 100%">
            <el-option label="自然风光" value="nature" />
            <el-option label="历史人文" value="culture" />
            <el-option label="都市漫游" value="city" />
            <el-option label="海岛度假" value="island" />
            <el-option label="休闲度假" value="leisure" />
          </el-select>
        </el-form-item>
        <el-form-item label="日均预算">
          <el-input-number v-model="destForm.avg_daily_budget" :min="100" :step="50" />
        </el-form-item>
        <el-form-item label="精选热门"><el-switch v-model="destForm.is_hot" /></el-form-item>
        <el-form-item label="简介"><el-input v-model="destForm.description" type="textarea" :rows="3" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="destDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreateDest">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="attrDialogVisible" title="新增景点" width="500px">
      <el-form :model="attrForm" label-width="92px">
        <el-form-item label="景点名称" required><el-input v-model="attrForm.name" /></el-form-item>
        <el-form-item label="门票(元)"><el-input-number v-model="attrForm.ticket_price" :min="0" /></el-form-item>
        <el-form-item label="建议时长"><el-input-number v-model="attrForm.suggested_hours" :min="0.5" :step="0.5" /></el-form-item>
        <el-form-item label="开放时间"><el-input v-model="attrForm.open_time" placeholder="如 08:30-17:30" /></el-form-item>
        <el-form-item label="交通路线"><el-input v-model="attrForm.transport_info" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="attrDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreateAttr">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import {
  adminCreateAttractionApi,
  adminCreateDestinationApi,
  fetchDestinationDetailApi,
  fetchDestinationsApi,
  type DestinationItem
} from '@/api/phase1'

const auth = useAuthStore()
const loading = ref(false)
const keyword = ref('')
const category = ref('')
const hotOnly = ref(false)
const destinations = ref<DestinationItem[]>([])
const drawerVisible = ref(false)
const activeDest = ref<DestinationItem | null>(null)
const destDialogVisible = ref(false)
const attrDialogVisible = ref(false)

const destForm = reactive({
  name: '',
  province: '',
  category: 'nature' as DestinationItem['category'],
  avg_daily_budget: 500,
  is_hot: false,
  description: ''
})

const attrForm = reactive({
  name: '',
  ticket_price: 0,
  suggested_hours: 2,
  open_time: '',
  transport_info: ''
})

function categoryLabel(cat: string) {
  const map: Record<string, string> = {
    nature: '自然风光',
    culture: '历史人文',
    city: '都市漫游',
    island: '海岛度假',
    leisure: '休闲度假'
  }
  return map[cat] || cat
}

async function loadDestinations() {
  loading.value = true
  try {
    const res = await fetchDestinationsApi({
      keyword: keyword.value || undefined,
      category: category.value || undefined,
      hot_only: hotOnly.value
    })
    destinations.value = res.data
  } finally {
    loading.value = false
  }
}

async function openDetail(id: number) {
  const res = await fetchDestinationDetailApi(id)
  activeDest.value = res.data
  drawerVisible.value = true
}

async function handleCreateDest() {
  if (!destForm.name) {
    ElMessage.warning('请填写目的地名称')
    return
  }
  await adminCreateDestinationApi({ ...destForm, best_seasons: ['春', '秋'], tags: [] })
  ElMessage.success('目的地已添加')
  destDialogVisible.value = false
  destForm.name = ''
  await loadDestinations()
}

async function handleCreateAttr() {
  if (!activeDest.value || !attrForm.name) return
  await adminCreateAttractionApi(activeDest.value.id, { ...attrForm, tags: [] })
  ElMessage.success('景点已添加')
  attrDialogVisible.value = false
  attrForm.name = ''
  await openDetail(activeDest.value.id)
}

onMounted(loadDestinations)
</script>

<style scoped>
.gallery-page {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.gallery-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 16px;
}

.g-kicker {
  font-size: 10.5px;
  letter-spacing: 0.12em;
  color: var(--color-accent);
}

.g-title {
  margin: 6px 0 0;
  font-size: 28px;
  font-weight: 600;
  color: #111111;
}

.g-controls {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.gallery-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.gallery-card {
  cursor: pointer;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.gallery-card.is-featured-span {
  grid-column: span 2;
}

.art-cover {
  position: relative;
  height: 148px;
  padding: 18px 22px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  color: #f6f5f2;
  overflow: hidden;
}

/* Muted organic architectural tones (no loud neon) */
.tone-nature {
  background: radial-gradient(circle at 80% 20%, #344e41 0%, #1d2d25 100%);
}
.tone-culture {
  background: radial-gradient(circle at 80% 20%, #5c3d2e 0%, #2b1d16 100%);
}
.tone-city {
  background: radial-gradient(circle at 80% 20%, #2f3542 0%, #16181d 100%);
}
.tone-island {
  background: radial-gradient(circle at 80% 20%, #264653 0%, #15262e 100%);
}
.tone-leisure {
  background: radial-gradient(circle at 80% 20%, #4a443f 0%, #211f1d 100%);
}

.contour-svg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.cover-top {
  position: relative;
  z-index: 1;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 10.5px;
  letter-spacing: 0.08em;
  color: rgba(246, 245, 242, 0.72);
}

.cover-badge {
  padding: 2px 8px;
  border-radius: 999px;
  border: 1px solid rgba(214, 182, 130, 0.45);
  color: #e6cba0;
  font-size: 9.5px;
}

.cover-bottom {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: baseline;
  gap: 10px;
}

.cover-city {
  margin: 0;
  font-size: 28px;
  font-weight: 600;
  color: #ffffff;
  line-height: 1.1;
}

.cover-prov {
  font-size: 12.5px;
  color: rgba(246, 245, 242, 0.76);
}

.card-body {
  padding: 20px 22px 22px;
  display: flex;
  flex-direction: column;
  flex: 1;
}

.dest-desc {
  margin: 0 0 16px;
  font-size: 13px;
  color: var(--color-muted-foreground);
  line-height: 1.65;
  flex: 1;
}

.tag-row {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 18px;
}

.micro-tag {
  font-size: 11.5px;
  padding: 3px 9px;
  border-radius: 999px;
  background: var(--color-surface-subtle);
  border: 1px solid rgba(23, 23, 23, 0.07);
  color: var(--color-muted-foreground);
}

.card-foot {
  padding-top: 14px;
  border-top: 1px solid rgba(23, 23, 23, 0.06);
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
}

.foot-col {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.align-right {
  text-align: right;
}

.foot-k {
  font-size: 9.5px;
  letter-spacing: 0.08em;
  color: var(--color-subtle-foreground);
}

.foot-price {
  font-size: 15px;
  font-weight: 600;
  color: var(--color-accent);
}

.foot-season {
  font-size: 12.5px;
  color: #171717;
}

.drawer-desc {
  margin: 0 0 18px;
  color: var(--color-muted-foreground);
  font-size: 13.5px;
  line-height: 1.7;
}

.drawer-meta {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  padding: 16px;
  margin-bottom: 22px;
}

.drawer-meta > div {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.dm-lbl {
  font-size: 10px;
  letter-spacing: 0.08em;
  color: var(--color-subtle-foreground);
}

.dm-val {
  font-size: 13px;
  font-weight: 600;
  color: #171717;
}

.drawer-subhead {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

.drawer-subhead h4 {
  margin: 0;
  font-size: 17px;
  color: #111111;
}

.attr-card {
  padding: 16px 18px;
  margin-bottom: 12px;
}

.attr-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.attr-price {
  font-size: 11.5px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--color-accent-soft);
  color: var(--color-accent);
}

.attr-meta {
  font-size: 12.5px;
  color: var(--color-muted-foreground);
  display: flex;
  flex-direction: column;
  gap: 4px;
}

@media (max-width: 1040px) {
  .gallery-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .gallery-card.is-featured-span {
    grid-column: span 2;
  }
}

@media (max-width: 680px) {
  .gallery-grid {
    grid-template-columns: 1fr;
  }
  .gallery-card.is-featured-span {
    grid-column: span 1;
  }
}
</style>
