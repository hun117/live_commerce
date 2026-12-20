<script setup>
import { computed, ref } from 'vue'
import { api, day, won } from '../../api/client'
import winterFeature from '../../assets/viewer/winter-feature.webp'
import LiveCard from '../../components/LiveCard.vue'
import { viewerImage } from '../../viewerImages'

const lives = ref(null)
const error = ref('')

async function load() {
  error.value = ''
  try {
    lives.value = await api('/lives')
  } catch (e) {
    error.value = e.message
  }
}
load()

const onAir = computed(() => lives.value?.filter((live) => live.status === 'LIVE') ?? [])
const upcoming = computed(() => lives.value?.filter((live) => live.status === 'SCHEDULED') ?? [])
const replays = computed(() => lives.value?.filter((live) => live.status === 'ENDED' && live.replay_url).reverse() ?? [])
const pick = computed(() => lives.value?.find((live) => live.is_home_pick && live.status !== 'ENDED') ?? onAir.value[0])
const featureImage = computed(() => {
  const url = pick.value?.thumbnail_url || pick.value?.featured_product?.image_url
  return url === '/mock/p1.svg' ? winterFeature : viewerImage(url)
})
</script>

<template>
  <main class="viewer-ui home">
    <div class="viewer-wrap">
      <nav v-if="lives" class="program-nav" aria-label="방송 바로가기">
        <a href="#on-air"><span class="live-dot" aria-hidden="true"></span>지금 라이브</a>
        <a href="#upcoming">라이브 예고</a>
        <a href="#replays">다시보기</a>
      </nav>

      <!-- 추천 방송: 썸네일을 크게 흐려 배경으로 깔아 방송마다 색이 달라진다 -->
      <section v-if="pick" class="feature" :style="{ '--art': `url(${featureImage})` }" aria-labelledby="feature-title">
        <RouterLink :to="`/live/${pick.id}`" class="feature-thumb" :aria-label="`${pick.title} 보기`">
          <img v-if="featureImage" :src="featureImage" alt="" fetchpriority="high" />
          <span class="feature-tags">
            <span v-if="pick.status === 'LIVE'" class="viewer-chip is-live">라이브</span>
            <span v-else class="viewer-chip num">{{ day(pick.scheduled_at) }}</span>
          </span>
        </RouterLink>
        <div class="feature-copy">
          <p class="feature-status num">
            <template v-if="pick.status === 'LIVE'">{{ (pick.viewers ?? 0).toLocaleString('ko-KR') }}명이 보고 있어요</template>
            <time v-else :datetime="pick.scheduled_at">{{ day(pick.scheduled_at) }} 시작</time>
          </p>
          <h1 id="feature-title">{{ pick.title }}</h1>
          <p v-if="pick.description" class="feature-description">{{ pick.description }}</p>
          <div v-if="pick.featured_product" class="feature-product">
            <img :src="viewerImage(pick.featured_product.image_url)" alt="" />
            <span>{{ pick.featured_product.name }}<strong class="num">{{ won(pick.featured_product.price) }}</strong></span>
          </div>
          <RouterLink :to="`/live/${pick.id}`" class="feature-go">
            {{ pick.status === 'LIVE' ? '방송 보러 가기' : '판매 상품 미리 보기' }}
          </RouterLink>
        </div>
      </section>
      <h1 v-else class="sr-only">미니 라이브 방송</h1>

      <div v-if="error" class="viewer-empty load-state" role="alert">
        <p>방송 목록을 불러오지 못했어요. {{ error }}</p>
        <button type="button" class="viewer-action" @click="load">다시 시도</button>
      </div>
      <p v-else-if="!lives" class="viewer-empty load-state" role="status">방송 목록을 불러오는 중이에요.</p>

      <div v-else class="program">
        <section id="on-air" class="now" aria-labelledby="now-title">
          <header class="section-heading">
            <h2 id="now-title">지금 라이브</h2>
            <span v-if="onAir.length" class="live-total num">{{ onAir.length }}개 방송 중</span>
          </header>
          <ul v-if="onAir.length" class="broadcast-rail">
            <li v-for="live in onAir" :key="live.id"><LiveCard :live="live" /></li>
          </ul>
          <p v-else class="viewer-empty">진행 중인 방송이 없어요. <a href="#upcoming">라이브 예고</a>를 확인해 보세요.</p>
        </section>

        <section id="upcoming" class="upcoming" aria-labelledby="upcoming-title">
          <header class="section-heading">
            <h2 id="upcoming-title">라이브 예고</h2>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">
              <rect x="3.5" y="5.5" width="17" height="15" rx="2" />
              <path d="M7.5 3.5v4m9-4v4M4 10h16" stroke-linecap="round" />
            </svg>
          </header>
          <ol v-if="upcoming.length" class="schedule">
            <li v-for="live in upcoming" :key="live.id"><LiveCard :live="live" /></li>
          </ol>
          <p v-else class="schedule-empty">예정된 방송이 없어요.</p>
        </section>

        <section id="replays" class="replays" aria-labelledby="replays-title">
          <header class="section-heading"><h2 id="replays-title">다시보기</h2></header>
          <ul v-if="replays.length" class="broadcast-rail">
            <li v-for="live in replays" :key="live.id"><LiveCard :live="live" /></li>
          </ul>
          <p v-else class="viewer-empty">아직 다시 볼 수 있는 방송이 없어요.</p>
        </section>
      </div>
    </div>
  </main>
