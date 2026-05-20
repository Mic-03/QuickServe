import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/',       component: () => import('../views/HomeView.vue') },
  { path: '/menu',   component: () => import('../views/MenuView.vue') },
  { path: '/orders', component: () => import('../views/OrderView.vue') },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
