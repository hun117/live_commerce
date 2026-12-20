<script setup>
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api, day, openSocket, saveNickname, viewer, won } from '../../api/client'
import { play } from '../../api/webrtc'
import { viewerImage } from '../../viewerImages'

const id = Number(useRoute().params.id)
const me = ref(viewer())
const live = ref(null)
const error = ref('')
const chats = ref([])
const viewers = ref(0)
const socketState = ref('connecting')
const selectedId = ref(null)
const ordering = ref(false)
const toast = ref('')
const text = ref('')
const video = ref(null)
const mediaError = ref('')
const chatList = ref(null)
const chatInput = ref(null)
const muted = ref(true)
const slide = ref(0)
const mobile = window.matchMedia('(max-width: 760px)')
const compact = ref(mobile.matches)
const productsOpen = ref(false)
const panel = ref(null)
const listBack = ref(null)
let ws, toastTimer
let disposed = false

const isLive = computed(() => live.value?.status === 'LIVE')
const scheduled = computed(() => live.value?.status === 'SCHEDULED')
const replay = computed(() => live.value?.status === 'ENDED' && live.value.replay_url)
const pinned = computed(() => live.value?.products.find((p) => p.id === live.value.pinned_product_id))
const selected = computed(() => live.value?.products.find((p) => p.id === selectedId.value))
const mockFrame = computed(() => {
  if (!live.value || slide.value === 0) return {}
  const product = live.value.products[Math.floor((slide.value - 1) / 2)]
  return { product, showPrice: (slide.value - 1) % 2 === 1 }
})
const mockImage = computed(() => viewerImage(mockFrame.value.product?.image_url || live.value?.thumbnail_url))

function say(message) {
  toast.value = message
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => (toast.value = ''), 4200)
}

async function load() {
  error.value = ''
  try {
    const data = await api(`/lives/${id}`)
    if (disposed) return
    live.value = data
    chats.value = data.recent_chats
  } catch (e) {
    if (disposed) return
    if (live.value) say(e.message)
    else error.value = e.message
  }
}

function connect() {
  if (ws) {
    ws.onclose = null
    ws.close()
  }
  socketState.value = 'connecting'
  ws = openSocket(id, { session_id: me.value.sessionId, nickname: me.value.nickname }, (m) => {
    if (m.type === 'chat') chats.value.push(m)
    else if (m.type === 'viewer_count') viewers.value = m.count
    else if (m.type === 'pin') live.value.pinned_product_id = m.product_id
    else if (m.type === 'stock') {
      const product = live.value.products.find((p) => p.id === m.product_id)
      if (product) product.stock = m.stock
    } else if (m.type === 'status') load()
  })
  ws.onopen = () => (socketState.value = 'open')
  ws.onclose = () => (socketState.value = 'closed')
}

watch(chats, () => {
  if (chatList.value) chatList.value.scrollTop = chatList.value.scrollHeight
}, { deep: 1, flush: 'post' })

watch([() => live.value?.status, () => live.value?.source_type, video], ([status, source, el], _, onCleanup) => {
  mediaError.value = ''
  if (status !== 'LIVE') return
  if (source === 'MOCK') {
    slide.value = 0
    const timer = setInterval(() => {
      slide.value = (slide.value + 1) % (live.value.products.length * 2 + 1)
    }, 4000)
    onCleanup(() => clearInterval(timer))
  } else if (source === 'CAMERA' && el) {
    let active = true
    let connection
    onCleanup(() => {
      active = false
      connection?.close()
    })
    play(id, el).then((pc) => {
      if (active) connection = pc
      else pc.close()
    }).catch((e) => {
      if (active) mediaError.value = e.message
    })
  }
}, { flush: 'post' })

function syncMp4({ target }) {
  if (!Number.isFinite(target.duration) || !target.duration) return
  const elapsed = (Date.now() - new Date(live.value.started_at)) / 1000
  target.currentTime = Math.max(elapsed, 0) % target.duration
}

function submit() {
  const message = text.value.trim()
  if (!message || socketState.value !== 'open') return
  text.value = ''
  if (me.value.nickname) {
    ws.send(JSON.stringify({ type: 'chat', text: message }))
    return
  }
  saveNickname(message.slice(0, 20))
  me.value = viewer()
  connect()
  say(`${me.value.nickname}(으)로 채팅에 참여했어요.`)
}

