<script setup>
import { computed, onBeforeUnmount, ref } from 'vue'
import { useRoute } from 'vue-router'
import { adminToken, api, openSocket, won } from '../../api/client'
import { viewerImage } from '../../viewerImages'
import { publish } from '../../api/webrtc'
import ChatPanel from '../../components/ChatPanel.vue'

const id = Number(useRoute().params.id)
const live = ref(null)
const stats = ref({ viewers: 0, chats_per_min: 0, clicks: 0, orders: 0, order_amount: 0 })
const chats = ref([])
const preview = ref(null)
const error = ref('')
const busy = ref(false)
let ws, stream, session

const onAir = computed(() => live.value?.status === 'LIVE')

async function load() {
  live.value = await api(`/lives/${id}`)
  chats.value = live.value.recent_chats
}

function connect() {
  ws = openSocket(id, { session_id: 'admin', nickname: '진행자', role: 'admin' }, (m) => {
    if (m.type === 'chat') chats.value.push(m)
    else if (m.type === 'stats') stats.value = m
    else if (m.type === 'pin') live.value.pinned_product_id = m.product_id
    else if (m.type === 'stock') {
      const p = live.value.products.find((x) => x.id === m.product_id)
      if (p) p.stock = m.stock
    } else if (m.type === 'status') load()
  }, adminToken.get())
  ws.onclose = (e) => {
    error.value = e.code === 4401 ? '관리자 비밀번호가 바뀌었어요. 다시 로그인하세요.' : '실시간 연결이 끊겼어요. 새로고침하세요.'
  }
}

async function run(fn) {
  error.value = ''
  busy.value = true
  try { await fn() } catch (e) { error.value = e.message } finally { busy.value = false }
}

const startCamera = () => run(async () => {
  if (!navigator.mediaDevices) throw new Error('이 주소에서는 카메라를 쓸 수 없어요. localhost 주소(SSH 터널)로 접속하세요.')
  stream = await navigator.mediaDevices.getUserMedia({ video: { width: 1280, height: 720 }, audio: true }).catch((e) => {
    throw new Error(e.name === 'NotAllowedError' ? '카메라·마이크 권한을 허용하고 다시 켜 주세요.' : '카메라나 마이크를 찾지 못했어요. 장치를 연결하고 다시 켜 주세요.')
  })
  preview.value.srcObject = stream
})

// 카메라 송출: MediaMTX가 송출을 받으면 훅으로 LIVE가 된다
const goLive = () => run(async () => {
  session = await publish(id, stream, adminToken.get())
})
const stopCamera = () => run(async () => {
  await session?.stop()
  session = null
  stream?.getTracks().forEach((t) => t.stop())
  stream = null
})

const start = () => run(async () => (live.value = { ...live.value, ...(await api(`/admin/lives/${id}/start`, { method: 'POST' })) }))
const end = () => run(async () => {
  if (!confirm('방송을 종료할까요? 종료하면 다시 시작할 수 없어요.')) return
  await session?.stop()
  live.value = { ...live.value, ...(await api(`/admin/lives/${id}/end`, { method: 'POST' })) }
})
const pin = (productId) => run(() => api(`/admin/lives/${id}/pin`, { method: 'POST', body: { product_id: productId } }))
const sendChat = (text) => ws?.send(JSON.stringify({ type: 'chat', text }))

load().then(connect).catch((e) => (error.value = e.message))
onBeforeUnmount(() => { if (ws) { ws.onclose = null; ws.close() } session?.stop(); stream?.getTracks().forEach((t) => t.stop()) })
</script>

