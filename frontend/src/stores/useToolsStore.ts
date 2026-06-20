import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as toolsApi from '../api/tools'
import type { ServerStatus, ToolDefinition } from '../types'

export const useToolsStore = defineStore('tools', () => {
  const tools = ref<ToolDefinition[]>([])
  const status = ref<ServerStatus | null>(null)
  const loading = ref(false)

  async function loadTools() {
    loading.value = true
    try {
      const [t, s] = await Promise.all([toolsApi.fetchTools(), toolsApi.fetchStatus()])
      tools.value = t
      status.value = s
    } finally {
      loading.value = false
    }
  }

  async function toggleTool(name: string, enabled: boolean) {
    if (enabled) {
      await toolsApi.enableTool(name)
    } else {
      await toolsApi.disableTool(name)
    }
    await loadTools()
  }

  async function removeTool(name: string) {
    await toolsApi.deleteTool(name)
    await loadTools()
  }

  return { tools, status, loading, loadTools, toggleTool, removeTool }
})
