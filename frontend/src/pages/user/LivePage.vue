<script setup>
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api, day, openSocket, saveNickname, viewer, won } from '../../api/client'
import { play } from '../../api/webrtc'

const id = Number(useRoute().params.id)
const me = ref(viewer())
const live = ref(null)
const error = ref('')
const chats = ref([])
const viewers = ref(0)
const selected = ref(null)
const sheet = ref(false) // 모바일: 상품 목록 시트
const toast = ref('')
const text = ref('')
const video = ref(null)
const chatList = ref(null)
const muted = ref(true)
const slide = ref(0)
let ws, pc, timer, toastTimer

const isLive = computed(() => live.value?.status === 'LIVE')
const replay = computed(() => live.value?.status === 'ENDED' && live.value.replay_url)
const pinned = computed(() => live.value?.products.find((p) => p.id === live.value.pinned_product_id))

function say(msg, ms = 3000) {
  toast.value = msg
  clearTimeout(toastTimer)
  if (ms) toastTimer = setTimeout(() => (toast.value = ''), ms)
}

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
  ws.onclose = () => say('실시간 연결이 끊겼어요. 새로고침하면 다시 연결돼요.', 0)
}

watch(() => chats.value.length, async () => {
  await nextTick()
  if (chatList.value) chatList.value.scrollTop = chatList.value.scrollHeight
})

// 영상: 카메라는 WHEP, 사전 녹화는 시작 시각 기준 위치부터, 목업은 이미지 슬라이드
watch(() => [live.value?.status, video.value], async ([status, el]) => {
  clearInterval(timer)
  if (status !== 'LIVE') return
  if (live.value.source_type === 'MOCK') {
    timer = setInterval(() => (slide.value = (slide.value + 1) % (live.value.products.length * 2 + 1)), 4000)
  } else if (el && live.value.source_type === 'CAMERA' && !pc) {
    pc = await play(id, el).catch((e) => say(e.message, 0))
  } else if (el && live.value.source_type === 'MP4') {
    el.addEventListener('loadedmetadata', () => {
      // 모두가 같은 장면을 보도록 시작 시각 기준 위치로, 영상보다 길게 방송하면 처음부터 반복
      el.currentTime = Math.max((Date.now() - new Date(live.value.started_at)) / 1000, 0) % el.duration
    }, { once: true })
  }
})

// 목업 방송 순서: 방송 안내 → 상품마다 사진, 가격
const mockFrame = computed(() => {
  if (!live.value || slide.value === 0) return {}
  const p = live.value.products[Math.floor((slide.value - 1) / 2)]
  return { product: p, showPrice: (slide.value - 1) % 2 === 1 }
})

function submit() {
  const t = text.value.trim()
  if (!t) return
  text.value = ''
  if (me.value.nickname) return ws?.send(JSON.stringify({ type: 'chat', text: t }))
  saveNickname(t.slice(0, 20))
  me.value = viewer()
  connect()
  say(`${me.value.nickname}(으)로 채팅에 참여했어요.`)
}

function open(p) {
  selected.value = p
  sheet.value = true
  api(`/lives/${id}/clicks`, { method: 'POST', body: { product_id: p.id, session_id: me.value.sessionId } }).catch(() => {})
}

async function buy(p) {
  if (!me.value.nickname) return say('채팅창에 닉네임을 먼저 정해 주세요.')
  try {
    const o = await api(`/lives/${id}/orders`, { method: 'POST', body: {
      product_id: p.id, quantity: 1, session_id: me.value.sessionId, nickname: me.value.nickname } })
    say(`주문했어요. ${p.name} ${won(o.amount)}`)
  } catch (e) {
    say(e.message)
  }
}

function toggleSound() {
  muted.value = !muted.value
  video.value.muted = muted.value
}

load().then(() => live.value && connect())
onBeforeUnmount(() => { if (ws) { ws.onclose = null; ws.close() } pc?.close(); clearInterval(timer); clearTimeout(toastTimer) })
</script>

