import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as logsApi from '../api/logs'
import type { CallLog, LogStats } from '../types'

export const useLogsStore = defineStore('logs', () => {
  const logs = ref<CallLog[]>([])
  const stats = ref<LogStats | null>(null)
  const total = ref(0)
  const page = ref(1)
  const pageSize = ref(20)
  const loading = ref(false)
  const filterToolName = ref('')
  const filterStatus = ref('')

  async function loadLogs() {
    loading.value = true
    try {
      const result = await logsApi.fetchLogs({
        tool_name: filterToolName.value || undefined,
        status: filterStatus.value || undefined,
        page: page.value,
        page_size: pageSize.value,
      })
      logs.value = result.items
      total.value = result.total
    } finally {
      loading.value = false
    }
  }

  async function loadStats() {
    stats.value = await logsApi.fetchLogStats()
  }

  function setPage(p: number) {
    page.value = p
    loadLogs()
  }

  function setFilter(toolName: string, status: string) {
    filterToolName.value = toolName
    filterStatus.value = status
    page.value = 1
    loadLogs()
  }

  return { logs, stats, total, page, pageSize, loading, filterToolName, filterStatus, loadLogs, loadStats, setPage, setFilter }
})
