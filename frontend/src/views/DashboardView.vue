<template>
  <div class="bento-page">
    <!-- Top Editorial Statement -->
    <section class="bezel-frame">
      <div class="hero-panel">
        <div class="hero-copy">
          <div class="kicker font-mono">
            <span>TRAVELCOMPANION · 2027 EDITION</span>
            <span class="kicker-sep">/</span>
            <span>LLM + MULTI-CONSTRAINT OPTIMIZATION</span>
          </div>
          <h1 class="hero-heading font-serif">
            与节奏同频的旅伴一起，<br />
            把每一次出发都做成精致的协同作品。
          </h1>
          <p class="hero-sub">
            从自然语言需求解析、四维画像匹配到多约束智能组队、AI 行程规划与 AA 费用结算，完整打通结伴旅行全链路。
          </p>
          <div class="hero-cta">
            <el-button type="primary" size="large" @click="router.push('/plans')">
              <span>探索旅行计划广场</span>
              <el-icon class="el-icon--right"><ArrowRight /></el-icon>
            </el-button>
            <el-button plain size="large" @click="router.push('/destinations')">
              浏览目的地画廊
            </el-button>
            <el-button plain size="large" @click="router.push('/profile')">
              配置旅行画像
            </el-button>
          </div>
        </div>

        <div class="hero-obsidian">
          <div class="obs-top font-mono">
            <span>SYSTEM TELEMETRY</span>
            <span class="obs-live">
              <span class="pulse-dot" />
              {{ apiOnline ? 'ONLINE' : 'STANDBY' }}
            </span>
          </div>
          <div class="obs-big">
            <span class="obs-num font-serif">14</span>
            <span class="obs-caption">核心业务模块 · 20 张规范数据表</span>
          </div>
          <div class="obs-divider" />
          <div class="obs-rows font-mono">
            <div class="obs-row">
              <span>API ENGINE</span>
              <span>FastAPI :8000</span>
            </div>
            <div class="obs-row">
              <span>DATABASE</span>
              <span>{{ health?.database.connected ? health.database.detail : 'MySQL 5.7' }}</span>
            </div>
            <div class="obs-row">
              <span>LLM MODEL</span>
              <span>{{ health?.deepseek.model || 'deepseek-chat' }}</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Asymmetric 12-Column Bento Grid -->
    <section class="bento-grid">
      <!-- Left 7 cols: Workflow Loop -->
      <div class="bento-col-7 luxury-surface workflow-card">
        <div class="card-kicker">
          <span class="font-mono">01 · CLOSED-LOOP ARCHITECTURE</span>
          <el-button plain size="small" :loading="loading" @click="loadHealth">
            <el-icon><Refresh /></el-icon>
            <span>刷新诊断</span>
          </el-button>
        </div>
        <h2 class="card-heading font-serif">结伴旅行智能协同闭环</h2>
        <p class="card-desc">
          系统按六步业务闭环组织，确保从“模糊想法”到“成团出行与评价沉淀”全程可解释、可协商。
        </p>

        <div class="loop-grid">
          <div class="loop-step is-ready" @click="router.push('/plans')">
            <span class="step-no font-mono">01</span>
            <div class="step-title">需求发布与画像</div>
            <div class="step-sub">假期时间 · 预算区间 · 兴趣标签</div>
          </div>
          <div class="loop-step">
            <span class="step-no font-mono">02</span>
            <div class="step-title">DeepSeek 语义解析</div>
            <div class="step-sub">自然语言 → 结构化约束 JSON</div>
          </div>
          <div class="loop-step">
            <span class="step-no font-mono">03</span>
            <div class="step-title">四维伙伴推荐</div>
            <div class="step-sub">时间 / 预算 / 兴趣 / 习惯雷达图</div>
          </div>
          <div class="loop-step">
            <span class="step-no font-mono">04</span>
            <div class="step-title">多约束智能组队</div>
            <div class="step-sub">最大化群体整体兼容性</div>
          </div>
          <div class="loop-step">
            <span class="step-no font-mono">05</span>
            <div class="step-title">AI 行程与协商</div>
            <div class="step-sub">冲突预警 · 方案投票 · AA 结算</div>
          </div>
          <div class="loop-step">
            <span class="step-no font-mono">06</span>
            <div class="step-title">安全信用与复盘</div>
            <div class="step-sub">互评信用分 · 平台统计看板</div>
          </div>
        </div>
      </div>

      <!-- Right 5 cols: Stacked Live Diagnostics + Milestones -->
      <div class="bento-col-5">
        <div class="luxury-surface diag-card">
          <div class="card-kicker font-mono">02 · LIVE HEALTH CHECK</div>
          <div class="diag-list">
            <div class="diag-row">
              <div>
                <div class="diag-title">后端 RESTful API</div>
                <div class="diag-sub">FastAPI + SQLAlchemy 2.x</div>
              </div>
              <span class="status-badge" :class="apiOnline ? 'is-ok' : 'is-err'">
                {{ apiOnline ? '已联通' : '未连接' }}
              </span>
            </div>
            <div class="diag-row">
              <div>
                <div class="diag-title">MySQL 5.7 数据持久化</div>
                <div class="diag-sub font-mono">{{ health?.database.detail || 'travel_companion' }}</div>
              </div>
              <span class="status-badge" :class="health?.database.connected ? 'is-ok' : 'is-warn'">
                {{ health?.database.connected ? '正常' : '待配置' }}
              </span>
            </div>
            <div class="diag-row">
              <div>
                <div class="diag-title">DeepSeek API 通道</div>
                <div class="diag-sub font-mono">{{ health?.deepseek.model || 'deepseek-chat' }}</div>
              </div>
              <span class="status-badge" :class="health?.deepseek.configured ? 'is-ok' : 'is-muted'">
                {{ health?.deepseek.configured ? '已就绪' : '待填 Key' }}
              </span>
            </div>
          </div>
        </div>

        <div class="luxury-surface milestone-card">
          <div class="card-kicker font-mono">03 · DELIVERY MILESTONES</div>
          <div class="ms-track">
            <div class="ms-item is-done">
              <span class="ms-dot" />
              <span class="ms-label">Phase 0 · 架构与 20 表建库</span>
              <span class="ms-tag font-mono">DONE</span>
            </div>
            <div class="ms-item is-done">
              <span class="ms-dot" />
              <span class="ms-label">Phase 1 · 5 个基础业务模块</span>
              <span class="ms-tag font-mono">DONE</span>
            </div>
            <div class="ms-item is-next">
              <span class="ms-dot" />
              <span class="ms-label">Phase 2 · AI 解析与多约束算法</span>
              <span class="ms-tag font-mono">NEXT</span>
            </div>
            <div class="ms-item">
              <span class="ms-dot" />
              <span class="ms-label">Phase 4 · AI 行程与协同闭环</span>
              <span class="ms-tag font-mono">QUEUE</span>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { fetchHealth, type HealthData } from '@/api/health'

