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
  <header v-if="!route.path.startsWith('/live/')" :class="['bar', { admin: isAdmin }]">
    <nav class="inner">
      <RouterLink :to="isAdmin ? '/admin' : '/'" class="brand">미니 라이브{{ isAdmin ? ' 관리자' : '' }}</RouterLink>
      <template v-if="isAdmin">
        <RouterLink to="/admin">방송</RouterLink>
        <RouterLink to="/admin/products">상품</RouterLink>
        <RouterLink to="/" class="end">시청자 화면</RouterLink>
        <button v-if="route.path !== '/admin/login'" class="logout" @click="logout">로그아웃</button>
      </template>
      <template v-else>
        <RouterLink to="/orders" class="end">내 주문</RouterLink>
      </template>
    </nav>
  </header>
  <RouterView :key="route.fullPath" />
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
</style>
