import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

export const useFiltersStore = defineStore('filters', () => {
  const search = ref('')
  const dateFrom = ref('')
  const dateTo = ref('')

  const params = computed(() => ({
    search: search.value.trim() || undefined,
    date_from: dateFrom.value || undefined,
    date_to: dateTo.value || undefined,
  }))

  function reset() {
    search.value = ''
    dateFrom.value = ''
    dateTo.value = ''
  }

  return { search, dateFrom, dateTo, params, reset }
})
