<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { adminToken } from './api/client'

const route = useRoute()
const router = useRouter()
const isAdmin = computed(() => route.path.startsWith('/admin'))
function logout() {
  adminToken.clear()
  router.push('/admin/login')
}
</script>

<template>
  <header v-if="isAdmin" class="bar admin">
    <nav class="inner" aria-label="관리자 메뉴">
      <RouterLink to="/admin" class="brand">미니 라이브 관리자</RouterLink>
      <RouterLink to="/admin">방송</RouterLink>
      <RouterLink to="/admin/products">상품</RouterLink>
      <RouterLink to="/" class="end">시청자 화면</RouterLink>
      <button v-if="route.path !== '/admin/login'" class="logout" @click="logout">로그아웃</button>
    </nav>
  </header>
  <header v-else-if="!route.path.startsWith('/live/')" class="viewer-ui viewer-bar">
    <nav class="viewer-wrap viewer-nav" aria-label="시청자 메뉴">
      <RouterLink to="/" class="viewer-brand">
        <span class="brand-mark" aria-hidden="true"></span>미니 라이브
      </RouterLink>
      <RouterLink to="/orders" class="order-link">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" aria-hidden="true">
          <path d="M5 8h14l1 12H4L5 8Z" stroke-linejoin="round" />
          <path d="M9 9V6a3 3 0 0 1 6 0v3" stroke-linecap="round" />
        </svg>
        내 주문
      </RouterLink>
    </nav>
  </header>
  <RouterView :key="route.path === '/' ? '/' : route.fullPath" />
</template>

<style>
.bar { background: var(--surface); border-bottom: 1px solid var(--line); }
.bar.admin { background: var(--ink); color: #fff; border: 0; }
.bar .inner { max-width: 1180px; margin: 0 auto; padding: 12px 20px; display: flex; gap: 20px; align-items: center; }
.bar a { text-decoration: none; font-weight: 700; }
.bar a.router-link-exact-active:not(.brand) { text-decoration: underline; text-underline-offset: 6px; text-decoration-thickness: 2px; }
.brand { font-weight: 800; font-size: 1.1rem; }
.end { margin-left: auto; }
.bar.admin .logout { background: transparent; color: #fff; border-color: #fff; padding: 4px 10px; }
.viewer-bar { background: white; border-bottom: 1px solid var(--viewer-line); }
.viewer-nav { display: flex; align-items: center; justify-content: space-between; min-height: calc(var(--viewer-header-height) - 1px); gap: 16px; }
.viewer-brand, .order-link { display: inline-flex; align-items: center; text-decoration: none; gap: 9px; }
.viewer-brand { font-size: 1.32rem; font-weight: 900; letter-spacing: -.065em; }
.brand-mark { display: grid; place-items: center; width: 34px; height: 29px; border-radius: 9px 9px 9px 3px; background: var(--viewer-blue); }
.brand-mark::before { content: ""; border: 6px solid transparent; border-left: 9px solid white; border-right: 0; margin-left: 2px; }
.order-link { min-height: 44px; font-size: .875rem; font-weight: 750; }
.order-link svg { width: 21px; height: 21px; }
.order-link:hover, .order-link.router-link-active { color: var(--viewer-blue); }
@media (max-width: 600px) {
  .viewer-brand { font-size: 1.2rem; }
  .brand-mark { width: 30px; height: 26px; }
}
</style>
