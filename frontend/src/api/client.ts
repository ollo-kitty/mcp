const BASE = '/api'

interface ApiEnvelope<T> {
  code: string
  info: string
  data: T
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  })
  const body = await res.json().catch(() => ({} as Partial<ApiEnvelope<T>>))
  if (!res.ok) {
    throw new Error(body.info || `${res.status} ${res.statusText}`)
  }
  if (body.code !== '0000') {
    throw new Error(body.info || body.code || 'request failed')
  }
  return body.data as T
}

export const api = {
  get: <T>(path: string) => request<T>(path),
  patch: <T>(path: string, body: unknown) =>
    request<T>(path, { method: 'PATCH', body: JSON.stringify(body) }),
  post: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: 'POST', body: body ? JSON.stringify(body) : undefined }),
  put: <T>(path: string, body: unknown) =>
    request<T>(path, { method: 'PUT', body: JSON.stringify(body) }),
  delete: <T>(path: string) => request<T>(path, { method: 'DELETE' }),
}
