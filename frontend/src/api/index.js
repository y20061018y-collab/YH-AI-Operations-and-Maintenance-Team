import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 120000,
})

export default api

export const getContents = (params) => api.get('/contents', { params })
export const getContent = (id) => api.get(`/contents/${id}`)
export const getKeywords = () => api.get('/contents/keywords')
export const deleteContentsBatch = (ids) => api.post('/contents/batch-delete', ids)
export const refreshContentsBatch = (ids) => api.post('/contents/batch-refresh', ids)
export const createCrawlTask = (data) => api.post('/crawl/tasks', data)
export const getCrawlTasks = () => api.get('/crawl/tasks')
export const getCrawlTask = (id) => api.get(`/crawl/tasks/${id}`)
export const analyzeContent = (id) => api.post(`/analysis/${id}`)
export const analyzeBatch = (ids) => api.post('/analysis/batch', ids)
export const getOverview = (params) => api.get('/stats/overview', { params })
export const getTrend = (days = 30, params = {}) => api.get('/stats/trend', { params: { days, ...params } })
export const getTopKeywords = (params) => api.get('/stats/keywords', { params })
export const getViralList = (params) => api.get('/stats/viral-list', { params })
export const getViralStats = (params) => api.get('/stats/viral', { params })
export const getTrendStats = (params) => api.get('/stats/trends', { params })
export const getTags = (params) => api.get('/tags', { params })
export const getTagCategories = () => api.get('/tags/categories')
export const createTag = (data) => api.post('/tags', data)
export const mergeTags = (data) => api.post('/tags/merge', data)
export const getAssets = (params) => api.get('/assets', { params })
export const createAsset = (data) => api.post('/assets', data)
export const createExport = (data) => api.post('/export', data)
export const getExportHistory = () => api.get('/export/history')
export const getSettings = () => api.get('/settings')
export const updateAISettings = (data) => api.put('/settings/ai', data)
export const updateCollectSettings = (data) => api.put('/settings/collect', data)
export const testAI = () => api.post('/settings/ai/test')
export const getHealth = () => api.get('/settings/health')
