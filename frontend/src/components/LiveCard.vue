<script setup>
import { computed } from 'vue'
import { day, won } from '../api/client'
import { viewerImage } from '../viewerImages'

const props = defineProps({ live: { type: Object, required: true } })
const image = computed(() => viewerImage(props.live.thumbnail_url || props.live.featured_product?.image_url))
const extraProducts = computed(() => props.live.product_count - (props.live.featured_product ? 1 : 0))
</script>

<template>
  <RouterLink :to="`/live/${live.id}`" :class="['broadcast-card', { scheduled: live.status === 'SCHEDULED' }]">
    <div class="card-image">
      <img v-if="image" :src="image" alt="" loading="lazy" />
      <div v-if="live.status === 'LIVE'" class="card-status">
        <span class="viewer-chip is-live">라이브</span>
        <span class="view-count num">{{ (live.viewers ?? 0).toLocaleString('ko-KR') }}명 시청</span>
      </div>
      <span v-else-if="live.status === 'ENDED'" class="play-icon" aria-hidden="true"></span>
    </div>
    <div class="card-copy">
      <time v-if="live.status === 'SCHEDULED'" :datetime="live.scheduled_at" class="scheduled-time num">{{ day(live.scheduled_at) }}</time>
      <h3>{{ live.title }}</h3>
      <div v-if="live.featured_product" class="product-summary">
        <span class="product-name">{{ live.featured_product.name }}</span>
        <span class="product-price">
          <strong class="num">{{ won(live.featured_product.price) }}</strong>
          <small v-if="extraProducts > 0">외 {{ extraProducts }}개</small>
        </span>
      </div>
      <small v-else-if="extraProducts > 0" class="product-name">상품 {{ extraProducts }}개</small>
    </div>
    <span v-if="live.status === 'SCHEDULED'" class="viewer-chevron" aria-hidden="true"></span>
  </RouterLink>
</template>

<style scoped>
.broadcast-card { display: block; border-radius: 11px; text-decoration: none; }
.broadcast-card:hover h3 { text-decoration: underline; text-underline-offset: 3px; }
.card-image { position: relative; aspect-ratio: 4 / 5; border-radius: 11px; overflow: hidden; background: var(--viewer-ice); }
.card-image img { width: 100%; height: 100%; object-fit: cover; }
.card-status { position: absolute; top: 9px; left: 9px; right: 9px; display: flex; flex-wrap: wrap; gap: 5px; }
.view-count { align-content: center; padding: 3px 7px; border-radius: 5px; background: #18213be8; color: white; font-size: .72rem; font-weight: 800; }
.play-icon { position: absolute; display: grid; place-items: center; bottom: 10px; right: 10px; width: 35px; height: 35px; border-radius: 50%; background: #18213be8; }
.play-icon::before { content: ""; margin-left: 2px; border: 5px solid transparent; border-left: 8px solid white; border-right: 0; }
.card-copy { padding: 10px 1px 2px; min-width: 0; }
.card-copy h3 { font-size: .97rem; overflow-wrap: anywhere; }
.product-summary { display: grid; gap: 1px; margin-top: 6px; }
.product-name, .product-price small { color: var(--viewer-muted); font-size: .79rem; }
.product-name { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.product-price { display: flex; align-items: baseline; gap: 6px; flex-wrap: wrap; font-size: .9rem; }

.scheduled { display: grid; grid-template-columns: 68px minmax(0, 1fr) auto; gap: 11px; align-items: center; padding: 12px 4px; }
.scheduled:hover { background: #e7ebfc; }
.scheduled .card-image { aspect-ratio: 1; border-radius: 8px; }
.scheduled .card-copy { padding: 0; }
.scheduled-time { display: block; color: var(--viewer-blue); font-size: .78rem; font-weight: 800; margin-bottom: 3px; }
.scheduled .product-summary { margin-top: 4px; }
.scheduled .viewer-chevron { color: #536493; margin-right: 3px; }
</style>