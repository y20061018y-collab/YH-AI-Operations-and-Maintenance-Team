<script setup>
import { onMounted, ref } from 'vue'
import { getCrawlTasks, getHealth, getSettings, testAI, updateAISettings, updateCollectSettings } from '../api'

const st = ref('ai')
const settings = ref(null)
const health = ref(null)
const tasks = ref([])
const testing = ref(false)
const saving = ref(false)

async function load() {
  const [settingsRes, healthRes, tasksRes] = await Promise.all([
    getSettings(),
    getHealth(),
    getCrawlTasks(),
  ])
  settings.value = settingsRes.data
  health.value = healthRes.data
  tasks.value = tasksRes.data
}

async function saveAI() {
  saving.value = true
  try {
    await updateAISettings(settings.value.ai)
    alert('AI 配置已保存')
  } finally {
    saving.value = false
  }
}

async function saveCollect() {
  saving.value = true
  try {
    await updateCollectSettings(settings.value.collect)
    alert('采集配置已保存')
  } finally {
    saving.value = false
  }
}

async function testConnection() {
  testing.value = true
  try {
    await updateAISettings(settings.value.ai)
    const { data } = await testAI()
    alert(`连接成功：${data.message}`)
  } catch (error) {
    alert(error.response?.data?.detail || '连接失败')
  } finally {
    testing.value = false
  }
}

onMounted(load)
</script>

<template>
  <div v-if="settings" class="settings-layout">
    <div class="panel-card" style="padding: 12px">
      <div class="settings-sidebar-item" :class="{ active: st === 'account' }" @click="st = 'account'">👤 账号信息</div>
      <div class="settings-sidebar-item" :class="{ active: st === 'ai' }" @click="st = 'ai'">🤖 AI 模型配置</div>
      <div class="settings-sidebar-item" :class="{ active: st === 'collect' }" @click="st = 'collect'">📡 数据采集配置</div>
      <div class="settings-sidebar-item" :class="{ active: st === 'notify' }" @click="st = 'notify'">🔔 通知设置</div>
    </div>

    <div v-if="st === 'ai'">
      <div style="font-weight: 600; font-size: 16px; margin-bottom: 8px">🤖 AI 模型配置</div>
      <div style="font-size: 13px; color: var(--text-secondary); margin-bottom: 20px">配置 DeepSeek API 以启用内容分析功能。</div>
      <div class="panel-card" style="border: 2px solid #00B578; max-width: 520px">
        <div class="panel-body" style="display: grid; gap: 12px">
          <div>
            <label style="font-size: 12px; color: var(--text-secondary)">API Key</label>
            <input v-model="settings.ai.api_key" type="password" class="input" style="width: 100%; margin-top: 4px" placeholder="sk-..." />
          </div>
          <div>
            <label style="font-size: 12px; color: var(--text-secondary)">Base URL</label>
            <input v-model="settings.ai.base_url" class="input" style="width: 100%; margin-top: 4px" />
          </div>
          <div>
            <label style="font-size: 12px; color: var(--text-secondary)">模型名称</label>
            <input v-model="settings.ai.model" class="input" style="width: 100%; margin-top: 4px" />
          </div>
          <div style="display: flex; gap: 8px">
            <button class="btn-primary" :disabled="testing" @click="testConnection">{{ testing ? '测试中...' : '测试连接' }}</button>
            <button class="btn-secondary" :disabled="saving" @click="saveAI">保存配置</button>
          </div>
        </div>
      </div>
    </div>

    <div v-if="st === 'collect'">
      <div style="font-weight: 600; font-size: 16px; margin-bottom: 20px">📡 数据采集配置</div>
      <div class="panel-card" style="max-width: 520px">
        <div class="panel-body" style="display: grid; gap: 12px">
          <div>
            <label style="font-size: 12px; color: var(--text-secondary)">请求间隔（秒）</label>
            <input v-model.number="settings.collect.crawl_interval_seconds" type="number" step="0.5" class="input" style="width: 100%; margin-top: 4px" />
          </div>
          <div>
            <label style="font-size: 12px; color: var(--text-secondary)">单次采集上限</label>
            <input v-model.number="settings.collect.crawl_default_limit" type="number" class="input" style="width: 100%; margin-top: 4px" />
          </div>
          <div>
            <label style="font-size: 12px; color: var(--text-secondary)">定时采集关键词（逗号分隔）</label>
            <input v-model="settings.collect.auto_crawl_keywords" class="input" style="width: 100%; margin-top: 4px" />
          </div>
          <label style="display: flex; gap: 6px; align-items: center">
            <input type="checkbox" v-model="settings.collect.auto_crawl_enabled" /> 启用定时自动采集
          </label>
          <div style="font-size: 13px; color: var(--text-secondary)">
            小红书登录状态：
            <span :style="{ color: settings.xhs_logged_in ? '#00B578' : 'var(--viral)', fontWeight: 600 }">
              {{ settings.xhs_logged_in ? `已登录 (${settings.xhs_account || '未知账号'})` : '未登录，请在 Chrome 登录小红书' }}
            </span>
          </div>
          <button class="btn-primary" :disabled="saving" @click="saveCollect">保存配置</button>
        </div>
      </div>

      <div class="panel-card" style="margin-top: 20px">
        <div class="panel-header"><span>采集任务历史</span></div>
        <table class="data-table">
          <thead><tr><th>类型</th><th>查询</th><th>状态</th><th>进度</th><th>错误</th></tr></thead>
          <tbody>
            <tr v-for="task in tasks" :key="task.id">
              <td>{{ task.task_type }}</td>
              <td>{{ task.query }}</td>
              <td>{{ task.status }}</td>
              <td>{{ task.progress }}/{{ task.total }}</td>
              <td style="color: var(--viral)">{{ task.error_msg }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="st === 'account'" class="panel-card">
      <div class="panel-header"><span>👤 环境状态</span></div>
      <div class="panel-body" style="font-size: 14px; color: var(--text-secondary); line-height: 2">
        <div>OpenCLI: {{ health?.opencli ? '✓ 可用' : '✗ 不可用' }}</div>
        <div>agent-reach doctor: {{ health?.agent_reach ? '✓ 通过' : '✗ 未安装或未通过' }}</div>
        <div>小红书登录: {{ health?.xhs_logged_in ? '✓' : '✗' }} {{ health?.xhs_account }}</div>
      </div>
    </div>

    <div v-if="st === 'notify'" class="panel-card">
      <div class="panel-header"><span>🔔 通知设置</span></div>
      <div class="panel-body" style="color: var(--text-secondary)">新爆款内容提醒、周报邮件推送等开关（本地版预留）。</div>
    </div>
  </div>
</template>
