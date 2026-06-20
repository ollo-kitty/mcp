import { api } from './client'
import type { LogPage, LogStats, CallLog } from '../types'

export function fetchLogs(params: {
  tool_name?: string
  status?: string
  page?: number
  page_size?: number
}) {
  const qs = new URLSearchParams()
  if (params.tool_name) qs.set('tool_name', params.tool_name)
  if (params.status) qs.set('status', params.status)
  if (params.page) qs.set('page', String(params.page))
  if (params.page_size) qs.set('page_size', String(params.page_size))
  const query = qs.toString()
  return api.get<LogPage>(`/logs${query ? '?' + query : ''}`)
}

export function fetchLogStats() {
  return api.get<LogStats>('/logs/stats')
}

export function fetchLog(id: number) {
  return api.get<CallLog>(`/logs/${id}`)
}

export function clearLogs(before: string) {
  return api.delete<{ deleted_count: number }>(`/logs?before=${encodeURIComponent(before)}`)
}
