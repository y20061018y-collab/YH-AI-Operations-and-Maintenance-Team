<script setup>
import { onMounted, ref, nextTick, watch } from 'vue'
import { storeToRefs } from 'pinia'
import { getTrendStats } from '../api'
import { useMultiTrendChart } from '../composables/useCharts'
import { useFiltersStore } from '../stores/filters'

const filtersStore = useFiltersStore()
const { params: filterParams } = storeToRefs(filtersStore)

const stats = ref(null)
const multiTrendEl = ref(null)

async function load() {
  const { data } = await getTrendStats(filterParams.value)
  stats.value = data
  await nextTick()
  useMultiTrendChart(multiTrendEl.value, data.series)
}

onMounted(load)
watch(filterParams, load, { deep: true })
</script>

<template>
  <div v-if="stats">
    <div style="display: grid; grid-template-columns: 2fr 1fr; gap: 20px; margin-bottom: 20px">
      <div class="panel-card">
        <div class="panel-header"><span>📈 多关键词增长率对比</span></div>
        <div class="panel-body"><div ref="multiTrendEl" style="width: 100%; height: 380px"></div></div>
      </div>
      <div style="display: flex; flex-direction: column; gap: 16px">
        <div class="panel-card" style="flex: 1">
          <div class="panel-header"><span>🚀 上升最快 TOP5</span></div>
          <div class="panel-body">
            <div v-for="r in stats.rising" :key="r.k" style="display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #f5f6f8">
              <span>{{ r.k }}</span>
              <span style="color: #00B578; font-family: var(--font-number); font-weight: 600">↑ {{ r.g }}%</span>
            </div>
          </div>
        </div>
        <div class="panel-card" style="flex: 1">
          <div class="panel-header"><span>📉 热度下降 TOP5</span></div>
          <div class="panel-body">
            <div v-for="f in stats.falling" :key="f.k" style="display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #f5f6f8">
              <span>{{ f.k }}</span>
              <span style="color: var(--text-disabled); font-family: var(--font-number); font-weight: 600">↓ {{ Math.abs(f.g) }}%</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px">
      <div class="panel-card" v-for="tc in stats.cards" :key="tc.k">
        <div class="panel-body">
          <div style="display: flex; justify-content: space-between; align-items: center">
            <span style="font-weight: 600">{{ tc.k }}</span>
            <span :style="{ color: tc.g > 0 ? '#00B578' : 'var(--text-disabled)', fontSize: '12px', fontWeight: 600 }">{{ tc.g > 0 ? '▲' : '▼' }} {{ Math.abs(tc.g) }}%</span>
          </div>
          <div style="margin-top: 8px; font-family: var(--font-number); font-size: 20px; font-weight: 600">{{ tc.heat.toLocaleString() }}</div>
          <div style="font-size: 12px; color: var(--text-secondary)">当前热度值</div>
          <div style="margin-top: 8px; background: var(--bg-page); border-radius: 4px; height: 40px; display: flex; align-items: flex-end; gap: 2px; padding: 4px 2px">
            <div v-for="(v, vi) in tc.spark" :key="vi" :style="{ flex: 1, height: (v / 100 * 32) + 'px', background: 'var(--brand)', borderRadius: '2px', opacity: 0.3 + vi / tc.spark.length * 0.7 }"></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