<template>
  <main class="page">
    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <template v-if="live">
      <div class="head">
        <div>
          <span :class="['tally', { on: onAir }]">{{ onAir ? '방송 중' : live.status === 'ENDED' ? '종료됨' : '대기 중' }}</span>
          <h1>{{ live.title }}</h1>
        </div>
        <RouterLink :to="`/live/${id}`" target="_blank" class="button">시청 화면 열기</RouterLink>
      </div>

      <dl class="meters num" aria-label="실시간 지표">
        <div><dt>시청자</dt><dd>{{ stats.viewers }}</dd></div>
        <div><dt>분당 채팅</dt><dd>{{ stats.chats_per_min }}</dd></div>
        <div><dt>상품 클릭</dt><dd>{{ stats.clicks }}</dd></div>
        <div><dt>주문</dt><dd>{{ stats.orders }}</dd></div>
        <div><dt>주문 금액</dt><dd>{{ won(stats.order_amount) }}</dd></div>
      </dl>

      <div class="grid">
        <section class="stack">
          <div class="frame">
            <video v-if="live.source_type === 'CAMERA'" ref="preview" autoplay playsinline muted></video>
            <img v-else :src="viewerImage(live.thumbnail_url)" alt="" />
          </div>
          <div class="controls">
            <template v-if="live.source_type === 'CAMERA' && live.status !== 'ENDED'">
              <button :disabled="busy || onAir" @click="startCamera">카메라 켜기</button>
              <button class="primary onair" :disabled="busy || onAir" @click="goLive">송출 시작</button>
              <button :disabled="busy || !onAir" @click="stopCamera">송출 중지</button>
            </template>
            <button v-else-if="live.status === 'SCHEDULED'" class="primary onair" :disabled="busy" @click="start">방송 시작</button>
            <button v-if="onAir" class="danger" :disabled="busy" @click="end">방송 종료</button>
          </div>
          <p v-if="live.source_type === 'CAMERA'" class="muted">시청 화면은 세로라서 미리보기처럼 양옆이 잘려요. 송출을 중지하면 방송이 종료되고 녹화본이 다시보기로 올라가요.</p>
        </section>
        <section class="stack">
          <h2>상품 고정</h2>
          <ul class="pins">
            <li v-for="p in live.products" :key="p.id" :class="{ current: p.id === live.pinned_product_id }">
              <img :src="viewerImage(p.image_url)" alt="" />
              <span>{{ p.name }}<br /><small class="muted num">{{ won(p.price) }} · 재고 {{ p.stock }}</small></span>
              <button v-if="p.id === live.pinned_product_id" :disabled="busy" @click="pin(null)">고정 해제</button>
              <button v-else class="primary" :disabled="busy || !onAir" @click="pin(p.id)">고정</button>
            </li>
          </ul>
        </section>
        <ChatPanel class="chat" :messages="chats" placeholder="진행자로 채팅" @send="sendChat" />
      </div>
    </template>
  </main>
</template>

<style scoped>
.head { display: flex; justify-content: space-between; align-items: end; gap: 12px; }
.meters { display: flex; flex-wrap: wrap; gap: 1px; margin: 20px 0; background: var(--line); border: 1px solid var(--line); border-radius: 16px; overflow: hidden; }
.meters div { flex: 1 1 120px; background: var(--surface); padding: 14px 18px; }
.meters dt { font-size: .85rem; color: var(--muted); }
.meters dd { margin: 0; font-size: 1.5rem; font-weight: 800; }
.grid { display: grid; grid-template-columns: 300px minmax(0, 1fr) 320px; gap: 20px; align-items: start; }
.grid .frame { aspect-ratio: 9 / 16; border-radius: 17px; background: #151b31; }
.chat { height: 640px; }
@media (max-width: 960px) { .grid { grid-template-columns: 1fr; } .grid .frame { max-width: 300px; } .chat { height: 420px; } }
.controls { display: flex; gap: 8px; flex-wrap: wrap; }
.onair:not(:disabled) { background: var(--onair); border-color: var(--onair); }
.pins { list-style: none; padding: 0; margin: 0; background: var(--surface); border: 1px solid var(--line); border-radius: 16px; overflow: hidden; }
.pins li { display: flex; align-items: center; gap: 12px; padding: 10px 12px; border-bottom: 1px solid var(--line); }
.pins li:last-child { border-bottom: 0; }
.pins img { width: 52px; height: 52px; border-radius: 8px; object-fit: cover; }
.pins span { flex: 1; }
.current { box-shadow: inset 4px 0 var(--onair); }
</style>