function layoutChanged(event) {
  productsOpen.value = false
  compact.value = event.matches
}
mobile.addEventListener('change', layoutChanged)

function showProducts() {
  if (compact.value && panel.value && !panel.value.open) {
    productsOpen.value = true
    panel.value.showModal()
  }
}

async function openProduct(product) {
  selectedId.value = product.id
  showProducts()
  api(`/lives/${id}/clicks`, {
    method: 'POST',
    body: { product_id: product.id, session_id: me.value.sessionId },
  }).catch(() => {})
  await nextTick()
  listBack.value?.focus()
}

async function backToProducts() {
  const previous = selectedId.value
  selectedId.value = null
  await nextTick()
  panel.value?.querySelector(`[data-product-id="${previous}"]`)?.focus()
}

function closeProducts() {
  if (compact.value) panel.value?.close()
}

async function buy(product) {
  if (!isLive.value || !product.stock || ordering.value) return
  if (!me.value.nickname) {
    closeProducts()
    await nextTick()
    chatInput.value?.focus()
    say('구매하려면 채팅창에서 닉네임을 먼저 정해 주세요.')
    return
  }

  ordering.value = true
  try {
    const order = await api(`/lives/${id}/orders`, { method: 'POST', body: {
      product_id: product.id, quantity: 1, session_id: me.value.sessionId, nickname: me.value.nickname,
    } })
    if (!disposed) say(`주문했어요. ${product.name} ${won(order.amount)}`)
  } catch (e) {
    if (!disposed) say(e.message)
  } finally {
    ordering.value = false
  }
}

function toggleSound() {
  if (!video.value) return
  muted.value = !muted.value
  video.value.muted = muted.value
}

async function start() {
  await load()
  if (live.value && !disposed) connect()
}
start()

onBeforeUnmount(() => {
  disposed = true
  if (ws) {
    ws.onclose = null
    ws.close()
  }
  mobile.removeEventListener('change', layoutChanged)
  clearTimeout(toastTimer)
})
</script>

