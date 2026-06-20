<script setup lang="ts">
import { onMounted } from 'vue'
import { useToolsStore } from '../stores/useToolsStore'
import { useLogsStore } from '../stores/useLogsStore'

const toolsStore = useToolsStore()
const logsStore = useLogsStore()

onMounted(async () => {
  await Promise.all([toolsStore.loadTools(), logsStore.loadStats()])
})
</script>

<template>
  <div>
    <h2 class="page-title">Dashboard</h2>
    <p class="page-subtitle">Overview of registered tools and recent call activity.</p>
    <div class="card-grid">
      <div class="stat-card accent">
        <div class="stat-icon">⚙</div>
        <div>
          <div class="stat-value">{{ toolsStore.status?.tool_count ?? '-' }}</div>
          <div class="stat-label">Total Tools</div>
        </div>
      </div>
      <div class="stat-card enabled">
        <div class="stat-icon">✓</div>
        <div>
          <div class="stat-value">{{ toolsStore.status?.enabled_count ?? '-' }}</div>
          <div class="stat-label">Enabled</div>
        </div>
      </div>
      <div class="stat-card disabled">
        <div class="stat-icon">○</div>
        <div>
          <div class="stat-value">{{ toolsStore.status?.disabled_count ?? '-' }}</div>
          <div class="stat-label">Disabled</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">☰</div>
        <div>
          <div class="stat-value">{{ logsStore.stats?.total_calls ?? 0 }}</div>
          <div class="stat-label">Total Calls</div>
        </div>
      </div>
      <div class="stat-card error">
        <div class="stat-icon">!</div>
        <div>
          <div class="stat-value">{{ logsStore.stats?.error_count ?? 0 }}</div>
          <div class="stat-label">Errors</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">%</div>
        <div>
          <div class="stat-value">{{ logsStore.stats?.error_rate ?? 0 }}%</div>
          <div class="stat-label">Error Rate</div>
        </div>
      </div>
    </div>

    <div class="section" v-if="logsStore.stats && Object.keys(logsStore.stats.by_tool).length > 0">
      <h3 class="section-title">Calls by Tool</h3>
      <table class="table">
        <thead>
          <tr>
            <th>Tool</th>
            <th>Calls</th>
            <th>Errors</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(info, name) in logsStore.stats.by_tool" :key="name">
            <td><code>{{ name }}</code></td>
            <td>{{ info.calls }}</td>
            <td :class="{ 'text-error': info.errors > 0 }">{{ info.errors }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.page-title {
  font-size: 26px;
  font-weight: 700;
  letter-spacing: -0.3px;
}

.page-subtitle {
  font-size: 14px;
  color: var(--text-soft);
  margin: 6px 0 24px;
}

.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 18px;
  margin-bottom: 32px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 20px;
  box-shadow: var(--shadow-sm);
  transition: transform 0.18s ease, box-shadow 0.18s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.stat-icon {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  flex-shrink: 0;
  border-radius: 11px;
  font-size: 20px;
  background: var(--surface-soft);
  color: var(--text-soft);
}

.stat-card.accent .stat-icon { background: var(--accent-soft); color: var(--accent); }
.stat-card.enabled .stat-icon { background: var(--success-bg); color: var(--success); }
.stat-card.disabled .stat-icon { background: #f1f5f9; color: var(--text-muted); }
.stat-card.error .stat-icon { background: #fee2e2; color: var(--danger); }

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: var(--text);
  line-height: 1.1;
}

.stat-label {
  font-size: 13px;
  color: var(--text-soft);
  margin-top: 4px;
}

.section {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 22px;
  box-shadow: var(--shadow-sm);
}

.section-title {
  font-size: 16px;
  font-weight: 650;
  margin-bottom: 16px;
}

.table {
  width: 100%;
  border-collapse: collapse;
}

.table th {
  text-align: left;
  font-size: 12px;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  padding: 8px 12px;
  border-bottom: 1px solid var(--border-strong);
}

.table td {
  padding: 11px 12px;
  font-size: 14px;
  border-bottom: 1px solid var(--border);
}

.table tbody tr:last-child td { border-bottom: none; }
.table tbody tr { transition: background 0.15s ease; }
.table tbody tr:hover { background: var(--surface-soft); }

.table code {
  background: var(--surface-soft);
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 13px;
  font-family: var(--mono);
}

.text-error { color: var(--danger); font-weight: 600; }
</style>
