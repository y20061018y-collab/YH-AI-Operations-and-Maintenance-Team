<script setup>
import { onMounted, ref, nextTick, watch } from 'vue'
import { storeToRefs } from 'pinia'
import { getViralStats } from '../api'
import { useBarChart, useDonutChart, useHeatmapChart } from '../composables/useCharts'
import { useFiltersStore } from '../stores/filters'

const filtersStore = useFiltersStore()
const { params: filterParams } = storeToRefs(filtersStore)

const stats = ref(null)
const wordcloudEl = ref(null)
const donutEl = ref(null)
const heatmapEl = ref(null)
const contentTypeEl = ref(null)

async function load() {
  const { data } = await getViralStats(filterParams.value)
  stats.value = data
  await nextTick()
  useBarChart(wordcloudEl.value, data.keywords.map((k) => ({ name: k.keyword, value: k.count })))
  useDonutChart(donutEl.value, data.styles)
  useHeatmapChart(heatmapEl.value, data.publish_heatmap)
  useBarChart(contentTypeEl.value, data.content_types)
}

onMounted(load)
watch(filterParams, load, { deep: true })
</script>

<template>
  <div v-if="stats">
    <div style="display: grid; grid-template-columns: 2fr 1fr 1fr; gap: 16px">
      <div class="panel-card" style="grid-column: span 2; min-height: 360px">
        <div class="panel-header"><span>☁️ 热门标题关键词</span></div>
        <div class="panel-body"><div ref="wordcloudEl" style="width: 100%; height: 320px"></div></div>
      </div>
      <div class="panel-card">
        <div class="panel-header"><span>🎨 热门图片风格占比</span></div>
        <div class="panel-body"><div ref="donutEl" style="width: 100%; height: 280px"></div></div>
      </div>
      <div class="panel-card" style="grid-column: span 2">
        <div class="panel-header"><span>🕐 热门发布时间分布</span></div>
        <div class="panel-body"><div ref="heatmapEl" style="width: 100%; height: 280px"></div></div>
      </div>
      <div class="panel-card">
        <div class="panel-header"><span>📊 热门内容类型排行</span></div>
        <div class="panel-body"><div ref="contentTypeEl" style="width: 100%; height: 280px"></div></div>
      </div>
      <div class="panel-card" style="grid-column: 1 / -1">
        <div class="panel-header"><span>🔗 关键词 × 风格 交叉分析 TOP5</span></div>
        <div style="overflow-x: auto">
          <table class="data-table">
            <thead>
              <tr><th>关键词</th><th>图片风格</th><th>内容数量</th><th>平均互动量</th><th>爆款率</th></tr>
            </thead>
            <tbody>
              <tr v-for="cr in stats.cross_data" :key="cr.keyword + cr.style">
                <td><span class="tag-chip blue">{{ cr.keyword }}</span></td>
                <td><span class="tag-chip">{{ cr.style }}</span></td>
                <td style="font-family: var(--font-number)">{{ cr.count }}</td>
                <td style="font-family: var(--font-number); font-weight: 600">{{ cr.avg.toLocaleString() }}</td>
                <td><span :style="{ color: cr.rate >= 30 ? 'var(--viral)' : 'var(--text-secondary)', fontWeight: 600 }">{{ cr.rate }}%</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>
