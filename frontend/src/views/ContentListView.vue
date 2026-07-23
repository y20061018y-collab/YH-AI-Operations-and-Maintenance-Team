<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { storeToRefs } from 'pinia'
import { analyzeBatch, createCrawlTask, deleteContentsBatch, getContents, getCrawlTask, getKeywords, refreshContentsBatch } from '../api'
import { useFiltersStore } from '../stores/filters'

const router = useRouter()
const filtersStore = useFiltersStore()
const { params: filterParams } = storeToRefs(filtersStore)
const items = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 20
const keywords = ref([])
const selectedIds = ref([])
const showImport = ref(false)
const importQuery = ref('')
const importType = ref('keyword')
const importLimit = ref(20)
const importing = ref(false)
const deleting = ref(false)
const refreshing = ref(false)
const showDeleteConfirm = ref(false)
const filters = ref({ keyword: '', sortBy: 'engagement', viralOnly: false })

const totalPages = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))
const allSelected = computed(() => items.value.length > 0 && selectedIds.value.length === items.value.length)

async function load() {
  const { data } = await getContents({
    page: page.value,
    page_size: pageSize,
    keyword: filters.value.keyword || undefined,
    sort_by: filters.value.sortBy,
    viral_only: filters.value.viralOnly,
    ...filterParams.value,
  })
  items.value = data.items
  total.value = data.total
}

async function loadKeywords() {
  const { data } = await getKeywords()
  keywords.value = data
}

function toggleAll(e) {
  selectedIds.value = e.target.checked ? items.value.map((c) => c.id) : []
}

function toggleId(id) {
  const index = selectedIds.value.indexOf(id)
  if (index >= 0) selectedIds.value.splice(index, 1)
  else selectedIds.value.push(id)
}

function openDetail(item) {
  router.push(`/content/${item.id}`)
}

async function pollCrawlTask(taskId) {
  while (true) {
    const { data } = await getCrawlTask(taskId)
    if (data.status === 'completed') return data
    if (data.status === 'failed') throw new Error(data.error_msg || '采集失败')
    await new Promise((resolve) => setTimeout(resolve, 2000))
  }
}

async function startImport() {
  if (!importQuery.value.trim() || importing.value) return
  importing.value = true
  try {
    const { data } = await createCrawlTask({
      task_type: importType.value,
      query: importQuery.value.trim(),
      limit: importLimit.value,
    })
    showImport.value = false
    importQuery.value = ''
    await pollCrawlTask(data.id)
    await Promise.all([load(), loadKeywords()])
    alert('采集成功！')
  } catch (error) {
    alert(error.response?.data?.detail || error.message || '采集失败，请稍后重试')
  } finally {
    importing.value = false
  }
}

async function batchAnalyze() {
  if (!selectedIds.value.length) return
  await analyzeBatch(selectedIds.value)
  alert('批量分析任务已提交')
}

function openDeleteConfirm() {
  if (!selectedIds.value.length) return
  showDeleteConfirm.value = true
}

async function confirmDelete() {
  if (!selectedIds.value.length || deleting.value) return
  deleting.value = true
  try {
    const { data } = await deleteContentsBatch(selectedIds.value)
    showDeleteConfirm.value = false
    selectedIds.value = []
    if (page.value > 1 && items.value.length <= data.deleted) {
      page.value -= 1
    }
    await Promise.all([load(), loadKeywords()])
  } catch (error) {
    alert(error.response?.data?.detail || '删除失败，请稍后重试')
  } finally {
    deleting.value = false
  }
}

async function batchRefresh() {
  if (!selectedIds.value.length || refreshing.value) return
  refreshing.value = true
  try {
    const { data } = await refreshContentsBatch(selectedIds.value)
    await Promise.all([load(), loadKeywords()])
    alert(`已刷新 ${data.refreshed} 条内容的关键词`)
  } catch (error) {
    alert(error.response?.data?.detail || '刷新失败，请稍后重试')
  } finally {
    refreshing.value = false
  }
}

function formatDate(value) {
  if (!value) return '-'
  return String(value).slice(0, 10)
}

function getSourceUrl(item) {
  if (item.source_url) return item.source_url
  if (item.note_id) return `https://www.xiaohongshu.com/explore/${item.note_id}`
  return ''
}

onMounted(async () => {
  await Promise.all([load(), loadKeywords()])
})

watch(filterParams, () => {
  page.value = 1
  load()
}, { deep: true })
</script>

