<script setup>
import { computed, ref } from 'vue'
import { api, day, won } from '../../api/client'
import LiveCard from '../../components/LiveCard.vue'

const lives = ref(null)
const error = ref('')
api('/lives').then((d) => (lives.value = d)).catch((e) => (error.value = e.message))

const pick = computed(() => lives.value && (
  lives.value.find((l) => l.is_home_pick && l.status !== 'ENDED') || lives.value.find((l) => l.status === 'LIVE')))
const rows = computed(() => lives.value ? [
  { title: '지금 라이브', items: lives.value.filter((l) => l.status === 'LIVE'), empty: '진행 중인 방송이 없어요. 라이브 예고를 확인해 보세요.' },
  { title: '라이브 예고', items: lives.value.filter((l) => l.status === 'SCHEDULED'), empty: '예정된 방송이 없어요.' },
  { title: '다시보기', items: lives.value.filter((l) => l.status === 'ENDED' && l.replay_url).reverse(), empty: '아직 다시볼 방송이 없어요.' },
] : [])
</script>

<template>
  <main>
    <section v-if="pick" class="hero" :style="{ '--art': `url(${pick.thumbnail_url})` }">
      <div class="hero-inner">
        <RouterLink :to="`/live/${pick.id}`" class="hero-thumb" :aria-label="`${pick.title} 보기`">
          <img :src="pick.thumbnail_url" alt="" />
          <span class="tags">
            <span v-if="pick.status === 'LIVE'" class="badge live">LIVE</span>
            <span v-else class="badge num">{{ day(pick.scheduled_at) }}</span>
          </span>
        </RouterLink>
        <div class="hero-text">
          <p class="when num">{{ pick.status === 'LIVE' ? `${pick.viewers}명이 보고 있어요` : `${day(pick.scheduled_at)} 시작` }}</p>
          <h1>{{ pick.title }}</h1>
          <p class="desc">{{ pick.description }}</p>
          <div v-if="pick.featured_product" class="hero-prod">
            <img :src="pick.featured_product.image_url" alt="" />
            <span>{{ pick.featured_product.name }}<b class="num">{{ won(pick.featured_product.price) }}</b></span>
          </div>
          <RouterLink :to="`/live/${pick.id}`" class="button go">{{ pick.status === 'LIVE' ? '방송 보러 가기' : '판매 상품 미리 보기' }}</RouterLink>
        </div>
      </div>
    </section>

    <div class="page">
      <p v-if="error" class="error">방송 목록을 불러오지 못했습니다: {{ error }}</p>
      <p v-else-if="!lives" class="muted">방송 목록을 불러오는 중…</p>
      <section v-for="row in rows" :key="row.title" class="row">
        <h2>{{ row.title }} <span v-if="row.items.length" class="muted num">{{ row.items.length }}</span></h2>
        <div v-if="row.items.length" class="scroller">
          <LiveCard v-for="l in row.items" :key="l.id" :live="l" />
        </div>
        <p v-else class="muted">{{ row.empty }}</p>
      </section>
    </div>
  </main>
</template>

<style scoped>
/* 홈 상단 방송: 썸네일을 크게 흐려 배경으로 깔아 방송마다 색이 달라진다 */
.hero { position: relative; overflow: hidden; color: #fff; background: var(--ink); }
.hero::before { content: ""; position: absolute; inset: -60px; background: var(--art) center / cover; filter: blur(48px) brightness(.55) saturate(1.3); }
.hero-inner { position: relative; max-width: 1180px; margin: 0 auto; padding: 40px 20px; display: grid; grid-template-columns: 220px minmax(0, 1fr); gap: 40px; align-items: center; }
.hero-thumb { position: relative; display: block; aspect-ratio: 9 / 16; border-radius: 12px; overflow: hidden; box-shadow: 0 12px 40px rgba(0, 0, 0, .35); }
.hero-thumb img { width: 100%; height: 100%; object-fit: cover; }
.tags { position: absolute; top: 10px; left: 10px; display: flex; gap: 4px; }
.hero-text { max-width: 34rem; }
.when { margin: 0 0 6px; font-weight: 700; }
.hero h1 { font-size: 2.25rem; letter-spacing: -.02em; }
.desc { opacity: .85; margin: 10px 0 20px; }
.hero-prod { display: flex; gap: 12px; align-items: center; background: rgba(255, 255, 255, .12); border-radius: 10px; padding: 10px; max-width: 22rem; }
.hero-prod img { width: 52px; height: 52px; border-radius: 6px; }
.hero-prod span { display: flex; flex-direction: column; }
.hero-prod b { font-size: 1.15rem; }
.go { margin-top: 20px; background: #fff; border-color: #fff; color: var(--ink); padding: 12px 22px; border-radius: 24px; }
.row { margin-top: 36px; }
.row h2 span { font-weight: 700; margin-left: 4px; }
.scroller { display: flex; gap: 16px; overflow-x: auto; padding: 14px 0 8px; }
@media (max-width: 640px) {
  .hero-inner { grid-template-columns: 120px minmax(0, 1fr); gap: 16px; padding: 24px 16px; align-items: start; }
  .hero h1 { font-size: 1.35rem; }
  .desc { display: none; }
  .hero-prod { display: none; }
  .go { margin-top: 12px; padding: 8px 16px; }
}
</style>
