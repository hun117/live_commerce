<script setup>
import { computed } from 'vue'
import { when, won } from '../api/client'
const props = defineProps({ live: Object })
const to = computed(() => (props.live.status === 'ENDED' ? `/replay/${props.live.id}` : `/live/${props.live.id}`))
</script>

<template>
  <RouterLink :to="to" class="card">
    <div class="thumb">
      <img :src="live.thumbnail_url" alt="" />
      <span v-if="live.status === 'LIVE'" class="badge live tally on">방송 중</span>
      <span v-else-if="live.status === 'SCHEDULED'" class="badge num">{{ when(live.scheduled_at) }}</span>
      <span v-else class="badge">다시보기</span>
    </div>
    <h3>{{ live.title }}</h3>
    <p v-if="live.featured_product" class="product">
      {{ live.featured_product.name }} <b class="num">{{ won(live.featured_product.price) }}</b>
      <span v-if="live.product_count > 1" class="muted"> 외 {{ live.product_count - 1 }}개</span>
    </p>
  </RouterLink>
</template>

<style scoped>
.card { display: block; text-decoration: none; width: 260px; flex: none; }
.thumb { position: relative; aspect-ratio: 16 / 9; border-radius: var(--radius); overflow: hidden; background: var(--ink); }
.thumb img { width: 100%; height: 100%; object-fit: cover; }
.badge { position: absolute; left: 8px; top: 8px; background: var(--surface); color: var(--ink); font-size: .8rem; font-weight: 700; padding: 2px 8px; border-radius: 3px; }
.badge.live { background: var(--onair); color: #fff; }
.badge.live.tally.on { color: #fff; }
h3 { margin-top: 10px; }
.card:hover h3 { text-decoration: underline; }
.product { margin: 2px 0 0; font-size: .92rem; }
</style>
