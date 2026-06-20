<script setup lang="ts">
import { onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useLogsStore } from '../stores/useLogsStore'
import { useToolsStore } from '../stores/useToolsStore'

const store = useLogsStore()
const { tools } = useToolsStore()
const router = useRouter()

onMounted(async () => {
  await Promise.all([store.loadLogs(), store.loadStats(), useToolsStore().loadTools()])
})

const totalPages = computed(() => Math.ceil(store.total / store.pageSize))

function truncateText(value: string | null, max = 100): string {
  if (!value) return '-'
  try {
    const s = JSON.stringify(JSON.parse(value))
    return s.length > max ? s.slice(0, max) + '...' : s
  } catch {
    return value.length > max ? value.slice(0, max) + '...' : value
  }
}

function goDetail(id: number) {
  router.push(`/logs/${id}`)
}
</script>

<template>
  <div>
    <h2 class="page-title">Call History</h2>

    <div class="filters">
      <select v-model="store.filterToolName" @change="store.setFilter(store.filterToolName, store.filterStatus)">
        <option value="">All Tools</option>
        <option v-for="t in tools" :key="t.name" :value="t.name">{{ t.name }}</option>
      </select>
      <select v-model="store.filterStatus" @change="store.setFilter(store.filterToolName, store.filterStatus)">
        <option value="">All Status</option>
        <option value="success">Success</option>
        <option value="error">Error</option>
      </select>
    </div>

    <div v-if="store.loading" class="loading">Loading...</div>
    <table v-else class="table">
      <thead>
        <tr>
          <th>ID</th>
          <th>Tool</th>
          <th>Arguments</th>
          <th>Result Summary</th>
          <th>Error Msg</th>
          <th>Status</th>
          <th>Duration</th>
          <th>Time</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="log in store.logs" :key="log.id">
          <td class="muted">{{ log.id }}</td>
          <td><code>{{ log.tool_name }}</code></td>
          <td class="text-cell" :title="log.arguments">{{ truncateText(log.arguments) }}</td>
          <td class="text-cell" :title="log.result_summary || ''">{{ truncateText(log.result_summary) }}</td>
          <td class="text-cell error-msg" :title="log.error_message || ''">{{ truncateText(log.error_message) }}</td>
          <td>
            <span :class="log.status === 'success' ? 'status-ok' : 'status-err'">
              <span class="dot"></span>{{ log.status }}
            </span>
          </td>
          <td class="muted">{{ log.duration_ms ? log.duration_ms + 'ms' : '-' }}</td>
          <td class="muted">{{ log.created_at }}</td>
          <td><button class="btn-link" @click="goDetail(log.id)">Detail</button></td>
        </tr>
        <tr v-if="store.logs.length === 0">
          <td colspan="9" class="empty">No call logs</td>
        </tr>
      </tbody>
    </table>

    <div class="pagination" v-if="totalPages > 1">
      <button :disabled="store.page <= 1" @click="store.setPage(store.page - 1)">Prev</button>
      <span class="page-info">{{ store.page }} / {{ totalPages }}</span>
      <button :disabled="store.page >= totalPages" @click="store.setPage(store.page + 1)">Next</button>
    </div>
  </div>
</template>

<style scoped>
.page-title {
  font-size: 26px;
  font-weight: 700;
  letter-spacing: -0.3px;
  margin-bottom: 18px;
}

.filters {
  display: flex;
  gap: 12px;
  margin-bottom: 18px;
}

.filters select {
  padding: 8px 14px;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm);
  font-size: 13px;
  background: var(--surface);
  color: var(--text);
  cursor: pointer;
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.filters select:focus {
  outline: none;
  border-color: var(--accent);
  box-shadow: 0 0 0 3px var(--accent-soft);
}

.loading {
  text-align: center;
  color: var(--text-muted);
  padding: 48px;
}

.table {
  width: 100%;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  box-shadow: var(--shadow-sm);
  border-collapse: separate;
  border-spacing: 0;
  overflow: hidden;
}

.table th {
  text-align: left;
  font-size: 12px;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  padding: 14px 16px;
  background: var(--surface-soft);
  border-bottom: 1px solid var(--border-strong);
}

.table td {
  padding: 12px 16px;
  font-size: 14px;
  border-bottom: 1px solid var(--border);
}

.table tbody tr { transition: background 0.15s ease; }
.table tbody tr:last-child td { border-bottom: none; }
.table tbody tr:hover { background: var(--surface-soft); }

.muted { color: var(--text-muted); font-size: 13px; }

.text-cell {
  max-width: 180px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-family: var(--mono);
  font-size: 12px;
  color: var(--text-soft);
}

.error-msg { color: var(--danger); }

code {
  background: var(--surface-soft);
  padding: 3px 8px;
  border-radius: 6px;
  font-size: 13px;
  font-family: var(--mono);
}

.status-ok,
.status-err {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-weight: 600;
  font-size: 12px;
  text-transform: uppercase;
}

.status-ok .dot,
.status-err .dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: currentColor;
}

.status-ok { color: var(--success); }
.status-err { color: var(--danger); }

.empty {
  text-align: center;
  color: var(--text-muted);
  padding: 28px;
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  margin-top: 20px;
}

.pagination button {
  padding: 7px 16px;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm);
  background: var(--surface);
  font-size: 13px;
  font-weight: 500;
  color: var(--text);
  cursor: pointer;
  transition: border-color 0.15s ease, color 0.15s ease;
}

.pagination button:hover:not(:disabled) {
  border-color: var(--accent);
  color: var(--accent);
}

.pagination button:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.page-info {
  font-size: 13px;
  color: var(--text-soft);
  font-weight: 500;
}

.btn-link {
  background: none;
  border: none;
  color: var(--accent);
  cursor: pointer;
  font-size: 13px;
  font-weight: 500;
  transition: color 0.15s ease;
}

.btn-link:hover { color: var(--accent-strong); text-decoration: underline; }
</style>
