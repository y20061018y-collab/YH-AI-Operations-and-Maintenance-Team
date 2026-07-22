<script setup>
import { computed, onMounted, ref } from 'vue'
import { createTag, getTagCategories, getTags, mergeTags } from '../api'

const categories = ref([])
const tags = ref([])
const activeCat = ref(null)
const tagSearch = ref('')
const mergeIds = ref([])
const mergeToast = ref(false)
const mergeName = ref('')

const filteredTags = computed(() => {
  let list = tags.value
  if (activeCat.value) list = list.filter((t) => t.category_id === activeCat.value)
  if (tagSearch.value) list = list.filter((t) => t.name.includes(tagSearch.value))
  return list
})

async function load() {
  const [cats, tagList] = await Promise.all([getTagCategories(), getTags()])
  categories.value = cats.data
  tags.value = tagList.data
  if (!activeCat.value && categories.value.length) activeCat.value = categories.value[0].id
}

function toggleMerge(id) {
  const index = mergeIds.value.indexOf(id)
  if (index >= 0) mergeIds.value.splice(index, 1)
  else mergeIds.value.push(id)
}

function doMerge() {
  mergeName.value = ''
  mergeToast.value = true
}

async function confirmMerge() {
  await mergeTags({ tag_ids: mergeIds.value, name: mergeName.value })
  mergeToast.value = false
  mergeIds.value = []
  await load()
}

async function addTag() {
  const name = prompt('输入标签名称')
  if (!name) return
  await createTag({ name, category_id: activeCat.value || 1 })
  await load()
}

onMounted(load)
</script>

<template>
  <div class="settings-layout">
    <div class="panel-card" style="padding: 12px">
      <div style="font-weight: 600; padding: 8px 12px">标签分类</div>
      <div
        v-for="cat in categories"
        :key="cat.id"
        class="settings-sidebar-item"
        :class="{ active: activeCat === cat.id }"
        style="display: flex; justify-content: space-between"
        @click="activeCat = cat.id"
      >
        <span>{{ cat.icon }} {{ cat.name }}</span>
        <span style="font-size: 12px; color: var(--text-disabled)">{{ cat.count }}</span>
      </div>
    </div>

    <div>
      <div style="display: flex; gap: 12px; margin-bottom: 16px; flex-wrap: wrap">
        <input v-model="tagSearch" class="input" placeholder="搜索标签..." />
        <button class="btn-primary" @click="addTag">+ 新建标签</button>
        <button class="btn-secondary" :disabled="mergeIds.length < 2" @click="doMerge">合并标签 ({{ mergeIds.length }})</button>
      </div>
      <div style="display: flex; flex-wrap: wrap; gap: 10px">
        <div
          v-for="tag in filteredTags"
          :key="tag.id"
          :class="['tag-chip', tag.color]"
          style="padding: 8px 14px; font-size: 13px; cursor: pointer; border: 2px solid transparent"
          :style="{ borderColor: mergeIds.includes(tag.id) ? 'var(--brand)' : 'transparent' }"
          @click="toggleMerge(tag.id)"
        >
          {{ tag.name }} <span style="margin-left: 4px; font-size: 11px; opacity: 0.7">({{ tag.count }})</span>
        </div>
      </div>
    </div>
  </div>

  <div v-if="mergeToast" style="position: fixed; top: 80px; right: 40px; background: #fff; border: 1px solid var(--border-light); border-radius: 12px; padding: 16px 20px; box-shadow: 0 4px 20px rgba(0,0,0,0.1); z-index: 200; min-width: 280px">
    <div style="font-weight: 600; margin-bottom: 8px">合并标签</div>
    <input v-model="mergeName" class="input" style="width: 100%; margin: 8px 0" placeholder="合并后的标签名称" />
    <div style="display: flex; gap: 8px; justify-content: flex-end">
      <button class="btn-secondary" @click="mergeToast = false">取消</button>
      <button class="btn-primary" @click="confirmMerge">确认合并</button>
    </div>
  </div>
</template>
