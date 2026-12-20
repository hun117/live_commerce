<script setup>
import { won } from '../api/client'
defineProps({ product: Object, title: String, live: Boolean })
</script>

<!-- 홈쇼핑 방송의 하단 자막: 지금 소개하는 상품과 가격 -->
<template>
  <div class="caption">
    <span v-if="live" class="tally on">방송 중</span>
    <div class="what">
      <strong>{{ product ? product.name : title }}</strong>
      <span v-if="product && title" class="sub">{{ title }}</span>
    </div>
    <div v-if="product" class="price num">{{ won(product.price) }}</div>
    <slot />
  </div>
</template>

<style scoped>
.caption {
  position: absolute; left: 0; right: 0; bottom: 0;
  display: flex; align-items: center; gap: 16px; flex-wrap: wrap;
  padding: 12px 16px; background: rgba(27, 31, 59, .92); color: #fff;
}
.caption .tally.on { color: #fff; background: var(--onair); padding: 2px 8px; border-radius: 3px; }
.what { flex: 1 1 12rem; min-width: 0; display: flex; flex-direction: column; }
.what strong { font-size: 1.15rem; font-weight: 800; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.sub { font-size: .85rem; opacity: .75; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.price {
  background: var(--caption); color: var(--ink); font-weight: 800;
  font-size: 1.6rem; padding: 2px 12px; border-radius: 3px; letter-spacing: -.01em;
}
</style>
