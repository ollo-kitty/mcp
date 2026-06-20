<script setup lang="ts">
import { computed, ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useToolsStore } from '../stores/useToolsStore'
import type { ToolDefinition } from '../types'

const route = useRoute()
const router = useRouter()
const store = useToolsStore()

const tool = ref<ToolDefinition | null>(null)
const configJson = computed(() => {
  if (!tool.value || !Object.keys(tool.value.config).length) return '{}'
  return JSON.stringify(tool.value.config, null, 2)
})

onMounted(async () => {
  const name = route.params.name as string
  await store.loadTools()
  tool.value = store.tools.find(t => t.name === name) ?? null
})

function back() { router.push('/tools') }
function edit() { if (tool.value) router.push(`/tools/${tool.value.name}/edit`) }
</script>

<template>
  <div v-if="tool">
    <button class="back-link" @click="back">Back to Tools</button>
    <h2 class="page-title">{{ tool.name }}</h2>

    <div class="card">
      <div class="card-header">
        <h3>Tool Info</h3>
        <button class="btn-primary" @click="edit">Edit</button>
      </div>

      <div class="info-grid">
        <div class="info-label">Name</div>
        <div class="info-value"><code>{{ tool.name }}</code></div>

        <div class="info-label">Description</div>
        <div class="info-value">{{ tool.description || '-' }}</div>

        <div class="info-label">Async</div>
        <div class="info-value">{{ tool.is_async ? 'async' : 'sync' }}</div>

        <div class="info-label">Tags</div>
        <div class="info-value">
          <span v-for="tag in tool.tags" :key="tag" class="tag">{{ tag }}</span>
          <span v-if="!tool.tags.length">-</span>
        </div>

        <div class="info-label">Status</div>
        <div class="info-value">
          <span :class="`status-badge status-${tool.status}`">{{ tool.status }}</span>
        </div>
      </div>
    </div>

    <div class="card">
      <h3>Code</h3>
      <pre class="schema">{{ tool.code }}</pre>
    </div>

    <div class="card" v-if="tool.input_schema && Object.keys(tool.input_schema).length > 0">
      <h3>Parameters (JSON Schema)</h3>
      <pre class="schema">{{ JSON.stringify(tool.input_schema, null, 2) }}</pre>
    </div>

    <div class="card">
      <h3>Config</h3>
      <pre class="schema">{{ configJson }}</pre>
    </div>
  </div>
  <div v-else class="loading">Tool not found</div>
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

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 18px;
}

.card h3 {
  font-size: 16px;
  font-weight: 650;
}

.info-grid {
  display: grid;
  grid-template-columns: 120px 1fr;
  gap: 14px 16px;
}

.info-label {
  font-size: 13px;
  color: var(--text-muted);
  padding-top: 2px;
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

.schema {
  background: #1e293b;
  color: #e2e8f0;
  padding: 16px;
  border-radius: var(--radius-sm);
  font-size: 13px;
  line-height: 1.6;
  overflow-x: auto;
  font-family: var(--mono);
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
  transition: background 0.18s ease, transform 0.12s ease;
}

.btn-primary:hover:not(:disabled) {
  background: var(--accent-strong);
  transform: translateY(-1px);
}

.btn-primary:disabled {
  background: #cbd5e1;
  box-shadow: none;
  cursor: not-allowed;
}

.loading {
  text-align: center;
  color: var(--text-muted);
  padding: 48px;
}
</style>
