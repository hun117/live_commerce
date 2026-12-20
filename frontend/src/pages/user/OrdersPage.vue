<script setup>
import { ref } from 'vue'
import { api, viewer, when, won } from '../../api/client'

const orders = ref(null)
const error = ref('')

async function load() {
  error.value = ''
  try {
    orders.value = await api(`/orders?session_id=${viewer().sessionId}`)
  } catch (e) {
    error.value = e.message
  }
}
load()
</script>

<template>
  <main class="viewer-ui orders-page">
    <div class="viewer-wrap orders-inner">
      <header class="orders-heading">
        <h1>내 주문 <span v-if="orders?.length" class="num">{{ orders.length }}건</span></h1>
        <p>모의 주문 내역이에요. 실제 결제와 배송은 진행되지 않아요.</p>
      </header>

      <div v-if="error" class="viewer-empty orders-state" role="alert">
        <p>주문을 불러오지 못했어요. {{ error }}</p>
        <button type="button" class="viewer-action" @click="load">다시 시도</button>
      </div>
      <p v-else-if="!orders" class="viewer-empty orders-state" role="status">주문을 불러오는 중이에요.</p>
      <div v-else-if="!orders.length" class="viewer-empty orders-state">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">
          <path d="M5 8h14l1 12H4L5 8Z" stroke-linejoin="round" />
          <path d="M9 9V6a3 3 0 0 1 6 0v3" stroke-linecap="round" />
        </svg>
        <h2>아직 주문 내역이 없어요</h2>
        <RouterLink to="/" class="viewer-action">방송 둘러보기 <span class="viewer-chevron" aria-hidden="true"></span></RouterLink>
      </div>

      <ol v-else class="order-list">
        <li v-for="order in orders" :key="order.id" class="order">
          <div class="order-meta">
            <time :datetime="order.created_at" class="num">{{ when(order.created_at) }}</time>
            <span v-if="order.status === 'CONFIRMED'" class="viewer-chip">주문 완료</span>
            <span v-else-if="order.status === 'CREATED'" class="viewer-chip">주문 접수</span>
          </div>
          <div class="order-body">
            <div class="order-product">
              <h2>{{ order.product_name }}</h2>
              <RouterLink :to="`/live/${order.live_id}`">{{ order.live_title }} <span class="viewer-chevron" aria-hidden="true"></span></RouterLink>
            </div>
            <div class="order-total num">
              <strong>{{ won(order.amount) }}</strong>
              <span>{{ order.quantity }}개</span>
            </div>
          </div>
        </li>
      </ol>
    </div>
  </main>
</template>

<style scoped>
.orders-page { min-height: calc(100dvh - var(--viewer-header-height)); padding: 46px 0 64px; background: #f8f9fd; }
.orders-inner { max-width: 800px; }
.orders-heading { margin-bottom: 24px; }
.orders-heading h1 { font-size: clamp(1.85rem, 4vw, 2.6rem); }
.orders-heading h1 span { margin-left: 6px; color: var(--viewer-blue); font-size: 1rem; letter-spacing: 0; }
.orders-heading p { color: var(--viewer-muted); margin: 9px 0 0; font-size: .92rem; }
.orders-state { display: grid; justify-items: center; gap: 13px; text-align: center; padding: 40px 18px; background: white; }
.orders-state p { margin: 0; }
.orders-state svg { width: 44px; height: 44px; padding: 9px; border-radius: 12px; background: var(--viewer-ice); color: var(--viewer-blue); }
.orders-state h2 { color: var(--viewer-ink); font-size: 1.12rem; }
.order-list { display: grid; gap: 12px; margin: 0; padding: 0; list-style: none; }
.order { border: 1px solid var(--viewer-line); border-radius: 14px; background: white; padding: 16px 20px; }
.order-meta { display: flex; align-items: center; justify-content: space-between; gap: 8px; padding-bottom: 10px; border-bottom: 1px solid var(--viewer-line); color: var(--viewer-muted); font-size: .8rem; }
.order-body { display: flex; justify-content: space-between; align-items: start; gap: 12px; padding-top: 13px; }
.order-product { min-width: 0; overflow-wrap: anywhere; }
.order-product h2 { font-size: 1.09rem; }
.order-product a { display: inline-block; color: var(--viewer-blue); font-size: .84rem; text-decoration: none; padding: 6px 4px 4px 0; }
.order-product a:hover { text-decoration: underline; }
.order-product .viewer-chevron { margin-left: 4px; width: 5px; height: 5px; }
.order-total { display: grid; justify-items: end; flex: none; }
.order-total strong { font-size: 1.04rem; }
.order-total span { color: var(--viewer-muted); font-size: .82rem; }
@media (max-width: 600px) {
  .orders-page { padding-top: 30px; }
  .order { padding-inline: 14px; }
}
</style>
