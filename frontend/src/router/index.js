import { createRouter, createWebHistory } from 'vue-router'
import { adminToken } from '../api/client'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: () => import('../pages/user/HomePage.vue') },
    { path: '/live/:id', component: () => import('../pages/user/LivePage.vue') },
    { path: '/replay/:id', component: () => import('../pages/user/ReplayPage.vue') },
    { path: '/orders', component: () => import('../pages/user/OrdersPage.vue') },
    { path: '/admin/login', component: () => import('../pages/admin/AdminLogin.vue') },
    { path: '/admin', component: () => import('../pages/admin/AdminLives.vue') },
    { path: '/admin/products', component: () => import('../pages/admin/AdminProducts.vue') },
    { path: '/admin/lives/:id/studio', component: () => import('../pages/admin/AdminStudio.vue') },
    { path: '/admin/lives/:id/report', component: () => import('../pages/admin/AdminReport.vue') },
  ],
})

// 관리자 화면은 로그인한 브라우저에서만 (실제 권한 검사는 서버가 한다)
router.beforeEach((to) => {
  if (to.path.startsWith('/admin') && to.path !== '/admin/login' && !adminToken.get()) return '/admin/login'
})

export default router