<template>
  <main class="watch">
    <p v-if="error" class="error">{{ error }} <RouterLink to="/">홈으로</RouterLink></p>
    <div v-else-if="live" class="stage">
      <section class="player" aria-label="방송 화면">
        <video v-if="replay" :src="live.replay_url" controls playsinline class="media"></video>
        <template v-else-if="isLive">
          <video v-if="live.source_type === 'CAMERA'" ref="video" autoplay playsinline muted class="media"></video>
          <video v-else-if="live.source_type === 'MP4'" ref="video" :src="live.video_url" autoplay playsinline muted loop class="media"></video>
          <div v-else class="media mock">
            <img v-if="mockFrame.product" :src="mockFrame.product.image_url" alt="" />
            <p v-else class="mock-title">{{ live.title }}</p>
            <p v-if="mockFrame.showPrice" class="mock-price num">{{ won(mockFrame.product.price) }}</p>
          </div>
        </template>
        <img v-else :src="live.thumbnail_url" alt="" class="media dim" />

        <header class="top">
          <RouterLink to="/" class="icon" aria-label="홈으로">‹</RouterLink>
          <div class="title">
            <b>{{ live.title }}</b>
            <span v-if="isLive" class="badge live">LIVE</span>
            <span v-if="isLive" class="count num">{{ viewers }}명 시청</span>
            <span v-else-if="replay" class="badge">다시보기</span>
            <span v-else-if="live.status === 'SCHEDULED'" class="badge">방송 예정</span>
          </div>
          <button v-if="isLive && live.source_type !== 'MOCK'" class="icon" :aria-label="muted ? '소리 켜기' : '소리 끄기'" @click="toggleSound">
            {{ muted ? '🔇' : '🔊' }}
          </button>
          <button class="icon wide only-mobile" @click="sheet = true">상품 {{ live.products.length }}</button>
        </header>

        <div v-if="live.status === 'SCHEDULED'" class="center">
          <p class="big num">{{ day(live.scheduled_at) }}</p>
          <p>방송이 시작되면 이 화면에서 바로 볼 수 있어요.</p>
        </div>
        <div v-else-if="!isLive && !replay" class="center"><p class="big">방송이 끝났어요</p></div>

        <p v-if="toast" class="toast" role="status">{{ toast }}</p>

        <div v-if="isLive" class="bottom">
          <ol ref="chatList" class="chat" aria-live="polite" aria-label="채팅">
            <li v-for="(m, i) in chats" :key="i" :class="{ host: m.admin }"><b>{{ m.admin ? '진행자' : m.nickname }}</b>{{ m.text }}</li>
          </ol>
          <div v-if="pinned" class="pin-card">
            <button class="pin-info" @click="open(pinned)">
              <img :src="pinned.image_url" alt="" />
              <span>
                <small>지금 소개하는 상품</small>
                <span class="name">{{ pinned.name }}</span>
                <b class="num">{{ won(pinned.price) }}</b>
              </span>
            </button>
            <button class="buy" :disabled="!pinned.stock" @click="buy(pinned)">{{ pinned.stock ? '구매' : '품절' }}</button>
          </div>
          <form class="say" @submit.prevent="submit">
            <input v-model="text" :maxlength="me.nickname ? 200 : 20" :aria-label="me.nickname ? '채팅 입력' : '닉네임 입력'"
                   :placeholder="me.nickname ? '채팅을 입력하세요' : '닉네임을 정하고 채팅에 참여하세요'" />
            <button :disabled="!text.trim()">{{ me.nickname ? '보내기' : '참여' }}</button>
          </form>
        </div>
      </section>

      <aside :class="['panel', { open: sheet }]" aria-label="상품">
        <div class="panel-head">
          <button v-if="selected" class="plain" aria-label="상품 목록으로" @click="selected = null">‹</button>
          <h2>{{ selected ? '상품 정보' : `이 방송의 상품 ${live.products.length}개` }}</h2>
          <button class="plain only-mobile" aria-label="닫기" @click="sheet = false">✕</button>
        </div>
        <div v-if="selected" class="detail">
          <img :src="selected.image_url" alt="" />
          <h3>{{ selected.name }}</h3>
          <p class="price num">{{ won(selected.price) }}</p>
          <p>{{ selected.description }}</p>
          <p class="muted num">남은 수량 {{ selected.stock }}개</p>
          <button class="buy full" :disabled="!isLive || !selected.stock" @click="buy(selected)">
            {{ !isLive ? '방송 중에만 구매할 수 있어요' : selected.stock ? '구매하기' : '품절' }}
          </button>
        </div>
        <ul v-else class="list">
          <li v-for="p in live.products" :key="p.id">
            <button class="item" @click="open(p)">
              <img :src="p.image_url" alt="" />
              <span class="info">
                <small v-if="isLive && p.id === live.pinned_product_id" class="tag">지금 소개 중</small>
                <span>{{ p.name }}</span>
                <b class="num" :class="{ soldout: !p.stock }">{{ p.stock ? won(p.price) : '품절' }}</b>
              </span>
            </button>
          </li>
        </ul>
      </aside>
      <div v-if="sheet" class="scrim only-mobile" @click="sheet = false"></div>
    </div>
  </main>
