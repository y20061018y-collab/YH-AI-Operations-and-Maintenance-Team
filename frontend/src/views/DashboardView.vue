<script setup>
import { onMounted, ref, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { storeToRefs } from 'pinia'
import { getOverview, getTrend, getTopKeywords, getViralList } from '../api'
import { useTrendChart, useKeywordChart } from '../composables/useCharts'
import { useFiltersStore } from '../stores/filters'

const router = useRouter()
const filtersStore = useFiltersStore()
const { params: filterParams } = storeToRefs(filtersStore)
const overview = ref(null)
const trendRange = ref(30)
const trendData = ref([])
const keywords = ref([])
const topViral = ref([])
const trendEl = ref(null)
const keywordEl = ref(null)
let trendChart
let keywordChart

async function load() {
  const filters = filterParams.value
  const [ov, trend, kws, viral] = await Promise.all([
    getOverview(filters),
    getTrend(trendRange.value, filters),
    getTopKeywords(filters),
    getViralList(filters),
  ])
  overview.value = ov.data
  trendData.value = trend.data
  keywords.value = kws.data
  topViral.value = viral.data
  await nextTick()
  renderCharts()
}

function renderCharts() {
  trendChart?.dispose()
  keywordChart?.dispose()
  trendChart = useTrendChart(trendEl.value, trendData.value)
  keywordChart = useKeywordChart(keywordEl.value, keywords.value)
}

function openDetail(item) {
  router.push(`/content/${item.id}`)
}

function formatDate(value) {
  if (!value) return '-'
  return String(value).slice(0, 10)
}

watch(trendRange, load)
watch(filterParams, load, { deep: true })
onMounted(load)
</script>

<template>
  <div v-if="overview">
    <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 20px">
      <div class="stat-card" @click="router.push('/content')">
        <div class="stat-label">采集内容总数</div>
        <div class="stat-value">{{ overview.total_content.toLocaleString() }}</div>
        <div class="stat-change up">▲ {{ overview.total_change }}</div>
      </div>
      <div class="stat-card" @click="router.push('/content')">
        <div class="stat-label">爆款内容数量</div>
        <div class="stat-value">{{ overview.viral_count.toLocaleString() }}</div>
        <div class="stat-change up">▲ {{ overview.viral_rate }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">平均互动量</div>
        <div class="stat-value">{{ overview.avg_engagement.toLocaleString() }}</div>
        <div class="stat-change up">▲ {{ overview.engagement_change }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">高互动内容占比</div>
        <div class="stat-value">{{ overview.high_engagement_rate }}%</div>
        <div class="stat-change down">▼ {{ overview.high_rate_change }}</div>
      </div>
    </div>

    <div style="display: grid; grid-template-columns: 2fr 1fr; gap: 20px; margin-bottom: 20px">
      <div class="panel-card">
        <div class="panel-header">
          <span>📈 互动量趋势</span>
          <div style="display: flex; gap: 4px; background: #f5f6f8; border-radius: 6px; padding: 2px">
            <button
              v-for="d in [{ label: '7天', value: 7 }, { label: '30天', value: 30 }, { label: '90天', value: 90 }]"
              :key="d.value"
              @click="trendRange = d.value"
              :style="{
                padding: '4px 12px',
                borderRadius: '4px',
                border: 'none',
                cursor: 'pointer',
                fontSize: '12px',
                background: trendRange === d.value ? '#fff' : 'transparent',
                color: trendRange === d.value ? 'var(--brand)' : 'var(--text-secondary)',
                fontWeight: trendRange === d.value ? 600 : 400,
              }"
            >
              {{ d.label }}
            </button>
          </div>
        </div>
        <div class="panel-body"><div ref="trendEl" style="width: 100%; height: 340px"></div></div>
      </div>
      <div class="panel-card">
        <div class="panel-header"><span>🏆 热门关键词 TOP10</span></div>
        <div class="panel-body"><div ref="keywordEl" style="width: 100%; height: 340px"></div></div>
      </div>
    </div>

    <div class="panel-card">
      <div class="panel-header"><span>🔥 爆款内容排行榜</span><span style="font-size: 12px; color: var(--text-disabled)">本周</span></div>
      <div style="overflow-x: auto">
        <table class="data-table">
          <thead>
            <tr>
              <th>#</th><th>标题</th><th>作者</th><th>互动量</th><th>热度</th><th>发布时间</th><th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(item, i) in topViral" :key="item.id" class="viral-row" style="cursor: pointer" @click="openDetail(item)">
              <td>{{ i + 1 }}</td>
              <td><div style="max-width: 320px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap">{{ item.title }}</div></td>
              <td>{{ item.author }}</td>
              <td style="font-family: var(--font-number); font-weight: 600">{{ item.engagement.toLocaleString() }}</td>
              <td>
                <div style="display: flex; align-items: center; gap: 8px">
                  <div class="score-bar" style="width: 80px">
                    <div class="score-bar-fill" :style="{ width: item.score + '%', background: item.score >= 80 ? 'var(--viral)' : 'var(--brand)' }"></div>
                  </div>
                  <span style="font-family: var(--font-number); font-size: 12px; font-weight: 600">{{ item.score }}</span>
                </div>
              </td>
              <td>{{ formatDate(item.published_at || item.crawled_at) }}</td>
              <td><button style="border: none; background: none; color: var(--brand); cursor: pointer" @click.stop="openDetail(item)">分析</button></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