</template>

<style scoped>
.home { background: white; min-height: calc(100dvh - var(--viewer-header-height)); padding-bottom: 64px; }
.program-nav { display: flex; align-items: center; gap: clamp(18px, 4vw, 35px); min-height: 56px; }
.program-nav a { display: inline-flex; align-items: center; gap: 7px; padding-block: 10px; color: var(--viewer-muted); font-size: .92rem; font-weight: 800; text-decoration: none; }
.program-nav a:first-child { color: var(--viewer-ink); }
.program-nav a:hover { color: var(--viewer-blue); text-decoration: underline; text-underline-offset: 4px; }
.live-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--viewer-live); }

.feature { position: relative; isolation: isolate; display: grid; grid-template-columns: 220px minmax(0, 1fr); gap: 40px; align-items: center; padding: 36px clamp(20px, 4vw, 44px); border-radius: 20px; overflow: hidden; background: #1e1e23; color: white; }
.feature::before { content: ""; position: absolute; inset: -60px; z-index: -1; background: var(--art) center / cover; filter: blur(48px) brightness(.55) saturate(1.3); }
.feature-thumb { position: relative; display: block; aspect-ratio: 9 / 16; border-radius: 12px; overflow: hidden; background: #2b2b33; box-shadow: 0 12px 40px rgba(0, 0, 0, .35); }
.feature-thumb img { width: 100%; height: 100%; object-fit: cover; }
.feature-tags { position: absolute; top: 10px; left: 10px; display: flex; gap: 4px; }
.feature-copy { min-width: 0; max-width: 34rem; }
.feature-status { margin: 0 0 6px; font-weight: 800; font-size: .92rem; }
.feature h1 { font-size: clamp(1.85rem, 3.15vw, 2.6rem); line-height: 1.15; letter-spacing: -.04em; overflow-wrap: anywhere; color: white; }
.feature-description { margin: 10px 0 0; opacity: .85; overflow-wrap: anywhere; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.feature-product { display: flex; gap: 12px; align-items: center; max-width: 22rem; margin-top: 20px; padding: 10px; border-radius: 10px; background: rgba(255, 255, 255, .12); }
.feature-product img { width: 52px; height: 52px; border-radius: 6px; object-fit: cover; flex: none; }
.feature-product span { display: grid; min-width: 0; font-size: .9rem; }
.feature-product strong { font-size: 1.15rem; }
.feature-go { display: inline-block; margin-top: 20px; padding: 12px 22px; border-radius: 24px; background: white; color: var(--viewer-ink); font-weight: 800; text-decoration: none; }
.feature-go:hover { text-decoration: underline; }
.feature-go:focus-visible, .feature-thumb:focus-visible { outline: 3px solid white; outline-offset: 3px; }

.program { display: grid; grid-template-columns: minmax(0, 1fr) minmax(280px, .65fr); grid-template-areas: "now upcoming" "replays replays"; gap: 36px 34px; margin-top: 38px; align-items: start; }
.program > section { min-width: 0; scroll-margin-top: 16px; }
.now { grid-area: now; }
.upcoming { grid-area: upcoming; background: #f1f3ff; border-radius: 16px; padding: 22px; }
.replays { grid-area: replays; border-top: 1px solid var(--viewer-line); padding-top: 26px; }
.section-heading { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 15px; }
.section-heading h2 { font-size: clamp(1.35rem, 2.3vw, 1.7rem); }
.now .section-heading { justify-content: flex-start; gap: 12px; }
.live-total { color: var(--viewer-live); font-size: .82rem; font-weight: 800; }
.section-heading svg { width: 23px; height: 23px; color: var(--viewer-blue); flex: none; }
.broadcast-rail, .schedule { margin: 0; list-style: none; }
.broadcast-rail { display: flex; gap: 14px; overflow-x: auto; margin-inline: -4px; padding: 4px 4px 9px; scroll-snap-type: x proximity; scroll-padding-inline: 4px; scrollbar-width: thin; }
.broadcast-rail li { flex: 0 0 clamp(148px, 22vw, 236px); min-width: 0; scroll-snap-align: start; }
.schedule { padding: 0; display: grid; }
.schedule li { border-top: 1px solid #dce1f6; }
.schedule-empty { color: var(--viewer-muted); margin: 0; padding-block: 12px; }
.load-state { margin-top: 26px; }
.load-state p { margin-top: 0; }

@media (max-width: 760px) {
  .program { grid-template-columns: minmax(0, 1fr); grid-template-areas: "now" "upcoming" "replays"; gap: 28px; margin-top: 28px; }
  .broadcast-rail li { flex-basis: clamp(148px, 43vw, 208px); }
}
@media (max-width: 600px) {
  .home { padding-bottom: 40px; }
  .program-nav { min-height: 50px; }
  .program-nav a { font-size: .86rem; }
  .feature { grid-template-columns: 112px minmax(0, 1fr); gap: 16px; align-items: start; padding: 20px 16px; border-radius: 15px; }
  .feature h1 { font-size: 1.35rem; }
  .feature-description, .feature-product { display: none; }
  .feature-go { margin-top: 12px; padding: 8px 16px; font-size: .9rem; }
  .broadcast-rail li { flex-basis: min(208px, calc((100% - 14px) / 2)); }
  .upcoming { padding: 17px; }
}
@media (prefers-reduced-motion: reduce) { .broadcast-rail { scroll-snap-type: none; } }
</style>