</template>

<style scoped>
.watch { background: #000; min-height: 100vh; }
.watch > .error { color: #fff; padding: 24px; }
.stage { display: flex; justify-content: center; gap: 20px; height: 100vh; padding: 16px; }

/* 세로 9:16 플레이어. 가로 영상은 가운데를 잘라 채운다 */
.player { position: relative; height: 100%; aspect-ratio: 9 / 16; max-width: 100%; border-radius: 12px; overflow: hidden; background: #1e1e23; color: #fff; }
.media { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.dim { filter: brightness(.5); }
.mock { display: grid; place-items: center; }
.mock img { width: 100%; height: 100%; object-fit: cover; }
.mock-title { font-size: 1.6rem; font-weight: 800; text-align: center; padding: 0 24px; }
.mock-price { position: absolute; top: 76px; right: 12px; margin: 0; background: var(--caption); color: var(--ink); font-size: 1.6rem; font-weight: 800; padding: 2px 12px; border-radius: 6px; }

.top { position: absolute; inset: 0 0 auto; display: flex; align-items: center; gap: 8px; padding: 12px; background: linear-gradient(rgba(0, 0, 0, .55), transparent); }
.title { flex: 1; min-width: 0; display: flex; flex-wrap: wrap; align-items: center; gap: 4px 6px; }
.title b { width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; text-shadow: 0 1px 2px rgba(0, 0, 0, .5); }
.count { font-size: .8rem; opacity: .9; }
.icon {
  flex: none; display: inline-grid; place-items: center; min-width: 36px; height: 36px; padding: 0 10px;
  border: 0; border-radius: 18px; background: rgba(0, 0, 0, .35); color: #fff; font-size: 1.1rem; text-decoration: none;
}
.icon.wide { font-size: .85rem; }

.center { position: absolute; inset: 0; display: grid; place-content: center; text-align: center; padding: 24px; }
.big { font-size: 1.6rem; font-weight: 800; margin: 0 0 6px; }

.toast {
  position: absolute; top: 72px; left: 50%; transform: translateX(-50%); margin: 0; z-index: 2;
  width: max-content; max-width: 88%; padding: 8px 16px; border-radius: 20px;
  background: rgba(0, 0, 0, .78); font-size: .9rem; animation: pop .18s ease-out;
}
@keyframes pop { from { opacity: 0; transform: translate(-50%, -6px); } }

.bottom { position: absolute; inset: auto 0 0; display: flex; flex-direction: column; gap: 10px; padding: 40px 12px 12px; background: linear-gradient(transparent, rgba(0, 0, 0, .6) 45%); }
/* 채팅은 영상 위에 흘러가고 위쪽은 서서히 사라진다 */
.chat {
  list-style: none; margin: 0; padding: 32px 0 0; max-height: 30vh; overflow-y: auto; scrollbar-width: none;
  font-size: .92rem; line-height: 1.45; text-shadow: 0 1px 3px rgba(0, 0, 0, .7);
  -webkit-mask-image: linear-gradient(transparent, #000 32px); mask-image: linear-gradient(transparent, #000 32px);
}
.chat li + li { margin-top: 4px; }
.chat b { margin-right: 6px; opacity: .7; }
.chat .host b { opacity: 1; color: var(--caption); }

.pin-card { display: flex; align-items: center; gap: 8px; background: #fff; color: var(--ink); border-radius: 10px; padding: 8px; }
.pin-info { all: unset; flex: 1; min-width: 0; display: flex; gap: 10px; align-items: center; cursor: pointer; }
.pin-info:focus-visible { outline: 3px solid var(--live); }
.pin-info img { width: 48px; height: 48px; border-radius: 6px; flex: none; }
.pin-info > span { display: flex; flex-direction: column; min-width: 0; }
.pin-info small { color: var(--live); font-weight: 700; font-size: .75rem; }
.name { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: .9rem; }
.buy { background: var(--live); border-color: var(--live); color: #fff; border-radius: 8px; }
.buy.full { width: 100%; padding: 12px; margin-top: 8px; }
.say { display: flex; gap: 8px; }
.say input { border: 0; border-radius: 22px; padding: 10px 16px; background: rgba(255, 255, 255, .18); color: #fff; }
.say input::placeholder { color: rgba(255, 255, 255, .7); }
.say button { border: 0; border-radius: 22px; background: #fff; color: var(--ink); }

.panel { width: 360px; height: 100%; display: flex; flex-direction: column; overflow: hidden; background: #fff; border-radius: 12px; }
.panel-head { display: flex; align-items: center; gap: 8px; padding: 14px 16px; border-bottom: 1px solid var(--line); }
.panel-head h2 { flex: 1; font-size: 1.05rem; }
.plain { border: 0; background: none; padding: 4px 8px; font-size: 1.2rem; }
.list { list-style: none; margin: 0; padding: 4px 0; overflow-y: auto; }
.item { all: unset; box-sizing: border-box; display: flex; gap: 12px; align-items: center; width: 100%; padding: 10px 16px; cursor: pointer; }
.item:hover { background: var(--bg); }
.item:focus-visible { outline: 3px solid var(--ink); outline-offset: -3px; }
.item img { width: 72px; height: 72px; border-radius: 8px; flex: none; }
.info { display: flex; flex-direction: column; min-width: 0; }
.tag { color: var(--live); font-size: .75rem; font-weight: 800; }
.soldout { color: var(--muted); }
.detail { overflow-y: auto; padding: 16px; }
.detail img { width: 100%; border-radius: 10px; }
.detail h3 { margin-top: 14px; font-size: 1.15rem; }
.price { font-size: 1.4rem; font-weight: 800; margin: 4px 0 10px; }

@media (max-width: 760px) {
  .stage { padding: 0; gap: 0; height: 100dvh; }
  .player { width: 100%; aspect-ratio: auto; border-radius: 0; }
  .panel {
    position: fixed; inset: auto 0 0; width: auto; height: 72dvh; z-index: 10;
    border-radius: 16px 16px 0 0; transform: translateY(100%); transition: transform .25s ease-out;
  }
  .panel.open { transform: none; }
  .scrim { position: fixed; inset: 0; z-index: 9; background: rgba(0, 0, 0, .45); }
}
@media (prefers-reduced-motion: reduce) { .panel { transition: none; } .toast { animation: none; } }
</style>
