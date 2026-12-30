<template>
  <div ref="chartRef" class="radar-box" />
</template>

<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps<{
  nickname: string
  timeScore: number
  budgetScore: number
  interestScore: number
  habitScore: number
}>()

const chartRef = ref<HTMLDivElement | null>(null)
let chart: echarts.ECharts | null = null

function renderChart() {
  if (!chartRef.value) return
  if (!chart) {
    chart = echarts.init(chartRef.value)
  }
  chart.setOption({
    tooltip: { trigger: 'item' },
    radar: {
      radius: '66%',
      indicator: [
        { name: '时间重合度', max: 100 },
        { name: '预算兼容度', max: 100 },
        { name: '兴趣相似度', max: 100 },
        { name: '习惯与人格', max: 100 }
      ],
      axisName: { color: '#404040', fontSize: 12 },
      splitArea: { areaStyle: { color: ['#ffffff', '#faf9f7'] } }
    },
    series: [
      {
        type: 'radar',
        data: [
          {
            value: [props.timeScore, props.budgetScore, props.interestScore, props.habitScore],
            name: `${props.nickname} · 四维匹配度`,
            areaStyle: { color: 'rgba(154, 107, 38, 0.22)' },
            lineStyle: { color: '#9a6b26', width: 2 },
            itemStyle: { color: '#171717' }
          }
        ]
      }
    ]
  })
}

onMounted(renderChart)
watch(() => [props.nickname, props.timeScore, props.budgetScore, props.interestScore, props.habitScore], renderChart)
onBeforeUnmount(() => {
  chart?.dispose()
  chart = null
})
</script>

<style scoped>
.radar-box {
  width: 100%;
  height: 280px;
}
</style>
