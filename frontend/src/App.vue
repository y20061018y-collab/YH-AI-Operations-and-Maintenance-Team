<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { storeToRefs } from 'pinia'
import { useFiltersStore } from './stores/filters'

const route = useRoute()
const router = useRouter()
const filtersStore = useFiltersStore()
const { dateFrom, dateTo } = storeToRefs(filtersStore)
const searchInput = ref(filtersStore.search)
let searchTimer

watch(searchInput, (value) => {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    filtersStore.search = value
  }, 300)
})

watch(() => filtersStore.search, (value) => {
  if (value !== searchInput.value) searchInput.value = value
})

const breadcrumbs = {
  dashboard: '数据概览',
  content: '内容采集库',
  detail: '内容分析详情',
  viral: '爆款分析',
  trend: '趋势分析',
  tags: '标签库',
  assets: '素材库',
  export: '导出报告',
  settings: '设置中心',
}

const breadcrumb = computed(() => {
  const name = route.name === 'detail' ? 'detail' : route.name
  return `同行内容追踪助手 / ${breadcrumbs[name] || ''}`
})

const navItems = [
  { section: '分析', items: [
    { name: 'dashboard', icon: '📊', label: '数据概览', to: '/dashboard' },
    { name: 'content', icon: '📋', label: '内容采集库', to: '/content' },
    { name: 'viral', icon: '🔥', label: '爆款分析', to: '/viral' },
    { name: 'trend', icon: '📈', label: '趋势分析', to: '/trend' },
  ]},
  { section: '资产', items: [
    { name: 'tags', icon: '🏷️', label: '标签库', to: '/tags' },
    { name: 'assets', icon: '📁', label: '素材库', to: '/assets' },
  ]},
  { section: '工具', items: [
    { name: 'export', icon: '📥', label: '导出报告', to: '/export' },
    { name: 'settings', icon: '⚙️', label: '设置中心', to: '/settings' },
  ]},
]

function isActive(item) {
  if (item.name === 'content') return route.name === 'content' || route.name === 'detail'
  return route.name === item.name
}
</script>

<template>
  <div class="app-layout">
    <aside class="app-sidebar">
      <div class="sidebar-logo">
        <div class="logo-icon">🔍</div>
        <span>同行内容追踪</span>
      </div>
      <nav class="sidebar-nav">
        <template v-for="group in navItems" :key="group.section">
          <div class="sidebar-section">{{ group.section }}</div>
          <router-link
            v-for="item in group.items"
            :key="item.name"
            :to="item.to"
            class="sidebar-nav-item"
            :class="{ active: isActive(item) }"
          >
            <span style="width: 20px; text-align: center">{{ item.icon }}</span>
            <span>{{ item.label }}</span>
          </router-link>
        </template>
      </nav>
      <div style="padding: 12px 20px; border-top: 1px solid var(--border-light); font-size: 12px; color: var(--text-disabled)">
        v0.1.0 · 小红书数据
      </div>
    </aside>

    <div class="app-main">
      <header class="app-header">
        <span style="font-size: 13px; color: var(--text-secondary)">{{ breadcrumb }}</span>
        <div class="header-search">
          <input
            v-model="searchInput"
            class="input header-search-input"
            type="search"
            placeholder="搜索标题/作者..."
          />
        </div>
        <div class="header-date-range">
          <input v-model="dateFrom" class="input header-date-input" type="date" title="开始日期" />
          <span class="header-date-sep">至</span>
          <input v-model="dateTo" class="input header-date-input" type="date" title="结束日期" />
        </div>
        <div style="flex: 1"></div>
        <router-link to="/export" class="btn-secondary" style="display: flex; align-items: center; text-decoration: none">
          📥 导出Excel
        </router-link>
        <div style="width: 32px; height: 32px; background: var(--brand); border-radius: 50%; display: flex; align-items: center; justify-content: center; color: #fff; font-size: 14px; font-weight: 600">U</div>
      </header>
      <div class="app-content">
        <router-view />
      </div>
    </div>
  </div>
</template>