<template>
  <main class="viewer-ui watch">
    <div v-if="error || !live" class="viewer-wrap watch-state">
      <div v-if="error" class="viewer-empty" role="alert">
        <p>방송을 불러오지 못했어요. {{ error }}</p>
        <button type="button" class="viewer-action" @click="start">다시 시도</button>
        <RouterLink to="/">방송 홈</RouterLink>
      </div>
      <p v-else class="viewer-empty" role="status">방송을 불러오는 중이에요.</p>
    </div>

    <div v-else class="watch-inner">
      <nav class="watch-nav" aria-label="시청 메뉴">
        <RouterLink to="/"><span class="viewer-chevron back" aria-hidden="true"></span> 방송 홈</RouterLink>
        <RouterLink to="/orders">내 주문 <span class="viewer-chevron" aria-hidden="true"></span></RouterLink>
      </nav>

      <div class="stage">
        <section :class="['player', { 'has-replay': replay }]" aria-label="방송 화면">
          <video v-if="replay" :src="live.replay_url" :poster="viewerImage(live.thumbnail_url)" controls playsinline
                 class="media replay-media" @error="mediaError = '다시보기 영상을 재생할 수 없어요.'"></video>
          <template v-else-if="isLive">
            <video v-if="live.source_type === 'CAMERA'" ref="video" autoplay playsinline :muted="muted" class="media"></video>
            <video v-else-if="live.source_type === 'MP4'" ref="video" :src="live.video_url" autoplay playsinline :muted="muted" loop
                   class="media" @loadedmetadata="syncMp4" @error="mediaError = '방송 영상을 재생할 수 없어요.'"></video>
            <div v-else class="media mock">
              <img v-if="mockImage" :src="mockImage" alt="" class="mock-backdrop" />
              <img v-if="mockImage" :src="mockImage" :alt="mockFrame.product?.name || ''" class="mock-photo" />
              <p v-if="mockFrame.product && mockFrame.showPrice" class="mock-price num">
                {{ mockFrame.product.name }} <strong>{{ won(mockFrame.product.price) }}</strong>
              </p>
            </div>
          </template>
          <img v-else-if="live.thumbnail_url" :src="viewerImage(live.thumbnail_url)" alt="" class="media preview-media" />

          <header class="player-head">
            <RouterLink v-if="compact" to="/" class="player-icon" aria-label="방송 홈">
              <span class="viewer-chevron back" aria-hidden="true"></span>
            </RouterLink>
            <div class="player-heading">
              <div class="player-status">
                <template v-if="isLive">
                  <span class="viewer-chip is-live">라이브</span>
                  <span class="count num">{{ viewers.toLocaleString('ko-KR') }}명 시청</span>
                </template>
                <span v-else class="viewer-chip">{{ replay ? '다시보기' : scheduled ? '방송 예정' : '방송 종료' }}</span>
              </div>
              <h1>{{ live.title }}</h1>
            </div>
            <button v-if="isLive && live.source_type !== 'MOCK'" type="button" class="player-icon"
                    :aria-label="muted ? '소리 켜기' : '소리 끄기'" @click="toggleSound">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M11 5 6 9H3v6h3l5 4V5Z" />
                <path v-if="muted" d="m16 10 5 5m0-5-5 5" />
                <path v-else d="M15 9a4 4 0 0 1 0 6m3-9a8 8 0 0 1 0 12" />
              </svg>
            </button>
            <button v-if="compact && !isLive" type="button" class="player-icon nonlive-products" aria-haspopup="dialog" @click="showProducts">
              상품 {{ live.products.length }}
            </button>
          </header>

          <p v-if="mediaError" class="media-notice" role="alert">{{ mediaError }}</p>
          <p v-if="toast && !productsOpen" class="notice" role="status">{{ toast }}</p>

          <div v-if="isLive" class="player-foot">
            <p v-if="socketState === 'closed'" class="connection" role="status">실시간 연결이 끊겼어요. 새로고침하면 다시 연결돼요.</p>
            <ol v-if="chats.length" ref="chatList" class="chat" aria-live="polite" aria-label="채팅" tabindex="0">
              <li v-for="(message, i) in chats" :key="i" :class="{ host: message.admin }">
                <b>{{ message.admin ? '진행자' : message.nickname }}</b> {{ message.text }}
              </li>
            </ol>
            <div v-if="pinned" class="pin-card">
              <button type="button" class="pin-info" @click="openProduct(pinned)">
                <img v-if="pinned.image_url" :src="viewerImage(pinned.image_url)" alt="" />
                <span class="pin-copy">
                  <small>지금 소개하는 상품</small>
                  <span class="pin-name">{{ pinned.name }}</span>
                  <strong class="num">{{ won(pinned.price) }}</strong>
                </span>
              </button>
              <button type="button" class="viewer-action" :disabled="!pinned.stock || ordering" @click="buy(pinned)">
                {{ pinned.stock ? '구매' : '품절' }}
              </button>
            </div>
            <div class="player-tools">
              <form class="chat-form" @submit.prevent="submit">
                <input ref="chatInput" v-model="text" :maxlength="me.nickname ? 200 : 20"
                       :aria-label="me.nickname ? '채팅 입력' : '닉네임 입력'"
                       :placeholder="me.nickname ? '채팅을 입력하세요' : '닉네임을 입력하세요'" />
                <button :disabled="!text.trim() || socketState !== 'open'">{{ me.nickname ? '보내기' : '참여' }}</button>
              </form>
              <button v-if="compact" type="button" class="player-icon product-trigger" aria-haspopup="dialog" @click="showProducts">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" aria-hidden="true">
                  <path d="M5 8h14l1 12H4L5 8Z" stroke-linejoin="round" />
                  <path d="M9 9V6a3 3 0 0 1 6 0v3" stroke-linecap="round" />
                </svg>
                <span>상품 {{ live.products.length }}</span>
              </button>
            </div>
          </div>

          <div v-else-if="scheduled || !replay" class="preview-copy">
            <template v-if="scheduled">
              <time class="num" :datetime="live.scheduled_at">{{ day(live.scheduled_at) }}</time>
              <p>{{ live.description || '시작 시각에 이 화면에서 방송을 볼 수 있어요.' }}</p>
            </template>
            <p v-else>재생할 수 있는 다시보기가 없어요.</p>
          </div>
        </section>

        <component :is="compact ? 'dialog' : 'aside'" ref="panel" class="product-panel" aria-labelledby="products-title"
                   @close="productsOpen = false" @click.self="closeProducts">
          <header class="panel-head">
            <button v-if="selected" ref="listBack" type="button" class="panel-icon" aria-label="상품 목록으로" @click="backToProducts">
              <span class="viewer-chevron back" aria-hidden="true"></span>
            </button>
            <h2 id="products-title">
              {{ selected ? '상품 정보' : '방송 상품' }}
              <span v-if="!selected" class="num">{{ live.products.length }}</span>
            </h2>
            <button v-if="compact" type="button" class="panel-icon close-panel" aria-label="상품 닫기" @click="closeProducts">×</button>
          </header>
          <div v-if="toast && productsOpen" class="sheet-notice" role="status">{{ toast }}</div>

          <div v-if="selected" class="product-detail">
            <img v-if="selected.image_url" :src="viewerImage(selected.image_url)" alt="" />
            <h3>{{ selected.name }}</h3>
            <p class="detail-price num">{{ won(selected.price) }}</p>
            <p v-if="selected.description" class="detail-description">{{ selected.description }}</p>
            <p class="stock num">{{ selected.stock ? `남은 수량 ${selected.stock}개` : '품절' }}</p>
            <button type="button" class="viewer-action" :disabled="!isLive || !selected.stock || ordering" @click="buy(selected)">
              {{ !isLive ? '라이브 중 구매 가능' : !selected.stock ? '품절' : ordering ? '주문 중…' : '구매하기' }}
            </button>
          </div>
          <ul v-else-if="live.products.length" class="product-list">
            <li v-for="product in live.products" :key="product.id">
              <button type="button" class="product-row" :data-product-id="product.id" @click="openProduct(product)">
                <span class="product-image"><img v-if="product.image_url" :src="viewerImage(product.image_url)" alt="" /></span>
                <span class="product-info">
                  <small v-if="isLive && product.id === live.pinned_product_id" class="pin-label">지금 소개 중</small>
                  <span>{{ product.name }}</span>
                  <strong class="num">{{ won(product.price) }}</strong>
                  <small v-if="isLive" class="stock num">{{ product.stock ? `남은 수량 ${product.stock}개` : '품절' }}</small>
                </span>
                <span class="viewer-chevron" aria-hidden="true"></span>
              </button>
            </li>
          </ul>
          <p v-else class="panel-empty">등록된 상품이 없어요.</p>
        </component>
      </div>
    </div>
  </main>
