<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { analyzeContent, getContent } from '../api'

const route = useRoute()
const router = useRouter()
const content = ref(null)
const analyzing = ref(false)

const defaultAnalysis = {
  image_styles: [],
  colors: [],
  layout: '暂无分析',
  design_tactics: [],
  title_segs: [],
  marketing_tactics: [],
  pain_points: [],
  viral_reasons: [],
}

async function load() {
  const { data } = await getContent(route.params.id)
  content.value = data
}

async function runAnalysis() {
  analyzing.value = true
  try {
    const { data } = await analyzeContent(route.params.id)
    content.value.analysis = data
  } catch (error) {
    alert(error.response?.data?.detail || '分析失败')
  } finally {
    analyzing.value = false
  }
}

function formatDate(value) {
  if (!value) return '-'
  return String(value).slice(0, 10)
}

onMounted(load)
</script>

<template>
  <div v-if="content">
    <div style="margin-bottom: 16px; display: flex; align-items: center; gap: 12px">
      <button style="border: none; background: none; color: var(--text-secondary); cursor: pointer" @click="router.push('/content')">← 返回采集库</button>
      <span style="font-weight: 600; font-size: 15px">{{ content.title }}</span>
      <button class="btn-primary" style="margin-left: auto" :disabled="analyzing" @click="runAnalysis">
        {{ analyzing ? '⏳ 分析中...' : '🤖 重新分析' }}
      </button>
    </div>

    <div class="detail-layout">
      <div class="panel-card">
        <div class="panel-header"><span>📱 原文内容</span></div>
        <div class="panel-body">
          <div v-if="content.cover_url" style="margin-bottom: 16px">
            <img :src="content.cover_url" alt="cover" style="width: 100%; border-radius: 12px; object-fit: cover" />
          </div>
          <div style="font-weight: 600; font-size: 17px; line-height: 1.6">{{ content.title }}</div>
          <div style="margin-top: 12px; display: flex; gap: 24px; font-size: 13px; color: var(--text-secondary)">
            <span>👤 {{ content.author }}</span>
            <span>🕐 {{ formatDate(content.published_at || content.crawled_at) }}</span>
          </div>
          <div style="margin-top: 16px; display: flex; gap: 20px; font-size: 14px">
            <div><strong style="font-family: var(--font-number); font-size: 18px">{{ content.likes.toLocaleString() }}</strong><br /><span style="font-size: 12px; color: var(--text-secondary)">点赞</span></div>
            <div><strong style="font-family: var(--font-number); font-size: 18px">{{ content.favorites.toLocaleString() }}</strong><br /><span style="font-size: 12px; color: var(--text-secondary)">收藏</span></div>
            <div><strong style="font-family: var(--font-number); font-size: 18px">{{ content.comments.toLocaleString() }}</strong><br /><span style="font-size: 12px; color: var(--text-secondary)">评论</span></div>
            <div><strong style="font-family: var(--font-number); font-size: 18px">{{ content.engagement.toLocaleString() }}</strong><br /><span style="font-size: 12px; color: var(--text-secondary)">总互动</span></div>
          </div>
          <div style="margin-top: 16px; padding: 12px; background: var(--bg-page); border-radius: 8px; font-size: 13px; line-height: 1.8; color: var(--text-secondary)">
            {{ content.body || '暂无正文内容' }}
          </div>
        </div>
      </div>

      <div style="display: flex; flex-direction: column; gap: 16px">
        <div class="panel-card">
          <div class="panel-header"><span>🖼️ 图片分析</span></div>
          <div class="panel-body">
            <div style="display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px">
              <span v-for="s in (content.analysis?.image_styles || defaultAnalysis.image_styles)" :key="s" class="tag-chip blue">{{ s }}</span>
              <span v-if="!(content.analysis?.image_styles || []).length" style="color: var(--text-disabled); font-size: 13px">点击重新分析生成</span>
            </div>
            <div style="font-size: 13px; color: var(--text-secondary); margin-bottom: 8px">🎨 主色调</div>
            <div style="display: flex; gap: 8px; margin-bottom: 12px">
              <div v-for="c in (content.analysis?.colors || defaultAnalysis.colors)" :key="c" :style="{ width: '32px', height: '32px', borderRadius: '6px', background: c, border: '1px solid #eee' }"></div>
            </div>
            <div style="font-size: 13px; color: var(--text-secondary); margin-bottom: 4px">📐 布局分析</div>
            <div style="font-size: 13px; line-height: 1.7">{{ content.analysis?.layout || defaultAnalysis.layout }}</div>
            <div style="margin-top: 10px; display: flex; flex-wrap: wrap; gap: 6px">
              <span v-for="d in (content.analysis?.design_tactics || [])" :key="d" class="tag-chip purple">{{ d }}</span>
            </div>
          </div>
        </div>

        <div class="panel-card">
          <div class="panel-header"><span>📝 文本分析</span></div>
          <div class="panel-body">
            <div style="font-size: 13px; color: var(--text-secondary); margin-bottom: 4px">标题结构拆解</div>
            <div style="background: var(--bg-page); padding: 12px; border-radius: 8px; font-size: 14px; line-height: 1.6; margin-bottom: 12px">
              <span
                v-for="(seg, si) in (content.analysis?.title_segs || [{ text: content.title }])"
                :key="si"
                :style="{ background: seg.bg || '#EBF0FF', padding: '2px 6px', borderRadius: '4px', margin: '0 2px', fontWeight: 600, color: seg.color || '#3370FF' }"
              >{{ seg.text }}</span>
            </div>
            <div style="margin-bottom: 10px">
              <span style="font-size: 12px; color: var(--text-disabled)">营销方式 · </span>
              <span v-for="mt in (content.analysis?.marketing_tactics || [])" :key="mt" class="tag-chip orange" style="margin: 2px">{{ mt }}</span>
            </div>
            <div>
              <span style="font-size: 12px; color: var(--text-disabled)">用户痛点 · </span>
              <span v-for="(pp, pi) in (content.analysis?.pain_points || [])" :key="pi" style="font-size: 13px; color: var(--text-secondary); display: block; margin: 4px 0">• {{ pp }}</span>
            </div>
          </div>
        </div>

        <div class="panel-card" style="border: 1px solid var(--viral); border-left: 4px solid var(--viral)">
          <div class="panel-header" style="color: var(--viral)"><span>🔥 爆款原因总结</span></div>
          <div class="panel-body">
            <div v-for="(r, ri) in (content.analysis?.viral_reasons || [])" :key="ri" style="display: flex; gap: 10px; align-items: flex-start; padding: 8px 0; border-bottom: 1px solid #f5f6f8">
              <span style="background: var(--viral); color: #fff; width: 22px; height: 22px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 12px; font-weight: 600">{{ ri + 1 }}</span>
              <span style="font-size: 14px; line-height: 1.6">{{ r }}</span>
            </div>
            <div v-if="!(content.analysis?.viral_reasons || []).length" style="color: var(--text-disabled); font-size: 13px">暂无分析结果</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
