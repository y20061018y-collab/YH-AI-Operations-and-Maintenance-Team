<script setup>
import { onMounted, ref } from 'vue'
import { getAssets } from '../api'

const assetTab = ref('templates')
const assets = ref([])
const tabs = [
  { k: 'templates', v: '标题模板' },
  { k: 'keyword-combos', v: '关键词组合' },
  { k: 'image-refs', v: '图片风格参考' },
  { k: 'copywriting', v: '营销话术' },
]

async function load() {
  const { data } = await getAssets({ asset_type: assetTab.value })
  assets.value = data
}

function copyText(text) {
  navigator.clipboard?.writeText(text)
  alert('已复制')
}

onMounted(load)
</script>

<template>
  <div>
    <div style="display: inline-flex; gap: 4px; background: #f5f6f8; border-radius: 6px; padding: 2px; margin-bottom: 16px">
      <button
        v-for="t in tabs"
        :key="t.k"
        @click="assetTab = t.k; load()"
        :style="{
          padding: '6px 14px',
          borderRadius: '4px',
          border: 'none',
          cursor: 'pointer',
          fontSize: '12px',
          background: assetTab === t.k ? '#fff' : 'transparent',
          color: assetTab === t.k ? 'var(--brand)' : 'var(--text-secondary)',
          fontWeight: assetTab === t.k ? 600 : 400,
        }"
      >
        {{ t.v }}
      </button>
    </div>

    <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px">
      <div class="panel-card" v-for="tpl in assets" :key="tpl.id">
        <div class="panel-body">
          <div style="display: flex; justify-content: space-between; align-items: flex-start">
            <div style="font-weight: 700; color: var(--brand); margin-bottom: 8px">{{ tpl.formula || tpl.content }}</div>
            <button style="border: none; background: none; cursor: pointer" @click="copyText((tpl.examples || [])[0] || tpl.content)">📋</button>
          </div>
          <div style="font-size: 12px; color: var(--text-secondary); margin-bottom: 8px">示例：</div>
          <div v-for="(ex, ei) in tpl.examples" :key="ei" style="font-size: 13px; padding: 6px 0; border-bottom: 1px solid #f5f6f8">"{{ ex }}"</div>
          <div style="margin-top: 8px; font-size: 11px; color: var(--text-disabled)">来源：{{ tpl.source }}</div>
        </div>
      </div>
    </div>
  </div>
</template>