</template>

<style scoped>
.watch { min-height: 100dvh; background: #edf0f9; }
.watch-inner { width: fit-content; max-width: 100%; margin-inline: auto; padding: 13px 24px 22px; }
.watch-nav { display: flex; justify-content: space-between; align-items: center; gap: 20px; margin-bottom: 8px; }
.watch-nav a { display: inline-flex; align-items: center; gap: 8px; min-height: 36px; text-decoration: none; color: #354467; font-size: .86rem; font-weight: 800; }
.watch-nav a:hover { color: var(--viewer-blue); text-decoration: underline; }
.back { transform: rotate(135deg); }
.watch-state { padding-top: 30px; }
.watch-state p { margin-top: 0; }
.watch-state a { margin-left: 12px; }
.stage {
  --panel-width: clamp(295px, 34vw, 385px);
  --stage-height: clamp(510px, min(calc(100dvh - 80px), calc((100vw - var(--panel-width) - 82px) * 1.778)), 860px);
  display: flex;
  gap: 16px;
  align-items: stretch;
  height: var(--stage-height);
}
.player {
  position: relative;
  isolation: isolate;
  height: 100%;
  aspect-ratio: 9 / 16;
  overflow: clip; /* hidden이면 포커스·안내 문구가 넘칠 때 플레이어가 옆으로 스크롤돼 잘려 보인다 */
  border-radius: 17px;
  background: #151b31;
  color: white;
}
.media { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.replay-media { object-fit: contain; background: #101421; }
.preview-media { filter: brightness(.82); }
.mock img { position: absolute; inset: 0; width: 100%; height: 100%; }
.mock-backdrop { object-fit: cover; filter: blur(40px) brightness(.53); transform: scale(1.15); }
.mock-photo { object-fit: contain; }
.mock-price {
  position: absolute;
  right: 14px;
  left: 14px;
  top: 56%;
  width: fit-content;
  max-width: calc(100% - 28px);
  padding: 8px 12px;
  margin: 0 auto;
  border-radius: 8px;
  background: #e9edff;
  color: var(--viewer-ink);
  overflow-wrap: anywhere;
}
.mock-price strong { margin-left: 5px; }

.player-head {
  position: absolute;
  inset: 0 0 auto;
  display: flex;
  align-items: start;
  gap: 10px;
  padding: max(16px, env(safe-area-inset-top)) 14px 34px;
  background: linear-gradient(180deg, #101525ea, #101525a6 56%, transparent);
  pointer-events: none;
}
.player-head a, .player-head button { pointer-events: auto; }
.player-heading { flex: 1; min-width: 0; }
.player-status { display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }
.player-heading h1 {
  margin-top: 7px;
  font-size: 1.05rem;
  line-height: 1.3;
  text-shadow: 0 1px 4px #151b31;
  overflow-wrap: anywhere;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.count { font-size: .76rem; font-weight: 700; }
.player-icon, .panel-icon { display: inline-grid; place-items: center; flex: none; padding: 0; min-width: 44px; min-height: 44px; border: 0; text-decoration: none; border-radius: 11px; }
.player-icon { background: #161b2bdc; color: white; }
.player-icon svg { width: 20px; height: 20px; }
.nonlive-products { padding-inline: 8px; font-size: .77rem; }
.player :focus-visible { outline-color: #bbc7ff; }
.player .pin-card :focus-visible { outline-color: var(--viewer-blue); }
.notice, .media-notice {
  position: absolute;
  z-index: 1;
  top: 95px;
  left: 14px;
  right: 14px;
  margin: 0;
  padding: 10px 12px;
  border-radius: 9px;
  background: #151b31f0;
  color: white;
  font-size: .82rem;
  overflow-wrap: anywhere;
  pointer-events: none;
}
.media-notice { top: 33%; text-align: center; }

.player-foot {
  position: absolute;
  inset: auto 0 0;
  display: grid;
  gap: 8px;
  padding: 30px 12px max(12px, env(safe-area-inset-bottom));
  background: linear-gradient(0deg, #121727, #121727dd 44%, #121727a8 78%, transparent);
}
.connection { margin: 0; padding: 6px 9px; border-radius: 7px; background: #282e43; font-size: .76rem; }
.chat { display: flex; flex-direction: column; align-items: flex-start; gap: 4px; margin: 0; padding: 3px 3px 4px; max-height: min(22dvh, 150px); overflow-y: auto; scrollbar-width: thin; list-style: none; font-size: .87rem; }
.chat li { padding: 3px 7px; border-radius: 6px; background: #161a29c2; overflow-wrap: anywhere; max-width: 100%; }
.chat b { color: #dde3fd; margin-right: 4px; }
.chat .host b { color: #c4ccff; text-decoration: underline; text-underline-offset: 2px; }
.pin-card { display: flex; align-items: center; gap: 8px; padding: 7px; border-radius: 11px; background: white; color: var(--viewer-ink); }
.pin-info { flex: 1; min-width: 0; display: flex; gap: 9px; align-items: center; padding: 2px; border: 0; text-align: left; }
.pin-info img { width: 52px; height: 52px; object-fit: cover; border-radius: 7px; flex: none; }
.pin-copy { min-width: 0; display: grid; line-height: 1.35; }
.pin-copy small { color: var(--viewer-blue); font-size: .73rem; }
.pin-copy strong { font-size: .94rem; }
.pin-name { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: .83rem; }
.pin-card .viewer-action { padding-inline: 12px; flex: none; }
.player-tools, .chat-form { display: flex; gap: 7px; }
.chat-form { flex: 1; min-width: 0; padding: 3px; border: 1px solid #8b93ac; border-radius: 11px; background: #1e2539; }
.chat-form input { flex: 1; min-width: 0; padding: 6px 7px; background: transparent; border: 0; color: white; font-size: 1rem; }
.chat-form input::placeholder { color: #d7ddf0; font-size: .84rem; }
.chat-form button { min-height: 38px; padding: 4px 10px; border: 0; border-radius: 7px; background: #eaedff; color: #232e7e; font-size: .8rem; }
.chat-form button:disabled { background: #383f56; color: #d7ddf0; opacity: 1; }
.product-trigger { padding: 3px 9px; background: #e9edff; color: #222e89; font-size: .69rem; line-height: 1.15; }
.preview-copy { position: absolute; inset: auto 0 0; max-height: 60%; overflow: auto; padding: 52px 18px max(24px, env(safe-area-inset-bottom)); background: linear-gradient(transparent, #13192be8 47%, #13192b); overflow-wrap: anywhere; }
.preview-copy time { font-size: clamp(1.28rem, 4vw, 1.75rem); font-weight: 850; }
.preview-copy p { margin: 6px 0 0; color: #edf0fa; }

.product-panel { display: flex; flex-direction: column; width: var(--panel-width); min-height: 0; border: 1px solid var(--viewer-line); border-radius: 17px; background: white; color: var(--viewer-ink); overflow: hidden; }
.panel-head { display: flex; align-items: center; flex: none; gap: 4px; min-height: 64px; padding: 8px 13px 8px 17px; border-bottom: 1px solid var(--viewer-line); }
.panel-head h2 { flex: 1; font-size: 1.23rem; }
.panel-head h2 span { margin-left: 4px; color: var(--viewer-blue); }
.panel-icon { background: #f1f3fb; color: var(--viewer-ink); }
.close-panel { font-size: 1.5rem; line-height: 1; }
.product-list { list-style: none; margin: 0; padding: 0 14px; overflow-y: auto; }
.product-list li + li { border-top: 1px solid var(--viewer-line); }
.product-row { display: flex; align-items: center; gap: 12px; width: 100%; padding: 12px 4px; border: 0; white-space: normal; text-align: left; }
.product-row:hover { background: #f2f4ff; }
.product-row:focus-visible { outline-offset: -3px; }
.product-image { width: 70px; height: 70px; flex: none; border-radius: 8px; overflow: hidden; background: var(--viewer-ice); }
.product-image img { width: 100%; height: 100%; object-fit: cover; }
.product-info { display: grid; flex: 1; gap: 1px; min-width: 0; font-size: .92rem; overflow-wrap: anywhere; }
.pin-label { color: var(--viewer-blue); font-size: .74rem; font-weight: 800; }
.stock { color: var(--viewer-muted); font-size: .8rem; }
.product-detail { padding: 16px; overflow-y: auto; overflow-wrap: anywhere; }
.product-detail img { width: 100%; height: auto; max-height: 290px; aspect-ratio: 4 / 3; object-fit: cover; border-radius: 10px; margin-bottom: 15px; }
.product-detail h3 { font-size: 1.27rem; }
.detail-price { font-size: 1.25rem; font-weight: 850; margin: 4px 0 10px; }
.detail-description { font-size: .9rem; }
.product-detail .viewer-action { width: 100%; margin-top: 3px; white-space: normal; }
.panel-empty { padding: 16px; margin: 0; color: var(--viewer-muted); }
.sheet-notice { flex: none; margin: 9px 14px 0; padding: 8px 10px; border-radius: 8px; background: var(--viewer-ice); color: #25338b; font-size: .82rem; overflow-wrap: anywhere; }

@media (max-width: 760px) {
  .watch { background: #151b31; }
  .watch-inner { width: auto; padding: 0; }
  .watch-nav { display: none; }
  .stage { display: block; height: max(445px, 100dvh); }
  .player { width: 100%; border-radius: 0; aspect-ratio: auto; }
  .product-panel:not([open]) { display: none; }
  .product-panel {
    position: fixed;
    inset: auto 0 0;
    margin: 0;
    width: 100%;
    max-width: none;
    height: min(72dvh, 650px);
    max-height: none;
    padding: 0 0 env(safe-area-inset-bottom);
    border: 0;
    border-radius: 18px 18px 0 0;
  }
  .product-panel::backdrop { background: #1015259c; }
}
</style>
