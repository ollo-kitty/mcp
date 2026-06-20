<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useToolsStore } from '../stores/useToolsStore'
import type { ToolDefinition } from '../types'

const router = useRouter()
const store = useToolsStore()

onMounted(() => store.loadTools())

function toggle(tool: ToolDefinition) {
  store.toggleTool(tool.name, tool.status !== 'enabled')
}

async function remove(tool: ToolDefinition) {
  if (confirm(`Delete tool "${tool.name}"?`)) {
    await store.removeTool(tool.name)
  }
}

function goDetail(name: string) {
  router.push(`/tools/${name}`)
}

function goEdit(name: string) {
  router.push(`/tools/${name}/edit`)
}

function goNew() {
  router.push('/tools/new')
}
</script>

<template>
  <div>
    <h2 class="page-title">Tools</h2>
    <div class="toolbar">
      <span class="count">{{ store.tools.length }} tools</span>
      <button class="btn-primary" @click="goNew">New Tool</button>
    </div>

    <div v-if="store.loading" class="loading">Loading...</div>
    <table v-else class="table">
      <thead>
        <tr>
          <th>Name</th>
          <th>Description</th>
          <th>Tags</th>
          <th>Async</th>
          <th>Status</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="tool in store.tools" :key="tool.name" class="tool-row">
          <td>
            <code class="tool-name" @click="goDetail(tool.name)">{{ tool.name }}</code>
          </td>
          <td class="desc">{{ tool.description }}</td>
          <td>
            <span v-for="tag in tool.tags" :key="tag" class="tag">{{ tag }}</span>
          </td>
          <td>{{ tool.is_async ? 'async' : 'sync' }}</td>
          <td>
            <span :class="`status-badge status-${tool.status}`">{{ tool.status }}</span>
          </td>
          <td class="actions">
            <button class="btn-link" @click="toggle(tool)">
              {{ tool.status === 'enabled' ? 'Disable' : 'Enable' }}
            </button>
            <button class="btn-link" @click="goEdit(tool.name)">Edit</button>
            <button class="btn-link danger" @click="remove(tool)">Delete</button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<style scoped>
.page-title {
  font-size: 26px;
  font-weight: 700;
  letter-spacing: -0.3px;
  margin-bottom: 18px;
}

.toolbar {
  margin-bottom: 18px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.count {
  font-size: 13px;
  color: var(--text-muted);
  font-weight: 500;
}

.btn-primary {
  border: none;
  border-radius: var(--radius-sm);
  background: var(--accent);
  color: #fff;
  cursor: pointer;
  font-size: 13px;
  font-weight: 600;
  padding: 9px 16px;
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.28);
  transition: background 0.18s ease, transform 0.12s ease, box-shadow 0.18s ease;
}

.btn-primary:hover {
  background: var(--accent-strong);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.35);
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
  padding: 13px 16px;
  font-size: 14px;
  border-bottom: 1px solid var(--border);
}

.tool-row { transition: background 0.15s ease; }
.tool-row:last-child td { border-bottom: none; }
.tool-row:hover { background: var(--surface-soft); }

.tool-name {
  background: var(--accent-soft);
  padding: 3px 9px;
  border-radius: 6px;
  font-size: 13px;
  font-family: var(--mono);
  cursor: pointer;
  color: var(--accent);
  transition: background 0.15s ease;
}

.tool-name:hover { background: rgba(99, 102, 241, 0.2); }

.desc {
  max-width: 260px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: var(--text-soft);
}

.tag {
  display: inline-block;
  background: var(--surface-soft);
  color: var(--text-soft);
  padding: 3px 9px;
  border-radius: 6px;
  font-size: 12px;
  margin-right: 4px;
  border: 1px solid var(--border);
}

.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 11px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
  text-transform: capitalize;
}

.status-badge::before {
  content: '';
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: currentColor;
}

.status-enabled { background: var(--success-bg); color: var(--success); }
.status-disabled { background: #f1f5f9; color: var(--text-muted); }
.status-draft { background: var(--warning-bg); color: var(--warning); }

.actions {
  white-space: nowrap;
}

.btn-link {
  background: none;
  border: none;
  color: var(--accent);
  cursor: pointer;
  font-size: 13px;
  font-weight: 500;
  margin-right: 10px;
  padding: 0;
  transition: color 0.15s ease;
}

.btn-link:hover { color: var(--accent-strong); text-decoration: underline; }

.btn-link.danger {
  color: var(--danger);
}

.btn-link.danger:hover { color: #dc2626; }
</style>
