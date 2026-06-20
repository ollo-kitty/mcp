import { api } from './client'
import type {
  ServerStatus,
  ToolDefinition,
  ToolDefinitionRequest,
  ToolTestResult,
} from '../types'

export function fetchTools() {
  return api.get<ToolDefinition[]>('/tools')
}

export function fetchTool(name: string) {
  return api.get<ToolDefinition>(`/tools/${name}`)
}

export function createTool(dto: ToolDefinitionRequest) {
  return api.post<ToolDefinition>('/tools', dto)
}

export function updateTool(name: string, dto: ToolDefinitionRequest) {
  return api.put<ToolDefinition>(`/tools/${name}`, dto)
}

export function deleteTool(name: string) {
  return api.delete<{ success: boolean }>(`/tools/${name}`)
}

export function enableTool(name: string) {
  return api.post<{ success: boolean }>(`/tools/${name}/enable`)
}

export function disableTool(name: string) {
  return api.post<{ success: boolean }>(`/tools/${name}/disable`)
}

export function testDraft(dto: ToolDefinitionRequest, args: Record<string, unknown>) {
  return api.post<ToolTestResult>('/tools/test', { arguments: args, definition: dto })
}

export function testExisting(name: string, args: Record<string, unknown>) {
  return api.post<ToolTestResult>(`/tools/${name}/test`, { arguments: args })
}

export function fetchStatus() {
  return api.get<ServerStatus>('/status')
}