const router = useRouter()
const loading = ref(false)
const apiOnline = ref(false)
const health = ref<HealthData | null>(null)

async function loadHealth() {
  loading.value = true
  try {
    const res = await fetchHealth()
    health.value = res.data
    apiOnline.value = true
  } catch {
    apiOnline.value = false
    health.value = null
  } finally {
    loading.value = false
  }
}

onMounted(loadHealth)
</script>

<style scoped>
.bento-page {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.hero-panel {
  background: #ffffff;
  border-radius: 19px;
  border: 1px solid rgba(23, 23, 23, 0.06);
  padding: 36px 38px;
  display: grid;
  grid-template-columns: 1.5fr 0.95fr;
  gap: 32px;
  align-items: stretch;
}

.kicker {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 11px;
  letter-spacing: 0.1em;
  color: var(--color-accent);
  margin-bottom: 18px;
}

.kicker-sep {
  opacity: 0.4;
}

.hero-heading {
  margin: 0 0 16px;
  font-size: 34px;
  line-height: 1.28;
  font-weight: 600;
  color: #111111;
  letter-spacing: -0.025em;
}

.hero-sub {
  margin: 0 0 28px;
  font-size: 14.5px;
  line-height: 1.75;
  color: var(--color-muted-foreground);
  max-width: 560px;
}

.hero-cta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.hero-obsidian {
  background: radial-gradient(circle at top right, #272522 0%, #141413 65%);
  color: #f6f5f2;
  border-radius: 16px;
  padding: 24px 26px;
  border: 1px solid rgba(255, 255, 255, 0.08);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.12);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.obs-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 10.5px;
  letter-spacing: 0.1em;
  color: #9e9d96;
}

.obs-live {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: #d6b682;
}

.pulse-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #4ade80;
  box-shadow: 0 0 0 3px rgba(74, 222, 128, 0.2);
}

