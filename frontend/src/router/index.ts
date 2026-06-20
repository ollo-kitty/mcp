import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'dashboard',
      component: () => import('../views/DashboardView.vue'),
    },
    {
      path: '/tools',
      name: 'tools',
      component: () => import('../views/ToolsView.vue'),
    },
    {
      path: '/tools/new',
      name: 'tool-new',
      component: () => import('../views/ToolEditorView.vue'),
    },
    {
      path: '/tools/:name/edit',
      name: 'tool-edit',
      component: () => import('../views/ToolEditorView.vue'),
    },
    {
      path: '/tools/:name',
      name: 'tool-detail',
      component: () => import('../views/ToolDetailView.vue'),
    },
    {
      path: '/logs',
      name: 'logs',
      component: () => import('../views/CallHistoryView.vue'),
    },
    {
      path: '/logs/:id',
      name: 'log-detail',
      component: () => import('../views/LogDetailView.vue'),
    },
  ],
})

export default router