<template>
  <div class="panel-card">
    <div class="panel-header">
      <span>📋 内容采集库</span>
      <div style="display: flex; gap: 8px; flex-wrap: wrap; align-items: center">
        <select v-model="filters.keyword" class="input" @change="load">
          <option value="">全部关键词</option>
          <option v-for="kw in keywords" :key="kw" :value="kw">{{ kw }}</option>
        </select>
        <select v-model="filters.sortBy" class="input" @change="load">
          <option value="engagement">互动量 ↓</option>
          <option value="likes">点赞 ↓</option>
          <option value="time">发布时间 ↓</option>
          <option value="score">热度评分 ↓</option>
        </select>
        <label style="display: flex; align-items: center; gap: 6px; font-size: 12px; color: var(--text-secondary)">
          <input type="checkbox" v-model="filters.viralOnly" @change="load" />仅爆款
        </label>
        <button class="btn-primary" :disabled="importing" @click="showImport = true">{{ importing ? '采集中...' : '📥 导入数据' }}</button>
        <button class="btn-secondary" :disabled="!selectedIds.length" @click="batchAnalyze">批量分析 ({{ selectedIds.length }})</button>
        <button class="btn-secondary" :disabled="!selectedIds.length || refreshing" @click="batchRefresh">{{ refreshing ? '刷新中...' : `刷新关键词 (${selectedIds.length})` }}</button>
        <button class="btn-danger" :disabled="!selectedIds.length" @click="openDeleteConfirm">批量删除 ({{ selectedIds.length }})</button>
      </div>
    </div>

    <div style="overflow-x: auto">
      <table class="data-table">
        <thead>
          <tr>
            <th><input type="checkbox" :checked="allSelected" @change="toggleAll" /></th>
            <th>标题</th><th>作者</th><th>发布时间</th><th>点赞</th><th>收藏</th><th>评论</th><th>互动量</th><th>热度</th><th>关键词</th><th>原文链接</th><th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in items" :key="item.id" :class="{ 'viral-row': item.score >= 80 }" style="cursor: pointer" @click="openDetail(item)">
            <td @click.stop><input type="checkbox" :checked="selectedIds.includes(item.id)" @change="toggleId(item.id)" /></td>
            <td><div style="max-width: 280px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-weight: 500">{{ item.title }}</div></td>
            <td>{{ item.author }}</td>
            <td>{{ formatDate(item.published_at || item.crawled_at) }}</td>
            <td style="font-family: var(--font-number)">{{ item.likes.toLocaleString() }}</td>
            <td style="font-family: var(--font-number)">{{ item.favorites.toLocaleString() }}</td>
            <td style="font-family: var(--font-number)">{{ item.comments.toLocaleString() }}</td>
            <td style="font-family: var(--font-number); font-weight: 600">{{ item.engagement.toLocaleString() }}</td>
            <td>
              <div style="display: flex; align-items: center; gap: 6px">
                <div class="score-bar" style="width: 60px">
                  <div class="score-bar-fill" :style="{ width: item.score + '%', background: item.score >= 80 ? 'var(--viral)' : 'var(--brand)' }"></div>
                </div>
                <span style="font-family: var(--font-number); font-size: 12px">{{ item.score }}</span>
              </div>
            </td>
            <td>
              <div style="display: flex; flex-wrap: wrap; gap: 4px; max-width: 220px">
                <span v-for="kw in (item.keywords || [])" :key="kw" class="tag-chip blue">{{ kw }}</span>
                <span v-if="!(item.keywords || []).length" style="color: var(--text-disabled); font-size: 12px">-</span>
              </div>
            </td>
            <td @click.stop>
              <a
                v-if="getSourceUrl(item)"
                :href="getSourceUrl(item)"
                target="_blank"
                rel="noopener noreferrer"
                style="color: var(--brand); text-decoration: none; font-size: 12px; white-space: nowrap"
              >查看原文</a>
              <span v-else style="color: var(--text-disabled); font-size: 12px">-</span>
            </td>
            <td @click.stop>
              <button style="border: none; background: none; color: var(--brand); cursor: pointer" @click="openDetail(item)">分析</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div style="padding: 12px 20px; border-top: 1px solid var(--border-light); display: flex; justify-content: space-between; align-items: center">
      <span style="font-size: 13px; color: var(--text-secondary)">共 {{ total }} 条</span>
      <div style="display: flex; gap: 4px">
        <button v-for="p in totalPages" :key="p" class="btn-secondary" :style="{ background: page === p ? '#EBF0FF' : '#fff', color: page === p ? 'var(--brand)' : 'var(--text-secondary)' }" @click="page = p; load()">{{ p }}</button>
      </div>
    </div>
  </div>

  <div v-if="showDeleteConfirm" style="position: fixed; inset: 0; background: rgba(0,0,0,0.3); display: flex; align-items: center; justify-content: center; z-index: 200">
    <div class="panel-card" style="width: 420px" role="alertdialog" aria-labelledby="delete-dialog-title" aria-describedby="delete-dialog-desc">
      <div class="panel-header"><span id="delete-dialog-title">🗑️ 确认删除</span></div>
      <div class="panel-body" style="display: grid; gap: 12px">
        <p id="delete-dialog-desc" style="font-size: 14px; line-height: 1.6; color: var(--text-secondary)">
          确定删除已选中的 <strong style="color: var(--text-primary)">{{ selectedIds.length }}</strong> 条内容吗？此操作不可恢复，关联的分析数据也会一并删除。
        </p>
        <div style="display: flex; gap: 8px; justify-content: flex-end">
          <button class="btn-secondary" :disabled="deleting" @click="showDeleteConfirm = false">取消</button>
          <button class="btn-danger" :disabled="deleting" @click="confirmDelete">{{ deleting ? '删除中...' : '确认删除' }}</button>
        </div>
      </div>
    </div>
  </div>

  <div v-if="showImport" style="position: fixed; inset: 0; background: rgba(0,0,0,0.3); display: flex; align-items: center; justify-content: center; z-index: 200">
    <div class="panel-card" style="width: 420px">
      <div class="panel-header"><span>📥 导入数据</span></div>
      <div class="panel-body" style="display: grid; gap: 12px">
        <select v-model="importType" class="input">
          <option value="keyword">按关键词搜索</option>
          <option value="user">按用户小红书号采集</option>
        </select>
        <input v-model="importQuery" class="input" :placeholder="importType === 'keyword' ? '输入搜索关键词' : '输入用户小红书号或主页链接'" />
        <input v-model.number="importLimit" class="input" type="number" min="1" max="100" placeholder="采集条数上限" />
        <div style="display: flex; gap: 8px; justify-content: flex-end">
          <button class="btn-secondary" @click="showImport = false">取消</button>
          <button class="btn-primary" :disabled="importing" @click="startImport">{{ importing ? '采集中...' : '开始采集' }}</button>
        </div>
      </div>
    </div>
  </div>
</template>
