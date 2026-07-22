<script setup>
import { onMounted, ref } from 'vue'
import { createExport, getExportHistory } from '../api'

const expType = ref('excel')
const expScope = ref('all')
const expModules = ref(['content', 'image', 'viral'])
const expLoading = ref(false)
const exportDone = ref(false)
const history = ref([])

const moduleOptions = [
  { k: 'content', v: 'Sheet1: 内容采集库' },
  { k: 'image', v: 'Sheet2: 图片分析' },
  { k: 'viral', v: 'Sheet3: AI爆款分析' },
]
const moduleLabels = { content: '📊 内容采集库', image: '🖼️ 图片分析', viral: '🔥 AI爆款分析' }

async function loadHistory() {
  const { data } = await getExportHistory()
  history.value = data
}

async function doExport() {
  expLoading.value = true
  try {
    await createExport({
      export_type: expType.value,
      scope: expScope.value,
      modules: expModules.value,
    })
    exportDone.value = true
    setTimeout(() => { exportDone.value = false }, 3000)
    await loadHistory()
  } finally {
    expLoading.value = false
  }
}

function formatSize(size) {
  if (size > 1024 * 1024) return `${(size / 1024 / 1024).toFixed(1)} MB`
  return `${(size / 1024).toFixed(1)} KB`
}

function download(id) {
  window.open(`/api/export/download/${id}`, '_blank')
}

onMounted(loadHistory)
</script>

<template>
  <div class="wizard-layout">
    <div class="panel-card">
      <div class="panel-header"><span>📥 报告配置</span></div>
      <div class="panel-body">
        <div style="margin-bottom: 16px">
          <div style="font-weight: 600; margin-bottom: 8px">报告类型</div>
          <label style="display: flex; gap: 6px; margin-bottom: 6px"><input type="radio" value="excel" v-model="expType" /> Excel 数据表 (.xlsx)</label>
          <label style="display: flex; gap: 6px"><input type="radio" value="pdf" v-model="expType" /> PDF 图文报告 (.pdf)</label>
        </div>
        <div style="margin-bottom: 16px">
          <div style="font-weight: 600; margin-bottom: 8px">内容范围</div>
          <label style="display: flex; gap: 6px; margin-bottom: 6px"><input type="radio" value="all" v-model="expScope" /> 全部内容</label>
          <label style="display: flex; gap: 6px"><input type="radio" value="viral" v-model="expScope" /> 仅爆款内容</label>
        </div>
        <div style="margin-bottom: 16px">
          <div style="font-weight: 600; margin-bottom: 8px">包含模块</div>
          <label v-for="mod in moduleOptions" :key="mod.k" style="display: flex; gap: 6px; margin-bottom: 8px">
            <input type="checkbox" :value="mod.k" v-model="expModules" /> {{ mod.v }}
          </label>
        </div>
        <button class="btn-primary" style="width: 100%; height: 36px" :disabled="expLoading" @click="doExport">
          {{ expLoading ? '⏳ 生成中...' : '📥 生成报告' }}
        </button>
      </div>
    </div>

    <div class="panel-card">
      <div class="panel-header"><span>📄 结构预览</span></div>
      <div class="panel-body" style="font-size: 13px; color: var(--text-secondary); line-height: 2">
        <div style="display: flex; gap: 8px; margin-bottom: 12px">
          <span v-for="m in expModules" :key="m" class="tag-chip">{{ moduleLabels[m] || m }}</span>
        </div>
        <div v-if="expModules.includes('content')">
          <div style="font-weight: 600; color: var(--text-primary)">Sheet 1: 内容采集库</div>
          <div>· 标题 · 作者 · 链接 · 发布时间 · 点赞 · 收藏 · 评论 · 热度评分</div>
        </div>
        <div v-if="expModules.includes('image')" style="margin-top: 12px">
          <div style="font-weight: 600; color: var(--text-primary)">Sheet 2: 图片分析</div>
        </div>
        <div v-if="expModules.includes('viral')" style="margin-top: 12px">
          <div style="font-weight: 600; color: var(--text-primary)">Sheet 3: AI爆款分析</div>
        </div>
      </div>
    </div>
  </div>

  <div class="panel-card" style="margin-top: 20px">
    <div class="panel-header"><span>📋 导出历史</span></div>
    <table class="data-table">
      <thead><tr><th>文件名</th><th>生成时间</th><th>文件大小</th><th>操作</th></tr></thead>
      <tbody>
        <tr v-for="h in history" :key="h.id">
          <td>📎 {{ h.filename }}</td>
          <td>{{ String(h.created_at).slice(0, 19).replace('T', ' ') }}</td>
          <td>{{ formatSize(h.file_size) }}</td>
          <td><button style="border: none; background: none; color: var(--brand); cursor: pointer" @click="download(h.id)">重新下载</button></td>
        </tr>
      </tbody>
    </table>
  </div>

  <div v-if="exportDone" style="position: fixed; top: 80px; right: 40px; background: #fff; border: 1px solid var(--border-light); border-radius: 12px; padding: 14px 20px; box-shadow: 0 4px 20px rgba(0,0,0,0.1); z-index: 200">
    ✓ 报告已生成
  </div>
</template>
