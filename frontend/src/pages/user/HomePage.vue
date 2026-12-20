<script setup>
import { computed, ref } from 'vue'
import { api, when } from '../../api/client'
import LiveCard from '../../components/LiveCard.vue'
import PriceCaption from '../../components/PriceCaption.vue'

const lives = ref(null)
const error = ref('')
api('/lives').then((d) => (lives.value = d)).catch((e) => (error.value = e.message))

const pick = computed(() => lives.value && (
  lives.value.find((l) => l.is_home_pick && l.status !== 'ENDED') || lives.value.find((l) => l.status === 'LIVE')))
const rows = computed(() => lives.value ? [
  { title: '지금 방송 중', items: lives.value.filter((l) => l.status === 'LIVE'), empty: '진행 중인 방송이 없어요.' },
  { title: '곧 시작', items: lives.value.filter((l) => l.status === 'SCHEDULED'), empty: '예정된 방송이 없어요.' },
  { title: '다시보기', items: lives.value.filter((l) => l.status === 'ENDED' && l.replay_url).reverse(), empty: '아직 다시볼 방송이 없어요.' },
] : [])
</script>

<template>
  <main class="page">
    <p v-if="error" class="error">방송 목록을 불러오지 못했습니다: {{ error }}</p>
    <p v-else-if="!lives" class="muted">방송 목록을 불러오는 중…</p>

    <RouterLink v-if="pick" :to="`/live/${pick.id}`" class="hero">
      <div class="frame">
        <img :src="pick.thumbnail_url" alt="" />
        <PriceCaption :product="pick.featured_product" :title="pick.title" :live="pick.status === 'LIVE'">
          <span v-if="pick.status === 'SCHEDULED'" class="starts num">{{ when(pick.scheduled_at) }} 시작</span>
        </PriceCaption>
      </div>
    </RouterLink>

    <section v-for="row in rows" :key="row.title" class="row">
      <h2>{{ row.title }}</h2>
      <div v-if="row.items.length" class="scroller">
        <LiveCard v-for="l in row.items" :key="l.id" :live="l" />
      </div>
      <p v-else class="muted">{{ row.empty }}</p>
    </section>
  </main>
</template>

<style scoped>
.hero { display: block; max-width: 880px; text-decoration: none; }
.hero .frame { border-radius: 10px; }
.starts { background: #fff; color: var(--ink); font-weight: 800; padding: 2px 10px; border-radius: 3px; }
.row { margin-top: 40px; }
.scroller { display: flex; gap: 20px; overflow-x: auto; padding: 12px 0 8px; }
</style>
