import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '../views/DashboardView.vue'
import ContentListView from '../views/ContentListView.vue'
import ContentDetailView from '../views/ContentDetailView.vue'
import ViralAnalysisView from '../views/ViralAnalysisView.vue'
import TrendAnalysisView from '../views/TrendAnalysisView.vue'
import TagsView from '../views/TagsView.vue'
import AssetsView from '../views/AssetsView.vue'
import ExportView from '../views/ExportView.vue'
import SettingsView from '../views/SettingsView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/dashboard' },
    { path: '/dashboard', name: 'dashboard', component: DashboardView },
    { path: '/content', name: 'content', component: ContentListView },
    { path: '/content/:id', name: 'detail', component: ContentDetailView },
    { path: '/viral', name: 'viral', component: ViralAnalysisView },
    { path: '/trend', name: 'trend', component: TrendAnalysisView },
    { path: '/tags', name: 'tags', component: TagsView },
    { path: '/assets', name: 'assets', component: AssetsView },
    { path: '/export', name: 'export', component: ExportView },
    { path: '/settings', name: 'settings', component: SettingsView },
  ],
})

export default router
