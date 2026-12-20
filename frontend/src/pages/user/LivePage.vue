<script setup>
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api, openSocket, saveNickname, viewer, when, won } from '../../api/client'
import { play } from '../../api/webrtc'
import ChatPanel from '../../components/ChatPanel.vue'
import PriceCaption from '../../components/PriceCaption.vue'

const route = useRoute()
const id = Number(route.params.id)
const me = ref(viewer())
const live = ref(null)
const error = ref('')
const chats = ref([])
const viewers = ref(0)
const selected = ref(null)
const notice = ref('')
const video = ref(null)
const muted = ref(true)
const slide = ref(0)
let ws, pc, timer

const pinned = computed(() => live.value?.products.find((p) => p.id === live.value.pinned_product_id))

async function load() {
  try {
    live.value = await api(`/lives/${id}`)
    chats.value = live.value.recent_chats
  } catch (e) {
    error.value = e.message
  }
}

function connect() {
  if (ws) { ws.onclose = null; ws.close() }
  ws = openSocket(id, { session_id: me.value.sessionId, nickname: me.value.nickname }, (m) => {
    if (m.type === 'chat') chats.value.push(m)
    else if (m.type === 'viewer_count') viewers.value = m.count
    else if (m.type === 'pin') live.value.pinned_product_id = m.product_id
    else if (m.type === 'stock') {
      const p = live.value.products.find((x) => x.id === m.product_id)
      if (p) p.stock = m.stock
    } else if (m.type === 'status') load()
  })
  // shortcut: 끊기면 안내만, 자동 재연결은 시청자가 늘면 추가
  ws.onclose = () => (notice.value = '실시간 연결이 끊겼어요. 새로고침하면 다시 연결돼요.')
}

// 영상: 카메라는 WHEP, 사전 녹화는 시작 시각 기준 위치부터, 목업은 이미지 슬라이드
watch(() => [live.value?.status, video.value], async ([status, el]) => {
  clearInterval(timer)
  if (status !== 'LIVE') return
  if (live.value.source_type === 'MOCK') {
    timer = setInterval(() => (slide.value = (slide.value + 1) % (live.value.products.length * 2 + 1)), 4000)
  } else if (el && live.value.source_type === 'CAMERA' && !pc) {
    pc = await play(id, el).catch((e) => (notice.value = e.message))
  } else if (el && live.value.source_type === 'MP4') {
    el.addEventListener('loadedmetadata', () => {
      // 모두가 같은 장면을 보도록 시작 시각 기준 위치로, 영상보다 길게 방송하면 처음부터 반복
      el.currentTime = Math.max((Date.now() - new Date(live.value.started_at)) / 1000, 0) % el.duration
    }, { once: true })
  }
})

// 목업 방송 순서: 방송 안내 → 상품마다 사진, 가격
const mockFrame = computed(() => {
  if (!live.value || slide.value === 0) return { title: live.value?.title }
  const p = live.value.products[Math.floor((slide.value - 1) / 2)]
  return { product: p, showPrice: (slide.value - 1) % 2 === 1 }
})

function setNickname(e) {
  const name = new FormData(e.target).get('nickname').trim()
  if (!name) return
  saveNickname(name)
  me.value = viewer()
  connect()
}

function sendChat(text) {
  ws?.send(JSON.stringify({ type: 'chat', text }))
}

function open(p) {
  selected.value = p
  api(`/lives/${id}/clicks`, { method: 'POST', body: { product_id: p.id, session_id: me.value.sessionId } }).catch(() => {})
}

async function buy(p) {
  notice.value = ''
  if (!me.value.nickname) return (notice.value = '주문하려면 먼저 닉네임을 정해 주세요.')
  try {
    const o = await api(`/lives/${id}/orders`, { method: 'POST', body: {
      product_id: p.id, quantity: 1, session_id: me.value.sessionId, nickname: me.value.nickname } })
    notice.value = `${p.name} 주문 완료 (${won(o.amount)}). 내 주문에서 확인할 수 있어요.`
  } catch (e) {
    notice.value = e.message
  }
}

function toggleSound() {
  muted.value = !muted.value
  video.value.muted = muted.value
}

load().then(() => live.value && connect())
onBeforeUnmount(() => { if (ws) { ws.onclose = null; ws.close() } pc?.close(); clearInterval(timer) })
</script>

