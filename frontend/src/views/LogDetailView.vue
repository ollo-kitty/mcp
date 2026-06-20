<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { fetchLog } from '../api/logs'
import type { CallLog } from '../types'

const route = useRoute()
const router = useRouter()
const log = ref<CallLog | null>(null)
const loading = ref(false)
const error = ref('')

onMounted(loadLog)

async function loadLog() {
  loading.value = true
  error.value = ''
  try {
    log.value = await fetchLog(Number(route.params.id))
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to load log'
  } finally {
    loading.value = false
  }
}

function pretty(value: string | null): string {
  if (!value) return '-'
  try {
    return JSON.stringify(JSON.parse(value), null, 2)
  } catch {
    return value
  }
}

const statusClass = computed(() => log.value?.status === 'success' ? 'status-ok' : 'status-err')
</script>

<template>
  <div>
    <button class="back-link" @click="router.push('/logs')">Back to Call History</button>
    <h2 class="page-title">Log Detail</h2>

    <div v-if="loading" class="loading">Loading...</div>
    <div v-else-if="error" class="empty">{{ error }}</div>
    <template v-else-if="log">
      <div class="card">
        <div class="info-grid">
          <div class="info-label">ID</div>
          <div class="info-value">{{ log.id }}</div>

          <div class="info-label">Tool</div>
          <div class="info-value"><code>{{ log.tool_name }}</code></div>

          <div class="info-label">Status</div>
          <div class="info-value"><span :class="statusClass">{{ log.status }}</span></div>

          <div class="info-label">Duration</div>
          <div class="info-value">{{ log.duration_ms !== null ? log.duration_ms + 'ms' : '-' }}</div>

          <div class="info-label">Time</div>
          <div class="info-value">{{ log.created_at }}</div>
        </div>
      </div>

      <div class="card">
        <h3>Arguments</h3>
        <pre>{{ pretty(log.arguments) }}</pre>
      </div>

      <div class="card">
        <h3>Result Summary</h3>
        <pre>{{ pretty(log.result_summary) }}</pre>
      </div>

      <div class="card" v-if="log.error_message">
        <h3>Error Msg</h3>
        <pre class="error-text">{{ log.error_message }}</pre>
      </div>
    </template>
  </div>
</template>

<style scoped>
.page-title {
  font-size: 26px;
  font-weight: 700;
  letter-spacing: -0.3px;
  margin-bottom: 24px;
}

.back-link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  background: none;
  border: none;
  color: var(--accent);
  cursor: pointer;
  font-size: 13px;
  font-weight: 500;
  margin-bottom: 10px;
  padding: 0;
}

.back-link::before { content: '←'; }
.back-link:hover { color: var(--accent-strong); }

.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 22px;
  box-shadow: var(--shadow-sm);
  margin-bottom: 18px;
}

.card h3 {
  font-size: 16px;
  font-weight: 650;
  margin-bottom: 14px;
}

.info-grid {
  display: grid;
  grid-template-columns: 120px 1fr;
  gap: 14px 16px;
}

.info-label {
  font-size: 13px;
  color: var(--text-muted);
  font-weight: 500;
}

.info-value {
  font-size: 14px;
}

code {
  background: var(--surface-soft);
  padding: 3px 8px;
  border-radius: 6px;
  font-size: 13px;
  font-family: var(--mono);
}

pre {
  background: #1e293b;
  color: #e2e8f0;
  border-radius: var(--radius-sm);
  overflow-x: auto;
  padding: 16px;
  white-space: pre-wrap;
  word-break: break-word;
  font-family: var(--mono);
  font-size: 13px;
  line-height: 1.6;
}

pre.error-text {
  background: #450a0a;
  color: #fca5a5;
}

.status-ok,
.status-err {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-weight: 600;
  text-transform: uppercase;
  font-size: 13px;
}

.status-ok::before,
.status-err::before {
  content: '';
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: currentColor;
}

.status-ok { color: var(--success); }
.status-err { color: var(--danger); }

.loading,
.empty {
  text-align: center;
  color: var(--text-muted);
  padding: 48px;
}
</style>
