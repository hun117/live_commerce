<script setup>
import { day, won } from '../api/client'
defineProps({ live: Object })
</script>

<template>
  <RouterLink :to="`/live/${live.id}`" class="card">
    <div class="thumb">
      <img :src="live.thumbnail_url" alt="" />
      <span class="tags">
        <template v-if="live.status === 'LIVE'">
          <span class="badge live">LIVE</span><span class="badge num">{{ live.viewers }}명 시청</span>
        </template>
        <span v-else-if="live.status === 'SCHEDULED'" class="badge num">{{ day(live.scheduled_at) }}</span>
        <span v-else class="badge">다시보기</span>
      </span>
      <p class="cap">{{ live.title }}</p>
    </div>
    <div v-if="live.featured_product" class="prod">
      <img :src="live.featured_product.image_url" alt="" />
      <span>
        <span class="pname">{{ live.featured_product.name }}</span>
        <b class="num">{{ won(live.featured_product.price) }}</b>
      </span>
    </div>
  </RouterLink>
</template>

<style scoped>
.card { display: block; width: 176px; flex: none; text-decoration: none; }
.thumb { position: relative; aspect-ratio: 9 / 16; border-radius: 10px; overflow: hidden; background: var(--ink); }
.thumb > img { width: 100%; height: 100%; object-fit: cover; }
.tags { position: absolute; top: 8px; left: 8px; display: flex; gap: 4px; }
.cap {
  position: absolute; left: 0; right: 0; bottom: 0; margin: 0; padding: 32px 10px 10px;
  color: #fff; font-weight: 700; font-size: .92rem; line-height: 1.35;
  background: linear-gradient(transparent, rgba(0, 0, 0, .7));
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
}
.card:hover .cap { text-decoration: underline; }
.prod { display: flex; gap: 8px; align-items: center; margin-top: 8px; }
.prod img { width: 40px; height: 40px; border-radius: 6px; flex: none; }
.prod > span { display: flex; flex-direction: column; min-width: 0; font-size: .85rem; }
.pname { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; color: var(--muted); }
</style>