<template>
  <main class="page">
    <p v-if="error" class="error">{{ error }}</p>
    <template v-else-if="live">
      <!-- 예정 방송 -->
      <section v-if="live.status === 'SCHEDULED'" class="upcoming stack">
        <p class="tally">방송 예정</p>
        <h1>{{ live.title }}</h1>
        <p class="when num">{{ when(live.scheduled_at) }} 시작</p>
        <p>{{ live.description }}</p>
        <h2>판매 예정 상품</h2>
        <ul class="products">
          <li v-for="p in live.products" :key="p.id"><img :src="p.image_url" alt="" /><span>{{ p.name }}</span><b class="num">{{ won(p.price) }}</b></li>
        </ul>
      </section>

      <!-- 종료 -->
      <section v-else-if="live.status === 'ENDED'" class="stack">
        <h1>{{ live.title }}</h1>
        <p>방송이 끝났어요.</p>
        <RouterLink v-if="live.replay_url" :to="`/replay/${live.id}`" class="button primary">다시보기</RouterLink>
      </section>

      <!-- 방송 중 -->
      <div v-else class="studio">
        <div class="main">
          <div class="frame">
            <video v-if="live.source_type === 'CAMERA'" ref="video" autoplay playsinline muted></video>
            <video v-else-if="live.source_type === 'MP4'" ref="video" :src="live.video_url" autoplay playsinline muted loop></video>
            <div v-else class="mock">
              <img v-if="mockFrame.product" :src="mockFrame.product.image_url" alt="" />
              <p v-else class="mock-title">{{ mockFrame.title }}</p>
              <p v-if="mockFrame.showPrice" class="mock-price num">{{ won(mockFrame.product.price) }}</p>
            </div>
            <button v-if="live.source_type !== 'MOCK'" class="sound" @click="toggleSound">{{ muted ? '소리 켜기' : '소리 끄기' }}</button>
            <PriceCaption :product="pinned" :title="live.title" live>
              <span class="num viewers">{{ viewers }}명 시청</span>
              <button v-if="pinned" class="primary buy" :disabled="!pinned.stock" @click="buy(pinned)">
                {{ pinned.stock ? `구매하기 · 남은 수량 ${pinned.stock}` : '품절' }}
              </button>
            </PriceCaption>
          </div>
          <p v-if="notice" class="notice" role="status">{{ notice }}</p>

          <h2 class="list-title">이 방송의 상품 {{ live.products.length }}개</h2>
          <ul class="products">
            <li v-for="p in live.products" :key="p.id" :class="{ current: p.id === live.pinned_product_id }">
              <button class="row" @click="open(p)">
                <img :src="p.image_url" alt="" />
                <span>{{ p.name }}<small v-if="p.id === live.pinned_product_id"> 지금 소개 중</small></span>
                <b class="num">{{ p.stock ? won(p.price) : '품절' }}</b>
              </button>
            </li>
          </ul>
        </div>

        <aside class="side">
          <div v-if="selected" class="detail stack">
            <div class="detail-head"><h3>{{ selected.name }}</h3><button @click="selected = null" aria-label="상세 닫기">닫기</button></div>
            <img :src="selected.image_url" alt="" />
            <p>{{ selected.description }}</p>
            <p class="num"><b>{{ won(selected.price) }}</b> · 남은 수량 {{ selected.stock }}</p>
            <button class="primary" :disabled="!selected.stock" @click="buy(selected)">{{ selected.stock ? '구매하기' : '품절' }}</button>
          </div>
          <ChatPanel v-else :messages="chats" :disabled="!me.nickname" :placeholder="me.nickname ? `${me.nickname}(으)로 채팅` : ''" @send="sendChat">
            <form v-if="!me.nickname" class="nick" @submit.prevent="setNickname">
              <input name="nickname" maxlength="20" placeholder="닉네임" aria-label="닉네임" required />
              <button>닉네임 정하기</button>
            </form>
          </ChatPanel>
        </aside>
      </div>
    </template>
  </main>
</template>

<style scoped>
.studio { display: grid; grid-template-columns: minmax(0, 1fr) 340px; gap: 20px; align-items: start; }
.side { position: sticky; top: 16px; height: calc(100vh - 120px); }
@media (max-width: 860px) {
  .studio { grid-template-columns: 1fr; }
  .side { position: static; height: 420px; }
}
.mock { width: 100%; height: 100%; display: grid; place-items: center; color: #fff; }
.mock img { height: 100%; width: auto; }
.mock-title { align-self: start; margin-top: 6%; font-size: clamp(1.1rem, 4vw, 2rem); font-weight: 800; padding: 0 24px; text-align: center; }
.mock-price { position: absolute; top: 16px; right: 16px; background: var(--caption); color: var(--ink); font-size: 2rem; font-weight: 800; padding: 4px 14px; border-radius: 3px; margin: 0; }
.sound { position: absolute; top: 12px; left: 12px; }
.viewers { font-size: .9rem; opacity: .85; }
.buy { background: var(--caption); color: var(--ink); border-color: var(--caption); }
.notice { background: var(--surface); padding: 10px 14px; border-left: 4px solid var(--ink); }
.list-title { margin-top: 28px; }
.products { list-style: none; padding: 0; margin: 12px 0 0; background: var(--surface); border-radius: var(--radius); }
.products li { display: flex; align-items: center; gap: 12px; padding: 10px 12px; border-bottom: 1px solid var(--line); }
.products li:has(.row) { padding: 0; }
.products li:last-child { border-bottom: 0; }
.products img { width: 56px; height: 56px; border-radius: 4px; }
.products span { flex: 1; }
.products small { color: var(--onair); font-weight: 700; margin-left: 6px; }
.row { all: unset; box-sizing: border-box; display: flex; align-items: center; gap: 12px; width: 100%; padding: 10px 12px; cursor: pointer; }
.row:hover span { text-decoration: underline; }
.row:focus-visible { outline: 3px solid var(--ink); }
.current { box-shadow: inset 4px 0 var(--onair); }
.detail { background: var(--surface); border-radius: var(--radius); padding: 16px; height: 100%; overflow-y: auto; }
.detail-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.detail img { border-radius: 4px; }
.nick { display: flex; gap: 8px; padding: 10px 10px 0; }
.nick button { flex: none; }
.upcoming { max-width: 680px; }
.when { font-size: 1.25rem; font-weight: 800; }
</style>
