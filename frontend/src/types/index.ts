export type ParamType =
  | 'string'
  | 'integer'
  | 'number'
  | 'boolean'
  | 'array'
  | 'object'

export interface ToolParameter {
  name: string
  type: ParamType
  required: boolean
  default: unknown
  description: string
}

export type ToolStatus = 'draft' | 'enabled' | 'disabled'

export interface ToolDefinition {
  name: string
  description: string | null
  code: string
  is_async: boolean
  tags: string[]
  parameters: ToolParameter[]
  status: ToolStatus
  input_schema: Record<string, any>
  config: Record<string, any>
  created_at?: string
  updated_at?: string
}

export interface ToolDefinitionRequest {
  name: string
  description: string | null
  code: string
  is_async: boolean
  tags: string[]
  parameters: ToolParameter[]
  config: Record<string, unknown>
}

export interface ToolTestResult {
  ok: boolean
  result: string | null
  error: string | null
  code: string | null
  duration_ms: number
}

export interface ServerStatus {
  tool_count: number
  enabled_count: number
  disabled_count: number
}

export interface CallLog {
  id: number
  tool_name: string
  arguments: string
  result_summary: string | null
  status: 'success' | 'error'
  error_message: string | null
  duration_ms: number | null
  created_at: string
}

export interface LogPage {
  items: CallLog[]
  total: number
  page: number
  page_size: number
}

export interface LogStats {
  total_calls: number
  error_count: number
  error_rate: number
  by_tool: Record<string, { calls: number; errors: number }>
}
