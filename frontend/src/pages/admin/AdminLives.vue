<script setup>
import { computed, ref } from 'vue'
import { api, when } from '../../api/client'

const lives = ref([])
const products = ref([])
const form = ref(null)
const error = ref('')
const SOURCES = { CAMERA: '카메라 생방송', MOCK: '목업 이미지', MP4: '사전 녹화 MP4' }
const STATUS = { SCHEDULED: '예정', LIVE: '방송 중', ENDED: '종료' }

async function load() {
  ;[lives.value, products.value] = await Promise.all([api('/lives'), api('/admin/products')])
}

const local = (iso) => {
  const d = new Date(iso)
  return new Date(d - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
}

async function edit(id) {
  error.value = ''
  if (!id) {
    form.value = { title: '', description: '', source_type: 'CAMERA', video_url: '', scheduled_at: local(new Date()),
                   is_home_pick: false, product_ids: [], featured_product_id: null }
    return
  }
  const l = await api(`/lives/${id}`)
  form.value = { id, title: l.title, description: l.description, source_type: l.source_type, video_url: l.video_url,
                 scheduled_at: local(l.scheduled_at), is_home_pick: l.is_home_pick,
                 product_ids: l.products.map((p) => p.id), featured_product_id: l.featured_product_id }
}

const chosen = computed(() => products.value.filter((p) => form.value?.product_ids.includes(p.id)))

async function save() {
  error.value = ''
  const { id, ...body } = form.value
  body.scheduled_at = new Date(body.scheduled_at).toISOString()
  if (!body.product_ids.includes(body.featured_product_id)) body.featured_product_id = body.product_ids[0] ?? null
  try {
    await api(id ? `/admin/lives/${id}` : '/admin/lives', { method: id ? 'PUT' : 'POST', body })
    form.value = null
    await load()
  } catch (e) {
    error.value = e.message
  }
}

load().catch((e) => (error.value = e.message))
</script>

<template>
  <main class="page stack">
    <div class="head"><h1>방송 관리</h1><button class="primary" @click="edit()">새 방송 등록</button></div>
    <p v-if="error && !form" class="error">{{ error }}</p>

    <form v-if="form" class="panel stack" @submit.prevent="save">
      <h2>{{ form.id ? '방송 수정' : '새 방송 등록' }}</h2>
      <label>제목<input v-model="form.title" required maxlength="100" /></label>
      <label>소개<textarea v-model="form.description" rows="2"></textarea></label>
      <div class="cols">
        <label>영상 소스
          <select v-model="form.source_type"><option v-for="(v, k) in SOURCES" :key="k" :value="k">{{ v }}</option></select>
        </label>
        <label>시작 시각<input v-model="form.scheduled_at" type="datetime-local" required /></label>
      </div>
      <label v-if="form.source_type === 'MP4'">영상 주소<input v-model="form.video_url" placeholder="/media-files/sample.mp4" required /></label>
      <fieldset>
        <legend>판매 상품 (대표 상품은 방송 목록에 표시돼요)</legend>
        <div v-for="p in products" :key="p.id" class="pick">
          <label class="inline"><input v-model="form.product_ids" type="checkbox" :value="p.id" /> {{ p.name }}</label>
          <label v-if="form.product_ids.includes(p.id)" class="inline muted">
            <input v-model="form.featured_product_id" type="radio" name="featured" :value="p.id" /> 대표 상품
          </label>
        </div>
      </fieldset>
      <label class="inline"><input v-model="form.is_home_pick" type="checkbox" /> 홈 상단에 노출 (한 방송만)</label>
      <p v-if="error" class="error">{{ error }}</p>
      <div class="actions"><button class="primary" :disabled="!chosen.length">저장</button><button type="button" @click="form = null">취소</button></div>
    </form>

    <div class="table-scroll"><table>
      <thead><tr><th>방송</th><th>상태</th><th>영상</th><th>시작 시각</th><th></th></tr></thead>
      <tbody>
        <tr v-for="l in lives" :key="l.id">
          <td><b>{{ l.title }}</b><span v-if="l.is_home_pick" class="muted"> · 홈 상단</span></td>
          <td><span :class="['tally', { on: l.status === 'LIVE' }]">{{ STATUS[l.status] }}</span></td>
          <td>{{ SOURCES[l.source_type] }}</td>
          <td class="num">{{ when(l.scheduled_at) }}</td>
          <td class="actions">
            <button @click="edit(l.id)">수정</button>
            <RouterLink v-if="l.status !== 'ENDED'" :to="`/admin/lives/${l.id}/studio`" class="button primary">스튜디오</RouterLink>
            <RouterLink :to="`/admin/lives/${l.id}/report`" class="button">리포트</RouterLink>
          </td>
        </tr>
      </tbody>
    </table></div>
  </main>
</template>

<style scoped>
.head { display: flex; justify-content: space-between; align-items: center; }
.panel { background: var(--surface); padding: 24px; border: 1px solid var(--line); border-radius: 16px; max-width: 720px; }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
fieldset { border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 14px; }
legend { font-weight: 700; font-size: .9rem; padding: 0 4px; }
.pick { display: flex; gap: 20px; padding: 3px 0; }
.inline { display: inline-flex; gap: 6px; align-items: center; font-weight: 400; }
.inline input { width: auto; margin: 0; }
.actions { display: flex; gap: 8px; flex-wrap: wrap; }
td:nth-child(n+2) { white-space: nowrap; }
td.actions { flex-wrap: nowrap; }
</style>
