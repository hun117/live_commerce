<script setup>
import { ref } from 'vue'
import { api, viewer, when, won } from '../../api/client'

const orders = ref(null)
const error = ref('')
api(`/orders?session_id=${viewer().sessionId}`).then((d) => (orders.value = d)).catch((e) => (error.value = e.message))
</script>

<template>
  <main class="page stack">
    <h1>내 주문</h1>
    <p class="muted">모의 주문입니다. 실제 결제·배송은 되지 않아요.</p>
    <p v-if="error" class="error">{{ error }}</p>
    <p v-else-if="orders && !orders.length">아직 주문이 없어요. <RouterLink to="/">방송 보러 가기</RouterLink></p>
    <table v-else-if="orders">
      <thead><tr><th>상품</th><th>방송</th><th>수량</th><th>금액</th><th>주문 시각</th></tr></thead>
      <tbody>
        <tr v-for="o in orders" :key="o.id">
          <td>{{ o.product_name }}</td>
          <td><RouterLink :to="`/live/${o.live_id}`">{{ o.live_title }}</RouterLink></td>
          <td class="num">{{ o.quantity }}</td>
          <td class="num">{{ won(o.amount) }}</td>
          <td class="num">{{ when(o.created_at) }}</td>
        </tr>
      </tbody>
    </table>
  </main>
</template>