.obs-big {
  margin: 22px 0 18px;
  display: flex;
  align-items: baseline;
  gap: 14px;
}

.obs-num {
  font-size: 52px;
  line-height: 1;
  color: #ffffff;
}

.obs-caption {
  font-size: 13px;
  color: #c7c6bf;
}

.obs-divider {
  height: 1px;
  background: linear-gradient(90deg, rgba(255, 255, 255, 0.14), transparent);
  margin-bottom: 16px;
}

.obs-rows {
  display: flex;
  flex-direction: column;
  gap: 9px;
  font-size: 11.5px;
}

.obs-row {
  display: flex;
  justify-content: space-between;
  color: #9e9d96;
}

.obs-row span:last-child {
  color: #ecebe6;
}

/* Asymmetric 12-Col Bento */
.bento-grid {
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  gap: 20px;
}

.bento-col-7 {
  grid-column: span 7;
  padding: 28px;
}

.bento-col-5 {
  grid-column: span 5;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.card-kicker {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 11px;
  letter-spacing: 0.09em;
  color: var(--color-subtle-foreground);
  margin-bottom: 12px;
}

.card-heading {
  margin: 0 0 6px;
  font-size: 21px;
  font-weight: 600;
  color: #111111;
}

.card-desc {
  margin: 0 0 22px;
  font-size: 13.5px;
  color: var(--color-muted-foreground);
}

.loop-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.loop-step {
  padding: 16px 18px;
  border-radius: 14px;
  background: var(--color-surface-subtle);
  border: 1px solid rgba(23, 23, 23, 0.06);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.9);
  transition: all 220ms ease;
}

.loop-step.is-ready {
  background: #ffffff;
  border-color: rgba(154, 107, 38, 0.28);
  cursor: pointer;
}

.loop-step.is-ready:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-sm);
}

.step-no {
  font-size: 11px;
  color: var(--color-accent);
  display: block;
  margin-bottom: 6px;
}

.step-title {
  font-size: 14px;
  font-weight: 600;
  color: #171717;
  margin-bottom: 3px;
}

.step-sub {
  font-size: 12px;
  color: var(--color-muted-foreground);
}

.diag-card,
.milestone-card {
  padding: 24px;
}

.diag-list {
  display: flex;
  flex-direction: column;
}

.diag-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 13px 0;
  border-bottom: 1px solid rgba(23, 23, 23, 0.06);
}

.diag-row:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.diag-title {
  font-size: 13.5px;
  font-weight: 600;
  color: #171717;
}

.diag-sub {
  font-size: 12px;
  color: var(--color-subtle-foreground);
  margin-top: 2px;
}

.status-badge {
  font-size: 11.5px;
  font-weight: 600;
  padding: 3px 10px;
  border-radius: 999px;
}

.status-badge.is-ok {
  background: var(--color-success-soft);
  color: var(--color-success);
}
.status-badge.is-warn {
  background: var(--color-accent-soft);
  color: var(--color-accent);
}
.status-badge.is-err {
  background: #fbf0ef;
  color: var(--color-destructive);
}
.status-badge.is-muted {
  background: var(--color-surface-muted);
  color: var(--color-muted-foreground);
}

.ms-track {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-top: 8px;
}

.ms-item {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 13px;
  color: var(--color-muted-foreground);
}

.ms-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #d4d4d0;
  flex-shrink: 0;
}

.ms-item.is-done {
  color: #171717;
  font-weight: 500;
}
.ms-item.is-done .ms-dot {
  background: var(--color-success);
}

.ms-item.is-next {
  color: var(--color-accent);
  font-weight: 600;
}
.ms-item.is-next .ms-dot {
  background: var(--color-accent);
  box-shadow: 0 0 0 3px rgba(154, 107, 38, 0.2);
}

.ms-label {
  flex: 1;
}

.ms-tag {
  font-size: 10.5px;
  letter-spacing: 0.06em;
  opacity: 0.78;
}

@media (max-width: 980px) {
  .hero-panel {
    grid-template-columns: 1fr;
    padding: 26px 24px;
  }
  .bento-col-7,
  .bento-col-5 {
    grid-column: span 12;
  }
  .hero-heading {
    font-size: 26px;
  }
}

@media (max-width: 600px) {
  .loop-grid {
    grid-template-columns: 1fr;
  }
}
</style>
